"""Caracteriza límites nativos sin sustituir la auditoría de palabras."""
import ctypes as ct

from src.linguistics.tokenization import tokenize
from src.normalization.unicode import utf16_span


def test_native_boundaries_preserve_source():
    """Comprueba grafemas, palabras y oraciones sobre texto original."""
    lib = ct.CDLL('libicui18n.so.76')
    open_iterator = lib.ubrk_open_76
    open_iterator.argtypes = [ct.c_int, ct.c_char_p,
                              ct.POINTER(ct.c_uint16), ct.c_int32,
                              ct.POINTER(ct.c_int32)]
    open_iterator.restype = ct.c_void_p
    close = lib.ubrk_close_76
    close.argtypes = [ct.c_void_p]
    close.restype = None
    for name in ('first', 'next'):
        function = getattr(lib, f'ubrk_{name}_76')
        function.argtypes = [ct.c_void_p]
        function.restype = ct.c_int32
    text = 'a😀e\u0301. Otra frase.'
    raw = text.encode('utf-16-le')
    data = (ct.c_uint16 * (len(raw) // 2)).from_buffer_copy(raw)
    results = {}
    for mode in (0, 1, 3):
        status = ct.c_int32(0)
        handle = open_iterator(mode, b'es_MX', data, len(data),
                               ct.byref(status))
        try:
            assert handle and status.value <= 0
            start = lib.ubrk_first_76(handle)
            parts = []
            while (end := lib.ubrk_next_76(handle)) != -1:
                left, right = utf16_span(text, start, end)
                parts.append(text[left:right])
                start = end
            assert ''.join(parts) == text
            results[mode] = parts
        finally:
            if handle:
                close(handle)
    assert results[0][:3] == ['a', '😀', 'e\u0301']
    assert results[3] == ['a😀e\u0301. ', 'Otra frase.']
    assert [token.word for token in tokenize(text)] == [
        'a', 'e\u0301', 'Otra', 'frase']
    assert all(word in results[1] for word in
               ('a', 'e\u0301', 'Otra', 'frase'))
