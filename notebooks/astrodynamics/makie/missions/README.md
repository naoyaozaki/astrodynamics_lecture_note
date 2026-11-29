# Mission-design exercises — option B

**Current lecture:** Part 3 now closes with [primer-vector rendezvous](../primer/README.md), notebook 08. The orbit-tour exercise below is retained as an optional example; Parts 1 and 2 still use notebooks 05 and 06.

Three self-contained English notebooks extend the original Hohmann, STM and DP examples. Each asks students to predict, calculate, inspect a trajectory and justify a design choice. The basic tasks fit the existing 8 / 12 / 10 minute closing slots; extensions are optional.

| Part | Notebook | Prepared controls | Decision |
|---|---|---|---|
| 1 | 05_geo_insertion | Three plane-change strategies | Select the lowest-ΔV GEO insertion |
| 2 | 06_midcourse_correction | Five correction times | Select the latest tested feasible correction opportunity |
| 3 | 07_orbit_tour | All 24 visit orders | Compare a prediction and a greedy route with the DP optimum |

## Models and assumptions

- **GEO insertion:** 7000 km inclined circular departure, 42164 km circular equatorial destination, inclination 28.5 degrees, initial mass 2000 kg, Isp 320 s. A changes plane in LEO before transfer injection; B changes plane separately at transfer apogee before circularization; C combines the apogee plane change and circularization. An optional 401-point grid splits the plane change between the two burns. This is an analytical comparison and sampled search, not an MSJL/SNOPT optimization run. The Earth-equatorial frame is deliberate because the design variable is equatorial inclination.
- **Midcourse correction:** ideal Earth two-body transfer from 7000 km to 384400 km, +1 m/s tangential injection error, fixed target and nominal arrival time. No Moon ephemeris, lunar gravity or capture is modeled. The STM maps a change in the burn velocity to the endpoint position; iterations refine one planned burn. Independently propagated position must be within 1 km and the complete planned burn within 20 m/s. Compare 6, 24, 48, 72 and 96 h; the latest accepted sample is not a continuous latest-time solution.
- **Orbit tour:** S = 10000 km, A = 7000 km, B = 15000 km, C = 26000 km, D = 36000 km, G = 42164 km. Visit A–D once and finish at G. Each edge includes both Hohmann impulses; the spacecraft circularizes at every orbit visit. DP state includes the current orbit and remaining visits. The result is checked against every permutation. Phasing, waiting, service time and actual satellite rendezvous are excluded. Flight time is reported but not optimized. This finite-state DP is not a continuous trajectory optimizer or DDP implementation.

All lengths are orbital radii, not altitudes. The ideal trajectories have no calendar epoch. Plot coordinates have equal spatial scaling, units, a central Earth, maneuver markers and direction arrows. Helvetica follows the lecture design.

## Default results for the instructor

| Exercise | Result |
|---|---|
| GEO A / B / C | Total ΔV = 7.486 / 4.578 / 4.148 km/s; remaining mass = 184.1 / 464.9 / 533.4 kg |
| GEO optional split | Sampled minimum near 2.28 degrees at departure; total ΔV = 4.121 km/s |
| Lunar-distance transfer | Nominal time 4.986 days; uncorrected miss about 4248.8 km |
| Corrections at 6 / 24 / 48 / 72 / 96 h | 4.550 / 8.427 / 13.917 / 23.196 / 49.136 m/s; all verified misses below 1 km |
| Latest tested accepted correction | 48 h; 13.917 m/s; verified miss about 8e-6 km |
| Tour optimum | S → A → B → C → D → G; 5.584633 km/s; 24.9586 h |
| Greedy route | S → B → C → D → A → G; 10.365621 km/s |

The tour's minimum-ΔV route is not its minimum-time route. Doubling the injection error makes 24 h the latest accepted candidate. With zero initial inclination, the three GEO strategies coincide. Changing B's radius to 18000 km makes the greedy route agree with DP; this is a useful extension showing that greedy failure is not universal.

## Running and rebuilding

The notebooks include computed outputs, prepared CairoMakie images, and compressed self-contained WGLMakie HTML. The basic task needs only Python/CPU and no Julia installation. The prepared viewer is displayed only when results match the bundled default cases; changed results must be re-exported. HTML sliders replay calculated cases, not an in-browser solver.

To regenerate locally, install NumPy, SciPy and pandas, then use Julia 1.12.6 and the pinned project:

```sh
python compute.py
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. render.jl results.json output
```

For a long workstation job, launch the renderer inside a named GNU screen session and save a log. Check `screen -ls` first to avoid a duplicate. Reconnect with `screen -r NAME`; detach with Ctrl-A then D; inspect the log for `EXPORTED geo`, `EXPORTED midcourse`, and `EXPORTED tour`. After a failed run, fix the error and rerun the same commands to regenerate the outputs.

## Validation

All 20 default code cells in notebooks 05–07 were executed in fresh local Python kernels. Numerical checks include reference energy conservation, analytical apogee agreement, STM versus central finite differences, tighter state-only endpoint verification, zero-inclination behavior and DP versus exhaustive enumeration. The +2 m/s error and changed-tour-radius extensions were also run.

The Julia renderer, PNG/PDF and offline HTML sliders were checked locally. Hosted Google Colab installation and iframe display have not been executed. If an iframe is blocked, download the prepared HTML; optional `RUN_MAKIE_EXPORT = True` installs Julia to render changed results. First setup can take several minutes and is outside the timed exercise.

References: [SciPy integration](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html), [WGLMakie export](https://docs.makie.org/stable/explanations/backends/wglmakie).
