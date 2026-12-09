"""Adaptador de la interfaz C de Hunspell 1.7."""

import codecs
import ctypes as ct
import ctypes.util
import os
from pathlib import Path

from src.normalization.unicode import normalize_text


class Hunspell:
    """Administra un manejador y las listas asignadas por Hunspell."""

    def __init__(self, aff: Path, dic: Path, *, library_identity=None):
        """Carga una pareja de diccionario sin modificar sus archivos."""
        self.library_identity = None
        if library_identity is not None:
            from src.persistence.integrity import file_digest

            path = Path(library_identity['library']).resolve(strict=True)
            sha = file_digest(path)
            if sha != library_identity['sha256']:
                raise ValueError('Hunspell library identity mismatch')
            name = str(path)
            self.library_identity = {'library': name, 'sha256': sha,
                                     'bytes': path.stat().st_size}
        else:
            name = ct.util.find_library('hunspell-1.7')
        if not name:
            raise RuntimeError('Hunspell 1.7 library not found')
        self.lib = ct.CDLL(name)
        self.handle = None
        strings = ct.POINTER(ct.c_char_p)
        list_args = [ct.c_void_p, ct.POINTER(strings), ct.c_char_p]
        signatures = {
            'create': ([ct.c_char_p, ct.c_char_p], ct.c_void_p),
            'destroy': ([ct.c_void_p], None),
            'get_dic_encoding': ([ct.c_void_p], ct.c_char_p),
            'spell': ([ct.c_void_p, ct.c_char_p], ct.c_int),
            'suggest': (list_args, ct.c_int),
            'analyze': (list_args, ct.c_int),
            'stem': (list_args, ct.c_int),
            'generate': ([ct.c_void_p, ct.POINTER(strings), ct.c_char_p,
                          ct.c_char_p], ct.c_int),
            'free_list': ([ct.c_void_p, ct.POINTER(strings), ct.c_int], None),
        }
        for symbol, (args, result) in signatures.items():
            function = getattr(self.lib, f'Hunspell_{symbol}')
            function.argtypes = args
            function.restype = result
        if not aff.is_file() or not dic.is_file():
            raise FileNotFoundError('Missing .aff or .dic file')
        self.handle = self.lib.Hunspell_create(
            os.fsencode(aff), os.fsencode(dic))
        if not self.handle:
            raise RuntimeError('Hunspell_create returned NULL')
        try:
            encoding = self.lib.Hunspell_get_dic_encoding(self.handle)
            self.encoding = encoding.decode('ascii')
            codecs.lookup(self.encoding)
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        """Devuelve el manejador activo."""
        if not self.handle:
            raise RuntimeError('Hunspell handle is closed')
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
        """Normaliza la consulta sin alterar el texto original."""
        if not self.handle:
            raise RuntimeError('Hunspell handle is closed')
        if not isinstance(word, str):
            raise TypeError('Expected Unicode text')
        if '\0' in word:
            raise ValueError('NUL is not allowed')
        return normalize_text(word).encode(self.encoding)

    def spell(self, word):
        """Comprueba reconocimiento léxico, no corrección contextual."""
        code = self.lib.Hunspell_spell(self.handle, self._encode(word))
        if code not in (0, 1, 2):
            raise RuntimeError(f"spell: unexpected code {code}")
        return code != 0

    def _list(self, operation, *words):
        """Copia resultados y libera las listas asignadas por Hunspell."""
        output = ct.POINTER(ct.c_char_p)()
        encoded = [self._encode(word) for word in words]
        function = getattr(self.lib, f'Hunspell_{operation}')
        count = function(self.handle, ct.byref(output), *encoded)
        if count < 0:
            raise RuntimeError(f'{operation}: {count}')
        if count and not output:
            raise RuntimeError(f"{operation}: NULL list")
        try:
            results = []
            for index in range(count):
                value = output[index]
                if value is None:
                    raise RuntimeError(f"{operation}: NULL element")
                results.append(value.decode(self.encoding))
            return results
        finally:
            if output:
                self.lib.Hunspell_free_list(
                    self.handle, ct.byref(output), count)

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
