import sys,json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root,minimize
from scipy.interpolate import CubicHermiteSpline
HERE=Path(__file__).resolve().parent
EPH=json.loads((HERE/'ephemeris.json').read_text())
def spline(key):
 z=np.array(EPH[key]);return CubicHermiteSpline(EPH['times_days'],z[:,:3],z[:,3:]*86400)
EARTH=spline('earth');MARS=spline('mars')
def body_state(body,days):return np.r_[body(days),body(days,1)/86400]
MU=132712440041.27942; AU=149597870.7; TU=np.sqrt(AU**3/MU);VU=AU/TU

E=body_state(EARTH,0);MU_M=42828.375214;RP=3389.5+250;RA=3389.5+10000
M0=2000.;ISP=320.;DRY=1000.;C3MAX=20.
def mars(days):return body_state(MARS,days)
def rhs(t,y):return np.r_[y[3:],-y[:3]/np.linalg.norm(y[:3])**3]
def prop(u,days,method='DOP853',rtol=2e-12,dense=False):return solve_ivp(rhs,(0,days*86400/TU),np.r_[E[:3]/AU,(E[3:]+u)/VU],rtol=rtol,atol=rtol*.01,method=method,dense_output=dense)
def residual(q):return prop(q[:3],q[3]*250).y[:3,-1]-mars(q[3]*250)[:3]/AU
def metrics(q):
 days=q[3]*250;end=prop(q[:3],days).y[:,-1];vinf=np.linalg.norm(end[3:]*VU-mars(days)[3:]);dv=(vinf**2+2*MU_M/RP)**.5-(MU_M*(2/RP-2/(RP+RA)))**.5
 return {'days':days,'c3':np.dot(q[:3],q[:3]),'arrival_vinf':vinf,'capture_dv':dv,'final_mass':M0*np.exp(-dv/(.00980665*ISP)),'propellant':M0*(1-np.exp(-dv/(.00980665*ISP)))}
def obj(q):return metrics(q)['capture_dv']
def ineq(q):return np.array([(C3MAX-np.dot(q[:3],q[:3]))/C3MAX,(metrics(q)['final_mass']-DRY)/M0])
seed=3*E[3:]/np.linalg.norm(E[3:]);records=[]
for days in [270,300,330]:
 s=root(lambda u:residual(np.r_[u,days/250]),seed,tol=1e-10)
 if not s.success or np.linalg.norm(s.fun)>1e-7:raise RuntimeError((days,s.message,s.fun))
 q=np.r_[s.x,days/250];m=metrics(q);m['q']=q.tolist();m['position_miss_km']=np.linalg.norm(residual(q))*AU;records.append(m);print('FIXED',m,flush=True);seed=s.x
q0=np.array(records[1]['q']);hist=[]
def cb(q):hist.append({**metrics(q),'miss_km':float(np.linalg.norm(residual(q))*AU),'q':q.tolist()})
s=minimize(obj,q0,method='SLSQP',bounds=[(-8,8)]*3+[(240/250,330/250)],constraints=[{'type':'eq','fun':residual},{'type':'ineq','fun':ineq}],callback=cb,options={'ftol':2e-10,'maxiter':100})
q=s.x;m=metrics(q);ind=prop(q[:3],q[3]*250,method='RK45',rtol=2e-13);m.update(q=q.tolist(),success=bool(s.success),message=s.message,miss_km=float(np.linalg.norm(ind.y[:3,-1]-mars(q[3]*250)[:3]/AU)*AU),iterations=s.nit)
print('OPT',m,flush=True)
assert s.success and m['miss_km']<1 and min(ineq(q))>-1e-7
sol=prop(q[:3],q[3]*250,rtol=2e-12,dense=True);tt=np.linspace(0,q[3]*250,601);xy=sol.sol(tt*86400/TU).T[:,:3];earth=np.array([EARTH(t)/AU for t in tt]);mp=np.array([mars(t)[:3]/AU for t in tt]);m['departure_parking_dv']=(m['c3']+2*398600.4355/(6378.137+200))**.5-(398600.4355/(6378.137+200))**.5
out={'epoch':'2028-11-20T00:00:00Z','model':'Sun point mass, DE440s Earth/Mars-barycenter ephemerides, patched-conic capture','constants':{'mu_sun':MU,'AU':AU,'mu_mars':MU_M,'rp_km':RP,'ra_km':RA,'m0_kg':M0,'dry_mass_kg':DRY,'Isp_s':ISP,'C3_limit':C3MAX},'fixed':records,'optimized':m,'history':hist,'times_days':tt.tolist(),'xyz_au':xy.tolist(),'earth_au':earth.tolist(),'mars_au':mp.tolist()}
(HERE/'result.json').write_text(json.dumps(out,indent=2))
