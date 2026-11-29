# Earth–Mars indirect shooting exercise

This replaces the local rendezvous exercise in Part 3 and notebook 08. The task is a heliocentric Mars **encounter**, not rendezvous or capture. Arrival position and flight time are fixed; arrival velocity is free. Circular coplanar Earth/Mars orbits are phased separately for each flight time; no calendar ephemeris is used.

## Implementation and scope

The Python solver integrates the state and adjoint equations and solves four boundary residuals with `scipy.optimize.root`. Unknowns are two initial velocity components and two initial companion-adjoint components. The primer starts in the unit departure-impulse direction and must vanish at arrival (free velocity). The primer sign is p = -lambda_v, a = -lambda_r relative to the preceding minimum-principle slides. During coast, p-dot = -a and a-dot = -G p, with G the gravity gradient.

This is the explicitly requested indirect method; it is not an MSJL/SNOPT direct optimization. The implementation solves departure-only candidates and diagnoses whether allowing deep-space maneuvers violates the primer condition. It does not solve an added-DSM optimization problem or certify a global optimum. All primer checks are sampled; a sampled pass is not a proof of a continuous bound.

## Reproduce

Run `python interplanetary.py` in this directory (NumPy/SciPy). Then `julia --project=. render.jl interplanetary_results.json figures` with Julia 1.12 and the included environment. Finally run `python build_html.py` for the offline HTML comparison. The browser uses CairoMakie-rendered figures and allows case switching and enlargement. No HTML payload or HTML generator is included in the notebook.

Long jobs use named GNU screen sessions with a log. Reconnect with `screen -r NAME`, detach with Ctrl-A D, and check for `EXPORTED interplanetary` in the renderer log. Restart a failed render only after checking no prior job remains active.

## Validation

Both notebook cases executed top-to-bottom in a fresh local Python kernel; hosted Colab execution is not claimed. Checks include root residual, independent RK45 state propagation, energy conservation, prograde motion, initial primer alignment and the free-final-velocity boundary condition. CairoMakie plots are visually checked; HTML case selection and enlargement are browser-tested.

| Flight time | Departure v-infinity (km/s) | Arrival v-infinity (km/s) | Peak sampled primer | Independent position miss (m) |
|---|---:|---:|---:|---:|
| 250 days | 5.495857 | 3.610 | 1.000000 | 0.848 |
| 350 days | 11.085223 | 8.894 | 1.062365 | 0.566 |

The 350-day maximum occurs at about day 109.4. Launch v-infinity is not the parking-orbit departure burn. The different cases are not two launches in one dated launch window.

Reference: [Prussing, Primer Vector Theory and Applications](https://prussing.ae.illinois.edu/ae508/lgp_chapter10.pdf).
