"""Caracteriza búsquedas nativas sin atribuir equivalencia semántica."""
import ctypes as ct
import unicodedata

from src.normalization.unicode import normalize_with_spans, utf16_span


def search(text, pattern, strength=2):
    """Recupera intervalos originales con el comparador regional ICU."""
    lib = ct.CDLL('libicui18n.so.76')
    status = ct.c_int32()
    ptr = ct.c_void_p
    integer = ct.c_int32
    status_ptr = ct.POINTER(integer)

    def bind(name, args, result):
        """Declara la interfaz nativa cualificada."""
        function = getattr(lib, name + '_76')
        function.argtypes = args
        function.restype = result
        return function

    open_coll = bind('ucol_open', [ct.c_char_p, status_ptr], ptr)
    close_coll = bind('ucol_close', [ptr], None)
    set_strength = bind('ucol_setStrength', [ptr, integer], None)
    open_search = bind('usearch_openFromCollator',
                       [ptr, integer, ptr, integer, ptr, ptr, status_ptr],
                       ptr)
    close_search = bind('usearch_close', [ptr], None)
    first = bind('usearch_first', [ptr, status_ptr], integer)
    next_match = bind('usearch_next', [ptr, status_ptr], integer)
    length = bind('usearch_getMatchedLength', [ptr], integer)
    source = text.encode('utf-16-le')
    query = pattern.encode('utf-16-le')
    coll = open_coll(b'es_MX', ct.byref(status))
    assert coll and status.value <= 0
    handle = None
    try:
        set_strength(coll, strength)
        status.value = 0
        handle = open_search(query, len(query)//2, source, len(source)//2,
                             coll, None, ct.byref(status))
        assert handle and status.value <= 0
        matches = []
        position = first(handle, ct.byref(status))
        while position >= 0:
            assert status.value <= 0
            matches.append(utf16_span(text, position,
                                      position + length(handle)))
            position = next_match(handle, ct.byref(status))
        assert status.value <= 0
        return matches
    finally:
        if handle:
            close_search(handle)
        close_coll(coll)


def test_native_search_original_spans():
    """Contrasta coincidencias múltiples y normalización conservadora."""
    text = '😀 cafe\u0301 / café / 𐐀 café'
    spans = search(text, 'café')
    assert [text[a:b] for a, b in spans] == ['cafe\u0301', 'café', 'café']
    normalized = normalize_with_spans(text)
    import re
    assert spans == [normalized.source_span(*m.span())
                     for m in re.finditer('café', normalized.text)]
    assert search('😀 canción', 'cancion', 0) == [(2, 9)]
    assert search('😀 canción', 'cancion', 2) == []


def test_native_search_separators():
    """Distingue espacios y saltos sin transformar el original."""
    text = '😀 Business Analyst|Business\u00a0Analyst|Business\nAnalyst'
    for strength in (0, 2):
        spans = search(text, 'Business Analyst', strength)
        matches = [text[a:b] for a, b in spans]
        print(strength, repr(matches))
        assert matches[0] == 'Business Analyst'
        assert all(match in ('Business Analyst', 'Business\u00a0Analyst',
                             'Business\nAnalyst') for match in matches)
    print('Python Unicode', unicodedata.unidata_version)
    lib = ct.CDLL('libicuuc.so.76')
    version = (ct.c_uint8 * 4)()
    lib.u_getUnicodeVersion_76.argtypes = [ct.POINTER(ct.c_uint8)]
    lib.u_getUnicodeVersion_76.restype = None
    lib.u_getUnicodeVersion_76(version)
    print('ICU Unicode', '.'.join(map(str, version)))
