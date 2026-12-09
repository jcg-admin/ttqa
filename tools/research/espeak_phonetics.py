"""Controles de fonética con el estado nativo aislado por proceso."""

import ctypes as c


def collect_phonemes(text, translate, mode):
    """Recupera todas las cláusulas y comprueba el avance del puntero."""
    if '\x00' in text:
        raise ValueError('Embedded NUL')
    if not text:
        return []
    data = text.encode('utf-8')
    buffer = c.create_string_buffer(data)
    start = c.addressof(buffer)
    pointer = c.c_void_p(start)
    clauses = []
    while pointer.value is not None:
        before = pointer.value
        result = translate(c.byref(pointer), 1, mode)
        if result is None:
            raise ValueError('Null phoneme result')
        clause = result.decode('utf-8').strip()
        if clause:
            clauses.append(clause)
        if (pointer.value is not None and
                not before < pointer.value <= start + len(data)):
            raise ValueError('Invalid text cursor')
    return clauses
