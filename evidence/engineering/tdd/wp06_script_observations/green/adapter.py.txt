"""Comparación visual mediante ICU 76, sin transformar el texto fuente."""

import ctypes as ct
from pathlib import Path

from src.persistence.integrity import file_digest


LIBRARIES = ('libicudata', 'libicuuc', 'libicui18n')


def verify_libraries(identity: dict) -> dict:
    """Comprueba rutas, tamaños y huellas de la revisión cualificada."""
    verified = {}
    for name in LIBRARIES:
        row = identity[name]
        path = Path(row['path']).resolve(strict=True)
        if (path.stat().st_size != row['bytes'] or
                file_digest(path) != row['sha256']):
            raise RuntimeError(f'ICU identity mismatch: {name}')
        verified[name] = {**row, 'path': str(path)}
    return verified


class SpoofChecker:
    """Administra un comparador nativo por ejecución, sin estado compartido."""

    def __init__(self, identity: dict):
        """Verifica las bibliotecas cualificadas antes de abrir el comparador."""
        self.handle = None
        self.identity = verify_libraries(identity)
        self.data = ct.CDLL(self.identity['libicudata']['path'])
        self.common = ct.CDLL(self.identity['libicuuc']['path'])
        self.library = ct.CDLL(self.identity['libicui18n']['path'])
        version = (ct.c_uint8 * 4)()
        get_version = self.common.u_getVersion_76
        get_version.argtypes = [ct.POINTER(ct.c_uint8)]
        get_version.restype = None
        get_version(version)
        self.version = '.'.join(map(str, version))
        if self.version != '76.1.0.0':
            raise RuntimeError(f'Unsupported ICU version: {self.version}')
        status_ptr = ct.POINTER(ct.c_int32)
        self.open = self.library.uspoof_open_76
        self.open.argtypes = [status_ptr]
        self.open.restype = ct.c_void_p
        self.release = self.library.uspoof_close_76
        self.release.argtypes = [ct.c_void_p]
        self.release.restype = None
        self.compare = self.library.uspoof_areConfusableUTF8_76
        self.compare.argtypes = [ct.c_void_p, ct.c_char_p, ct.c_int32,
                                 ct.c_char_p, ct.c_int32, status_ptr]
        self.compare.restype = ct.c_int32
        status = ct.c_int32(0)
        self.handle = self.open(ct.byref(status))
        if status.value > 0 or not self.handle:
            self.close()
            raise RuntimeError(f'ICU initialization failed: {status.value}')

    def __enter__(self):
        """Devuelve el comparador activo."""
        if not self.handle:
            raise RuntimeError('ICU checker is closed')
        return self

    def __exit__(self, *exc):
        """Libera el comparador incluso ante errores."""
        self.close()

    def close(self):
        """Libera una sola vez el recurso nativo."""
        if self.handle:
            self.release(self.handle)
            self.handle = None

    def __call__(self, left: str, right: str) -> int:
        """Devuelve las banderas de comparación, no una decisión semántica."""
        if not self.handle:
            raise RuntimeError('ICU checker is closed')
        a, b = left.encode('utf-8'), right.encode('utf-8')
        if max(len(a), len(b)) > 2**31 - 1:
            raise ValueError('ICU input exceeds int32 length')
        status = ct.c_int32(0)
        flags = self.compare(self.handle, a, len(a), b, len(b),
                             ct.byref(status))
        if status.value > 0 or flags < 0 or flags & ~7:
            raise RuntimeError(f'ICU comparison failed: {status.value}')
        return flags
