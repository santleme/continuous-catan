import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "python"))

def job(args):
    variant, replicate, generations, games, seed = args
    from continuous_catan.experiment import run_population
    t=time.time()
    rows=run_population("continual", replicate, generations, games, seed,
                        variant=variant, base="value")
    return variant, replicate, rows, time.time()-t

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="smoke":
        jobs=[(v,0,2,25,20261240) for v in ("endogenous","endo_vb_active50")]
        out="results-lab/plano-a/smoke.json"; workers=2
    else:
        jobs=[(v,r,12,25,20261241+r*10007) for v in ("endogenous","endo_vb_active50") for r in range(36)]
        out="results-lab/plano-a/confirmatory.json"; workers=int(sys.argv[2]) if len(sys.argv)>2 else 2
    os.makedirs("results-lab/plano-a",exist_ok=True)
    done=set(); results=[]
    if os.path.exists(out+".jsonl"):
        for line in open(out+".jsonl"):
            r=json.loads(line); done.add((r[0],r[1])); results.append(r)
        jobs=[j for j in jobs if (j[0],j[1]) not in done]
        print("resume: skipping",len(done),"done,",len(jobs),"remaining",flush=True)
    t=time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i,res in enumerate(ex.map(job,jobs)):
            results.append(res); print(i+1,"/",len(jobs),res[0],res[1],round(res[3],1),"s",flush=True)
            with open(out+".jsonl","a") as f: f.write(json.dumps(res)+"\n")
    json.dump({"mode":mode,"wall_s":time.time()-t,"results":results},open(out,"w"))
    print("WALL",round(time.time()-t,1),out)
