# %% Imports and physical units
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize, root
from pathlib import Path
import json
MU = 1.32712440018e11
AU = 149597870.7
TIME_UNIT = np.sqrt(AU**3 / MU)
VELOCITY_UNIT = AU / TIME_UNIT
DAYS = 350.
DURATION = DAYS * 86400 / TIME_UNIT
TARGET = 1.524 * np.array([np.cos(np.deg2rad(150)), np.sin(np.deg2rad(150))])
EARTH_V = np.array([0., 1.])
# %% State propagation: no costates and no independent interior states
def rhs(t, state):
    r, v = state[:2], state[2:]
    return np.r_[v, -r / np.linalg.norm(r)**3]

def coast(state, duration, method='DOP853', rtol=2e-10, dense=False):
    sol = solve_ivp(rhs, [0., duration], state, method=method,
                    rtol=rtol, atol=rtol*0.01, dense_output=dense)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol

def trajectory(q, fraction, method='DOP853', rtol=2e-10, dense=False):
    initial = np.r_[1., 0., EARTH_V + q[:2]]
    first = coast(initial, fraction*DURATION, method, rtol, dense)
    after = first.y[:, -1].copy()
    after[2:] += q[2:]
    second = coast(after, (1-fraction)*DURATION, method, rtol, dense)
    return first, second

def endpoint(q, fraction):
    return trajectory(q, fraction)[1].y[:2, -1] - TARGET

def cost(q):
    return np.linalg.norm(q[:2]) + np.linalg.norm(q[2:])

# %% Feasible reference: one departure impulse and a coast
baseline_root = root(lambda dv: coast(np.r_[1., 0., EARTH_V+dv], DURATION).y[:2,-1]-TARGET,
                     [0.37, 0.05], tol=1e-10)
assert baseline_root.success and np.linalg.norm(baseline_root.fun) < 1e-8
BASELINE = np.r_[baseline_root.x, 0., 0.]
print(f'One-burn baseline: {cost(BASELINE)*VELOCITY_UNIT:.6f} km/s')

# %% Direct single shooting: optimize four burn components, enforce two position constraints
def solve_case(fraction=0.35):
    # A nonzero maneuver seed avoids differentiating the norm at zero.
    q0 = BASELINE.copy()
    q0[2:] = [0.002, -0.001]
    repair = root(lambda dv: endpoint(np.r_[dv,q0[2:]], fraction), q0[:2], tol=1e-10)
    assert repair.success
    q0[:2] = repair.x
    result = minimize(cost, q0, method='SLSQP', bounds=[(-1.,1.)]*4,
                      constraints=[{'type':'eq','fun':lambda q: endpoint(q,fraction)}],
                      options={'ftol':1e-11,'maxiter':150})
    q = result.x
    first, second = trajectory(q,fraction,rtol=2e-12,dense=True)
    independent = trajectory(q,fraction,method='RK45',rtol=2e-12)[1]
    miss_km = np.linalg.norm(independent.y[:2,-1]-TARGET)*AU
    residual = np.linalg.norm(endpoint(q,fraction))
    assert result.success, result.message
    assert residual < 1e-8 and miss_km < 1.0
    print("SOLVED", fraction, result.message, cost(q)*VELOCITY_UNIT, "baseline",cost(BASELINE)*VELOCITY_UNIT, flush=True)
    assert cost(q) <= cost(BASELINE) + 1e-7
    assert np.max(np.abs(q)) < .999
    t1=np.linspace(0,fraction*DURATION,301);t2=np.linspace(0,(1-fraction)*DURATION,301)
    z1=first.sol(t1).T;z2=second.sol(t2).T
    e=lambda z:.5*np.sum(z[:,2:]**2,axis=1)-1/np.linalg.norm(z[:,:2],axis=1)
    energy_drift=max(np.ptp(e(z1)),np.ptp(e(z2)))
    assert energy_drift<1e-8
    return dict(fraction=fraction,burn_day=fraction*DAYS,q=q.tolist(),
        dv0=float(np.linalg.norm(q[:2])*VELOCITY_UNIT),dv1=float(np.linalg.norm(q[2:])*VELOCITY_UNIT),
        total=float(cost(q)*VELOCITY_UNIT),saving=float((cost(BASELINE)-cost(q))*VELOCITY_UNIT),
        miss_km=float(miss_km),residual=float(residual),energy_drift=float(energy_drift),
        iterations=int(result.nit),success=bool(result.success),xy1=z1[:,:2].tolist(),xy2=z2[:,:2].tolist())

# %% Solve three prescribed maneuver times and validate each returned solution
cases=[solve_case(f) for f in [0.2,0.35,0.5]]
for c in cases:
    print(f"Day {c['burn_day']:6.1f} | departure {c['dv0']:.4f} | DSM {c['dv1']:.4f} | total {c['total']:.4f} km/s | saving {c['saving']*1000:.2f} m/s | miss {c['miss_km']*1000:.2f} m")
baseline_path=coast(np.r_[1.,0.,EARTH_V+BASELINE[:2]],DURATION,rtol=2e-12,dense=True).sol(np.linspace(0,DURATION,601)).T
results=dict(days=DAYS,baseline_total=float(cost(BASELINE)*VELOCITY_UNIT),baseline_xy=baseline_path[:,:2].tolist(),cases=cases)
Path('single_shooting_results.json').write_text(json.dumps(results,allow_nan=False))
print('Validated local solutions; no claim of global optimality. Separate code renders the HTML demo.')
