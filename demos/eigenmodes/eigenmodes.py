# %% Setup: a circular chief orbit and a small in-plane relative displacement
import numpy as np
from scipy.linalg import expm, null_space
from scipy.integrate import solve_ivp
from pathlib import Path
import json
MU = 398600.4418  # km^3/s^2
RADIUS = 7000.0  # km, chief circular orbital radius
N = np.sqrt(MU / RADIUS**3)  # rad/s
PERIOD = 2*np.pi/N
LENGTH = 100.0  # m, initial radial offset
# Relative state z = [x/L, y/L, x_dot/(n L), y_dot/(n L)].
# x points radially outward; y points along the chief's motion.
# Independent variable tau = n*t; chief-centered rotating orbital frame.
A = np.array([[0.,0.,1.,0.], [0.,0.,0.,1.],
              [3.,0.,0.,2.], [0.,0.,-2.,0.]])
tau = np.linspace(0,6*np.pi,601)
# %% Eigenvalues and a physical oscillatory initial condition
values, vectors = np.linalg.eig(A)
print('Dimensionless eigenvalues:', np.round(values,8))
osc = np.argmax(values.imag)
v = vectors[:,osc] / vectors[0,osc]
assert np.linalg.norm(A@v-values[osc]*v) < 1e-12
print('Oscillatory eigenvector, first component = 1:', np.round(v,6))
bounded_initial = v.real
neutral = np.array([0.,1.,0.,0.])
generalized = np.array([-2/3,0.,0.,1.])
assert np.allclose(A@neutral,0.) and np.allclose(A@generalized,neutral)
print('Zero eigenvalue: algebraic multiplicity 2; eigenspace dimension',null_space(A).shape[1])
print(f'Orbit period: {PERIOD/60:.3f} min')
print(f'No-drift initial along-track velocity: {-2*N*LENGTH:.6f} m/s')
# %% Propagate and independently check the linear dynamics
cases=[]
for name,z0 in [('Oscillatory mode',bounded_initial),('Zero relative velocity',np.array([1.,0.,0.,0.]))]:
    z=np.array([expm(A*t)@z0 for t in tau])
    independent=solve_ivp(lambda t,z:A@z,[0,tau[-1]],z0,t_eval=tau,
                          method='DOP853',rtol=1e-11,atol=1e-13)
    discrepancy=np.max(np.abs(independent.y.T-z))
    assert independent.success and discrepancy<1e-8
    x0,y0,vx0,vy0=z0
    analytic_x=(4-3*np.cos(tau))*x0+np.sin(tau)*vx0+2*(1-np.cos(tau))*vy0
    analytic_y=6*(np.sin(tau)-tau)*x0+y0-2*(1-np.cos(tau))*vx0+(4*np.sin(tau)-3*tau)*vy0
    assert np.max(np.abs(z[:,:2]-np.c_[analytic_x,analytic_y]))<1e-9
    cases.append(dict(name=name,z0=z0.tolist(),x_m=(LENGTH*z[:,0]).tolist(),
                      y_m=(LENGTH*z[:,1]).tolist(),end_y_m=float(LENGTH*z[-1,1]),
                      check_error_m=float(LENGTH*discrepancy)))
    print(f"{name}: along-track offset after 3 orbits = {cases[-1]['end_y_m']:.3f} m")
assert np.max(np.abs(cases[0]['y_m'])) <= 2*LENGTH+1e-6
assert np.isclose(cases[1]['end_y_m'],-36*np.pi*LENGTH)
# %% Connect eigenvalues to the state transition matrix
step=.25*2*np.pi
Phi=expm(A*step)
assert np.linalg.norm(Phi@v-np.exp(values[osc]*step)*v)<1e-12
assert np.allclose(expm(A)@generalized,generalized+neutral)
print('STM eigenvector identity checked; zero-eigenvalue chain produces linear growth.')
print('This linear model is not asymptotically stable, and arbitrary small offsets need not remain bounded.')
results=dict(radius_km=RADIUS,n=N,period_seconds=PERIOD,length_m=LENGTH,
             orbits=(tau/(2*np.pi)).tolist(),eigenvalues=[[float(w.real),float(w.imag)] for w in values],
             eigenvector=[[float(w.real),float(w.imag)] for w in v],cases=cases,
             required_vy_mps=float(-2*N*LENGTH))
Path('eigenmode_results.json').write_text(json.dumps(results,allow_nan=False))
print('Exported numerical data. Separate CairoMakie/HTML code provides the visualization.')
