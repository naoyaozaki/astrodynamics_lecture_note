using CairoMakie, JSON3, Printf
D=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out)
set_theme!(Theme(font="Helvetica",fontsize=20,figure_padding=25,Axis=(xgridcolor=(:black,.12),ygridcolor=(:black,.12),xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.05),yminorgridcolor=(:black,.05),xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4))))
for (i,c) in enumerate(D.cases)
 f=Figure(size=(1120,410));a=Axis(f[1,1],xlabel="x, au",ylabel="y, au",aspect=DataAspect());b=Axis(f[1,2],ylabel="Velocity change, km/s",xticks=([1,2,3],["Departure","DSM","Total"]))
 theta=range(0,2pi,length=401)
 for r in [1.,1.524];lines!(a,r*cos.(theta),r*sin.(theta),color=(:black,.35),linewidth=.8);end
 ref=[Point2f(v[1],v[2]) for v in D.baseline_xy];lines!(a,ref,color=(:gray,.65),linestyle=:dash,linewidth=1.5)
 paths=[[Point2f(v[1],v[2]) for v in c.xy1],[Point2f(v[1],v[2]) for v in c.xy2]]
 for (xy,col) in zip(paths,["#287eac","#df7855"])
  lines!(a,xy,color=col,linewidth=2);k=150;v=xy[k+2]-xy[k-2];scatter!(a,[xy[k]],marker=:utriangle,rotation=atan(v[2],v[1])-pi/2,color=col,markersize=11)
 end
 scatter!(a,[first(paths[1]),last(paths[1]),last(paths[2])],color=:white,strokecolor="#303236",strokewidth=1.5,markersize=10)
 scatter!(a,[Point2f(0,0)],color="#edb938",markersize=12)
 text!(a,.08,-.16,text="Sun",fontsize=17);text!(a,1.15,-.30,text="Earth departure",fontsize=16,align=(:right,:center))
 text!(a,-1.46,.96,text="Mars encounter",fontsize=16)
 limits!(a,-1.7,1.25,-.5,2.)
 barplot!(b,[1,2,3],[c.dv0,c.dv1,c.total],color=["#287eac","#df7855","#46b5c1"],width=.6)
 hlines!(b,[D.baseline_total],color="#72787e",linestyle=:dash,linewidth=1.5)
 text!(b,1.65,11.85,text="Departure-only reference",fontsize=16)
 for (x,y) in zip(1:3,[c.dv0,c.dv1,c.total]);text!(b,x,y+.23,text=@sprintf("%.3f",y),align=(:center,:bottom),fontsize=17);end
 limits!(b,.4,3.6,0,13.3)
 Label(f[2,1:2],@sprintf("DSM day %.1f  |  Total %.4f km/s  |  Saving %.2f m/s  |  Independent miss %.1f m",c.burn_day,c.total,c.saving*1000,c.miss_km*1000),fontsize=19)
 save(joinpath(out,"case-$i.png"),f,px_per_unit=1.5);save(joinpath(out,"case-$i.pdf"),f)
end
println("EXPORTED single shooting")
