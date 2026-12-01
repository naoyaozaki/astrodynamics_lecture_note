# Earth–Mars transfer only

This independent teaching problem ends at Mars encounter; no Mars capture, parking orbit, propellant model, or Phobos segment is included. Launch is 2028 NOV 20, flight time 240–330 days, launch C3 at most 20 km²/s². Three departure excess-velocity components and flight time are optimized by direct single shooting with SciPy SLSQP, preserving the requested Colab teaching method (not standard MSJL/SNOPT).

The objective is Mars arrival excess speed. Three position constraints match the moving Mars-barycenter ephemeris. Archived DE440s Earth/Mars states are in Sun-centered ECLIPJ2000, km and km/s, sampled every six hours and interpolated with cubic Hermite splines. Cruise dynamics use solar point-mass gravity. The ephemeris window is tied to the specified launch date.

A four-iteration local solve converged to 301.6704 days, 9.2593 km²/s² C3 and 2.965899 km/s arrival excess speed. Independent RK45 propagation gives a 2.22 m miss (DOP853 was used in the solve). These verify the simplified numerical model, not flight accuracy or a global optimum. Fixed 270/300/330-day cases give 3.452218/2.967230/3.313348 km/s. There is no capture cost or mass calculation.

Run `python solve.py`, then `julia --project=. render.jl result.json figures`, then `python build_html.py`. The notebook is `15_earth_mars_transfer.ipynb`, executed top-to-bottom. Numerical functions and JSON export stay in the notebook; CairoMakie/HTML code remain separate. GNU screen sessions used: aizu-earth-transfer-only, aizu-transfer-figures, aizu-transfer-notebooks. Reconnect with `screen -r NAME`; detach with Ctrl-a d. Check completion logs before rerunning.
