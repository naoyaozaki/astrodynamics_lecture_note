# %%
import numpy as np
import pandas as pd
from pathlib import Path
import json
MU = 398600.4354360959  # km^3/s^2
R_EARTH = 6378.0  # km
r_leo = 7000.0  # radius, not altitude, km
r_geo = 42164.0  # circular equatorial target radius, km
inclination_deg = 28.5
initial_mass_kg = 2000.0
isp_s = 320.0
# %%
a = (r_leo + r_geo) / 2
v_leo, v_geo = np.sqrt(MU / np.array([r_leo, r_geo]))
v_peri, v_apo = np.sqrt(MU * (2 / np.array([r_leo, r_geo]) - 1 / a))
inc = np.deg2rad(inclination_deg)
def combined_burn(v_before, v_after, angle):
    return np.sqrt((v_after-v_before)**2 + 4*v_before*v_after*np.sin(angle/2)**2)
base = (v_peri-v_leo)+(v_geo-v_apo)
strategies = [
    ('A: plane change in LEO', 2*v_leo*np.sin(inc/2), base),
    ('B: separate change at apogee', 2*v_apo*np.sin(inc/2), base),
    ('C: combined GEO insertion', 0., (v_peri-v_leo)+combined_burn(v_apo,v_geo,inc)),
]
rows = []
for name, plane, other in strategies:
    dv = plane+other
    rows.append(dict(strategy=name, total_dv_km_s=dv,
                     remaining_mass_kg=initial_mass_kg*np.exp(-dv*1000/(9.80665*isp_s))))
comparison = pd.DataFrame(rows)
display(comparison.round(3))
print('Transfer duration:', round(np.pi*np.sqrt(a**3/MU)/3600,3), 'h')
# %%
# Extension: distribute the plane change between the two transfer burns.
split_deg = np.linspace(0, inclination_deg, 401)
split_cost = np.array([combined_burn(v_leo,v_peri,np.deg2rad(s)) +
                      combined_burn(v_apo,v_geo,inc-np.deg2rad(s)) for s in split_deg])
best = int(np.argmin(split_cost))
print(f'Grid minimum: first burn changes {split_deg[best]:.3f} deg; total ΔV {split_cost[best]:.6f} km/s')
assert np.isclose(combined_burn(v_leo,v_peri,0),v_peri-v_leo)
assert split_cost[best] <= comparison.total_dv_km_s.min()+1e-10
# %%
# Geometry: Earth-equatorial inertial x-y and x-z projections.
# The line of nodes is the x axis; departure is at +x. No calendar epoch.
e = (r_geo-r_leo)/(r_geo+r_leo)
f = np.linspace(0,np.pi,241); radius=a*(1-e*e)/(1+e*np.cos(f))
geo_cases=[]
for k,(name,_,_) in enumerate(strategies):
    tilt = 0 if k==0 else inc
    xyz=np.column_stack([radius*np.cos(f),radius*np.sin(f)*np.cos(tilt),radius*np.sin(f)*np.sin(tilt)])
    geo_cases.append(dict(label=name,xyz=xyz.tolist(),dv=float(comparison.iloc[k].total_dv_km_s),
      mass=float(comparison.iloc[k].remaining_mass_kg),r1=r_leo,r2=r_geo,inc=inclination_deg,
      split=split_deg.tolist(),cost=split_cost.tolist(),best_split=float(split_deg[best])))
results={'geo':geo_cases}
result_path=Path('geo_results.json'); result_path.write_text(json.dumps(results,allow_nan=False))
print('Saved',result_path)
