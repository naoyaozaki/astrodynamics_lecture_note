"""MMX-inspired Mars capture to a Phobos rendezvous staging point.
Teaching Single Shooting formulation; not an operational MMX reconstruction.
"""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize
MU=42828.375214; RM=3389.5; RP=RM+500; AP=9376.; RA=40*RM
VINF=2.6; DECLINATION=np.deg2rad(20); STANDOFF=100.; ISP=325.; M0=2000.
L=AP; V=np.sqrt(MU/L); TU=L/V
# The x axis is the common apsidal line; xy is the idealized Phobos orbital plane.
e_hyp=1+RP*VINF**2/MU
inclination=np.arcsin(np.sin(DECLINATION)/np.sqrt(1-e_hyp**-2))
vin=np.sqrt(VINF**2+2*MU/RP)
v1=np.sqrt(MU*(2/RP-2/(RP+RA)))
v2in=np.sqrt(MU*(2/RA-2/(RP+RA)))
v2out=np.sqrt(MU*(2/RA-2/(AP+RA)))
v3in=np.sqrt(MU*(2/AP-2/(AP+RA)))
t1=np.pi*np.sqrt(((RP+RA)/2)**3/MU)
t2=np.pi*np.sqrt(((AP+RA)/2)**3/MU)
tangent=np.array([0.,np.cos(inclination),np.sin(inclination)])
lag=STANDOFF/AP
# Fix the target phase BEFORE optimization: baseline arrival misses by 8 degrees.
PHASE0=lag+np.deg2rad(8)-(t1+t2)/TU

def target(t):
    th=PHASE0+t-lag
    return np.array([np.cos(th),np.sin(th),0,-np.sin(th),np.cos(th),0])
def phobos(t):
    th=PHASE0+t
    return np.array([np.cos(th),np.sin(th),0,-np.sin(th),np.cos(th),0])
def rhs(t,y):return np.r_[y[3:],-y[:3]/np.linalg.norm(y[:3])**3]
def coast(x,t,method='DOP853',rtol=3e-11,dense=False):
    return solve_ivp(rhs,(0,t),x,method=method,rtol=rtol,atol=rtol*.01,dense_output=dense)
# q = post-MOI1 speed, MOI2 vector, MOI3 vector, two coast durations (scaled).
q0=np.r_[v1/V, (np.array([0,-v2out,0])+v2in*tangent)/V,
          np.array([0,V-v3in,0])/V,t1/TU,t2/TU]
def propagate(q,method='DOP853',rtol=3e-11,dense=False):
    x0=np.r_[[RP/L,0,0],q[0]*tangent]
    a=coast(x0,q[7],method,rtol,dense);x1=a.y[:,-1].copy();x1[3:]+=q[1:4]
    b=coast(x1,q[8],method,rtol,dense);xf=b.y[:,-1].copy();xf[3:]+=q[4:7]
    return a,b,xf
_cache={}
def evaluate(q):
    key=tuple(q)
    if key not in _cache:
        if len(_cache)>1000:_cache.clear()
        _cache[key]=propagate(q)
    return _cache[key]
def objective(q):return (abs(vin/V-q[0])+np.linalg.norm(q[1:4])+np.linalg.norm(q[4:7]))
def residual(q):return evaluate(q)[2]-target(q[7]+q[8])
def orbital_extrema(x):
    r=x[:3];v=x[3:];h=np.cross(r,v);ee=np.cross(v,h)-r/np.linalg.norm(r)
    ecc=np.linalg.norm(ee);p=h@h
    return p/(1+ecc),p/max(1-ecc,1e-9)
def inequalities(q):
    a,b,_=evaluate(q)
    peri1,apo1=orbital_extrema(a.y[:,0]);peri2,apo2=orbital_extrema(b.y[:,0])
    # Bound complete Kepler ellipses, not only sampled points.
    return np.array([peri1-RP/L,peri2-RP/L,(RA-0.)/L-apo1,RA/L-apo2])
def summarize(q):
    a,b,xf=propagate(q,method='RK45',rtol=2e-13)
    delta=xf-target(q[7]+q[8]);dv=np.array([abs(vin/V-q[0]),np.linalg.norm(q[1:4]),np.linalg.norm(q[4:7])])*V
    return dict(q=q.tolist(),burns_kms=dv.tolist(),total_dv_kms=float(sum(dv)),
      hours=float((q[7]+q[8])*TU/3600),coast_hours=(q[7:9]*TU/3600).tolist(),
      position_error_km=float(np.linalg.norm(delta[:3])*L),velocity_error_mps=float(np.linalg.norm(delta[3:])*V*1000),
      phobos_distance_km=float(np.linalg.norm(xf[:3]-phobos(q[7]+q[8])[:3])*L),
      rotating_relative_speed_mps=float(np.linalg.norm((xf[3:]-phobos(q[7]+q[8])[3:])-np.cross([0,0,1],xf[:3]-phobos(q[7]+q[8])[:3]))*V*1000),
      final_mass_kg=float(M0*np.exp(-sum(dv)/(.00980665*ISP))),
      minimum_radius_km=float(min(orbital_extrema(a.y[:,0])[0],orbital_extrema(b.y[:,0])[0])*L),
      maximum_radius_km=float(max(orbital_extrema(a.y[:,0])[1],orbital_extrema(b.y[:,0])[1])*L))
def solve():
    # Fixed teaching bounds around the paper's nominal bi-elliptic architecture.
    bounds=[(v1/V-.04,v1/V)]+[(-.6,.6)]*6+[(.85*t1/TU,1.05*t1/TU),(.85*t2/TU,1.05*t2/TU)]
    history=[]
    def callback(q):history.append(dict(dv_kms=float(objective(q)*V),residual=float(np.linalg.norm(residual(q)))))
    s=minimize(objective,q0,method='SLSQP',bounds=bounds,
        constraints=[dict(type='eq',fun=residual),dict(type='ineq',fun=inequalities)],
        callback=callback,options=dict(ftol=2e-10,maxiter=220,disp=True))
    m=summarize(s.x);m.update(success=bool(s.success),message=s.message,iterations=int(s.nit))
    print(json.dumps(m,indent=2),flush=True)
    assert s.success and m['position_error_km']<.1 and m['velocity_error_mps']<.01 and min(inequalities(s.x))>-1e-6
    a,b,xf=propagate(s.x,dense=True);tt1=np.linspace(0,s.x[7],401);tt2=np.linspace(0,s.x[8],401)
    times=np.r_[tt1,s.x[7]+tt2];states=np.vstack([a.sol(tt1).T,b.sol(tt2).T]);states[-1]=xf
    pp=np.array([phobos(t) for t in times]);relative=[]
    for t,x,p in zip(times,states,pp):
        th=PHASE0+t;rot=np.array([[np.cos(th),np.sin(th),0],[-np.sin(th),np.cos(th),0],[0,0,1]])
        relative.append((rot@(x[:3]-p[:3])*L).tolist())
    return dict(source='https://doi.org/10.51094/jxiv.770',model='Mars point mass; ideal circular Phobos; impulsive burns; Phobos gravity omitted',
      constants=dict(mu_mars=MU,mars_radius_km=RM,periapsis_km=RP,max_apoapsis_km=RA,phobos_radius_km=AP,vinf_kms=VINF,asymptote_declination_deg=20,inclination_deg=float(np.rad2deg(inclination)),standoff_km=STANDOFF,isp_s=ISP,m0_kg=M0,time_unit_s=TU,phase0_rad=PHASE0),
      baseline=summarize(q0),optimized=m,history=history,times_hours=(times*TU/3600).tolist(),
      xyz_km=(states[:,:3]*L).tolist(),phobos_km=(pp[:,:3]*L).tolist(),relative_km=relative,
      burn_indices=[0,401,801],burn_vectors_kms=[((s.x[0]-vin/V)*tangent*V).tolist(),(s.x[1:4]*V).tolist(),(s.x[4:7]*V).tolist()])

def add_incoming(result):
    ah=MU/VINF**2
    hmax=np.arccosh((60000/ah+1)/e_hyp)
    H=np.linspace(-hmax,0,301)
    t=np.sqrt(ah**3/MU)*(e_hyp*np.sinh(H)-H)
    xx=ah*(e_hyp-np.cosh(H))
    yy=ah*np.sqrt(e_hyp**2-1)*np.sinh(H)
    xyz=np.column_stack([xx,yy*np.cos(inclination),yy*np.sin(inclination)])
    result['incoming']=dict(times_hours=(t/3600).tolist(),xyz_km=xyz.tolist(),phobos_km=[(phobos(ti/TU)[:3]*L).tolist() for ti in t],vinf_kms=VINF)
    return result

def add_approach(result):
    q=np.array(result['optimized']['q']);a,b,xf=propagate(q,dense=True)
    tail=np.linspace(q[8]-600/TU,q[8],301);hold=np.linspace(0,2*np.pi,361)
    post=coast(xf,2*np.pi,dense=True)
    t=np.r_[q[7]+tail,q[7]+q[8]+hold]
    x=np.vstack([b.sol(tail).T,post.sol(hold).T]);relative=[]
    for ti,xi in zip(t,x):
        th=PHASE0+ti
        rot=np.array([[np.cos(th),np.sin(th),0],[-np.sin(th),np.cos(th),0],[0,0,1]])
        relative.append((rot@(xi[:3]-phobos(ti)[:3])*L).tolist())
    result['approach']=dict(minutes_to_arrival=((t-q[7]-q[8])*TU/60).tolist(),relative_km=relative,burn_index=300)
    distances=np.linalg.norm(np.array(relative)[301:],axis=1)
    result['optimized']['coorbit_distance_range_km']=[float(min(distances)),float(max(distances))]
    return add_incoming(result)

if __name__=='__main__':
    result=add_approach(solve());Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2))
