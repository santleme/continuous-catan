import csv, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "python"))
from continuous_catan.experiment import run_population

def job(args):
    variant, rep, seed = args
    # Paired populations: same seed across cells per replicate.
    rows = run_population("continual", rep, 12, 25, seed + rep * 100003,
                          variant=variant)
    return variant, rep, rows

def run_cells(cells, reps, seed, workers, ckpt=None):
    tasks = [(v, r, seed) for v in cells for r in range(reps)]
    out = {v: {} for v in cells}
    if ckpt:
        os.makedirs(ckpt, exist_ok=True)
        for v, r, _ in tasks:
            path = os.path.join(ckpt, f"{v}-{r}.json")
            if os.path.exists(path):
                out[v][r] = json.load(open(path))
    tasks = [t for t in tasks if t[1] not in out[t[0]]]
    total = sum(len(out[v]) for v in cells) + len(tasks)
    done = total - len(tasks)
    print(f"checkpoint resume: {done}/{total} already done", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(job, t) for t in tasks]
        for f in as_completed(futs):
            v, r, rows = f.result(); out[v][r] = rows; done += 1
            if ckpt:
                with open(os.path.join(ckpt, f"{v}-{r}.json"), "w") as fh:
                    json.dump(rows, fh)
            print(f"{done}/{total} {v} rep{r} {time.time()-t0:.0f}s", flush=True)
    return out

def pop_summary(rows):
    final = rows[9:12]
    trades = sum(r["trades"] for r in final)
    return {
        "adoption": statistics.mean(r["adoption_fraction"] for r in final),
        "keep_trades": sum(r["kept"] for r in final) / trades if trades else 0.0,
        "trades_per_game": trades / 75,
        "mass_ge_34": None,
    }

def cell_summary(cell):
    pops = [pop_summary(cell[r]) for r in sorted(cell)]
    allrows = [r for rep in cell.values() for r in rep]
    assessed = sum(r["res_assessed_per_game"] * 25 for r in allrows)
    collected = sum(r["res_collected_per_game"] * 25 for r in allrows)
    paid = sum(r["res_paid_per_game"] * 25 for r in allrows)
    return {
        "adoption_final3": statistics.mean(p["adoption"] for p in pops),
        "mass_ge_34": statistics.mean(p["adoption"] >= 0.75 for p in pops),
        "keep_trades_final3": statistics.mean(p["keep_trades"] for p in pops),
        "trades_per_game_final3": statistics.mean(p["trades_per_game"] for p in pops),
        "collection_rate": collected / assessed if assessed else None,
        "delivery_rate": paid / collected if collected else None,
        "assessed": assessed, "collected": collected, "paid": paid,
        "refunded": sum(r["res_refunded_per_game"] * 25 for r in allrows),
        "burned": sum(r["res_burned_per_game"] * 25 for r in allrows),
        "conservation_violations": sum(r["res_conservation_violations"] for r in allrows),
        "punish_acts_per_game": statistics.mean(r["punish_acts_per_game"] for r in allrows),
        "broken_per_game": statistics.mean(r["broken"] / 25 for r in allrows),
        "mean_vp_punisher": statistics.mean(r["mean_vp_punisher"] for r in allrows if r["mean_vp_punisher"] is not None),
        "mean_vp_nonpunisher": statistics.mean(r["mean_vp_nonpunisher"] for r in allrows if r["mean_vp_nonpunisher"] is not None),
        "_pops": pops,
    }

def paired_ci(a, b, key, seed=12345, n=20000):
    diffs = [x[key] - y[key] for x, y in zip(a, b)]
    rng = random.Random(seed); m = len(diffs)
    boots = sorted(statistics.mean(rng.choices(diffs, k=m)) for _ in range(n))
    return {"mean": statistics.mean(diffs),
            "ci95": [boots[int(0.025*n)], boots[int(0.975*n)-1]]}

def save(name, data, summaries):
    base = os.path.join(os.path.dirname(__file__), name)
    rows = []
    for v, cell in data.items():
        for rep in sorted(cell):
            rows.extend(cell[rep])
    with open(base + "-generations.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    clean = {v: {k: val for k, val in s.items() if k != "_pops"}
             for v, s in summaries.items()}
    with open(base + "-summary.json", "w") as fh:
        json.dump(clean, fh, indent=2)
    print(json.dumps(clean, indent=2), flush=True)

if __name__ == "__main__":
    phase = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    if phase == "screen":
        cells = ["endo_res0", "endo_res1", "endo_res2", "endo_res3"]
        data = run_cells(cells, 12, 20261243, workers)
        sums = {v: cell_summary(data[v]) for v in cells}
        for v in cells[1:]:
            sums[v]["paired_adoption_vs_control"] = paired_ci(
                sums[v]["_pops"], sums["endo_res0"]["_pops"], "adoption")
            sums[v]["paired_keep_vs_control"] = paired_ci(
                sums[v]["_pops"], sums["endo_res0"]["_pops"], "keep_trades")
        save("screening", data, sums)
        chosen = None
        for k in (1, 2, 3):
            s = sums[f"endo_res{k}"]
            if (s["collection_rate"] or 0) >= 0.80 and s["adoption_final3"] >= 0.70 \
               and s["paired_adoption_vs_control"]["mean"] > 0:
                chosen = k; break
        fallback = chosen is None
        if fallback:
            chosen = 3
        print(json.dumps({"chosen_dose": chosen, "fallback": fallback}), flush=True)
        with open(os.path.join(os.path.dirname(__file__), "chosen-dose.json"), "w") as fh:
            json.dump({"chosen_dose": chosen, "fallback": fallback}, fh)
    elif phase == "confirm":
        dose = int(sys.argv[3])
        cells = ["endo_res0", f"endo_res{dose}", f"endo_resburn{dose}"]
        data = run_cells(cells, 36, 20261242, workers, ckpt=os.path.join(os.path.dirname(__file__), "confirm-ckpt"))
        sums = {v: cell_summary(data[v]) for v in cells}
        for v in cells[1:]:
            sums[v]["paired_adoption_vs_control"] = paired_ci(
                sums[v]["_pops"], sums["endo_res0"]["_pops"], "adoption")
            sums[v]["paired_keep_vs_control"] = paired_ci(
                sums[v]["_pops"], sums["endo_res0"]["_pops"], "keep_trades")
        # pay vs burn paired
        sums[cells[1]]["paired_adoption_vs_burn"] = paired_ci(
            sums[cells[1]]["_pops"], sums[cells[2]]["_pops"], "adoption")
        sums[cells[1]]["paired_keep_vs_burn"] = paired_ci(
            sums[cells[1]]["_pops"], sums[cells[2]]["_pops"], "keep_trades")
        save("confirmatory", data, sums)
