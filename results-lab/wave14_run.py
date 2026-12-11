"""Wave 14 runner: checkpoint generations.csv per population, resumable."""
import argparse, csv, json, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from continuous_catan.experiment import run_population

def job(spec):
    label, variant, rep, seed = spec
    rows = run_population("continual", rep, 12, 25,
                          seed + rep * 7919, 1.0, variant)
    return label, rep, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--replicates", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", required=True,
                    help="label:variant,...")
    args = ap.parse_args()
    cells = [tuple(c.split(":")) for c in args.cells.split(",")]
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    path = out / "generations.csv"
    done = set()
    if path.exists():
        existing = list(csv.DictReader(open(path)))
        counts = {}
        for r in existing:
            key = (r["label"], int(r["replicate"]))
            counts[key] = counts.get(key, 0) + 1
        done = {k for k, n in counts.items() if n == 12}
        if len(done) * 12 != len(existing):  # drop partial checkpoint
            with open(path, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(existing[0]))
                w.writeheader()
                w.writerows(r for r in existing
                            if (r["label"], int(r["replicate"])) in done)
    jobs = [(label, variant, rep, args.seed)
            for label, variant in cells
            for rep in range(args.replicates)
            if (label, rep) not in done]
    print(f"{len(done)} populations checkpointed, {len(jobs)} to run",
          flush=True)
    start = time.time()
    writer = None
    mode = "a" if path.exists() and done else "w"
    with open(path, mode, newline="") as f:
        with ProcessPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(job, j) for j in jobs]
            for fut in as_completed(futures):
                label, rep, rows = fut.result()
                rows = [{"label": label, **r} for r in rows]
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                    if mode == "w":
                        writer.writeheader()
                writer.writerows(rows)
                f.flush()
                print(label, rep, "done", flush=True)
    summary = {"seed": args.seed, "replicates": args.replicates,
               "cells": [c[0] for c in cells],
               "total_games": len(cells) * args.replicates * 300,
               "wall_seconds_last_run": round(time.time() - start, 1)}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary))

if __name__ == "__main__":
    main()
