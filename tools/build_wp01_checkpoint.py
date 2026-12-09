"""Conserva la línea base WP01 sin modificar los resultados históricos."""

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath


BASE_SHA256 = (
    '2823bafec2682baf3d7bda6ecbaf641773c1a7a9f9953807e16c0f51e8967f4d'
)
LABEL = '0.3.3-wp01'


def require(condition, message):
    """Interrumpe la operación si una comprobación no se satisface."""
    if not condition:
        raise RuntimeError(message)


def digest(data):
    """Calcula la huella de una representación de bytes."""
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    """Persiste JSON de manera legible."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + '\n',
        encoding='utf-8',
    )


def inventory(archive):
    """Verifica las entradas y recupera sus identidades."""
    names = archive.namelist()
    require(len(names) == len(set(names)), 'Duplicate ZIP members')
    for name in names:
        path = PurePosixPath(name)
        require(
            not path.is_absolute() and '..' not in path.parts
            and '\\' not in name and not name.endswith('/'),
            f'Invalid member path: {name}',
        )
    require(archive.testzip() is None, 'ZIP CRC mismatch')
    return [
        {'path': name, 'bytes': len(data), 'sha256': digest(data)}
        for name in sorted(names)
        for data in [archive.read(name)]
    ]


def verify_manifest(archive, records):
    """Comprueba la cobertura exacta y cada huella registrada."""
    manifest = json.loads(archive.read('manifest.json'))
    expected = sorted(manifest['files'], key=lambda row: row['path'])
    actual = [row for row in records if row['path'] != 'manifest.json']
    require(expected == actual, 'Manifest coverage or hash mismatch')
    return len(actual)


def main():
    """Genera y verifica el expediente de recuperación de WP01."""
    parent, root, output = map(Path, sys.argv[1:4])
    require(not root.exists() and not output.exists(), 'Output already exists')
    require(digest(parent.read_bytes()) == BASE_SHA256, 'Parent hash mismatch')
    with zipfile.ZipFile(parent) as archive:
        original = inventory(archive)
        count = verify_manifest(archive, original)
        root.mkdir(parents=True)
        archive.extractall(root)

    evidence = root / 'evidence/engineering/baseline'
    evidence.mkdir(parents=True)
    write_json(evidence / 'file_inventory.json', original)
    history = root / 'history/revisions/0.3.3'
    history.mkdir(parents=True, exist_ok=True)
    for name in ('manifest.json', 'checkpoint.json'):
        require(not (history / name).exists(), f'History collision: {name}')
        shutil.copyfile(root / name, history / name)

    checkpoint = json.loads((root / 'checkpoint.json').read_text())
    source = root / 'sources/BABOK_Guide_v3.pdf'
    source_sha256 = digest(source.read_bytes())
    require(source_sha256 == checkpoint['source_sha256'], 'Source hash mismatch')
    authorities = [
        row for row in original
        if row['path'].startswith('.agents/context/')
        or row['path'].startswith('sources/Proceso integral')
        or row['path'] in (
            'docs/instruction_130_crosswalk.md',
            'docs/activity_matrix.csv',
            'docs/packaging_policy.md',
            'recovered/ttqa_140_evidence/workspace/automated_evaluation_protocol.md',
        )
    ]
    write_json(evidence / 'source_identity.json', {
        'path': source.relative_to(root).as_posix(),
        'bytes': source.stat().st_size,
        'sha256': source_sha256,
        'authorities': authorities,
    })
    test_records = [
        row for row in original
        if ('test' in PurePosixPath(row['path']).name.lower()
            or 'regression' in row['path'].lower()
            or row['path'].endswith('structural_source_checks.json'))
        and row['path'].endswith(('.py', '.json', '.log'))
    ]
    write_json(evidence / 'historical_test_inventory.json', {
        'status': 'historical_not_reexecuted',
        'files': test_records,
    })
    write_json(evidence / 'baseline_verification.json', {
        'parent': parent.name,
        'parent_sha256': BASE_SHA256,
        'parent_entries': len(original),
        'manifest_verified': count,
        'crc': 'pass',
        'manifest_coverage': 'pass',
        'source_sha256': source_sha256,
    })
    write_json(evidence / 'baseline_status.json', {
        'package': 'WP01',
        'target_release': '0.3.4',
        'status': 'baseline_verified',
        'previous_implementation': 'not_recovered',
        'historical_tests': 'not_reexecuted',
        'next_package': 'WP02',
        'pc03': checkpoint['pc03'],
        'accepted_memory_count': checkpoint['accepted_memory_count'],
        'limitations': [
            'No se recuperó el código nuevo ni los registros TDD de la '
            'ejecución interrumpida de 0.3.4.',
            'Las pruebas históricas están identificadas, no reejecutadas.',
        ],
    })
    # Mantener las autoridades históricas sin cambiar sus veredictos.
    checkpoint['implementation'] = {
        'target_release': '0.3.4',
        'checkpoint_label': LABEL,
        'completed_scope': 'WP01 baseline recovery and integrity verification',
        'next_package': 'WP02',
        'previous_implementation': 'not_recovered',
        'baseline_evidence': 'evidence/engineering/baseline',
        'publication_policy': 'publish each package before next package',
    }
    write_json(root / 'checkpoint.json', checkpoint)
    recovery = root / '.agents/workspace/implementation-recovery'
    recovery.mkdir(parents=True)
    (recovery / 'README.md').write_text(
        '# Recuperación de la implementación 0.3.4\n\n'
        'La ejecución previa no publicó el código intermedio. WP01 '
        'recuperó y verificó la línea base 0.3.3. No se recuperaron '
        'los mecanismos nuevos ni los registros RED/GREEN. Reanudar '
        'en WP02, sin atribuir a la nueva ejecución resultados no '
        'verificados. Publicar un ZIP autosuficiente después de cada '
        'paquete y antes de iniciar el siguiente.\n', encoding='utf-8',
    )
    (recovery / 'assignment.md').write_text(
        '# Asignación de recuperación\n\n'
        'Rol: Coordinator / Knowledge Management. Alcance: verificar '
        'la línea base y publicar WP01; no implementar WP02. '
        'Autoridades: E10, plan 0.3.4, checkpoint y política de '
        'preservación. Cierre: identidad de la población original, '
        'evidencia, manifiesto y CRC comprobados.\n', encoding='utf-8',
    )
    write_json(recovery / 'recovery.json', checkpoint['implementation'])
    script = root / 'tools' / 'build_wp01_checkpoint.py'
    shutil.copyfile(Path(__file__), script)
    # Comprobar cada original contra su ubicación vigente o histórica.
    dispositions = []
    for row in original:
        name = row['path']
        destination = (
            history / name if name in ('manifest.json', 'checkpoint.json')
            else root / name
        )
        require(digest(destination.read_bytes()) == row['sha256'],
                f'Original content mismatch: {name}')
        dispositions.append({
            **row, 'destination': destination.relative_to(root).as_posix(),
            'status': 'preserved',
        })
    write_json(evidence / 'disposition.json', dispositions)
    write_json(recovery / 'manifest.json', {
        'task_id': 'implementation-recovery',
        'status': 'baseline_verified',
        'references': [
            {'path': path.relative_to(root).as_posix(),
             'sha256': digest(path.read_bytes())}
            for path in sorted(evidence.glob('*.json'))
        ],
    })
    records = []
    for path in sorted(root.rglob('*')):
        if path.is_file() and path != root / 'manifest.json':
            records.append({
                'path': path.relative_to(root).as_posix(),
                'bytes': path.stat().st_size,
                'sha256': digest(path.read_bytes()),
            })
    write_json(root / 'manifest.json', {
        'revision': LABEL, 'algorithm': 'SHA-256', 'files': records,
    })
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(root).as_posix())
    with zipfile.ZipFile(output) as archive:
        final = inventory(archive)
        verified = verify_manifest(archive, final)
        for row in dispositions:
            require(digest(archive.read(row['destination'])) == row['sha256'],
                    f'Final disposition mismatch: {row["path"]}')
    print(json.dumps({
        'archive': str(output), 'bytes': output.stat().st_size,
        'sha256': digest(output.read_bytes()), 'entries': len(final),
        'manifest_verified': verified, 'originals_verified': len(dispositions),
        'crc': 'pass', 'historical_test_records': len(test_records),
        'next_package': 'WP02',
    }, indent=2))


if __name__ == '__main__':
    main()
