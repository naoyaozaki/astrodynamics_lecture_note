using CairoMakie, JSON3, Printf
D=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out)
set_theme!(Theme(font="Helvetica",fontsize=20,figure_padding=30,Axis=(xgridcolor=(:black,.12),ygridcolor=(:black,.12),xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.05),yminorgridcolor=(:black,.05),xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4))))
for (i,c) in enumerate(D.cases)
 f=Figure(size=(1120,410));a=Axis(f[1,1],xlabel="x, au",ylabel="y, au",aspect=DataAspect());b=Axis(f[1,2],xlabel="Elapsed time, days",ylabel="Primer magnitude |p|")
 θ=range(0,2pi,length=401)
 for r in [1.,1.524];lines!(a,r*cos.(θ),r*sin.(θ),color=(:black,.4),linewidth=.8);end
 xy=[Point2f(v[1],v[2]) for v in c.xy]
 lines!(a,xy,color="#287eac",linewidth=2)
 scatter!(a,[first(xy),last(xy)],color=:white,strokecolor="#287eac",strokewidth=2,markersize=12)
 scatter!(a,[Point2f(0,0)],color="#edb938",markersize=13)
 text!(a,.08,-.18,text="Sun",fontsize=18)
 text!(a,1.15,-.3,text="Earth departure",fontsize=17,align=(:right,:center))
 text!(a,-1.47,.97,text="Mars encounter",fontsize=17)
 k=700;dir=xy[k+10]-xy[k-10];scatter!(a,[xy[k]],marker=:utriangle,rotation=atan(dir[2],dir[1])-pi/2,color="#287eac",markersize=12)
 limits!(a,-1.7,1.25,-.5,2.0)
 lines!(b,Float64.(c.time_days),Float64.(c.primer),color="#287eac",linewidth=2)
 hlines!(b,[1.],color="#df7855",linestyle=:dash,linewidth=1.5)
 if c.peak>1.00001;scatter!(b,[c.peak_day],[c.peak],color="#df7855",markersize=12);end
 limits!(b,0,c.days,0,1.15)
 Label(f[2,1:2],@sprintf("%.0f days  |  Departure v∞: %.3f km/s  |  Arrival v∞: %.3f km/s  |  Peak |p|: %.4f",c.days,c.departure_vinf,c.arrival_vinf,c.peak),fontsize=20)
 save(joinpath(out,"case-$i.png"),f,px_per_unit=1.5);save(joinpath(out,"case-$i.pdf"),f)
end
println("EXPORTED interplanetary")
