"""Genera evidencia auxiliar de reconstrucción y evaluación lingüística."""
import argparse
from contextlib import ExitStack
from pathlib import Path

from src.context.recovery import rank_context, verify_context, verify_inputs
from src.linguistics.functional_review import (
    ReviewResources, reconstruct_preview, review_project,
)
from src.linguistics.icu_spoof import SpoofChecker
from src.linguistics.orthography import target_fields
from src.persistence.integrity import digest
from src.persistence.json_io import read_json, write_json
from src.terminology.retrieval import read_rows


def _inventory_rows(value, name, source_sha, pages):
    """Recupera bloques físicos identificados, sin cambiar su orden."""
    if isinstance(value, dict):
        if value.get('identity', {}).get('sha256') != source_sha:
            raise ValueError('Inventory source mismatch')
        value = value['blocks']
    for row in value:
        if pages and row['page'] not in pages:
            continue
        yield {**row, 'id': name + '#' + row['id'], 'input_locator': {
            'path': name, 'block_id': row['id'], 'page': row['page'],
            'bbox': row['bbox']}}


def _source_locator(value, pointer, context):
    """Verifica el anclaje de cada campo respecto de la fuente PT03."""
    local = context['local_content']
    parts = [p.replace('~1', '/').replace('~0', '~')
             for p in pointer.split('/')[1:-1]]
    try:
        if parts[0] == 'blocks':
            candidate = value['blocks'][int(parts[1])]
            matches = [row for row in local['content']
                       if row.get('block_number') == candidate['source_block']]
            if (len(matches) != 1 or matches[0]['text_sha256'] !=
                    candidate['source_text_sha256']):
                raise ValueError('Source locator mismatch')
            index = local['content'].index(matches[0])
            original = matches[0]
            source_pointer = f'/content/{index}'
        elif parts[0] == 'content':
            original, candidate = local, value['content']
            for part in parts[1:]:
                original = (original[int(part)] if isinstance(original, list)
                            else original[part])
                candidate = (candidate[int(part)]
                             if isinstance(candidate, list)
                             else candidate[part])
            keys = ('text', 'label', 'text_sha256', 'bounds', 'row',
                    'column', 'block_number')
            anchors = [key for key in keys if key in original]
            if not anchors or any(original[key] != candidate.get(key)
                                  for key in anchors):
                raise ValueError('Source locator mismatch')
            source_pointer = ''.join(
                f'/{part}' for part in pointer.split('/')[2:-1])
        else:
            raise ValueError('Unsupported source locator')
    except (KeyError, IndexError, TypeError, AttributeError) as error:
        raise ValueError('Source locator mismatch') from error
    return {'pt03_pointer': source_pointer,
            **{key: original[key] for key in ('text_sha256', 'bounds',
                'block_number', 'row', 'column') if key in original}}


def _candidate_rows(value, name, source_sha, pages, context=None):
    """Conserva puntero JSON, identidad y revisión del candidato."""
    if value['source_sha256'] != source_sha:
        raise ValueError('Candidate source mismatch')
    if context is not None:
        verify_context(context, source_sha, context['pt03_revision'],
                       expected_digest=value.get('context_digest', ''),
                       unit_id=value['unit_id'])
        page = context['local_content']['physical_page']
        content = value.get('content', {})
        if (value.get('physical_page', page) != page or
                (isinstance(content, dict) and
                 content.get('physical_page', page) != page)):
            raise ValueError('Candidate page mismatch')
    else:
        page = value['physical_page']
    for pointer, text in target_fields(value):
        if pages and page not in pages:
            continue
        parts = pointer.split('/')
        source_block = None
        if len(parts) == 4 and parts[1] == 'blocks':
            source_block = value['blocks'][int(parts[2])].get('source_block')
        yield {'id': name + '#' + pointer, 'text': text, 'page': page,
               'sha256': digest(text.encode()), 'input_locator': {
                   'path': name, 'pointer': pointer,
                   'unit_id': value['unit_id'], 'revision': value['revision'],
                   'source_block': source_block, 'physical_page': page,
                   **({'context_digest': context['context_digest'],
                       'source_locator': _source_locator(value, pointer,
                                                         context)}
                      if context is not None else {})}}


def review_inputs(root, project, source, identities, inputs, policy, terms,
                  resources, output, *, kind, language, pages=(),
                  icu=None, thesaurus_queries=(), decisions=None,
                  contexts=None, hunspell=None):
    """Verifica entradas y persiste evidencia sin reemplazar resultados."""
    root = Path(root)
    output = Path(output) if output is not None else None
    if output is not None and (output.exists() or output.is_symlink()):
        raise FileExistsError(output)
    if kind not in ('inventory', 'candidate'):
        raise ValueError('Unknown review input kind')
    required = {source, policy, terms, *inputs}
    if icu is not None:
        required.add(icu)
    if decisions is not None:
        required.add(decisions)
    if hunspell is not None:
        required.add(hunspell)
    if required != set(identities) or not inputs:
        raise ValueError('Incomplete or unexpected input identities')
    verify_inputs(root, identities)
    source_sha = identities[source]
    protected = read_json(root / policy)['terms']
    if (not isinstance(protected, list) or
            any(not isinstance(t, str) or not t.strip() for t in protected)):
        raise ValueError('Invalid project policy terms')
    term_rows = read_rows(root / terms, 'concept_id')
    designations = {k: v['proposed_es_mx'] for k, v in term_rows.items()
                    if v['treatment'] == 'translate' and v['proposed_es_mx']}
    rows = []
    allowed = {}
    seen_units = set()
    if contexts is not None and (kind != 'candidate' or not
            contexts['source_verified'] or contexts['terminology_sha256'] !=
            identities[terms]):
        raise ValueError('Context terminology or input kind mismatch')
    for name in inputs:
        value = read_json(root / name)
        if kind == 'inventory':
            rows.extend(_inventory_rows(value, name, source_sha, pages))
            continue
        context = None
        if contexts is not None:
            unit = value['unit_id']
            if unit in seen_units:
                raise ValueError('Duplicate candidate unit')
            seen_units.add(unit)
            context = contexts['units'].get(unit)
            if context is None:
                raise ValueError('Unknown context unit')
        for row in _candidate_rows(value, name, source_sha, pages, context):
            rows.append(row)
            if context is not None:
                allowed[row['id']] = {t['concept_id']
                                      for t in context['terminology']}
    with ExitStack() as stack:
        shared = (stack.enter_context(ReviewResources(
                      resources, hunspell_identity=read_json(root / hunspell)
                      if hunspell else None))
                  if language == 'es-MX' or thesaurus_queries else None)
        compare = (stack.enter_context(SpoofChecker(
            read_json(root / icu)['libraries'])) if icu else None)
        result = review_project(project, source_sha, rows, language,
                                protected, designations, shared,
                                thesaurus_queries=thesaurus_queries,
                                confusable=compare)
        if shared is not None and shared.hunspell.library_identity:
            result['hunspell_library'] = shared.hunspell.library_identity
        if compare:
            result['icu'] = {'version': compare.version,
                             'libraries': compare.identity}
    if contexts is not None:
        result['terminology_candidates'] = [
            t for t in result['terminology_candidates']
            if t['concept_id'] in allowed[t['block_id']]]
        rankings, count = rank_context({r['id']: r['text'] for r in rows})
        result['context_baseline'] = {'rankings': rankings,
                                      'feature_count': count,
                                      'status': 'lexical_only'}
    for report, row in zip(result['blocks'], rows):
        report['input_locator'] = row['input_locator']
    result.update({'input_kind': kind, 'input_identities': identities,
                   'pages_requested': list(pages),
                   'inventory_source_binding': (
                       'explicit_input_identity' if kind == 'inventory'
                       else 'candidate_embedded_source_identity')})
    if decisions is not None:
        specification = read_json(root / decisions)
        if (specification['project_id'] != project or
                specification['source_sha256'] != source_sha):
            raise ValueError('Reconstruction decision project mismatch')
        by_id = {row['id']: (row, report)
                 for row, report in zip(rows, result['blocks'])}
        previews = {}
        for item in specification['blocks']:
            name = item['block_id']
            if name not in by_id or name in previews:
                raise ValueError('Unknown or duplicate reconstruction block')
            row, report = by_id[name]
            if item['text_sha256'] != row['sha256']:
                raise ValueError('Reconstruction decision text mismatch')
            previews[name] = reconstruct_preview(
                row, report, item['decisions'])
        result['reconstruction_previews'] = previews
    # Una modificación concurrente impide publicar evidencia obsoleta.
    verify_inputs(root, identities)
    if output is not None:
        write_json(output, result)
    return result


def load_review_spec(path, expected_sha256):
    """Recupera configuración explícita, identificada por sus bytes."""
    if (path is None) != (expected_sha256 is None):
        raise ValueError('Review specification requires path and checksum')
    if path is None:
        return None
    raw = Path(path).read_bytes()
    if digest(raw) != expected_sha256:
        raise ValueError('Review specification checksum mismatch')
    from src.persistence.json_io import decode_json

    value = decode_json(raw)
    permitted = {'root', 'project', 'source', 'identities', 'inputs',
                 'policy', 'terms', 'resources', 'pages', 'icu',
                 'thesaurus_queries', 'decisions', 'hunspell'}
    if not isinstance(value, dict) or not set(value) <= permitted:
        raise ValueError('Invalid review specification')
    return value


def main():
    """Ejecuta una revisión de entradas explícitas de un proyecto."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--project', required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--identity', action='append', required=True,
                        help='ruta relativa=sha256')
    parser.add_argument('--input', action='append', required=True)
    parser.add_argument('--policy', required=True)
    parser.add_argument('--terms', required=True)
    parser.add_argument('--resources', type=Path, required=True)
    parser.add_argument('--kind', choices=('inventory', 'candidate'),
                        required=True)
    parser.add_argument('--language', choices=('en', 'es-MX'), required=True)
    parser.add_argument('--page', type=int, action='append', default=[])
    parser.add_argument('--icu')
    parser.add_argument('--hunspell')
    parser.add_argument('--decisions')
    parser.add_argument('--thesaurus', action='append', default=[])
    args = parser.parse_args()
    pairs = [item.rsplit('=', 1) for item in args.identity]
    if any(len(pair) != 2 for pair in pairs):
        parser.error('Invalid identity pair')
    identities = dict(pairs)
    if len(identities) != len(pairs):
        parser.error('Duplicate input identity')
    try:
        result = review_inputs(
            args.root, args.project, args.source, identities, args.input,
            args.policy, args.terms, args.resources, args.output,
            kind=args.kind, language=args.language, pages=args.page,
            hunspell=args.hunspell,
            icu=args.icu, thesaurus_queries=args.thesaurus,
            decisions=args.decisions)
    except (OSError, ValueError, TypeError, RuntimeError, KeyError) as error:
        parser.exit(1, f'Linguistic review failed: {error}\n')
    print(f"Reviewed blocks: {len(result['blocks'])}")


if __name__ == '__main__':
    main()
