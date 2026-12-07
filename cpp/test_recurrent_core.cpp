#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>

#include "recurrent_core.hpp"

int main() {
  RecurrentMemory mem;
  assert(std::abs(mem.score() - 0.5) < 1e-9);  // no evidence, neutral trust

  const std::array<double, 8> kept{1, 0, 0, 0, 0, 0, 0, 0};
  const std::array<double, 8> broken{0, 1, 0, 0, 0, 0, 0, 0};
  for (int i = 0; i < 50; ++i) mem.update(kept, 1.0);
  const double trusted = mem.score();
  assert(trusted > 0.7);

  for (int i = 0; i < 50; ++i) mem.update(broken, 0.0);
  assert(mem.score() < trusted - 0.2);  // betrayal evidence moves trust down

  // Snapshot/restore is exact: inheritance loses nothing.
  auto snap = mem.snapshot();
  const double before = mem.score();
  mem.reset();
  assert(std::abs(mem.score() - 0.5) < 1e-9);
  mem.restore(snap);
  assert(std::abs(mem.score() - before) < 1e-12);

  // Self-edit: shrinking half-lives makes old evidence decay faster.
  RecurrentMemory slow, fast;
  slow.set_params(10.0, 0.01);
  fast.set_params(0.05, 0.01);
  for (int i = 0; i < 30; ++i) { slow.update(kept, 1.0); fast.update(kept, 1.0); }
  for (int i = 0; i < 30; ++i) { slow.update(broken, 0.0); fast.update(broken, 0.0); }
  assert(fast.score() < slow.score());

  std::printf("all recurrent core tests passed (trusted=%.3f)\n", trusted);
  return 0;
}
