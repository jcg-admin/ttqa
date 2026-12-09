"""Reproduce los consumidores afectados en un entorno de pruebas aislado."""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest

HISTORICAL_SHA = ('8dac3eec749f300cfa77758b9be9e272'
                  '2337ffa00c07d59e070070a493be42d7')


def execute(command: list[str], cwd: Path) -> dict:
    """Registra el diagnóstico de una ejecución aislada."""
    process = subprocess.run(command, cwd=cwd, capture_output=True,
                             text=True, timeout=120)
    return {'argv': command, 'exit_code': process.returncode,
            'stdout': process.stdout, 'stderr': process.stderr}


def replay(root: Path, historical: Path, output: Path) -> dict:
    """Comprueba Hunspell y estructuras sin sobrescribir evidencia previa."""
    root, historical = root.resolve(), historical.resolve()
    if file_digest(historical) != HISTORICAL_SHA:
        raise ValueError('Historical audit input identity mismatch')
    verified = verify_manifest(historical)
    checkpoint = read_json(root / 'checkpoint.json')
    pdf = root / 'sources/BABOK_Guide_v3.pdf'
    if file_digest(pdf) != checkpoint['source_sha256']:
        raise ValueError('Source PDF identity mismatch')
    with tempfile.TemporaryDirectory(prefix='ttqa_unicode_replay_') as path:
        sandbox = Path(path)
        project = sandbox / 'ttqa'
        for directory in ('tools', 'history', 'evidence'):
            (project / directory).mkdir(parents=True, exist_ok=True)
        # Los candidatos deben residir dentro de la raíz auditada.
        shutil.copytree(root / 'production', project / 'production')
        for directory in ('resources', 'src'):
            (project / directory).symlink_to(root / directory,
                                             target_is_directory=True)
        (sandbox / 'files').symlink_to(root / 'sources',
                                       target_is_directory=True)
        (project / 'history' / historical.name).symlink_to(historical)
        names = ('hunspell_native.py', 'qualify_es_mx.py',
                 'test_hunspell_native.py', 'verify_structures.py')
        for name in names:
            original = root / 'tools' / name
            # La reproducción anterior requiere el punto de entrada original.
            if name == 'verify_structures.py':
                preserved = (root / 'history/revisions/0.3.3-wp05-03'
                             / 'tools' / name)
                if preserved.is_file():
                    original = preserved
            shutil.copyfile(original, project / 'tools' / name)
        tests = execute([sys.executable, '-B',
                         'tools/test_hunspell_native.py'], project)
        audit_command = (
            "import sys,json; from pathlib import Path; "
            "sys.path.insert(0,'tools'); from qualify_es_mx import audit; "
            "Path('evidence/audit.json').write_text("
            "json.dumps(audit(),ensure_ascii=False),encoding='utf-8')"
        )
        audit = execute([sys.executable, '-B', '-c', audit_command], project)
        structural = execute([sys.executable, '-B',
                              'tools/verify_structures.py'], project)
        result = {
            'historical_parent_sha256': HISTORICAL_SHA,
            'historical_manifest_entries': verified['verified'],
            'source_sha256': file_digest(pdf),
            'hunspell': tests, 'orthographic_audit': audit,
            'structural': structural,
        }
        if audit['exit_code'] == 0:
            actual = read_json(project / 'evidence/audit.json')
            expected = read_json(root / 'evidence/orthographic_audit.json')
            result['orthographic_equal'] = actual == expected
            counts = {}
            for item in actual['files']:
                for key, value in item['counts'].items():
                    counts[key] = counts.get(key, 0) + value
            result['orthographic_counts'] = counts
        if structural['exit_code'] == 0:
            report = read_json(
                project / 'evidence/structural_source_checks.json')
            expected = read_json(
                root / 'evidence/structural_source_checks.json')
            result['structural_equal'] = report == expected
            result['structural_report'] = report
        result['passed'] = (
            all(item['exit_code'] == 0 for item in (tests, audit, structural))
            and result.get('orthographic_equal') is True
            and result.get('structural_equal') is True
        )
        write_json(output, result)
        if not result['passed']:
            raise ValueError('Historical normalization regression failed')
        return result


def main() -> None:
    """Ejecuta la reproducción con la dependencia histórica explícita."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('historical', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = replay(args.root, args.historical, args.output)
    print('Historical consumer replay:', result['passed'])


if __name__ == '__main__':
    main()
