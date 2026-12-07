"""ctypes bridge to the C++ recurrent memory. No fallback: one way only."""
import ctypes
import os
from pathlib import Path

_LIB_PATH = Path(os.environ.get(
    "CONTINUOUS_CORE_LIB",
    Path(__file__).resolve().parents[2] / "build" / "libcontinuous_core.so",
))
_lib = ctypes.CDLL(str(_LIB_PATH))
_lib.cc_create.restype = ctypes.c_void_p
_lib.cc_score.argtypes = [ctypes.c_void_p]
_lib.cc_score.restype = ctypes.c_double
_lib.cc_snapshot_size.restype = ctypes.c_int
for _name in ("cc_destroy", "cc_reset"):
    getattr(_lib, _name).argtypes = [ctypes.c_void_p]
_lib.cc_set_params.argtypes = [ctypes.c_void_p, ctypes.c_double, ctypes.c_double]
_lib.cc_update.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double), ctypes.c_double]
_lib.cc_snapshot.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double)]
_lib.cc_restore.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double)]
_lib.cc_update_many.argtypes = [
    ctypes.c_void_p, ctypes.POINTER(ctypes.c_double),
    ctypes.POINTER(ctypes.c_double), ctypes.c_int,
]

# Social event channels. The ledger speaks this language; nothing else does.
KEPT, BROKEN, TRADE_OK, TRADE_NO, ROBBED, ROBBER_SPARED, LEADER, ALLY = range(8)


def event(channel: int, magnitude: float = 1.0) -> list[float]:
    e = [0.0] * 8
    e[channel] = magnitude
    return e


class RecurrentMemory:
    """One opponent's reputation, held in C++."""

    def __init__(self):
        self._ptr = _lib.cc_create()

    def __del__(self):
        if getattr(self, "_ptr", None):
            _lib.cc_destroy(self._ptr)
            self._ptr = None

    def set_params(self, halflife_scale: float, lr: float) -> None:
        _lib.cc_set_params(self._ptr, halflife_scale, lr)

    def reset(self) -> None:
        _lib.cc_reset(self._ptr)

    def update(self, evt: list[float], target: float) -> None:
        arr = (ctypes.c_double * 8)(*evt)
        _lib.cc_update(self._ptr, arr, target)

    def score(self) -> float:
        return _lib.cc_score(self._ptr)

    def snapshot(self) -> list[float]:
        n = _lib.cc_snapshot_size()
        arr = (ctypes.c_double * n)()
        _lib.cc_snapshot(self._ptr, arr)
        return list(arr)

    def restore(self, snap: list[float]) -> None:
        arr = (ctypes.c_double * len(snap))(*snap)
        _lib.cc_restore(self._ptr, arr)
