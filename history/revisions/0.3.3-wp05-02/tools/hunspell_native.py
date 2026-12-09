"""Adaptador experimental de la interfaz C de Hunspell."""
import ctypes as ct
import ctypes.util
import os
import sys
from pathlib import Path

# Conserva los puntos de entrada históricos de tools/.
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.normalization.unicode import normalize_text


class Hunspell:
    """Administra un manejador y las listas asignadas por Hunspell."""

    def __init__(self, aff: Path, dic: Path):
        """Carga una pareja de diccionario sin modificar sus archivos."""
        name = ct.util.find_library('hunspell-1.7')
        if not name:
            raise RuntimeError('Biblioteca Hunspell 1.7 no localizada')
        self.lib = ct.CDLL(name)
        self.handle = None
        strings = ct.POINTER(ct.c_char_p)
        signatures = {
            'create': ([ct.c_char_p, ct.c_char_p], ct.c_void_p),
            'destroy': ([ct.c_void_p], None),
            'get_dic_encoding': ([ct.c_void_p], ct.c_char_p),
            'spell': ([ct.c_void_p, ct.c_char_p], ct.c_int),
            'suggest': ([ct.c_void_p, ct.POINTER(strings), ct.c_char_p], ct.c_int),
            'analyze': ([ct.c_void_p, ct.POINTER(strings), ct.c_char_p], ct.c_int),
            'stem': ([ct.c_void_p, ct.POINTER(strings), ct.c_char_p], ct.c_int),
            'generate': ([ct.c_void_p, ct.POINTER(strings), ct.c_char_p,
                          ct.c_char_p], ct.c_int),
            'free_list': ([ct.c_void_p, ct.POINTER(strings), ct.c_int], None),
        }
        for symbol, (args, result) in signatures.items():
            function = getattr(self.lib, f'Hunspell_{symbol}')
            function.argtypes = args
            function.restype = result
        if not aff.is_file() or not dic.is_file():
            raise FileNotFoundError('Falta archivo .aff o .dic')
        self.handle = self.lib.Hunspell_create(os.fsencode(aff), os.fsencode(dic))
        if not self.handle:
            raise RuntimeError('Hunspell_create devolvió NULL')
        self.encoding = self.lib.Hunspell_get_dic_encoding(self.handle).decode('ascii')

    def __enter__(self):
        """Devuelve el manejador activo."""
        return self

    def __exit__(self, *exc):
        """Libera el manejador incluso ante errores."""
        self.close()

    def close(self):
        """Destruye el manejador una sola vez."""
        if self.handle:
            self.lib.Hunspell_destroy(self.handle)
            self.handle = None

    def _encode(self, word):
        """Normaliza solo la consulta; conserva el texto original fuera del adaptador."""
        if not self.handle:
            raise RuntimeError('Manejador cerrado')
        if '\0' in word:
            raise ValueError('NUL no permitido')
        return normalize_text(word).encode(self.encoding)

    def spell(self, word):
        """Devuelve si la forma es reconocida, no si es correcta en contexto."""
        return bool(self.lib.Hunspell_spell(self.handle, self._encode(word)))

    def _list(self, operation, *words):
        """Copia el resultado nativo y libera la memoria en el bloque finally."""
        output = ct.POINTER(ct.c_char_p)()
        encoded = [self._encode(word) for word in words]
        function = getattr(self.lib, f'Hunspell_{operation}')
        count = function(self.handle, ct.byref(output), *encoded)
        if count < 0:
            raise RuntimeError(f'{operation}: {count}')
        try:
            return [output[i].decode(self.encoding) for i in range(count)]
        finally:
            if output:
                self.lib.Hunspell_free_list(self.handle, ct.byref(output), count)

    def suggest(self, word):
        """Recupera sugerencias sin aplicarlas automáticamente."""
        return self._list('suggest', word)

    def analyze(self, word):
        """Recupera el análisis morfológico del diccionario."""
        return self._list('analyze', word)

    def stem(self, word):
        """Recupera las raíces propuestas por Hunspell."""
        return self._list('stem', word)

    def generate(self, word, example):
        """Intenta generar una forma mediante un ejemplo morfológico."""
        return self._list('generate', word, example)
