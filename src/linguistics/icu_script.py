"""Recuperación de escrituras primarias con ICU previamente verificado."""

import ctypes as ct


class ScriptInspector:
    """Consulta propiedades sin adquirir manejadores nativos propios."""

    def __init__(self, library: ct.CDLL):
        """Reutiliza la biblioteca común cualificada por el consumidor."""
        self.script = library.uscript_getScript_76
        self.script.argtypes = [ct.c_int32, ct.POINTER(ct.c_int32)]
        self.script.restype = ct.c_int32
        self.name = library.uscript_getName_76
        self.name.argtypes = [ct.c_int32]
        self.name.restype = ct.c_char_p

    def __call__(self, text: str) -> tuple[str, ...]:
        """Recupera nombres primarios, sin inferir idioma o corrección."""
        codes = set()
        for char in dict.fromkeys(text):
            status = ct.c_int32(0)
            code = self.script(ord(char), ct.byref(status))
            if status.value > 0 or code < 0:
                raise RuntimeError(f'ICU script failed: {status.value}')
            codes.add(code)
        scripts = set()
        for code in codes:
            raw = self.name(code)
            if raw is None:
                raise RuntimeError('ICU script name is NULL')
            name = raw.decode('ascii')
            if name not in ('Common', 'Inherited'):
                scripts.add(name)
        return tuple(sorted(scripts))
