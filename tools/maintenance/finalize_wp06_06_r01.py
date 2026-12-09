"""Publica R01 con los recursos externos identificados y recuperables."""
import json
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree
from tools.research.pocketsphinx_model import resolve_model

EVIDENCE = Path('evidence/engineering/wp06_06_r01')
HISTORY = 'history/revisions/0.3.3-wp06-06'
REVISION = '0.3.3-wp06-06-r01'
PARENT_SHA = ('bac2ae3bdd9a2cfcb470d344e31e82ea186'
              'b21395a6851de4bad49f7b5adc27e')


def load(path):
    """Lee evidencia JSON."""
    return json.loads(path.read_text(encoding='utf-8'))


def encode(value):
    """Conserva el formato de evidencia legible."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def write(path, value):
    """Persiste una evidencia nueva sin sobrescribirla."""
    with path.open('xb') as stream:
        stream.write(encode(value))


def replace(root, path, data):
    """Conserva cada revisión previa modificada."""
    preserve_and_replace(root, path, data, HISTORY)


def append(root, path, suffix):
    """Añade una disposición a una autoridad existente."""
    replace(root, path, (root / path).read_bytes() + suffix.encode())


def disposition(root, parent, model):
    """Verifica cada miembro previo en su ubicación o ancla externa."""
    rows = []
    prefix = 'tools/pocketsphinx/en-us/'
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            if name.startswith(prefix):
                external = model / name.removeprefix(prefix)
                assert file_digest(external) == sha, name
                rows.append(dict(parent_path=name, sha256=sha,
                                 disposition='external_dependency',
                                 parent_archive=parent.name,
                                 parent_sha256=PARENT_SHA,
                                 installed_path=str(external)))
                continue
            if name == 'tools/pocketsphinx/COPYRIGHT':
                target = (EVIDENCE / 'COPYRIGHT').as_posix()
            elif name == 'manifest.json' or not (root / name).is_file() or (
                    file_digest(root / name) != sha):
                target = HISTORY + '/' + name
            else:
                target = name
            assert file_digest(root / target) == sha, name
            rows.append(dict(parent_path=name, sha256=sha,
                             disposition='preserved', recovered_path=target))
    return rows


def finalize(root, parent, output):
    """Verifica la regresión, registra la disposición y publica el ZIP."""
    assert file_digest(parent) == PARENT_SHA
    original = verify_manifest(parent)
    e = root / EVIDENCE
    model = resolve_model(root)
    assert not (root / 'tools/pocketsphinx').exists()
    replay = load(e / 'replay_comparison.json')['files']
    assert len(replay) == 14 and all(r['identical'] for r in replay)
    assert (e / 'regression.exit').read_text().strip() == '0'
    assert '289 passed' in (e / 'regression.log').read_text()
    cycles = []
    for path in sorted((root / 'evidence/engineering/tdd').glob(
            'wp0[56]*/cycle.json')):
        assert not validate_cycle(path.parent, load(path)), path
        cycles.append(dict(path=path.relative_to(root).as_posix(),
                           sha256=file_digest(path)))
    assert len(cycles) == 33
    write(e / 'tdd_verification.json', cycles)
    names = ['tools/research/pocketsphinx_model.py',
             'tools/research/qualify_pocketsphinx.py',
             'tools/research/replay_pocketsphinx_mapping.py',
             'tests/research/test_pocketsphinx_model.py',
             'tools/maintenance/finalize_wp06_06_r01.py']
    audit = {n: inspect_source((root / n).read_text()) for n in names}
    write(e / 'style_audit.json', audit)
    cp = load(root / 'checkpoint.json')
    assert len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
    assert cp['accepted_memory_count'] == 0
    imp = cp['implementation']
    imp.update(checkpoint_label=REVISION,
               wp06_06_r01_status='completed_limited',
               wp06_06_r01_evidence=EVIDENCE.as_posix(),
               wp06_06_r01_tests=289, wp06_06_r01_tdd_cycles=1,
               next_milestone='WP06-07', next_activity='WP06-L08')
    imp['completed_milestones'].append('WP06-06-R01')
    replace(root, 'checkpoint.json', encode(cp))
    releases = load(root / 'history/releases.json')
    releases.append(dict(filename=parent.name, sha256=PARENT_SHA,
                         bytes=parent.stat().st_size, embedded=False,
                         availability='verified_at_wp06_06_r01',
                         package='WP06-06'))
    replace(root, 'history/releases.json', encode(releases))
    cat = load(root / 'docs/utilities/catalog.json')
    selected = {'native/libpocketsphinx', 'native/libsphinxbase',
                'linguistic-resources/pocketsphinx'}
    updated = []
    for row in cat['entries']:
        if row['id'] in selected:
            row['wp06_06_r01'] = dict(status='qualified_limited',
                                     model='external_verified',
                                     evidence=EVIDENCE.as_posix())
            append(root, row['path'], '\n\n## WP06-06-R01\n\n'
                   'Modelo instalado verificado, sin copia activa. Véase '
                   '`docs/engineering/wp06_06_r01_dependencies.md`.\n')
            updated.append(row['id'])
    assert set(updated) == selected and len(cat['entries']) == 97
    replace(root, 'docs/utilities/catalog.json', encode(cat))
    append(root, 'docs/engineering/engineering_conventions.md',
           '\n\n## Dependencias externas — WP06-06-R01\n\n'
           'Durante el desarrollo, utilice dependencias instaladas e '
           'identificadas. No duplique recursos estándar en tools ni src. '
           'Preserve inventarios, licencias, pruebas, versiones y huellas. '
           'Los recursos propios o derivados necesarios se conservan. '
           'Difiera las decisiones de empaquetado y redistribución.\n')
    append(root, 'docs/engineering/wp06_execution_plan.md',
           '\n\n## Corrección WP06-06-R01\n\n'
           'Antes de WP06-07, resolver y verificar el modelo instalado; '
           'retirar la copia redundante y conservar WP06-06 como ancla '
           'histórica externa. Véase `wp06_06_r01_dependencies.md`.\n')
    append(root, 'docs/engineering/wp06_06_pocketsphinx.md',
           '\n\n## Disposición posterior R01\n\n'
           'La copia fue experimental y se conserva en WP06-06, no en '
           'el árbol activo R01. Véase `wp06_06_r01_dependencies.md`.\n')
    append(root, 'docs/engineering/README.md',
           '\n- [Dependencias externas R01](wp06_06_r01_dependencies.md).\n')
    replace(root, 'README.md', ('# TTQA — '+REVISION+'\n\n'
            'Estado: completed_limited. Consulte '
            '`docs/engineering/wp06_06_r01_dependencies.md`.\n').encode())
    replace(root, 'manifest.json', (root / 'manifest.json').read_bytes())
    rows = disposition(root, parent, model)
    assert len(rows) == original['members']
    external = [r for r in rows if r['disposition']=='external_dependency']
    assert len(external) == 11
    write(e / 'parent_disposition.json', rows)
    paths = ['parent_disposition.json', 'model_comparison.json',
             'model_comparison.json', 'consumers.json',
             '../tdd/wp06_pocketsphinx_resolution/cycle.json',
             '../tdd/wp06_pocketsphinx_resolution/cycle.json',
             'model_comparison.json',
             '../tdd/wp06_pocketsphinx_resolution/cycle.json',
             'parent_disposition.json', 'COPYRIGHT',
             'replay_comparison.json', 'regression.log',
             'docs/engineering/engineering_conventions.md', 'manifest.json']
    write(e / 'acceptance_matrix.json', [
        dict(id=f'R01-A{i:02d}', status='completed_limited' if i in (3, 5, 6,
             8, 10, 12, 13, 14) else 'pass', evidence=path)
        for i, path in enumerate(paths, 1)])
    write(e / 'summary.json', dict(status='completed_limited',
          tests=289, new_tests=8, tdd_cycles=len(cycles),
          parent_members=len(rows), external_members=len(external),
          internal_members=len(rows)-len(external), replay_matches=14,
          updated_cards=updated))
    return publish_tree(root, output, REVISION)


if __name__ == '__main__':
    import sys

    print(json.dumps(finalize(*(Path(p).resolve() for p in sys.argv[1:])),
                     indent=2))
