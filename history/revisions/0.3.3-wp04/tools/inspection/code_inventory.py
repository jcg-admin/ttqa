"""Recupera un censo estático trazable de fuentes y archivos comprimidos."""

import ast
import hashlib
import io
import json
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile
import tokenize
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


MAX_MEMBER_BYTES = 128 * 1024 * 1024
MAX_EXPANDED_BYTES = 768 * 1024 * 1024
MAX_MEMBERS = 100_000
CODE_SUFFIXES = {
    '.py': 'python', '.pyw': 'python', '.pyi': 'python_stub',
    '.c': 'c', '.h': 'c_header', '.cc': 'cpp', '.cpp': 'cpp',
    '.cxx': 'cpp', '.hpp': 'cpp_header', '.hh': 'cpp_header',
    '.sh': 'shell', '.bash': 'shell', '.zsh': 'shell',
    '.js': 'javascript', '.mjs': 'javascript', '.ts': 'typescript',
    '.awk': 'awk', '.pl': 'perl', '.rb': 'ruby', '.ps1': 'powershell',
    '.bat': 'batch', '.cmd': 'batch', '.mk': 'make', '.cmake': 'cmake',
    '.toml': 'toml', '.yaml': 'yaml', '.yml': 'yaml',
    '.php': 'php', '.cfg': 'configuration', '.conf': 'configuration',
    '.xcu': 'xml_configuration',
}
CONFIG_NAMES = {
    'makefile': 'make', 'gnumakefile': 'make', 'makefile.am': 'make',
    'makefile.in': 'make', 'cmakelists.txt': 'cmake',
    'configure.ac': 'autoconf', 'configure.in': 'autoconf',
    'dockerfile': 'dockerfile', 'package.json': 'json_configuration',
    'setup.cfg': 'configuration', 'tox.ini': 'configuration',
    'pytest.ini': 'configuration', 'ruff.toml': 'toml',
    'requirements.txt': 'requirements', 'requirements-dev.txt': 'requirements',
}
CONFIG_LANGUAGES = {
    'toml', 'yaml', 'json_configuration', 'configuration', 'requirements',
    'make', 'cmake', 'autoconf', 'dockerfile', 'xml_configuration',
    'package_configuration',
}
C_LANGUAGES = {'c', 'c_header'}
PYTHON_LANGUAGES = {'python', 'python_stub'}


@dataclass(frozen=True)
class Entry:
    """Identidad de una ocurrencia; el localizador incluye su contenedor."""

    path: str
    data: bytes
    language: str | None
    depth: int

    @property
    def sha256(self):
        """Calcula la huella de los bytes sin transformar."""
        return digest(self.data)

    def record(self):
        """Produce la representación serializable del inventario."""
        return {'path': self.path, 'bytes': len(self.data),
                'sha256': self.sha256, 'language': self.language,
                'archive_depth': self.depth, 'origin': classify_origin(self.path)}


def digest(data):
    """Calcula una identidad SHA-256."""
    return hashlib.sha256(data).hexdigest()


def archive_kind(name):
    """Reconoce los formatos comprimidos pertinentes por extensión."""
    name = name.lower()
    if name.endswith(('.zip', '.oxt', '.whl', '.jar')):
        return 'zip'
    if name.endswith(('.tar', '.tar.gz', '.tgz', '.tar.xz', '.tar.bz2')):
        return 'tar'
    return None


def valid_member(name):
    """Impide localizadores ambiguos, absolutos o fuera del contenedor."""
    path = PurePosixPath(name)
    return (bool(name) and not path.is_absolute() and '..' not in path.parts
            and '\\' not in name and '\x00' not in name and '!/' not in name
            and not re.match(r'^[A-Za-z]:', name)
            and path.as_posix() == name.rstrip('/'))


def detect_language(name, data):
    """Clasifica fuentes y configuración; reconoce scripts por shebang."""
    path = PurePosixPath(name)
    known = CONFIG_NAMES.get(path.name.lower()) or CODE_SUFFIXES.get(
        path.suffix.lower())
    if known:
        return known
    if path.parent.name == 'debian' and path.name in (
            'control', 'compat', 'dirs', 'files'):
        return 'package_configuration'
    if path.name in ('manifest.xml', 'description.xml'):
        return 'xml_configuration'
    first = data[:256].split(b'\n', 1)[0]
    if first.startswith(b'#!'):
        text = first.decode('ascii', errors='ignore')
        for expression, language in (
            (r'\bpython(?:[0-9.]+)?\b', 'python'),
            (r'\b(?:ba|da|z|k)?sh\b', 'shell'),
            (r'\bperl\b', 'perl'), (r'\bruby\b', 'ruby'),
            (r'\bnode\b', 'javascript'),
            (r'\bmake\b', 'make'),
        ):
            if re.search(expression, text):
                return language
    return None


def classify_origin(path):
    """Distingue fuentes propias, antecedente GI05 y código externo."""
    if path.startswith('resources/') and '!/' in path:
        return 'third_party'
    if path.startswith('sources/gi05-11-') and '!/' in path:
        return 'gi05'
    if path.startswith('resources/'):
        return 'third_party_resource'
    return 'ttqa'


class ArchiveInventory:
    """Recorre archivos como datos, con límites y sin extraer miembros."""

    def __init__(self, max_depth):
        """Inicializa los límites y resultados de una inspección."""
        self.max_depth = max_depth
        self.entries = []
        self.issues = []
        self.expanded_bytes = 0
        self.member_count = 0

    def issue(self, path, kind, detail):
        """Conserva cada exclusión o impedimento con su causa."""
        self.issues.append({'path': path, 'kind': kind, 'detail': detail})

    def accept(self, path, size, reader, depth):
        """Inspecciona una entrada regular bajo límites de consumo."""
        self.member_count += 1
        if self.member_count > MAX_MEMBERS:
            raise ValueError('Archive member count exceeds limit')
        if size > MAX_MEMBER_BYTES:
            self.issue(path, 'member_limit', 'Member size exceeds limit')
            return
        if self.expanded_bytes + size > MAX_EXPANDED_BYTES:
            raise ValueError('Expanded archive bytes exceed limit')
        data = reader()
        if len(data) != size:
            raise ValueError(f'Member size mismatch: {path}')
        self.expanded_bytes += size
        self.entries.append(Entry(path, data, detect_language(path, data),
                                  depth))
        kind = archive_kind(path)
        if kind:
            if depth >= self.max_depth:
                self.issue(path, 'depth_limit', 'Archive depth exceeds limit')
            else:
                self.scan(data, path, depth + 1, path + '!/')

    def scan_zip(self, data, prefix, depth):
        """Recorre miembros ZIP únicos y regulares."""
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            duplicates = Counter(info.filename for info in infos)
            reported = set()
            for info in infos:
                name = info.filename
                path = prefix + name
                if not valid_member(name):
                    self.issue(path, 'unsafe_path', 'Unsafe member path')
                    continue
                if duplicates[name] > 1:
                    if name not in reported:
                        self.issue(path, 'duplicate_member', 'Ambiguous member')
                        reported.add(name)
                    continue
                if info.is_dir():
                    continue
                mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(mode):
                    self.issue(path, 'non_regular_member', 'Symbolic link')
                    continue
                self.accept(path, info.file_size,
                            lambda: archive.read(info), depth)

    def scan_tar(self, data, prefix, depth):
        """Recorre miembros TAR regulares sin resolver enlaces."""
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:*') as archive:
            members = archive.getmembers()
            duplicates = Counter(member.name for member in members)
            reported = set()
            for member in members:
                name = member.name
                path = prefix + name
                if not valid_member(name):
                    self.issue(path, 'unsafe_path', 'Unsafe member path')
                    continue
                if duplicates[name] > 1:
                    if name not in reported:
                        self.issue(path, 'duplicate_member', 'Ambiguous member')
                        reported.add(name)
                    continue
                if member.isdir():
                    continue
                if not member.isfile():
                    self.issue(path, 'non_regular_member', 'Not a regular file')
                    continue
                self.accept(path, member.size,
                            lambda: archive.extractfile(member).read(), depth)

    def scan(self, data, name, depth, prefix):
        """Inspecciona un contenedor y registra cualquier error de formato."""
        try:
            if archive_kind(name) == 'zip':
                self.scan_zip(data, prefix, depth)
            elif archive_kind(name) == 'tar':
                self.scan_tar(data, prefix, depth)
            else:
                raise ValueError('Unsupported archive format')
        except (OSError, ValueError, RuntimeError, EOFError,
                zipfile.BadZipFile, tarfile.TarError) as error:
            self.issue(name, 'invalid_archive', str(error))


def inventory(data, name, max_depth=5):
    """Devuelve ocurrencias de archivos e incidencias de recuperación."""
    if max_depth < 0:
        raise ValueError('Maximum archive depth must not be negative')
    scanner = ArchiveInventory(max_depth)
    scanner.scan(data, name, 0, '')
    return scanner.entries, scanner.issues


def verify_manifest(data):
    """Comprueba CRC, rutas, cobertura exacta, tamaños y huellas del ZIP."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if (len(names) != len(set(names)) or not all(map(valid_member, names))
                or archive.testzip() is not None):
            raise ValueError('Invalid ZIP members or CRC')
        manifest = json.loads(archive.read('manifest.json'))['files']
        expected = {row['path']: row for row in manifest}
        if (len(expected) != len(manifest) or 'manifest.json' in expected
                or set(names) != set(expected) | {'manifest.json'}):
            raise ValueError('Manifest coverage mismatch')
        for name, row in expected.items():
            content = archive.read(name)
            if digest(content) != row['sha256'] or len(content) != row['bytes']:
                raise ValueError(f'Manifest hash or size mismatch: {name}')
        return len(expected)


def exact_duplicates(entries):
    """Agrupa ocurrencias con bytes idénticos, sin deducir equivalencia."""
    groups = defaultdict(list)
    for entry in entries:
        groups[entry.sha256].append(entry.path)
    return [{'sha256': sha, 'paths': sorted(paths), 'occurrences': len(paths)}
            for sha, paths in sorted(groups.items()) if len(paths) > 1]


def source_text(data):
    """Respeta la codificación declarada por una fuente Python."""
    encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
    return data.decode(encoding)


def structural_digest(node):
    """Compara firma y cuerpo AST sin nombre de función ni docstring inicial."""
    body = node.body
    if (body and isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)):
        body = body[1:]
    payload = (type(node).__name__, ast.dump(node.args),
               ast.dump(node.returns) if node.returns else None,
               [ast.dump(item) for item in node.decorator_list],
               [ast.dump(item) for item in body])
    return digest(json.dumps(payload).encode())


def coupling_kind(value):
    """Detecta candidatos a acoplamiento; no prueba dependencia efectiva."""
    if re.match(r'^(?:/(?!/)|[A-Za-z]:[\\/]|\\\\)', value):
        if '\n' not in value and len(value) < 1024:
            return 'absolute_path_literal'
    if re.search(r'(?i)\bBABOK\b|\bP(?:12|24|111|452|480|481|503)-', value):
        return 'project_literal'
    return None


class PythonInventory(ast.NodeVisitor):
    """Inspecciona declaraciones, firmas, atributos y llamadas sintácticas."""

    def __init__(self, path):
        """Asocia el visitante a una fuente sin ejecutarla."""
        self.path = path
        self.stack = []
        self.symbols = []
        self.imports = []
        self.attributes = []
        self.constants = []
        self.calls = []
        self.coupling = []

    def scope(self):
        """Identifica el alcance léxico inmediato."""
        return '.'.join(name for name, _ in self.stack) or '<module>'

    def qualified(self, name):
        """Construye un nombre léxico sin resolver instancias dinámicas."""
        return '.'.join([part for part, _ in self.stack] + [name])

    def symbol_base(self, node, kind):
        """Conserva identidad, ubicación y propósito documentado."""
        name = self.qualified(node.name)
        return {'id': f'{self.path}:{node.lineno}:{name}', 'name': node.name,
                'qualified_name': name, 'kind': kind, 'line': node.lineno,
                'end_line': node.end_lineno, 'scope': self.scope(),
                'docstring': ast.get_docstring(node, clean=False)}

    def visit_ClassDef(self, node):
        """Recupera clases y bases tal como aparecen en la fuente."""
        record = self.symbol_base(node, 'class')
        record.update({'bases': [ast.unparse(item) for item in node.bases],
                       'decorators': [ast.unparse(item)
                                      for item in node.decorator_list]})
        self.symbols.append(record)
        self.stack.append((node.name, 'class'))
        self.generic_visit(node)
        self.stack.pop()

    def visit_FunctionDef(self, node):
        """Distingue métodos, propiedades y funciones locales."""
        in_class = self.stack and self.stack[-1][1] == 'class'
        kind = 'method' if in_class else 'function'
        record = self.symbol_base(node, kind)
        decorators = [ast.unparse(item) for item in node.decorator_list]
        returns = ast.unparse(node.returns) if node.returns else None
        signature = '(' + ast.unparse(node.args) + ')'
        if returns:
            signature += ' -> ' + returns
        record.update({'signature': signature, 'returns': returns,
                       'async': isinstance(node, ast.AsyncFunctionDef),
                       'decorators': decorators,
                       'property': any(item in ('property', 'builtins.property')
                                       or item.endswith(('.setter', '.deleter', '.getter'))
                                       for item in decorators),
                       'structural_sha256': structural_digest(node)})
        self.symbols.append(record)
        self.stack.append((node.name, kind))
        self.generic_visit(node)
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Import(self, node):
        """Conserva importaciones directas y alias."""
        for item in node.names:
            self.imports.append({'module': item.name, 'name': None,
                                 'alias': item.asname or item.name.split('.')[0],
                                 'level': 0, 'line': node.lineno,
                                 'scope': self.scope()})

    def visit_ImportFrom(self, node):
        """Conserva símbolos importados y nivel relativo."""
        for item in node.names:
            self.imports.append({'module': node.module or '', 'name': item.name,
                                 'alias': item.asname or item.name,
                                 'level': node.level, 'line': node.lineno,
                                 'scope': self.scope()})

    def visit_Call(self, node):
        """Recupera el objetivo sintáctico de una llamada."""
        self.calls.append({'caller': self.scope(), 'target': ast.unparse(node.func),
                           'line': node.lineno, 'column': node.col_offset})
        self.generic_visit(node)

    def record_assignment(self, target, annotation, value, line):
        """Recupera asignaciones de clase, instancia y constantes visibles."""
        name = ast.unparse(target)
        row = {'name': name, 'scope': self.scope(), 'line': line,
               'annotation': ast.unparse(annotation) if annotation else None,
               'value_expression': ast.unparse(value)[:500] if value else None}
        if (isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id in ('self', 'cls')) or (
                    self.stack and self.stack[-1][1] == 'class'
                    and isinstance(target, ast.Name)):
            self.attributes.append(row)
        if isinstance(target, ast.Name) and target.id.isupper():
            self.constants.append(row)

    def visit_Assign(self, node):
        """Recupera destinos de asignaciones ordinarias."""
        for target in node.targets:
            self.record_assignment(target, None, node.value, node.lineno)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        """Recupera asignaciones anotadas y declaraciones de atributos."""
        self.record_assignment(node.target, node.annotation, node.value,
                               node.lineno)
        self.generic_visit(node)

    def visit_Constant(self, node):
        """Localiza valores particulares del documento o del entorno."""
        if isinstance(node.value, str):
            kind = coupling_kind(node.value)
            if kind:
                self.coupling.append({'kind': kind, 'value': node.value,
                                      'line': node.lineno,
                                      'scope': self.scope()})


def analyze_python(data, path):
    """Recupera declaraciones mediante AST sin importar ni ejecutar código."""
    visitor = PythonInventory(path)
    report = {'path': path, 'sha256': digest(data), 'status': 'parsed',
              'symbols': visitor.symbols, 'imports': visitor.imports,
              'attributes': visitor.attributes, 'constants': visitor.constants,
              'calls': visitor.calls, 'coupling': visitor.coupling}
    try:
        tree = ast.parse(source_text(data), filename=path, type_comments=True)
        report['docstring'] = ast.get_docstring(tree, clean=False)
        visitor.visit(tree)
    except (SyntaxError, UnicodeError, ValueError) as error:
        report['status'] = 'parse_error'
        report['diagnostic'] = str(error)
    return report


def structural_duplicates(reports):
    """Agrupa firmas/cuerpos AST iguales; no acredita equivalencia funcional."""
    groups = defaultdict(list)
    for report in reports:
        for symbol in report['symbols']:
            if 'structural_sha256' in symbol:
                groups[symbol['structural_sha256']].append({
                    'id': symbol['id'], 'file_sha256': report['sha256'],
                    'qualified_name': symbol['qualified_name'],
                    'signature': symbol['signature']})
    return [{'structural_sha256': sha, 'symbols': rows,
             'distinct_file_contents': len({r['file_sha256'] for r in rows}),
             'status': 'candidate_not_equivalence'}
            for sha, rows in sorted(groups.items()) if len(rows) > 1]


def module_suffix(path):
    """Recupera un nombre de módulo candidato desde su ruta física."""
    path = path.rsplit('!/', 1)[-1]
    return PurePosixPath(path).stem


def consumer_candidates(reports):
    """Conserva aristas candidatas locales/importadas y llamadas no resueltas."""
    by_module = defaultdict(list)
    for report in reports:
        by_module[module_suffix(report['path'])].append(report)
    links = []
    for report in reports:
        symbols = report['symbols']
        for call in report['calls']:
            target = call['target']
            caller = call['caller']
            ids = []
            resolution = 'unresolved'
            if target.startswith(('self.', 'cls.')):
                name = target.split('.', 1)[1]
                class_name = caller.rsplit('.', 1)[0]
                ids = [s['id'] for s in symbols
                       if s['qualified_name'] == f'{class_name}.{name}']
            elif re.fullmatch(r'\w+', target):
                ids = [s['id'] for s in symbols
                       if s['qualified_name'] == target
                       or s['qualified_name'] == f'{caller}.{target}']
            if ids:
                resolution = 'local_candidate'
            else:
                first, *rest = target.split('.')
                for imp in report['imports']:
                    if imp['alias'] != first:
                        continue
                    imported = imp['name'] or (rest[-1] if rest else None)
                    module = imp['module'].split('.')[-1]
                    if imported:
                        ids.extend(s['id'] for candidate in by_module[module]
                                   for s in candidate['symbols']
                                   if s['qualified_name'] == imported)
                if ids:
                    resolution = 'import_candidate'
            links.append({'path': report['path'], **call, 'resolution': resolution,
                          'candidates': sorted(set(ids)), 'status': 'static_candidate'})
    return links


def c_source_location(node, local_file, size):
    """Descarta declaraciones implícitas y las procedentes de encabezados."""
    loc = node.get('loc', {})
    loc = loc.get('expansionLoc', loc)
    if node.get('isImplicit') or not loc or 'includedFrom' in loc:
        return None
    if loc.get('file') and Path(loc['file']) != local_file:
        return None
    offset = loc.get('offset')
    if not isinstance(offset, int) or not 0 <= offset < size:
        return None
    return loc


def c_declarations(tree, local_file, data):
    """Recupera declaraciones del archivo inspeccionado a partir del AST."""
    symbols = []
    kinds = {'FunctionDecl', 'RecordDecl', 'EnumDecl', 'TypedefDecl', 'VarDecl'}
    for node in tree.get('inner', []):
        if node.get('kind') not in kinds:
            continue
        loc = c_source_location(node, local_file, len(data))
        if loc is None:
            continue
        children = node.get('inner', [])
        kind = node['kind']
        row = {'kind': kind, 'name': node.get('name', '<anonymous>'),
               'line': data[:loc['offset']].count(b'\n') + 1,
               'type': node.get('type', {}).get('qualType'),
               'definition': (any(x['kind'] == 'CompoundStmt' for x in children)
                              if kind == 'FunctionDecl' else
                              bool(node.get('completeDefinition') or children)),
               'children': [{'kind': child['kind'], 'name': child.get('name'),
                             'type': child.get('type', {}).get('qualType')}
                            for child in children if child['kind'] in
                            ('ParmVarDecl', 'FieldDecl', 'EnumConstantDecl')]}
        symbols.append(row)
    return symbols


def analyze_c(data, path):
    """Obtiene declaraciones C mediante Clang; no compila ni ejecuta binarios."""
    text = data.decode('utf-8', errors='replace')
    report = {'path': path, 'sha256': digest(data), 'status': 'unavailable',
              'symbols': [], 'attempts': [], 'macros': [], 'includes': []}
    # Estas coincidencias son directivas textuales, no expansión del preprocesador.
    for line_number, line in enumerate(text.splitlines(), 1):
        macro = re.match(r'^\s*#\s*define\s+(\w+)', line)
        include = re.match(r'^\s*#\s*include\s+(.+)', line)
        if macro:
            report['macros'].append({'name': macro[1], 'line': line_number})
        if include:
            report['includes'].append({'target': include[1], 'line': line_number})
    clang = shutil.which('clang')
    if not clang:
        return report
    with tempfile.TemporaryDirectory(prefix='ttqa-census-') as directory:
        local = Path(directory) / 'source.c'
        local.write_bytes(data)
        for standard in ('c17', 'gnu89'):
            command = [clang, f'-std={standard}', '-x', 'c', '-fsyntax-only',
                       '-fno-color-diagnostics', '-Xclang', '-ast-dump=json',
                       str(local)]
            try:
                proc = subprocess.run(command, capture_output=True, timeout=30,
                                      check=False)
            except (OSError, subprocess.TimeoutExpired) as error:
                report['attempts'].append({'standard': standard,
                                           'returncode': None,
                                           'diagnostic': str(error)})
                report['status'] = 'analysis_failed'
                continue
            report['attempts'].append({'standard': standard,
                                       'command': command[:-1] + ['source.c'],
                                       'returncode': proc.returncode,
                                       'diagnostic': proc.stderr.decode(
                                           'utf-8', errors='replace').replace(
                                               str(local), 'source.c')})
            try:
                tree = json.loads(proc.stdout)
                symbols = c_declarations(tree, local, data)
            except (ValueError, KeyError) as error:
                report['attempts'][-1]['ast_diagnostic'] = str(error)
                continue
            report['symbols'] = symbols
            if proc.returncode == 0:
                report['status'] = 'parsed' if standard == 'c17' else 'parsed_legacy'
                break
            report['status'] = 'partial_ast'
    return report
