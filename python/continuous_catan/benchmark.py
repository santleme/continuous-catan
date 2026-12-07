"""Why the C++ core exists, in numbers. Run: python -m continuous_catan.benchmark"""
import ctypes
import math
import random
import time

from .memory import RecurrentMemory, _lib

N = 200_000


def python_equivalent(events, targets):
    dim = 32
    state = [0.0] * dim
    trace = [0.0] * dim
    readout = [0.0] * dim
    decay = [math.exp(-math.log(2) / math.exp(math.log(512) * i / (dim - 1))) for i in range(dim)]
    for k in range(N):
        e = events[k * 8:(k + 1) * 8]
        for i in range(dim):
            drive = sum(((i * 7 + j * 13) % 17 - 8) / 44.0 * e[j] for j in range(8))
            state[i] = decay[i] * state[i] + drive
            trace[i] = decay[i] * trace[i] + state[i]
        z = sum(readout[i] * state[i] for i in range(dim))
        error = targets[k] - 1 / (1 + math.exp(-max(-30, min(30, z))))
        for i in range(dim):
            readout[i] += 0.01 * error * trace[i] / (1 + abs(trace[i]))


def main():
    rng = random.Random(1)
    events = [rng.random() for _ in range(N * 8)]
    targets = [rng.random() for _ in range(N)]
    mem = RecurrentMemory()
    c_events = (ctypes.c_double * (N * 8))(*events)
    c_targets = (ctypes.c_double * N)(*targets)
    start = time.time()
    _lib.cc_update_many(mem._ptr, c_events, c_targets, N)
    cpp = time.time() - start
    start = time.time()
    python_equivalent(events, targets)
    py = time.time() - start
    print(f"{N} recurrent updates: C++ {cpp:.3f}s, Python {py:.3f}s, speedup {py / cpp:.0f}x")


if __name__ == "__main__":
    main()
