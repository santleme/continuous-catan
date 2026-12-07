#include "recurrent_core.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>

namespace {
// Deterministic projection: same weights on every machine, no RNG state.
double proj_value(std::size_t i, std::size_t j) {
  std::uint64_t x = (i + 1) * 0x9E3779B97F4A7C15ULL ^ (j + 1) * 0xBF58476D1CE4E5B9ULL;
  x ^= x >> 29;
  x *= 0x94D049BB133111EBULL;
  x ^= x >> 32;
  return (static_cast<double>(x % 20001) / 10000.0 - 1.0) * 0.18;
}
}  // namespace

RecurrentMemory::RecurrentMemory() {
  for (std::size_t i = 0; i < kDim; ++i) {
    // Half-lives spread geometrically from 1 to 512 events: fast dimensions
    // react to the last betrayal, slow ones carry the long reputation.
    const double halflife = std::exp(std::log(512.0) * i / (kDim - 1));
    decay_[i] = std::exp(-std::log(2.0) / halflife);
    for (std::size_t j = 0; j < kInput; ++j) projection_[i][j] = proj_value(i, j);
  }
  reset();
}

void RecurrentMemory::set_params(double halflife_scale, double lr) {
  halflife_scale_ = std::clamp(halflife_scale, 0.02, 50.0);
  lr_ = std::clamp(lr, 0.0001, 0.2);
  for (std::size_t i = 0; i < kDim; ++i) {
    const double halflife = std::exp(std::log(512.0) * i / (kDim - 1)) * halflife_scale_;
    decay_[i] = std::exp(-std::log(2.0) / halflife);
  }
}

void RecurrentMemory::reset() {
  state_.fill(0.0);
  trace_.fill(0.0);
  readout_.fill(0.0);
}

double RecurrentMemory::score() const {
  double z = 0.0;
  for (std::size_t i = 0; i < kDim; ++i) z += readout_[i] * state_[i];
  return 1.0 / (1.0 + std::exp(-std::clamp(z, -30.0, 30.0)));
}

void RecurrentMemory::update(const std::array<double, kInput>& event, double target) {
  for (std::size_t i = 0; i < kDim; ++i) {
    double drive = 0.0;
    for (std::size_t j = 0; j < kInput; ++j) drive += projection_[i][j] * event[j];
    state_[i] = decay_[i] * state_[i] + drive;
    trace_[i] = decay_[i] * trace_[i] + state_[i];
  }
  const double error = std::clamp(target, 0.0, 1.0) - score();
  for (std::size_t i = 0; i < kDim; ++i) {
    readout_[i] += lr_ * error * trace_[i] / (1.0 + std::abs(trace_[i]));
  }
}

std::array<double, 3 * RecurrentMemory::kDim + 2> RecurrentMemory::snapshot() const {
  std::array<double, 3 * kDim + 2> out{};
  std::copy(state_.begin(), state_.end(), out.begin());
  std::copy(trace_.begin(), trace_.end(), out.begin() + kDim);
  std::copy(readout_.begin(), readout_.end(), out.begin() + 2 * kDim);
  out[3 * kDim] = halflife_scale_;
  out[3 * kDim + 1] = lr_;
  return out;
}

void RecurrentMemory::restore(const std::array<double, 3 * kDim + 2>& snap) {
  std::copy(snap.begin(), snap.begin() + kDim, state_.begin());
  std::copy(snap.begin() + kDim, snap.begin() + 2 * kDim, trace_.begin());
  std::copy(snap.begin() + 2 * kDim, snap.begin() + 3 * kDim, readout_.begin());
  set_params(snap[3 * kDim], snap[3 * kDim + 1]);
}

// ---- C ABI for Python ctypes ----
extern "C" {
void* cc_create() { return new RecurrentMemory(); }
void cc_destroy(void* p) { delete static_cast<RecurrentMemory*>(p); }
void cc_reset(void* p) { static_cast<RecurrentMemory*>(p)->reset(); }
void cc_set_params(void* p, double scale, double lr) {
  static_cast<RecurrentMemory*>(p)->set_params(scale, lr);
}
void cc_update(void* p, const double* event, double target) {
  std::array<double, RecurrentMemory::kInput> e{};
  std::copy(event, event + RecurrentMemory::kInput, e.begin());
  static_cast<RecurrentMemory*>(p)->update(e, target);
}
double cc_score(void* p) { return static_cast<RecurrentMemory*>(p)->score(); }
int cc_snapshot_size() { return static_cast<int>(3 * RecurrentMemory::kDim + 2); }
void cc_snapshot(void* p, double* out) {
  auto snap = static_cast<RecurrentMemory*>(p)->snapshot();
  std::copy(snap.begin(), snap.end(), out);
}
void cc_restore(void* p, const double* in) {
  std::array<double, 3 * RecurrentMemory::kDim + 2> snap{};
  std::copy(in, in + snap.size(), snap.begin());
  static_cast<RecurrentMemory*>(p)->restore(snap);
}
// Batch update for the benchmark that justifies this file existing.
void cc_update_many(void* p, const double* events, const double* targets, int n) {
  auto* mem = static_cast<RecurrentMemory*>(p);
  for (int k = 0; k < n; ++k) {
    std::array<double, RecurrentMemory::kInput> e{};
    std::copy(events + k * RecurrentMemory::kInput,
              events + (k + 1) * RecurrentMemory::kInput, e.begin());
    mem->update(e, targets[k]);
  }
}
}
