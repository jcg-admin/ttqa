"""Reproduce contratos PT05, A19 y validación del piloto documental."""

import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from src.context.recovery import (
    rank_context, recover_packages, text_parts, verify_context, verify_inputs,
)
from src.extraction.pdf import block_locator, block_representation
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.terminology.retrieval import index_rows, rank_terms, read_rows
from src.validation.structures import valid_relations, verify_locator
from tools.verify_structures import run_verification

EVIDENCE = Path('evidence/engineering/wp05_05')
PILOT = Path('recovered/ttqa_140_evidence')
CHECKPOINT = Path('workspace/pt16_checkpoint.json')
TERMS = Path('basis/terminology_pilot.csv')
CHECKPOINT_SHA = ('9bc1c35906d61dcc604c96f9539328a274'
                  '84d2db0b12c6665b0a27303483590d')
VARIANT_SHA = ('bb3ec9a54ff8325d0cb5241cc972089def'
               'e1ddc71f6d2f2cdf919bbbd60baf58')
ARCHIVES = {
    'ttqa_gp02_gp03_release.zip': (
        '58cccc03cabf8225a82ad10ca6e2b7c83'
        'f734f6bfe5593113f2b0089dfe00d65'),
    'ttqa_gp03_gp04_continuity.zip': (
        'e14457d56e51def6d62c4900e3f690bca'
        '8e591eb07f227dc0e7fd0000224cfa0'),
}


def require(condition, message):
    """Declara explícitamente la falla de un control de reproducción."""
    if not condition:
        raise ValueError(message)


def verified_archive(path, expected_sha):
    """Verifica cobertura e identidad de un expediente primario recuperado."""
    require(file_digest(path) == expected_sha, 'Archive identity mismatch')
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), 'Duplicate archive member')
        require(archive.testzip() is None, 'Archive CRC mismatch')
        manifest_name = 'evidence/delivery_manifest.json'
        rows = json.loads(archive.read(manifest_name))['artifacts']
        records = index_rows(rows, 'path')
        require(set(records) | {manifest_name} == set(names),
                'Historical manifest coverage mismatch')
        for name, row in records.items():
            data = archive.read(name)
            require(len(data) == row['bytes']
                    and digest(data) == row['sha256'],
                    f'Historical artifact mismatch: {name}')
    return {'sha256': expected_sha, 'members': len(names),
            'manifest_entries': len(rows), 'status': 'pass'}


def recover_antecedents(root, output):
    """Recupera los casos E22 y la variante C02 de sus fuentes originales."""
    directory = root / EVIDENCE / 'historical'
    archives = {name: verified_archive(directory / name, sha)
                for name, sha in ARCHIVES.items()}
    path = directory / 'ttqa_gp02_gp03_release.zip'
    with zipfile.ZipFile(path) as archive:
        pilot = archive.read('docs/babok_terminology_pilot.md')
        original_terms = archive.read('evidence/terminology_pilot.csv')
    require(original_terms == (root / PILOT / TERMS).read_bytes(),
            'Recovered PT05 differs from the historical original')
    cases = []
    for line in pilot.decode('utf-8').splitlines():
        if line.startswith('|T'):
            cells = line.strip('|').split('|')
            require(len(cells) == 4, 'Unexpected E22 case representation')
            cases.append({'case_id': cells[0].split(' · ')[0],
                          'original_row': line,
                          'state': 'historical_internal_review'})
    require([r['case_id'] for r in cases] == [f'T{i:02d}'
            for i in range(1, 11)], 'Historical E22 population mismatch')
    (output / 'e22_terminology_pilot.md').write_bytes(pilot)
    write_json(output / 'e22_cases.json', cases)
    path = directory / 'ttqa_gp03_gp04_continuity.zip'
    with zipfile.ZipFile(path) as archive:
        original_variant = archive.read('evidence/modified_terminology.csv')
        original_checks = json.loads(
            archive.read('evidence/check_results.json'))
        require(archive.read('basis/terminology_pilot.csv') == original_terms,
                'GP04 terminology differs from GP03')
    require(digest(original_variant) == VARIANT_SHA,
            'Historical variant identity mismatch')
    (output / 'variant_c02.csv').write_bytes(original_variant)
    write_json(output / 'historical_continuity_checks.json', original_checks)
    return archives, original_checks


def scenarios(root, output, baseline, historical_checks):
    """Prueba la variante declarada y el rechazo de sustitución inadvertida."""
    pilot = root / PILOT
    source = root / 'sources/BABOK_Guide_v3.pdf'
    variant = output / 'variant_c02.csv'
    report = recover_packages(
        pilot, source, checkpoint_sha256=CHECKPOINT_SHA,
        variant_path=variant, variant_sha256=VARIANT_SHA)
    before = baseline['units']
    after = report['units']
    changed = sorted(key for key in before
                     if before[key]['context_digest']
                     != after[key]['context_digest'])
    expected = historical_checks['checks']['change']['expected']
    require(changed == expected, 'Unexpected terminology impact')
    preserved = all(before[key]['pc02'] == after[key]['pc02']
                    and before[key]['pc03'] == after[key]['pc03']
                    for key in before)
    require(preserved, 'Variant changed methodological state')
    write_json(output / 'declared_variant_packages.json', report)
    cp = read_json(pilot / CHECKPOINT)
    terms = read_rows(pilot / TERMS, 'concept_id')
    variant_terms = read_rows(variant, 'concept_id')
    changed_terms = sorted(key for key in terms
                           if terms[key] != variant_terms[key])
    require(changed_terms == ['C02'], 'Unexpected changed concepts')
    with tempfile.TemporaryDirectory() as temporary:
        isolated = Path(temporary)
        for name in [*cp['inputs'], CHECKPOINT.as_posix()]:
            target = isolated / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pilot / name, target)
        # Reproduce la sustitución exacta, sin alterar el proyecto original.
        (isolated / TERMS).write_bytes(variant.read_bytes())
        rejected = isolated / 'rejected.json'
        command = [sys.executable, '-B', '-m', 'scripts.recover_context',
                   str(isolated), str(source), str(rejected),
                   '--checkpoint-sha256', CHECKPOINT_SHA]
        result = subprocess.run(command, cwd=root, capture_output=True,
                                text=True, timeout=60)
        require(result.returncode != 0 and not rejected.exists(),
                'Undeclared variant was not rejected')
        diagnostic = result.stderr.strip()
        require('Input checksum mismatch: basis/terminology_pilot.csv'
                in diagnostic, 'Unexpected rejection diagnostic')
        rejected_result = {'exit_code': result.returncode,
                           'diagnostic': diagnostic,
                           'output_created': rejected.exists(),
                           'substituted_sha256': file_digest(isolated / TERMS)}
    verify_inputs(pilot, cp['inputs'])
    return {'baseline': {'packages': len(before), 'status': 'pass'},
            'undeclared_variant': rejected_result,
            'declared_variant': {'packages': len(after),
                                 'changed_terms': changed_terms,
                                 'changed_units': changed,
                                 'unchanged_units': sorted(set(before)
                                                           - set(changed)),
                                 'pc02_pc03_preserved': preserved}}


def replay_retrieval(root, output, packages, terms):
    """Compara las poblaciones completas de candidatos léxicos históricos."""
    expected_terms = read_json(root / 'evidence/terminology_retrieval.json')
    results = {q: rank_terms(q, terms) for q in expected_terms['queries']}
    results = json.loads(json.dumps(results))
    require(results == expected_terms['queries'], 'RapidFuzz parity mismatch')
    require(list(terms.values()) == expected_terms['terms'],
            'Terminology decision parity mismatch')
    corpus = {key: ' '.join(text_parts(unit['local_content']))
              for key, unit in packages.items()}
    results_context, features = rank_context(corpus)
    expected = read_json(root / 'evidence/context_retrieval.json')
    require(results_context == expected['units']
            and features == expected['features'], 'TF-IDF parity mismatch')
    write_json(output / 'terminology_retrieval.json', {
        'queries': results, 'terms': list(terms.values()),
        'policy': expected_terms['policy']})
    write_json(output / 'context_retrieval.json', {
        'units': results_context, 'features': features,
        'scope': expected['scope']})
    return {'term_queries': len(results),
            'term_results': sum(map(len, results.values())),
            'context_rankings': len(results_context),
            'context_results': sum(map(len, results_context.values())),
            'features': features, 'historical_parity': True}


def replay_locators(root, output, packages, source_sha):
    """Relaciona pasajes PT03 y candidatos de glosario con bloques físicos."""
    rows = read_json(root / 'inventory/blocks.json')
    blocks = index_rows(rows, 'id')
    inventory = {'identity': {'sha256': source_sha}, 'blocks': rows}
    passages = []
    for key, package in packages.items():
        local = package['local_content']
        for item in local.get('content', []):
            page, number = local['physical_page'], item['block_number']
            name = f'P{page:03d}-B{number:03d}'
            block = blocks[name]
            raw = block_representation(block).original
            start, end = len(raw) - len(raw.lstrip()), len(raw.rstrip())
            require(raw[start:end] == item['text']
                    and digest(item['text'].encode()) == item['text_sha256']
                    and block['bbox'] == item['bounds'],
                    f'PT03 locator mismatch: {name}')
            locator = block_locator(inventory, name)
            verify_locator(inventory, locator)
            passages.append({'unit_id': key, 'order': item['order'],
                             'locator': locator, 'source_span': [start, end],
                             'passage_sha256': item['text_sha256']})
    glossary = read_json(root / 'production/glossary_candidates.json')
    index_rows(glossary, 'source_block')
    candidates = []
    for row in glossary:
        name = row['source_block']
        block = blocks[name]
        locator = block_locator(inventory, name)
        verify_locator(inventory, locator)
        require(digest(block['text'].encode()) == row['source_text_sha256']
                and locator['page'] == row['source_page']
                and locator['text_sha256'] == row['source_text_sha256'],
                f'Glossary locator mismatch: {name}')
        candidates.append({'candidate': row, 'locator': locator})
    write_json(output / 'passage_locators.json', passages)
    write_json(output / 'glossary_locators.json', candidates)
    return {'passages': len(passages), 'glossary_candidates': len(candidates),
            'scope': 'physical identity, not semantic classification'}


def replay_structures(root, output, units):
    """Reproduce los controles particulares con validadores canónicos."""
    figure = units['P24-FIGURE']['local_content']
    labels = [row['label'] for row in figure['labels']]
    require(valid_relations(labels, figure['relations']),
            'Figure relationship mismatch')
    table = units['P111-TABLE']['local_content']['cells']
    appendices = [units[key]['local_content']['cells'] for key in
                  ('P480-APPENDIX-B', 'P481-APPENDIX-B')]
    annotations = [sum(len(cell['verified_annotations']) for cell in cells)
                   for cells in appendices]
    result = run_verification(root, output / 'structural_replay.json')
    expected = root / 'evidence/structural_source_checks.json'
    require(result == read_json(expected),
            'Historical structural report differs')
    counts = {'labels': len(labels), 'relations': len(figure['relations']),
              'table_cells': len(table),
              'appendix_cells': list(map(len, appendices)),
              'appendix_annotations': annotations,
              'checks': result['passed_checks'],
              'negative_controls': len(result['regressions'])}
    require(counts == {'labels': 6, 'relations': 15, 'table_cells': 14,
                       'appendix_cells': [42, 35],
                       'appendix_annotations': [47, 57], 'checks': 32,
                       'negative_controls': 5},
            'Structural population differs')
    return counts


def run(root: Path, output: Path):
    """Ejecuta la reconciliación reproducible en un directorio nuevo."""
    root, output = root.resolve(), output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    pilot = root / PILOT
    source = root / 'sources/BABOK_Guide_v3.pdf'
    baseline = recover_packages(pilot, source,
                                checkpoint_sha256=CHECKPOINT_SHA)
    historical = read_json(pilot / 'evidence/context_packages.json')
    require(baseline == historical, 'A19 package replay differs')
    units = baseline['units']
    source_sha = file_digest(source)
    for key, package in units.items():
        old = historical['units'][key]
        verify_context(package, source_sha, old['pt03_revision'],
                       unit_id=key, plan_revision=old['plan_revision'],
                       expected_digest=old['context_digest'])
    write_json(output / 'context_packages.json', baseline)
    archives, checks = recover_antecedents(root, output)
    terms = read_rows(pilot / TERMS, 'concept_id')
    summary = {'archives': archives, 'source_sha256': source_sha,
               'checkpoint_sha256': CHECKPOINT_SHA,
               'context_packages': len(units), 'concepts': len(terms),
               'historical_cases_recovered': 10,
               'historical_cases_reevaluated_semantically': 0,
               'baseline_full_parity': True,
               'decision_states': sorted({r['decision_state']
                                          for r in terms.values()}),
               'scenarios': scenarios(root, output, baseline, checks),
               'retrieval': replay_retrieval(root, output, units, terms),
               'locators': replay_locators(root, output, units, source_sha),
               'structures': replay_structures(root, output, units),
               'semantic_acceptance': False}
    write_json(output / 'summary.json', summary)
    return summary


if __name__ == '__main__':
    print(json.dumps(run(Path.cwd(), Path(sys.argv[1])), indent=2))
