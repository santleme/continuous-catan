# AGENTS.md

This project follows the tinygrad philosophy, applied without decoration.

## The rule

Every line must earn its keep. If a component does not measurably help the
project, delete it. No exceptions for elegance, future plans, or sunk cost.

## Evidence, not opinion

- A claim enters the README, write-up, or video only with a number, a test, or
  a reproducible command behind it.
- A feature stays only if an ablation, benchmark, or test shows it matters.
  "It might be useful later" is a reason to delete, not to keep.
- Negative results are results. Report them at the same size as positive ones.
- Never tune on the reported run. Seeds and arms are declared before the run;
  changing them after seeing results invalidates the comparison.

## Code

- No code golf. Low line count is a consequence of deleting complexity, never
  of compressing it.
- No abstraction with one caller. Inline it.
- No framework, config system, plugin layer, or fallback path without measured
  need. One way to do each thing.
- C++ exists only where a benchmark proves Python is the bottleneck. If the
  benchmark stops proving it, the C++ goes.
- Dependencies must pay rent: Catanatron is the game; everything else is ours
  or the standard library.
- A bug fix ships with a regression test that fails before and passes after.

## Freeze (2026-12-09)

Experiments are frozen. No new wave, arm, component, or claim unless it
would change the dominant sentence in the README — strengthen, weaken, or
replace it — under a criterion declared before running. Evidence that
only decorates that sentence is a reason to stop, not to run.
Deletion criterion: anything in code or short documents that does not
directly support the dominant sentence, its reproduction, or a declared
negative is deleted or demoted to the long record. Freeze lifts only by
explicit decision, recorded here with the sentence it aims to change.
Lifted 2026-12-10 for Plano A/B boundary tests (strong agents;
in-game currency) against the dominant sentence; A passed, B did not
settle, sentence qualified to selection fitness, freeze restored.

## Experiment integrity

- The four arms differ in exactly one variable each. If two things change,
  the comparison is void.
- Promise-keeping is measured from the ledger, never inferred from outcomes.
- Report games, generations, seeds, and wall time with every result.
