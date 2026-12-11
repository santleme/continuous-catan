import json, random, statistics as st
res=[json.loads(l) for l in open('results-lab/plano-a/confirmatory.json.jsonl')]
cells={}
for v,r,rows,t in res:
    f=rows[-3:]
    cells.setdefault(v,{})[r]={
      'adoption':st.mean(x['adoption_fraction'] for x in f),
      'keep_trades':sum(x['kept'] for x in f)/sum(x['trades'] for x in f),
      'trades_g':st.mean(x['trades']/x['games'] for x in f),
      'offers_g':st.mean(x['offers']/x['games'] for x in f),
      'resolution':st.mean(x['resolution_rate'] for x in f),
      'punish_g':st.mean(x['punish_acts_per_game'] for x in f),
      'mean_vp':st.mean(x['mean_vp'] for x in f),
      'vp_pun':(lambda v: st.mean(v) if v else None)([x['mean_vp_punisher'] for x in f if x['mean_vp_punisher'] is not None]),
      'vp_non':(lambda v: st.mean(v) if v else None)([x['mean_vp_nonpunisher'] for x in f if x['mean_vp_nonpunisher'] is not None]),
      'fines_g':st.mean(x['mechanism_fines_per_game'] for x in f),
      'payouts_g':st.mean(x['mechanism_payouts_per_game'] for x in f),
      'refunds_g':st.mean(x['mechanism_refunds_per_game'] for x in f),
      'net_g':st.mean(x['mechanism_net_per_game'] for x in f),
      'broken_g':st.mean(x['broken']/x['games'] for x in f),
      'wall':t}
def boot(diffs,seed=1):
    rng=random.Random(seed); n=len(diffs); means=[]
    for _ in range(20000):
        means.append(st.mean(diffs[rng.randrange(n)] for _ in range(n)))
    means.sort(); return means[int(.025*len(means))],means[int(.975*len(means))]
out={}
for v in cells:
    pops=list(cells[v].values())
    out[v]={k:(st.mean([p[k] for p in pops if p[k] is not None]) if any(p[k] is not None for p in pops) else None) for k in pops[0]}
    out[v]['mass_ge_34']=sum(p['adoption']>=0.75 for p in pops)/len(pops)
    out[v]['n']=len(pops)
for metric in ('adoption','keep_trades','trades_g','resolution','punish_g','mean_vp'):
    d=[cells['endo_vb_active50'][r][metric]-cells['endogenous'][r][metric] for r in range(36)]
    lo,hi=boot(d); out['paired_'+metric]={'mean':st.mean(d),'ci95':[lo,hi],'sd':st.stdev(d)}
print(json.dumps(out,indent=1,allow_nan=False))
json.dump(out,open('results-lab/plano-a/summary.json','w'),indent=1,allow_nan=False)
