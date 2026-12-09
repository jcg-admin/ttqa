"""Reconcilia las poblaciones físicas de diferentes revisiones históricas."""


def reconcile_blocks(inventory: dict, historical_rows: list[dict]) -> dict:
    """Compara la población completa por página y ordinal de extracción."""
    actual = {}
    nonempty = inventory['blocks']
    empty = inventory['empty_text_blocks']
    for block in nonempty + empty:
        page = block['page']
        ordinal = int(block['id'].split('-B')[1])
        key = (page, ordinal)
        if key in actual:
            raise ValueError(f'Duplicate physical block: {key}')
        actual[key] = (tuple(round(value, 2) for value in block['bbox']),
                       len(block['text'].strip()), block['sha256'])
    expected = {}
    for row in historical_rows:
        key = (int(row['physical_page']), int(row['extraction_order']))
        if key in expected:
            raise ValueError(f'Duplicate historical block: {key}')
        expected[key] = (tuple(float(row[name]) for name in
                               ('x0', 'y0', 'x1', 'y1')),
                         int(row['characters']), row['raw_text_sha256'])
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mismatches = sorted(key for key in set(expected) & set(actual)
                        if expected[key] != actual[key])
    return {'equal': not (missing or extra or mismatches),
            'historical_count': len(expected), 'nonempty_count': len(nonempty),
            'empty_count': len(empty), 'missing': [list(x) for x in missing],
            'extra': [list(x) for x in extra],
            'mismatches': [list(x) for x in mismatches]}


def reconcile_profile(rows: list[dict], historical_rows: list[dict]) -> dict:
    """Compara diferencias de caracteres y secuencia por página física."""
    if len(rows) != len(historical_rows):
        raise ValueError('Page count mismatch')
    mismatches = []
    for actual, expected in zip(rows, historical_rows, strict=True):
        page = int(expected['physical_page'])
        if (actual['page'] != page
                or actual['reference_only_characters']
                != int(expected['pymupdf_only_characters'])
                or actual['candidate_only_characters']
                != int(expected['poppler_only_characters'])
                or str(actual['normalized_sequence_equal'])
                != expected['same_normalized_sequence']):
            mismatches.append(page)
    return {'equal': not mismatches, 'mismatches': mismatches,
            'pages': len(rows), 'matched': len(rows) - len(mismatches)}
