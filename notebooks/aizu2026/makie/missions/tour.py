# %%
import numpy as np
import pandas as pd
from itertools import permutations
from functools import lru_cache
from pathlib import Path
import json
MU=398600.4354360959
# Radii in km, not altitudes. Coplanar circular orbit visits, not satellite rendezvous.
radii={'S':10000.,'A':7000.,'B':15000.,'C':26000.,'D':36000.,'G':42164.}
targets=('A','B','C','D')
# %%
def edge(u,v):
    r1,r2=radii[u],radii[v];a=(r1+r2)/2
    dv1=abs(np.sqrt(MU*(2/r1-1/a))-np.sqrt(MU/r1))
    dv2=abs(np.sqrt(MU/r2)-np.sqrt(MU*(2/r2-1/a)))
    return float(dv1+dv2),float(np.pi*np.sqrt(a**3/MU)/3600)
@lru_cache(None)
def value(current,remaining):
    if not remaining:return edge(current,'G')[0],('G',)
    candidates=[]
    for nxt in remaining:
        future,route=value(nxt,tuple(x for x in remaining if x!=nxt))
        candidates.append((edge(current,nxt)[0]+future,(nxt,)+route))
    return min(candidates,key=lambda x:(x[0],x[1]))
opt_dv,tail=value('S',targets);optimal=('S',)+tail

def evaluate(order):
    route=('S',)+tuple(order)+('G',)
    pairs=[edge(u,v) for u,v in zip(route[:-1],route[1:])]
    return dict(route=list(route),dv=sum(p[0] for p in pairs),hours=sum(p[1] for p in pairs))
all_routes=sorted([evaluate(p) for p in permutations(targets)],key=lambda x:x['dv'])
assert np.isclose(opt_dv,all_routes[0]['dv'],rtol=1e-12)
nearest=[];current='S';remaining=list(targets)
while remaining:
    nxt=min(remaining,key=lambda x:edge(current,x)[0]);nearest.append(nxt);remaining.remove(nxt);current=nxt
print('DP optimum:', ' → '.join(optimal), f'ΔV = {opt_dv:.6f} km/s')
print('Greedy next-cheapest:',evaluate(nearest))
display(pd.DataFrame([dict(route=' → '.join(c['route']),dv_km_s=c['dv'],flight_h=c['hours']) for c in all_routes]).round(4))
# %%
# A physical transfer arc for each edge, including inward transfers.
# Impulsive circularization and immediate departure at each visited radius.
def geometry(route):
    legs=[];theta=0.
    for u,v in zip(route[:-1],route[1:]):
        r1,r2=radii[u],radii[v];a=(r1+r2)/2;e=abs(r2-r1)/(r2+r1)
        f0=0 if r2>=r1 else np.pi
        f=np.linspace(f0,f0+np.pi,121);rr=a*(1-e*e)/(1+e*np.cos(f));ang=theta+f-f0
        legs.append(np.column_stack([rr*np.cos(ang),rr*np.sin(ang)]).tolist());theta+=np.pi
    return legs
# Slider compares every possible order. Route 1 has the smallest total ΔV.
tour_cases=[]
for j,c in enumerate(all_routes):
    tour_cases.append(dict(**c,label=f'Rank {j+1}: '+ ' → '.join(c['route']),legs=geometry(c['route']),
      radii=radii,optimal_dv=opt_dv,all_dv=[p['dv'] for p in all_routes],all_hours=[p['hours'] for p in all_routes],rank=j+1))
results={'tour':tour_cases};result_path=Path('tour_results.json')
result_path.write_text(json.dumps(results,allow_nan=False))
assert all(np.isclose(edge(u,v)[0],edge(v,u)[0]) for u in radii for v in radii if u!=v)
print('Saved',result_path,'— 24 orders checked against dynamic programming')
