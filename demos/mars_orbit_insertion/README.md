# Mars orbiter: direct Single Shooting

The closing Part 3 example extends the introductory four-burn-component model to a dated, 3-D Mars-orbit-insertion problem. Its implementation remains direct Single Shooting with SciPy SLSQP for the explicitly requested Colab teaching workflow; it is not standard MSJL/SNOPT optimization.

## Requirements

Launch: 2028 NOV 20 00:00 UTC. Flight time: 240–330 days. Launch-system C3 limit: 20 km²/s². Mass after Earth injection: 2000 kg. Dry mass: 1000 kg. Isp: 320 s. Target Mars orbit: 250 × 10,000 km altitude above a 3389.5 km reference radius. Capture orientation and periapsis are assumed targetable.

Decision variables are three departure excess-velocity components and flight time. Three equality constraints match Mars's position at arrival. The objective minimizes impulsive Mars-capture ΔV, equivalent to propellant for fixed Isp and initial mass. C3 and remaining-mass constraints are independently reevaluated. Earth injection is a launch-system cost, not part of the onboard 1000 kg propellant budget. The computed 200 km Earth-parking-orbit injection burn is reported separately in `result.json`.

## Evidence and results

`ephemeris.json` contains Earth and Mars-barycenter states sampled every six hours from NASA/JPL [DE440s](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp), in Sun-centered ECLIPJ2000, km and km/s. Cubic Hermite interpolation uses those positions and velocities; the data are specific to the archived epoch/window. Sun-centered propagation uses only solar point-mass gravity. Planetary capture uses patched conics.

The local solution: 301.6704 days; C3 9.2593 km²/s²; arrival excess 2.9659 km/s; capture ΔV 1.38434 km/s; propellant 713.388 kg; final mass 1286.612 kg. Independent RK45 repropagation gives about 2.1 m miss in this model. DOP853 propagation is used in the solve. Neither this error nor solver success proves navigation accuracy or a global optimum. The fixed 270/300/330-day references use 818.8/713.7/788.5 kg.

The initial feasibility trial with only 600 kg onboard propellant did not converge to a feasible solution. The final educational spacecraft specification uses a 1000 kg onboard allowance (1000 kg dry mass) and is stated before the solve; no failed trial is presented as a solution.

## Reproduce

Run `python solve.py` (NumPy/SciPy). It prints fixed-time cases and the returned optimized point, checks success, independently repropagates, and saves `result.json` with iteration history.

Run `julia --project=. render.jl result.json figures`, then `python build_html.py`. CairoMakie figures are standalone; the notebook contains computation/JSON export only. The capture plot is an illustrative orientation of the calculated incoming hyperbola and target ellipse, not a resolved B-plane approach.

The Colab notebook is `13_mars_orbit_insertion.ipynb` in the programming repository. It includes the visible functions and constraints rather than hiding the computation in downloaded executable code. The notebook was executed top-to-bottom locally with the same archived ephemeris; Colab uses its default Python CPU runtime.

Long jobs run in GNU screen (`mars-shooting-final`, `mars-cairo-final`, `mars-notebook`). Reconnect using `screen -r NAME`, detach using Ctrl-a d; inspect the corresponding preserved log for completion before restarting.
