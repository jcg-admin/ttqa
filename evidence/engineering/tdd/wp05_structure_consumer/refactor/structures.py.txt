"""Controles de invariantes documentales."""

from src.extraction.pdf import block_locator


def same_cells(source, target):
    """Comprueba las asociaciones de celdas, sin validar traducciones."""
    def identity(cells):
        """Recupera posiciones y contenido original en su orden."""
        return [(row['row'], row['column'], row['bounds'], row['text'])
                for row in cells]

    left, right = identity(source), identity(target)
    positions = {(row[0], row[1]) for row in left}
    return len(positions) == len(left) and left == right


def valid_relations(labels, relations):
    """Comprueba extremos y unicidad de relaciones no dirigidas."""
    known = set(labels)
    if len(known) != len(labels):
        return False
    seen = set()
    for edge in relations:
        if len(edge) != 2 or edge[0] == edge[1]:
            return False
        pair = frozenset(edge)
        if not pair <= known or pair in seen:
            return False
        seen.add(pair)
    return True


def verify_locator(inventory, locator):
    """Comprueba la identidad y geometría de un bloque."""
    expected = block_locator(inventory, locator['block_id'])
    if expected != locator:
        raise ValueError('Document locator mismatch')
