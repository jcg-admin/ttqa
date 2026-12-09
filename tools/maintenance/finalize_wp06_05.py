"""Publica la cualificación acotada de eSpeak y preserva la línea base."""

import json
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

E = Path('evidence/engineering/wp06_05')
H = 'history/revisions/0.3.3-wp06-04'
REV = '0.3.3-wp06-05'
PARENT_SHA = ('f68f471ecb7acac0ab82d62f59ebba17dac'
              '6ab8fcad49032290d698e376671b0')


def load(path):
    """Lee un documento JSON."""
    return json.loads(Path(path).read_text())


def write(path, value):
    """Persiste un documento nuevo."""
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def replace(root, path, value):
    """Preserva la revisión previa antes de sustituir metadatos."""
    data = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    preserve_and_replace(root, path, data, H)


def finalize(root, parent, output):
    """Valida evidencia y publica con cobertura del padre."""
    assert file_digest(parent) == PARENT_SHA
    previous = verify_manifest(parent)
    e = root / E
    results = load(e / 'controls_final/historical_comparison.json')
    assert all(results[k] for k in ('native_audio_metrics_match',
               'native_wav_match', 'ipa_match', 'voice_count_match'))
    assert all(r['historical_bytes_match'] for r in results['audio_cli'])
    assert '272 passed' in (e / 'regression_final.log').read_text()
    cycles = []
    for p in sorted((root / 'evidence/engineering/tdd').glob(
            'wp0[56]*/cycle.json')):
        assert not validate_cycle(p.parent, load(p)), p
        cycles.append({'path': p.relative_to(root).as_posix(),
                       'sha256': file_digest(p)})
    assert len(cycles) == 31
    write(e / 'tdd_verification.json', cycles)
    names = ['tools/research/espeak_phonetics.py',
             'tools/research/qualify_espeak.py',
             'tests/research/test_espeak_phonetics.py',
             'tools/maintenance/finalize_wp06_05.py']
    audit = {n: inspect_source((root / n).read_text()) for n in names}
    write(e / 'style_audit.json', audit)
    assert not any(audit.values()), audit
    cat = load(root / 'docs/utilities/catalog.json')
    selected = {'native/libespeak', 'commands/espeak',
                'linguistic-resources/espeak-data'}
    updated = []
    for row in cat['entries']:
        if row['id'] in selected:
            row['wp06_05'] = {'status': 'qualified_limited',
                              'evidence': E.as_posix()}
            path = row['path']
            text = ('\n\n## WP06-05 — eSpeak\n\nControles acotados. '
                    'Consulte `docs/engineering/wp06_05_espeak.md`. '
                    'No se promueve una dependencia productiva.\n')
            preserve_and_replace(root, path,
                                 (root / path).read_bytes()+text.encode(), H)
            updated.append(row['id'])
    assert set(updated) == selected and len(cat['entries']) == 97
    replace(root, 'docs/utilities/catalog.json', cat)
    cp = load(root / 'checkpoint.json')
    assert len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
    assert cp['accepted_memory_count'] == 0
    imp = cp['implementation']
    assert imp['next_milestone'] == 'WP06-05'
    imp.update({'checkpoint_label': REV, 'next_milestone': 'WP06-06',
                'next_activity': 'WP06-L07',
                'wp06_05_status': 'completed_limited',
                'wp06_05_evidence': E.as_posix(), 'wp06_05_tests': 272,
                'wp06_05_subtests': 6, 'wp06_05_tdd_cycles': 1})
    imp['completed_milestones'].append('WP06-05')
    replace(root, 'checkpoint.json', cp)
    releases = load(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp06_05',
                     'package': 'WP06-04'})
    replace(root, 'history/releases.json', releases)
    preserve_and_replace(root, 'README.md', (
        '# TTQA — 0.3.3-wp06-05\n\nWP06-05 cualificado con alcance '
        'limitado. Siguiente: WP06-06.\n\n'
        'Consulte `docs/engineering/wp06_05_espeak.md`.\n').encode(), H)
    preserve_and_replace(root, 'manifest.json',
                         (root / 'manifest.json').read_bytes(), H)
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            sha = digest(archive.read(name))
            target = name
            if not (root / target).is_file() or (
                    file_digest(root / target) != sha) or (
                    name == 'manifest.json'):
                target = H + '/' + name
            assert file_digest(root / target) == sha, name
            rows.append({'parent_path': name, 'sha256': sha,
                         'recovered_path': target})
    assert len(rows) == previous['members']
    write(e / 'parent_disposition.json', rows)
    # La matriz distingue investigación acotada de verificación completa.
    full = {1, 2, 3, 4, 20, 23, 24, 26}
    paths = {1: 'historical/', 2: 'controls_final/native.json',
             3: 'controls_final/inventory.json',
             4: 'controls_final/inventory.json',
             9: 'controls_final/dictionary_headers.json',
             10: 'controls_final/rule_traces.json',
             11: 'controls_final/inventory.json',
             20: 'controls_final/historical_comparison.json',
             22: 'controls_final/native_audio.json',
             24: 'tdd_verification.json', 25: 'regression_final.log',
             26: 'manifest.json'}
    write(e / 'acceptance_matrix.json', [
        {'id': f'WP06-05-A{i:02d}',
         'status': 'pass' if i in full else 'completed_limited',
         'evidence': paths.get(i, 'docs/engineering/wp06_05_espeak.md')}
        for i in range(1, 27)])
    write(e / 'summary.json', {'status': 'completed_limited',
          'tests': 272, 'subtests': 6, 'tdd_cycles': len(cycles),
          'parent_files': len(rows), 'resources': 275, 'voices': 75,
          'updated_cards': updated, 'new_src_modules': 0,
          'next_milestone': 'WP06-06'})
    return publish_tree(root, output, REV)


if __name__ == '__main__':
    import sys
    print(json.dumps(finalize(*(Path(p).resolve() for p in sys.argv[1:])),
                     indent=2))
