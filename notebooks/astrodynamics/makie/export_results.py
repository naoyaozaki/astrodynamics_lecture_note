"""Execute the classroom notebooks and export their numerical results for Makie.
Usage: python export_results.py NOTEBOOK_DIRECTORY OUTPUT_JSON
"""
import os
os.environ.setdefault('MPLBACKEND','Agg')
import sys,json,io,contextlib
from pathlib import Path
import numpy as np
import nbformat

def execute(path):
    env={}
    with contextlib.redirect_stdout(io.StringIO()):
        n=nbformat.read(path,4)
        for c in n.cells:
            if c.cell_type=='code' and not c.metadata.get('makie_export',False):
                exec(c.source.replace('%matplotlib inline','').replace('plt.show()','plt.close("all")'),env)
    return env

def cases_for(kind,g):
    cases=[]
    if kind=='hohmann':
        for r2 in sorted(set([14000.,20000.,30000.,42164.,55000.,float(g['r2'])])):
            r1,mu=g['r1'],g['mu']
            if r2 <= r1: continue
            a=(r1+r2)/2;e=(r2-r1)/(r2+r1)
            E=np.linspace(0,np.pi,241);x=a*(np.cos(E)-e);y=a*np.sqrt(1-e*e)*np.sin(E)
            dv1=np.sqrt(mu*(2/r1-1/a))-np.sqrt(mu/r1);dv2=np.sqrt(mu/r2)-np.sqrt(mu*(2/r2-1/a));dv=dv1+dv2
            cases.append(dict(label=f'Final radius {r2:g} km',r1=r1,r2=r2,xy=np.c_[x,y].tolist(),dv=float(dv),hours=float(np.pi*np.sqrt(a**3/mu)/3600),mass=float(g['m0']*np.exp(-1000*dv/(g['g0']*g['isp'])))))
    elif kind=='propagation':
        times=np.linspace(0,g['T'],241)
        ref=g['solve_ivp'](g['two_body'] if 'two_body' in g else g['rhs'],(0,g['T']),g['x0'],method='DOP853',rtol=1e-10,atol=1e-12,t_eval=times)
        for j,d in enumerate('XYZ'):
            for magnitude in sorted(set([1.,10.,float(g['perturbation_mps'])])):
                initial=g['x0'].copy();initial[3+j]+=magnitude/1000
                sol=g['solve_ivp'](g['two_body'] if 'two_body' in g else g['rhs'],(0,g['T']),initial,method='DOP853',rtol=1e-10,atol=1e-12,t_eval=times)
                assert sol.success
                cases.append(dict(label=f'{d} velocity +{magnitude:g} m/s',xy=sol.y[:2].T.tolist(),reference=ref.y[:2].T.tolist(),hours=(times/3600).tolist(),displacement=(sol.y[:3]-ref.y[:3]).T.tolist(),endpoint=(sol.y[:3,-1]-ref.y[:3,-1]).tolist()))
    elif kind=='correction':
        initial=g['x0'].copy();target=g['target'];times=np.linspace(0,g['T'],241)
        for i in range(4):
            sol=g['with_stm'](initial,samples=times);res=target-sol.y[:3,-1]
            verified=g['propagate'](initial);error=float(np.linalg.norm(target-verified.y[:3,-1]))
            cases.append(dict(label=f'{i} correction'+('' if i==1 else 's'),xy=sol.y[:2].T.tolist(),target=target[:2].tolist(),endpoint=verified.y[:2,-1].tolist(),error=error,dv=float(np.linalg.norm(initial[3:]-g['x0'][3:])*1000)))
            if i<3:initial[3:]+=np.linalg.solve(sol.y[6:,-1].reshape(6,6)[:3,3:],res)
        assert cases[-1]['error']<g['position_tolerance']
    elif kind=='dp':
        for cost in sorted(set([*range(1,9),g['graph']['B']['E']])):
            graph={k:dict(v) for k,v in g['graph'].items()};graph['B']['E']=cost
            values={'G':0};policy={}
            for node in g['backward_order'][1:]:
                policy[node]=min(graph[node],key=lambda nxt:graph[node][nxt]+values[nxt]);values[node]=graph[node][policy[node]]+values[policy[node]]
            route=['S']
            while route[-1]!='G':route.append(policy[route[-1]])
            cases.append(dict(label=f'B → E cost = {cost}',cost=cost,value=values,route=route,graph=graph))
    return cases

if __name__=='__main__':
    folder=Path(sys.argv[1]);out={}
    for name,kind in [('01_hohmann','hohmann'),('02_propagation','propagation'),('03_stm_correction','correction'),('04_dynamic_programming','dp')]:
        print('Exporting',name,flush=True);g=execute(folder/(name+'.ipynb'));out[kind]=cases_for(kind,g)
    Path(sys.argv[2]).write_text(json.dumps(out,allow_nan=False))
