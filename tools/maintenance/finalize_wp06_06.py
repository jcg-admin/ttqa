"""Preserva y publica la cualificación experimental de PocketSphinx."""
import json
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

E = Path('evidence/engineering/wp06_06')
H = 'history/revisions/0.3.3-wp06-05'
REV = '0.3.3-wp06-06'
PARENT_SHA = ('f66a3f641033f9e218c46306cbc2a9bb57'
              '64bb2bf5744ecfab9296128e242dc1')


def load(path):
    """Lee evidencia JSON."""
    return json.loads(Path(path).read_text())


def write(path, value):
    """Persiste evidencia nueva."""
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def replace(root, path, value):
    """Conserva la revisión anterior."""
    data = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    preserve_and_replace(root, path, data, H)


def finalize(root, parent, output):
    """Publica sin confundir controles observados con cierre de regresión."""
    assert file_digest(parent) == PARENT_SHA
    previous = verify_manifest(parent)
    e = root / E
    model = load(e / 'model_inventory.json')
    assert len(model) == 11
    assert all(file_digest(root / r['copy']) == r['sha256'] for r in model)
    mapping = load(e / 'mapping.json')
    assert mapping['lookup_match'] and len(mapping['mapping']) == 346
    assert all(r['match'] for r in mapping['mapping'])
    cycles = []
    for p in sorted((root / 'evidence/engineering/tdd').glob(
            'wp0[56]*/cycle.json')):
        assert not validate_cycle(p.parent, load(p)), p
        cycles.append({'path': p.relative_to(root).as_posix(),
                       'sha256': file_digest(p)})
    assert len(cycles) == 32
    write(e / 'tdd_verification.json', cycles)
    names = ['tools/research/ipa_arpabet.py',
             'tools/research/qualify_pocketsphinx.py',
             'tools/research/replay_pocketsphinx_mapping.py',
             'tests/research/test_ipa_arpabet.py',
             'tools/maintenance/finalize_wp06_06.py']
    audit = {n: inspect_source((root / n).read_text()) for n in names}
    write(e / 'style_audit.json', audit)
    cat = load(root / 'docs/utilities/catalog.json')
    selected = {'native/libpocketsphinx', 'native/libsphinxbase',
                'linguistic-resources/pocketsphinx'}
    updated = []
    for row in cat['entries']:
        if row['id'] in selected:
            row['wp06_06'] = {'status': 'qualified_limited',
                              'evidence': E.as_posix()}
            path = row['path']
            text = ('\n\n## WP06-06 — PocketSphinx\n\nModelo copiado y '
                    'controles experimentales. Consulte '
                    '`docs/engineering/wp06_06_pocketsphinx.md`.\n')
            preserve_and_replace(root, path,
                                 (root / path).read_bytes()+text.encode(), H)
            updated.append(row['id'])
    assert set(updated) == selected and len(cat['entries']) == 97
    replace(root, 'docs/utilities/catalog.json', cat)
    cp = load(root / 'checkpoint.json')
    assert len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
    assert cp['accepted_memory_count'] == 0
    regression = (e / 'regression_final.log').read_text()
    passed = '281 passed' in regression
    status = 'completed_limited' if passed else 'verification_pending'
    imp = cp['implementation']
    imp.update({'checkpoint_label': REV, 'wp06_06_status': status,
                'wp06_06_evidence': E.as_posix(), 'wp06_06_tdd_cycles': 1,
                'wp06_06_new_tests': 9,
                'wp06_06_regression_confirmed': passed})
    if passed:
        imp['wp06_06_tests'] = 281
        imp['completed_milestones'].append('WP06-06')
        imp['next_milestone'] = 'WP06-07'
        imp['next_activity'] = 'WP06-L08'
    replace(root, 'checkpoint.json', cp)
    releases = load(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp06_06',
                     'package': 'WP06-05'})
    replace(root, 'history/releases.json', releases)
    preserve_and_replace(root, 'README.md', (
        '# TTQA — 0.3.3-wp06-06\n\nEstado: '+status+'\n\n'
        'Consulte `docs/engineering/wp06_06_pocketsphinx.md`.\n'
        ).encode(), H)
    preserve_and_replace(root, 'manifest.json',
                         (root / 'manifest.json').read_bytes(), H)
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            sha = digest(archive.read(name))
            target = name
            if name == 'manifest.json' or not (root / name).is_file() or (
                    file_digest(root / name) != sha):
                target = H + '/' + name
            assert file_digest(root / target) == sha, name
            rows.append({'parent_path': name, 'sha256': sha,
                         'recovered_path': target})
    assert len(rows) == previous['members']
    write(e / 'parent_disposition.json', rows)
    full = {1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 23, 24}
    paths = {1: 'historical/', 2: 'historical/', 3: 'native_inventory.json',
             4: 'native_inventory.json', 5: 'model_inventory.json',
             13: 'controls/native_results.json', 15: 'mapping.json',
             16: 'mapping.json', 21: 'controls/native_results.json',
             24: 'tdd_verification.json', 25: 'regression_final.log',
             26: 'manifest.json'}
    write(e / 'acceptance_matrix.json', [
        {'id': f'WP06-06-A{i:02d}',
         'status': ('pass' if i in full or i == 26 else
                    'verification_pending' if i == 25 and not passed else
                    'completed_limited'),
         'evidence': paths.get(i, 'docs/engineering/wp06_06_pocketsphinx.md')}
        for i in range(1, 27)])
    write(e / 'summary.json', {'status': status, 'new_tests': 9,
          'regression_confirmed': passed, 'tdd_cycles': len(cycles),
          'parent_files': len(rows), 'resources': len(model),
          'model_bytes': sum(r['bytes'] for r in model),
          'mapping_matches': 346, 'updated_cards': updated})
    return publish_tree(root, output, REV)


if __name__ == '__main__':
    import sys
    print(json.dumps(finalize(*(Path(p).resolve() for p in sys.argv[1:])),
                     indent=2))
