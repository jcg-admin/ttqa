"""Recuperación léxica de candidatos terminológicos."""

import csv


def index_rows(rows, key):
    """Indexa registros con identidades únicas."""
    result = {}
    for row in rows:
        identity = row[key]
        if not isinstance(identity, str) or not identity.strip():
            raise ValueError(f'Invalid identity: {identity}')
        if identity in result:
            raise ValueError(f'Duplicate {key}: {identity}')
        result[identity] = row
    return result


def read_rows(path, key):
    """Recupera registros CSV sin alterar sus decisiones."""
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        if (not fields or key not in fields
                or len(set(fields)) != len(fields) or not all(fields)):
            raise ValueError("Invalid or duplicate CSV columns")
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError("Incomplete or extra CSV fields")
        return index_rows(rows, key)


def rank_terms(query, terms, limit=3):
    """Recupera candidatos léxicos sin decidir su significado."""
    if type(limit) is not int or limit < 1:
        raise ValueError('Invalid retrieval limit')
    # La lectura de contratos no necesita cargar RapidFuzz.
    from rapidfuzz import fuzz, process

    choices = {key: row['source_designation']
               for key, row in terms.items()}
    return process.extract(query, choices, scorer=fuzz.WRatio, limit=limit)
