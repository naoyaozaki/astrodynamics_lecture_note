using CairoMakie, JSON3, Printf
D=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out);m=D.optimized
set_theme!(Theme(font="Helvetica",fontsize=18,figure_padding=20,Axis=(aspect=DataAspect(),xgridcolor=(:black,.10),ygridcolor=(:black,.10),xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.04),yminorgridcolor=(:black,.04),xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4))))
x=reduce(hcat,[Float64.(v) for v in D.xyz_km])'/1000
inc=reduce(hcat,[Float64.(v) for v in D.incoming.xyz_km])'/1000
θ=range(0,2pi,length=361);rp=Float64(D.constants.phobos_radius_km)/1000
f=Figure(size=(1120,470));a=Axis(f[1,1],xlabel="x, 1000 km",ylabel="y, 1000 km");b=Axis(f[1,2],xlabel="x, 1000 km",ylabel="z, 1000 km")
for (ax,k) in [(a,2),(b,3)]
 lines!(ax,rp*cos.(θ),k==2 ? rp*sin.(θ) : zeros(length(θ)),color=(:black,.6),linewidth=.9)
 lines!(ax,inc[:,1],inc[:,k],color="#4d9b97",linewidth=2)
 j=180;v=inc[j+1,[1,k]]-inc[j-1,[1,k]];scatter!(ax,[Point2f(inc[j,1],inc[j,k])],marker=:utriangle,rotation=atan(v[2],v[1])-pi/2,markersize=10,color="#4d9b97")
 poly!(ax,Circle(Point2f(0,0),Float32(D.constants.mars_radius_km/1000)),color="#c58a67")
 for (lo,hi,col) in [(1,401,"#409bd3"),(402,802,"#ee8965")]
  lines!(ax,x[lo:hi,1],x[lo:hi,k],color=col,linewidth=1.7)
  j=lo+130;v=x[j+1,[1,k]]-x[j-1,[1,k]];scatter!(ax,[Point2f(x[j,1],x[j,k])],marker=:utriangle,rotation=atan(v[2],v[1])-pi/2,markersize=10,color=col)
 end
 for j in [1,402,802];scatter!(ax,[Point2f(x[j,1],x[j,k])],color=:white,strokecolor=:black,strokewidth=1.3,markersize=9);end
 limits!(ax,-145,24,-60,42)
end
text!(a,-133,25,text="MOI-2\n77.59 h",fontsize=17);lines!(a,[-130,x[402,1]],[20,x[402,2]],color=:gray,linewidth=.8)
text!(a,17,32,text="MOI-1: t = 0\nMOI-3: 159.77 h",align=(:right,:top),fontsize=16)
text!(b,-110,30,text="Plane change at high apoapsis",fontsize=16)
text!(a,-130,-50,text="Incoming hyperbola → MOI-1",fontsize=16,color="#357e79")
Label(f[2,1:2],"Mars-centered inertial frame · xy = ideal Phobos orbital plane · numbered events relative to MOI-1",fontsize=17)
Label(f[3,1:2],@sprintf("MOI-1 %.1f m/s   →   MOI-2 %.1f m/s   →   MOI-3 %.1f m/s   |   Total %.3f km/s",m.burns_kms[1]*1000,m.burns_kms[2]*1000,m.burns_kms[3]*1000,m.total_dv_kms),fontsize=20)
save(joinpath(out,"capture.png"),f,px_per_unit=1.5);save(joinpath(out,"capture.pdf"),f)
f=Figure(size=(1120,470));a=Axis(f[1,1],xlabel="Along-track offset, km",ylabel="Radial offset, km");b=Axis(f[1,2],xlabel="Time before arrival, min",ylabel="Distance to staging point, km",aspect=nothing)
r=reduce(hcat,[Float64.(v) for v in D.approach.relative_km])'
poly!(a,Circle(Point2f(0,0),11.1f0),color="#9c9389");text!(a,-55,70,text="Phobos",fontsize=16)
lines!(a,r[1:301,2],r[1:301,1],color="#ee8965",linewidth=2);scatter!(a,[Point2f(r[301,2],r[301,1])],color=:white,strokecolor=:black,strokewidth=1.3,markersize=11)
lines!(a,r[302:end,2],r[302:end,1],color="#409bd3",linewidth=3)
text!(a,-530,105,text="MOI-3: 100 km behind Phobos",fontsize=16);lines!(a,[-190,r[301,2]],[80,r[301,1]],color=:gray,linewidth=.8)
text!(a,-550,-65,text="↓ Mars direction",fontsize=16);limits!(a,-640,100,-100,140)
d=sqrt.(sum((r[1:301,:].-reshape(r[301,:],1,3)).^2,dims=2))[:]
lines!(b,Float64.(D.approach.minutes_to_arrival[1:301]),d,color="#ee8965",linewidth=2)
Label(f[2,1:2],"Phobos-centered rotating frame · radial axis points away from Mars · same angular rate after MOI-3",fontsize=17)
Label(f[3,1:2],@sprintf("Endpoint position error %.2f m   |   Velocity error %.5f m/s   |   Phobos gravity omitted",m.position_error_km*1000,m.velocity_error_mps),fontsize=20)
save(joinpath(out,"rendezvous.png"),f,px_per_unit=1.5);save(joinpath(out,"rendezvous.pdf"),f)
