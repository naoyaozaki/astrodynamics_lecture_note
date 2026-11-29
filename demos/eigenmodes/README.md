# Eigenvalues, eigenvectors, and local orbital stability

Part 2, notebook 12: a 7000 km circular chief orbit, planar unforced Hill–Clohessy–Wiltshire (HCW) relative motion. The origin is the chief; x is radially outward and y along its motion. Earth lies outside the relative-motion plot toward negative x. The same constant matrix represents small relative states in this rotating frame, not a frozen inertial Jacobian for an arbitrary orbit.

State scaling: z = [x/L, y/L, x_dot/(nL), y_dot/(nL)], independent variable tau = nt. L = 100 m by default and n = sqrt(mu/r^3). Eigenvalues are dimensionless per tau; physical rates are multiplied by n. Eigenvectors mix positions and scaled velocities and must not be interpreted as unscaled physical direction vectors.

## Learning task

Compute the spectrum {0,0,+i,−i}; identify a normalized oscillatory eigenvector [1,2i,i,−2]. Its real part yields the bounded relative ellipse x=L cos(tau), y=−2L sin(tau). Compare with z0=[1,0,0,0], which produces a secular along-track drift. Change L to 200 m and predict the velocity and drift before running again.

The zero eigenvalue has algebraic multiplicity two but a one-dimensional eigenspace. The notebook checks A g = v0 and A v0 = 0, hence exp(A tau)g = g + tau v0. Imaginary-axis eigenvalues alone do not prove boundedness. The full linear equilibrium is not Lyapunov stable under arbitrary perturbations; selected oscillatory modes are bounded and are not asymptotically decaying. No global nonlinear stability conclusion is claimed.

## Verified results and scope

At L=100 m, the chief period is 97.142 min and the no-drift initial relative along-track velocity is −0.215602 m/s. With zero initial relative velocity, the along-track displacement after three orbits is −11309.734 m; with the eigenmode initial state it returns to zero, up to roundoff.

The notebook was executed top-to-bottom in a fresh local Python kernel. Checks include eigenvector residuals, the zero eigenspace dimension, matrix-exponential identities, numerical DOP853 integration against expm (scaled-state error <1e-8), and analytic HCW positions (scaled error <1e-9). These are independent numerical checks of the same linear model, not validation against nonlinear two-body motion or long-term formation safety. Hosted Colab execution is not claimed.

## Reproduce

Run `python eigenmodes.py` (NumPy/SciPy), then `julia --project=. render.jl eigenmode_results.json figures` with Julia 1.12.6 and the pinned environment, then `python build_html.py`. The separate HTML viewer packages the CairoMakie figure and supports enlargement. The notebook exports JSON only and contains no HTML demo code.

Use a named GNU screen session and a log for longer builds. Reconnect with `screen -r NAME`, detach with Ctrl-A D, and check for `EXPORTED eigenmodes`. Check existing jobs before restarting a failed command.

Background derivation: [Clohessy–Wiltshire relative motion](https://devendra-ghate.github.io/courses/sfm/sfm-slides/cw-equations.html). The spectrum, modal states, numerical comparisons, and diagrams here were calculated directly from the stated matrix.
