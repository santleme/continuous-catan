#pragma once
#include <array>
#include <cstddef>

// A persistent recurrent memory in the spirit of test-model-thing's TMT0Block:
// multi-timescale decay state + eligibility traces, online updates, no BPTT.
// One memory tracks one opponent. Input is an 8-dim social event vector;
// output is a trust score in (0,1).
class RecurrentMemory {
 public:
  static constexpr std::size_t kDim = 32;
  static constexpr std::size_t kInput = 8;

  RecurrentMemory();
  void reset();
  // Self-modification surface: the successor edits how fast its inherited
  // memory forgets and how fast it learns. Scale multiplies every
  // half-life; lr is the online readout learning rate.
  void set_params(double halflife_scale, double lr);
  double halflife_scale() const { return halflife_scale_; }
  double lr() const { return lr_; }
  // Observe an event and learn toward target trust (0..1).
  void update(const std::array<double, kInput>& event, double target);
  double score() const;
  // Snapshot/restore the full state (the inheritance mechanism).
  std::array<double, 3 * kDim + 2> snapshot() const;
  void restore(const std::array<double, 3 * kDim + 2>& snap);

 private:
  std::array<double, kDim> state_{};
  std::array<double, kDim> trace_{};
  std::array<double, kDim> readout_{};
  std::array<double, kDim> decay_{};
  double projection_[kDim][kInput];
  double halflife_scale_ = 1.0;
  double lr_ = 0.01;
};
