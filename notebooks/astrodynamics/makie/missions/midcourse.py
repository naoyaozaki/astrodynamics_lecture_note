# %%
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from pathlib import Path
import json
MU = 398600.4354360959  # km^3/s^2
r_departure = 7000.0
r_target = 384400.0  # lunar-distance waypoint, km
injection_error_m_s = np.array([0.,1.,0.])
correction_hours = [6.,24.,48.,72.,96.]
dv_budget_m_s = 20.0
arrival_tolerance_km = 1.0
# %%
# Two-body Earth model. The target is a fixed waypoint at a fixed time.
# There is no lunar gravity, lunar ephemeris, capture, navigation or execution error.
a=(r_departure+r_target)/2
T=np.pi*np.sqrt(a**3/MU)
x0=np.array([r_departure,0.,0.,0.,np.sqrt(MU*(2/r_departure-1/a)),0.])
target=np.array([-r_target,0.,0.])
x_bad=x0.copy();x_bad[3:]+=injection_error_m_s/1000

def rhs(t,x):
    r=x[:3];return np.r_[x[3:6],-MU*r/np.linalg.norm(r)**3]
def augmented(t,y):
    x=y[:6];r=x[:3];rn=np.linalg.norm(r)
    A=np.zeros((6,6));A[:3,3:]=np.eye(3)
    A[3:,:3]=MU*(3*np.outer(r,r)/rn**5-np.eye(3)/rn**3)
    return np.r_[rhs(t,x),(A@y[6:].reshape(6,6)).ravel()]
def propagate(x,t0,t1,stm=False,tight=False):
    y=np.r_[x,np.eye(6).ravel()] if stm else x
    sol=solve_ivp(augmented if stm else rhs,(t0,t1),y,method='DOP853',
        rtol=2e-13 if tight else 2e-11,atol=1e-12 if tight else 1e-10,dense_output=True)
    if not sol.success: raise RuntimeError(sol.message)
    return sol
ref=propagate(x0,0,T,tight=True);bad=propagate(x_bad,0,T,tight=True)
print(f'Transfer time: {T/86400:.3f} days; uncorrected miss: {np.linalg.norm(bad.y[:3,-1]-target):.3f} km')
assert np.linalg.norm(ref.y[:3,-1]-target)<0.01
assert all(0<h*3600<T for h in correction_hours)
# %%
def correct_at(hour):
    tc=hour*3600;xc=bad.sol(tc);dv=np.zeros(3);history=[]
    for step in range(8):
        start=xc.copy();start[3:]+=dv
        sol=propagate(start,tc,T,stm=True)
        residual=target-sol.y[:3,-1]
        history.append(float(np.linalg.norm(residual)))
        if history[-1]<1e-4:break
        phi=sol.y[6:,-1].reshape(6,6)
        dv+=np.linalg.solve(phi[:3,3:],residual)
    start=xc.copy();start[3:]+=dv
    verified=propagate(start,tc,T,tight=True)
    error=float(np.linalg.norm(verified.y[:3,-1]-target))
    # Independent finite-difference check of the local STM at the corrected state.
    st=propagate(start,tc,T,stm=True);B=st.y[6:,-1].reshape(6,6)[:3,3:]
    eps=1e-6;fd=np.zeros((3,3))
    for j in range(3):
        plus=start.copy();minus=start.copy();plus[3+j]+=eps;minus[3+j]-=eps
        fd[:,j]=(propagate(plus,tc,T,tight=True).y[:3,-1]-propagate(minus,tc,T,tight=True).y[:3,-1])/(2*eps)
    rel=np.linalg.norm(fd-B)/np.linalg.norm(B)
    before=bad.sol(np.linspace(0,tc,160))[:3].T
    after=verified.sol(np.linspace(tc,T,200))[:3].T
    return dict(label=f'Correction at {hour:g} h',hour=hour,dv=float(np.linalg.norm(dv)*1000),
      error=error,first_error=history[1] if len(history)>1 else history[0],history=history,
      feasible=bool(error<=arrival_tolerance_km and np.linalg.norm(dv)*1000<=dv_budget_m_s),
      before=before.tolist(),after=after.tolist(),reference=ref.sol(np.linspace(0,T,400))[:3].T.tolist(),
      uncorrected=bad.sol(np.linspace(0,T,400))[:3].T.tolist(),target=target.tolist(),
      endpoint=verified.y[:3,-1].tolist(),bad_endpoint=bad.y[:3,-1].tolist(),budget=dv_budget_m_s,
      tolerance=arrival_tolerance_km,stm_fd_relative_error=float(rel))
midcourse_cases=[correct_at(h) for h in correction_hours]
display(pd.DataFrame([{k:c[k] for k in ['hour','dv','first_error','error','feasible']} for c in midcourse_cases]).round(6))
assert all(c['error']<arrival_tolerance_km for c in midcourse_cases)
assert max(c['stm_fd_relative_error'] for c in midcourse_cases)<2e-5
# %%
# Energy conservation on the unforced reference arc.
xx=ref.sol(np.linspace(0,T,400));energy=np.sum(xx[3:]**2,axis=0)/2-MU/np.linalg.norm(xx[:3],axis=0)
print('Reference relative energy drift:',np.ptp(energy)/abs(energy[0]))
assert np.ptp(energy)/abs(energy[0])<1e-8
results={'midcourse':midcourse_cases}
result_path=Path('midcourse_results.json');result_path.write_text(json.dumps(results,allow_nan=False))
print('Saved',result_path)
