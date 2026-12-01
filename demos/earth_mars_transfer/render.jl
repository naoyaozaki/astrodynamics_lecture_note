using CairoMakie, JSON3, Printf
D=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out);c=D.optimized
set_theme!(Theme(font="Helvetica",fontsize=19,figure_padding=22,Axis=(xgridcolor=(:black,.10),ygridcolor=(:black,.10),xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.04),yminorgridcolor=(:black,.04),xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4))))
f=Figure(size=(1120,420));a=Axis(f[1,1],xlabel="x, au",ylabel="y, au",aspect=DataAspect());b=Axis(f[1,2],ylabel="Mars arrival excess speed, km/s",xticks=([1,2,3,4],["270 d","300 d","330 d","Optimized"]))
xy=[Point2f(z[1],z[2]) for z in D.xyz_au];earth=[Point2f(z[1],z[2]) for z in D.earth_au];mars=[Point2f(z[1],z[2]) for z in D.mars_au]
lines!(a,earth,color=(:black,.35),linewidth=.8);lines!(a,mars,color=(:black,.35),linewidth=.8);lines!(a,xy,color="#409bd3",linewidth=2)
for k in [200,420];v=xy[k+2]-xy[k-2];scatter!(a,[xy[k]],marker=:utriangle,rotation=atan(v[2],v[1])-pi/2,color="#409bd3",markersize=10);end
scatter!(a,[Point2f(0,0)],color="#edb938",markersize=12);text!(a,.08,-.1,text="Sun",fontsize=16)
scatter!(a,[xy[1],xy[end]],color=:white,strokecolor="#303236",strokewidth=1.5,markersize=10)
text!(a,xy[1][1]-.08,xy[1][2]+.16,text="Earth departure\n2028 NOV 20",align=(:right,:bottom),fontsize=15)
text!(a,xy[end][1]-.15,xy[end][2]+.16,text="Mars arrival\n2029 SEP 17",align=(:right,:bottom),fontsize=15)
limits!(a,-1.8,1.65,-1.5,1.45)
vals=[Float64(x.arrival_vinf) for x in D.fixed];push!(vals,c.arrival_vinf);barplot!(b,1:4,vals,color=["#b6d8eb","#b6d8eb","#b6d8eb","#ee8965"])

for (i,v) in enumerate(vals);text!(b,i,v+.04,text=@sprintf("%.3f",v),align=(:center,:bottom),fontsize=17);end
limits!(b,.4,4.6,0,4.3)
Label(f[2,1:2],@sprintf("3-D propagation; ecliptic x–y projection  |  %.2f days  |  Arrival v∞ %.3f km/s  |  C₃ %.2f km²/s²",c.days,c.arrival_vinf,c.c3),fontsize=18)
save(joinpath(out,"transfer.png"),f,px_per_unit=1.5);save(joinpath(out,"transfer.pdf"),f)
