"""Caracteriza las categorías Unicode usadas por TTQA."""
import ctypes as ct
import unicodedata

from src.linguistics.tokenization import tokenize


def test_native_unicode_categories():
    """Contrasta letras y marcas de ICU con Python y el tokenizador."""
    lib = ct.CDLL('libicuuc.so.76')
    open_set = lib.uset_openPattern_76
    open_set.argtypes = [ct.POINTER(ct.c_uint16), ct.c_int32,
                         ct.POINTER(ct.c_int32)]
    open_set.restype = ct.c_void_p
    contains = lib.uset_contains_76
    contains.argtypes = [ct.c_void_p, ct.c_int32]
    contains.restype = ct.c_int8
    close = lib.uset_close_76
    close.argtypes = [ct.c_void_p]
    close.restype = None
    pattern = '[[:L:][:M:]]'.encode('utf-16-le')
    units = (ct.c_uint16 * (len(pattern) // 2)).from_buffer_copy(pattern)
    status = ct.c_int32()
    handle = open_set(units, len(units), ct.byref(status))
    assert handle and status.value <= 0
    try:
        text = '😀 México e\u0301 μm Ж 123 — 𐐀'
        for char in text:
            assert bool(contains(handle, ord(char))) == (
                unicodedata.category(char)[0] in 'LM')
        assert [token.word for token in tokenize(text)] == [
            'México', 'e\u0301', 'μm', 'Ж', '𐐀']
    finally:
        close(handle)
