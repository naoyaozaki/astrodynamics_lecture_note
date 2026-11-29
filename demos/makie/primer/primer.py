# %%
import numpy as np
import pandas as pd
from scipy.optimize import root
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from pathlib import Path
import json
MU = 398600.4354360959  # km^3/s^2
chief_radius_km = 7000.0
separation_km = 1.0
flight_angle = 5.0  # n*T, radians; try 3.0, 4.0, 5.0 or 5.5
n = np.sqrt(MU/chief_radius_km**3)
velocity_unit_m_s = n*separation_km*1000
# State [x,y,dx/dtau,dy/dtau]; tau=n*t, distance unit=separation_km.
# LVLH: x radially outward, y along the chief's velocity; target is the chief.
A=np.array([[0,0,1,0],[0,0,0,1],[3,0,0,2],[0,0,-2,0.]])
B=np.vstack([np.zeros((2,2)),np.eye(2)])
x_initial=np.array([-1.,0.,0.,0.]); x_target=np.zeros(4)
# %%
def phi(tau):
    c,s=np.cos(tau),np.sin(tau)
    return np.array([[4-3*c,0,s,2*(1-c)],
                     [6*(s-tau),1,-2*(1-c),4*s-3*tau],
                     [3*s,0,c,2*s],[-6*(1-c),0,-2*s,4*c-3]])
T=flight_angle
E=np.column_stack([phi(T)@B,B])
q=x_target-phi(T)@x_initial
if np.linalg.cond(E)>1e8: raise ValueError('Choose a nonsingular flight time.')
two_burns=np.linalg.solve(E,q).reshape(2,2)
def adjoint_from_end_burns(end_burns):
    magnitudes=np.linalg.norm(end_burns,axis=1)
    if min(magnitudes)<1e-10: raise ValueError('This formulation requires nonzero endpoint burns.')
    return np.linalg.solve(E.T,(end_burns/magnitudes[:,None]).ravel())
def primer(tau,lam): return B.T@phi(T-tau).T@lam
def primer_rate(tau,lam): return -B.T@A.T@phi(T-tau).T@lam
lambda_two=adjoint_from_end_burns(two_burns)
grid=np.linspace(0,T,1001)
primer_two=np.array([np.linalg.norm(primer(t,lambda_two)) for t in grid])
peak=int(np.argmax(primer_two));guess_time=grid[peak]
print(f'Flight time: {T/n/60:.2f} min; two-burn ΔV: {np.linalg.norm(two_burns,axis=1).sum()*velocity_unit_m_s:.6f} m/s')
print(f'Two-burn max sampled |p|: {primer_two[peak]:.6f}')
# %%
# Unknowns: 2 components of an interior burn and its time.
# End burns are recomputed to satisfy all four endpoint constraints exactly.
def indirect_conditions(z,details=False):
    mid=z[:2];tm=z[2]
    if np.linalg.norm(mid)<1e-12: return np.ones(3)*1e3
    ends=np.linalg.solve(E,q-phi(T-tm)@B@mid).reshape(2,2)
    lam=adjoint_from_end_burns(ends)
    residual=np.r_[primer(tm,lam)-mid/np.linalg.norm(mid),primer_rate(tm,lam)@mid]
    return (residual,ends,lam) if details else residual
if primer_two[peak]<=1+1e-6:
    raise ValueError('No interior-burn violation detected. Use n*T = 3, 4, 5 or 5.5 for the three-burn exercise.')
direction=primer(guess_time,lambda_two);direction/=np.linalg.norm(direction)
seed=np.r_[.2*np.linalg.norm(two_burns)*direction,guess_time]
solution=root(indirect_conditions,seed,tol=1e-10)
residual,ends,lambda_three=indirect_conditions(solution.x,True)
mid=solution.x[:2];tm=float(solution.x[2])
if not solution.success or np.linalg.norm(residual)>1e-7 or not 0<tm<T:
    raise RuntimeError('Indirect solve failed; do not interpret this result as optimal.')
three_burns=np.vstack([ends[0],mid,ends[1]])
three_times=np.array([0.,tm,T]);two_times=np.array([0.,T])
J2=float(np.linalg.norm(two_burns,axis=1).sum());J3=float(np.linalg.norm(three_burns,axis=1).sum())
print(f'Interior burn: {tm/n/60:.3f} min; three-burn ΔV: {J3*velocity_unit_m_s:.6f} m/s; saving {(1-J3/J2)*100:.2f}%')
display(pd.DataFrame({'time_min':three_times/n/60,'radial_dv_m_s':three_burns[:,0]*velocity_unit_m_s,
                     'along_track_dv_m_s':three_burns[:,1]*velocity_unit_m_s,
                     'magnitude_m_s':np.linalg.norm(three_burns,axis=1)*velocity_unit_m_s}))
# %%
# Independent checks: matrix exponential, ODE propagation, primer directions,
# and a conservative continuous-time bound plus a dual lower bound.
assert np.allclose(phi(T),expm(A*T),atol=1e-11)
def propagate_burns(times,burns,numerical=False):
    state=x_initial.copy();legs=[]
    for j,(time,burn) in enumerate(zip(times,burns)):
        state=state+B@burn
        if j==len(times)-1: break
        dt=times[j+1]-time;sample=np.linspace(0,dt,151)
        if numerical:
            sol=solve_ivp(lambda t,x:A@x,(0,dt),state,method='DOP853',rtol=1e-12,atol=1e-13,dense_output=True)
            assert sol.success
            states=sol.sol(sample).T
        else:states=np.array([phi(t)@state for t in sample])
        legs.append((states[:,:2]*separation_km).tolist());state=states[-1]
    return state,legs
end2,legs2=propagate_burns(two_times,two_burns)
end3,legs3=propagate_burns(three_times,three_burns)
verified,_=propagate_burns(three_times,three_burns,True)
assert np.linalg.norm(verified-x_target)<1e-9
assert J3<J2 and np.linalg.norm(end3-x_target)<1e-10
assert max(np.linalg.norm(primer(t,lambda_three)-u/np.linalg.norm(u)) for t,u in zip(three_times,three_burns))<1e-7
# For s=T-tau: p_x=a*sin(s)+b*cos(s)+c;
# p_y=d*sin(s)+e*cos(s)+f*s+g. These coefficients bound |dp/dtau|.
lx,ly,lvx,lvy=lambda_three
a,b=lx-2*lvy,2*ly+lvx
d,e,f=4*ly+2*lvx,-2*lx+4*lvy,-3*ly
L=np.hypot(abs(a)+abs(b),abs(d)+abs(e)+abs(f))
fine=np.linspace(0,T,20001)
max_sample=max(np.linalg.norm(primer(t,lambda_three)) for t in fine)
upper=max_sample+L*(T/(len(fine)-1))/2+1e-12
# Rescale lambda to obtain a dual-feasible lower bound for the linear problem.
lower=float(lambda_three@q/max(1.,upper));relative_gap=(J3-lower)/J3
assert relative_gap<1e-3
print('Indirect residual:',np.linalg.norm(residual))
print('Verified linear endpoint norm:',np.linalg.norm(verified-x_target))
print(f'Continuous primer upper bound: {upper:.7f}; linear-model relative optimality gap bound: {relative_gap:.3g}')
# %%
# Model-validity check only: execute the same burns in nonlinear two-body dynamics.
# It is not a nonlinear reoptimization, and its endpoint need not be exactly zero.
def nonlinear_check(times,burns):
    r=np.array([chief_radius_km-separation_km,0.])
    v=np.array([0.,n*(chief_radius_km-separation_km)])
    state=np.r_[r,v]
    def gravity(t,s):return np.r_[s[2:],-MU*s[:2]/np.linalg.norm(s[:2])**3]
    for j,(tau,burn) in enumerate(zip(times,burns)):
        c,s=np.cos(tau),np.sin(tau);Q=np.array([[c,-s],[s,c]])
        state[2:]+=Q@(burn*n*separation_km)
        if j<len(times)-1:
            sol=solve_ivp(gravity,(tau/n,times[j+1]/n),state,method='DOP853',rtol=2e-13,atol=1e-12)
            assert sol.success;state=sol.y[:,-1]
    c,s=np.cos(T),np.sin(T);Q=np.array([[c,-s],[s,c]])
    chief_r=chief_radius_km*np.array([c,s]);chief_v=n*chief_radius_km*np.array([-s,c])
    dr=Q.T@(state[:2]-chief_r);dv=Q.T@(state[2:]-chief_v)-n*np.array([-dr[1],dr[0]])
    return float(np.linalg.norm(dr)*1000),float(np.linalg.norm(dv)*1000)
nonlinear_position_m,nonlinear_velocity_m_s=nonlinear_check(three_times,three_burns)
print(f'Nonlinear model check: miss {nonlinear_position_m:.4f} m, relative speed {nonlinear_velocity_m_s:.6f} m/s')
# %%
primer_cases=[]
for label,times,burns,lam,legs,J in [('Two endpoint burns',two_times,two_burns,lambda_two,legs2,J2),
                                 ('Three burns: indirect solution',three_times,three_burns,lambda_three,legs3,J3)]:
    primer_cases.append(dict(label=label,legs=legs,times_min=(times/n/60).tolist(),burns_m_s=(burns*velocity_unit_m_s).tolist(),
       time_min=(grid/n/60).tolist(),primer=[float(np.linalg.norm(primer(t,lam))) for t in grid],
       dv=J*velocity_unit_m_s,chief_radius=chief_radius_km,separation=separation_km,
       linear_endpoint_norm=float(np.linalg.norm(propagate_burns(times,burns,True)[0])),
       nonlinear_miss_m=nonlinear_check(times,burns)[0]))
results={'primer':primer_cases}
result_path=Path('primer_results.json');result_path.write_text(json.dumps(results,allow_nan=False))
print('Saved',result_path)
