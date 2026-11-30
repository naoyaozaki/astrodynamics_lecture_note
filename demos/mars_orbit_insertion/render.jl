using CairoMakie, JSON3, Printf
D=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out);c=D.optimized
set_theme!(Theme(font="Helvetica",fontsize=19,figure_padding=22,Axis=(xgridcolor=(:black,.10),ygridcolor=(:black,.10),xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.04),yminorgridcolor=(:black,.04),xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4))))
f=Figure(size=(1120,420));a=Axis(f[1,1],xlabel="x, au",ylabel="y, au",aspect=DataAspect());b=Axis(f[1,2],ylabel="Onboard propellant, kg",xticks=([1,2,3,4],["270 d","300 d","330 d","Optimized"]))
xy=[Point2f(z[1],z[2]) for z in D.xyz_au];earth=[Point2f(z[1],z[2]) for z in D.earth_au];mars=[Point2f(z[1],z[2]) for z in D.mars_au]
lines!(a,earth,color=(:black,.35),linewidth=.8);lines!(a,mars,color=(:black,.35),linewidth=.8);lines!(a,xy,color="#409bd3",linewidth=2)
for k in [200,420];v=xy[k+2]-xy[k-2];scatter!(a,[xy[k]],marker=:utriangle,rotation=atan(v[2],v[1])-pi/2,color="#409bd3",markersize=10);end
scatter!(a,[Point2f(0,0)],color="#edb938",markersize=12);text!(a,.08,-.1,text="Sun",fontsize=16)
scatter!(a,[xy[1],xy[end]],color=:white,strokecolor="#303236",strokewidth=1.5,markersize=10)
text!(a,xy[1][1]-.08,xy[1][2]+.16,text="Earth departure\n2028 NOV 20",align=(:right,:bottom),fontsize=15)
text!(a,xy[end][1]-.15,xy[end][2]+.16,text="Mars arrival\n2029 SEP 17",align=(:right,:bottom),fontsize=15)
limits!(a,-1.8,1.65,-1.5,1.45)
vals=[Float64(x.propellant) for x in D.fixed];push!(vals,c.propellant);barplot!(b,1:4,vals,color=["#b6d8eb","#b6d8eb","#b6d8eb","#ee8965"]);hlines!(b,[1000],color=:gray,linestyle=:dash,linewidth=1.5)
text!(b,.65,1030,text="1000 kg available",fontsize=16)
for (i,v) in enumerate(vals);text!(b,i,v+12,text=@sprintf("%.1f",v),align=(:center,:bottom),fontsize=17);end
limits!(b,.4,4.6,0,1120)
Label(f[2,1:2],@sprintf("3-D propagation; ecliptic x–y projection  |  %.2f days  |  Capture ΔV %.3f km/s  |  C₃ %.2f km²/s²",c.days,c.capture_dv,c.c3),fontsize=18)
save(joinpath(out,"transfer.png"),f,px_per_unit=1.5);save(joinpath(out,"transfer.pdf"),f)
f=Figure(size=(1120,420));a=Axis(f[1,1],xlabel="x, 1000 km",ylabel="y, 1000 km",aspect=DataAspect());rp=Float64(D.constants.rp_km);ra=Float64(D.constants.ra_km);mu=Float64(D.constants.mu_mars);ah=mu/c.arrival_vinf^2;e=1+rp/ah;H=range(-1.1,0,length=300);hx=ah*(e.-cosh.(H))/1000;hy=ah*sqrt(e^2-1)*sinh.(H)/1000
lines!(a,hx,hy,color="#409bd3",linewidth=2);ab=(rp+ra)/2;eb=(ra-rp)/(ra+rp);E=range(0,2pi,length=401);lines!(a,ab*(cos.(E).-eb)/1000,ab*sqrt(1-eb^2)*sin.(E)/1000,color="#ee8965",linewidth=2);poly!(a,Circle(Point2f(0,0),3.3895),color="#c58a67");scatter!(a,[Point2f(rp/1000,0)],color=:white,strokecolor=:black,markersize=10);text!(a,7.5,5.5,text="Capture burn\n250 km altitude",fontsize=16,align=(:right,:bottom));lines!(a,[rp/1000,6.5],[0,5.0],color=:gray,linewidth=.7);text!(a,-11.5,4.5,text="Bound 250 × 10,000 km orbit",fontsize=17);limits!(a,-14,8,-10,8)
Label(f[1,2],@sprintf("Arrival excess speed\n%.3f km/s\n\nCapture burn\n%.3f km/s\n\nMass after capture\n%.1f kg\n\nDry-mass margin\n%.1f kg",c.arrival_vinf,c.capture_dv,c.final_mass,c.final_mass-1000),fontsize=23,halign=:left)
Label(f[2,1:2],"Mars-centered orbital plane · impulsive patched-conic insertion · hyperbola orientation is illustrative",fontsize=18)
save(joinpath(out,"capture.png"),f,px_per_unit=1.5);save(joinpath(out,"capture.pdf"),f)
