# %%
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from pathlib import Path
import json
MU_SUN = 1.32712440018e11  # km^3/s^2
AU = 149597870.7  # km
TIME_UNIT = np.sqrt(AU**3 / MU_SUN)  # seconds
VELOCITY_UNIT = AU / TIME_UNIT  # km/s
# Sun-centered inertial ideal ecliptic plane; circular Earth and Mars.
# No epoch is assigned. Mars phase is selected to reach the specified endpoint.
MARS_RADIUS = 1.524  # au
ARRIVAL_ANGLE = np.deg2rad(150.)
TARGET = MARS_RADIUS * np.array([np.cos(ARRIVAL_ANGLE), np.sin(ARRIVAL_ANGLE)])
# Departure impulse is measured relative to Earth's heliocentric velocity.
# Its magnitude equals v-infinity, NOT the burn from an Earth parking orbit.
EARTH_VELOCITY = np.array([0., 1.])
# %%
def dynamics(t, z):
    """State [r,v] and sign-chosen adjoint [a,p], with p in burn direction."""
    r, v, a, p = z[:2], z[2:4], z[4:6], z[6:8]
    radius = np.linalg.norm(r)
    G = 3*np.outer(r, r)/radius**5 - np.eye(2)/radius**3
    return np.r_[v, -r/radius**3, -G@p, -a]

def initial_state(q):
    # Four unknowns: two departure-velocity and two adjoint-a components.
    dv = q[:2] - EARTH_VELOCITY
    return np.r_[1., 0., q[:2], q[2:], dv/np.linalg.norm(dv)]

def propagate(q, duration, **kwargs):
    result = solve_ivp(dynamics, [0, duration], initial_state(q),
                       method='DOP853', rtol=2e-12, atol=2e-14, **kwargs)
    if not result.success:
        raise RuntimeError(result.message)
    return result

def shooting_residual(q, duration):
    final = propagate(q, duration).y[:, -1]
    # Fixed arrival position (2 equations); free arrival velocity => p(tf)=0 (2).
    return np.r_[final[:2] - TARGET, final[6:8]]
# %%
def solve_transfer(days=250., initial_guess=None):
    duration = days*86400 / TIME_UNIT
    if initial_guess is None:
        initial_guess = [0.17, 1.08, 0.84, 0.58] if days < 300 else [0.37, 1.05, 0.62, 0.65]
    history = []
    def equations(q):
        residual = shooting_residual(q, duration)
        history.append(float(np.linalg.norm(residual)))
        return residual
    solution = root(equations, initial_guess, method='hybr', options={'xtol': 1e-9})
    residual_norm = np.linalg.norm(shooting_residual(solution.x, duration))
    if not solution.success or residual_norm > 1e-8:
        raise RuntimeError(f'Shooting did not converge: {solution.message}; residual={residual_norm}')
    time = np.linspace(0, duration, 2001)
    trajectory = propagate(solution.x, duration, t_eval=time)
    state = trajectory.y[:4].T
    primer = trajectory.y[6:8].T
    magnitude = np.linalg.norm(primer, axis=1)
    # Independent state-only integration with another integrator.
    def state_rhs(t, z):
        return np.r_[z[2:], -z[:2]/np.linalg.norm(z[:2])**3]
    independent = solve_ivp(state_rhs, [0, duration], initial_state(solution.x)[:4],
                            method='RK45', rtol=2e-12, atol=2e-14)
    miss_km = np.linalg.norm(independent.y[:2, -1] - TARGET)*AU
    energy = .5*np.sum(state[:,2:]**2, axis=1) - 1/np.linalg.norm(state[:,:2], axis=1)
    earth = np.c_[np.cos(time), np.sin(time)]
    mars_rate = MARS_RADIUS**-1.5
    phase = ARRIVAL_ANGLE - mars_rate*duration
    mars = MARS_RADIUS*np.c_[np.cos(phase + mars_rate*time), np.sin(phase + mars_rate*time)]
    dv = solution.x[:2] - EARTH_VELOCITY
    arrival_vinf = np.linalg.norm(state[-1,2:] - MARS_RADIUS**-.5*np.array([-np.sin(ARRIVAL_ANGLE),np.cos(ARRIVAL_ANGLE)]))*VELOCITY_UNIT
    assert miss_km < .1
    assert np.max(np.abs(energy-energy[0])) < 1e-9
    assert np.all(state[:,0]*state[:,3]-state[:,1]*state[:,2] > 0)
    assert np.linalg.norm(primer[0]-dv/np.linalg.norm(dv)) < 1e-10
    assert np.linalg.norm(primer[-1]) < 1e-8
    return dict(days=days, q=solution.x.tolist(), xy=state[:,:2].tolist(),
                earth=earth.tolist(), mars=mars.tolist(), time_days=(time*TIME_UNIT/86400).tolist(),
                primer=magnitude.tolist(), departure_vinf=float(np.linalg.norm(dv)*VELOCITY_UNIT),
                arrival_vinf=float(arrival_vinf), residual=float(residual_norm), miss_km=float(miss_km),
                energy_drift=float(np.max(np.abs(energy-energy[0]))),
                peak=float(magnitude.max()), peak_day=float(time[np.argmax(magnitude)]*TIME_UNIT/86400),
                evaluations=len(history), history=history,
                diagnosis='No sampled violation; not a global-optimality certificate.' if magnitude.max() <= 1.00001 else 'Primer exceeds one: departure-only candidate fails a necessary condition.')
# %%
cases = [solve_transfer(250.), solve_transfer(350.)]
for c in cases:
    print(f"{c['days']:.0f} days | departure v∞ {c['departure_vinf']:.3f} km/s | arrival v∞ {c['arrival_vinf']:.3f} km/s")
    print(f"  peak |p| {c['peak']:.6f}; independent miss {c['miss_km']:.6f} km; shooting residual {c['residual']:.2e}")
    print(' ', c['diagnosis'])
Path('interplanetary_results.json').write_text(json.dumps({'cases': cases}, allow_nan=False))
print('Saved numerical results. The separate renderer produces CairoMakie figures and an HTML demo.')
