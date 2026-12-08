"""Why the C++ core exists, measured on the real per-event path.

Python equivalent uses the identical projection weights, decay, and
update equations as cpp/recurrent_core.cpp. The C++ side is timed
through RecurrentMemory.update (ctypes overhead included), which is
what the agent actually calls; the batched cc_update_many number is
reported separately and labeled as such.
Run: python -m continuous_catan.benchmark
"""
import ctypes
import math
import random
import time

from .memory import RecurrentMemory, _lib

N = 50_000
MASK = (1 << 64) - 1


def _proj(i, j):
    x = (((i + 1) * 0x9E3779B97F4A7C15) & MASK) ^ (((j + 1) * 0xBF58476D1CE4E5B9) & MASK)
    x ^= x >> 29
    x = (x * 0x94D049BB133111EB) & MASK
    x ^= x >> 32
    return ((x % 20001) / 10000.0 - 1.0) * 0.18


def python_equivalent(events, targets):
    dim = 32
    state, trace, readout = [0.0] * dim, [0.0] * dim, [0.0] * dim
    decay = [math.exp(-math.log(2) / math.exp(math.log(512) * i / (dim - 1)))
             for i in range(dim)]
    proj = [[_proj(i, j) for j in range(8)] for i in range(dim)]
    for k in range(N):
        e = events[k * 8:(k + 1) * 8]
        for i in range(dim):
            drive = sum(proj[i][j] * e[j] for j in range(8))
            state[i] = decay[i] * state[i] + drive
            trace[i] = decay[i] * trace[i] + state[i]
        z = sum(readout[i] * state[i] for i in range(dim))
        score = 1 / (1 + math.exp(-max(-30, min(30, z))))
        error = max(0.0, min(1.0, targets[k])) - score
        for i in range(dim):
            readout[i] += 0.01 * error * trace[i] / (1 + abs(trace[i]))
    return 1 / (1 + math.exp(-max(-30, min(30,
            sum(readout[i] * state[i] for i in range(dim))))))


def main():
    rng = random.Random(1)
    events = [rng.random() for _ in range(N * 8)]
    targets = [rng.random() for _ in range(N)]
    mem = RecurrentMemory()
    start = time.time()
    for k in range(N):
        mem.update(events[k * 8:(k + 1) * 8], targets[k])
    cpp_event = time.time() - start
    cpp_score = mem.score()
    mem2 = RecurrentMemory()
    c_events = (ctypes.c_double * (N * 8))(*events)
    c_targets = (ctypes.c_double * N)(*targets)
    start = time.time()
    _lib.cc_update_many(mem2._ptr, c_events, c_targets, N)
    cpp_batch = time.time() - start
    start = time.time()
    py_score = python_equivalent(events, targets)
    py = time.time() - start
    assert abs(cpp_score - py_score) < 1e-9, (cpp_score, py_score)
    print(f"{N} updates, identical math (score {cpp_score:.6f} both):")
    print(f"  C++ per-event ctypes path: {cpp_event:.3f}s ({py / cpp_event:.0f}x vs Python)")
    print(f"  C++ batched cc_update_many: {cpp_batch:.3f}s ({py / cpp_batch:.0f}x, not the agent path)")
    print(f"  Python equivalent: {py:.3f}s")


if __name__ == "__main__":
    main()
