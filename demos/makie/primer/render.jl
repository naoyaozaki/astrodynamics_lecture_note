using CairoMakie, WGLMakie, Bonito, JSON3, Printf
const BLUE="#287eac"; const CORAL="#df7855"; const GOLD="#a88a24"
data=JSON3.read(read(ARGS[1],String));out=ARGS[2];mkpath(out)
set_theme!(Theme(font="Helvetica",fontsize=17,figure_padding=12,
 Axis=(xgridcolor=(:black,.12),ygridcolor=(:black,.12),xgridwidth=.6,ygridwidth=.6,
 xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,.05),yminorgridcolor=(:black,.05),
 xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4),spinewidth=.7)))
pts(x,k=2)=[Point2f(v[1]/1000,v[k]/1000) for v in x]
function orbitaxis(f,place;z=false)
 ax=Axis(f[place...],xlabel="x, 1000 km",ylabel=z ? "z, 1000 km" : "y, 1000 km",aspect=DataAspect())
 poly!(ax,Circle(Point2f(0,0),6.378f0),color="#d6edf7",strokecolor=BLUE,strokewidth=.8)
 return ax
end
function motion!(ax, xy, color)
 scatter!(ax,map(p->[p[61]],xy),rotation=map(p->[atan(p[65][2]-p[57][2],p[65][1]-p[57][1])-pi/2],xy),marker=:utriangle,color=color,markersize=10)
end
function figfor(kind,cases,index)
 c=map(i->cases[i],index);f=Figure(size=(1080,350));theta=range(0,2pi,length=200)
 if kind=="primer"
  ax=Axis(f[1,1],xlabel="Radial x, km",ylabel="Along-track y, km",aspect=DataAspect(),xticks=[-1,0,1])
  for j in 1:2
   xy=map(q->j<=length(q.legs) ? [Point2f(v[1],v[2]) for v in q.legs[j]] : Point2f[],c)
   lines!(ax,xy,color=j==1 ? BLUE : CORAL,linewidth=2)
   scatter!(ax,map(p->isempty(p) ? Point2f[] : [first(p),last(p)],xy),color=:white,strokecolor=j==1 ? BLUE : CORAL,strokewidth=1.5,markersize=9)
  end
  scatter!(ax,[Point2f(0,0)],color=:black,marker=:cross,markersize=14)
  allpoints=[Point2f(v[1],v[2]) for q in cases for leg in q.legs for v in leg]
  xmin,xmax=extrema(p[1] for p in allpoints);ymin,ymax=extrema(p[2] for p in allpoints)
  dx=max(xmax-xmin,.1);dy=max(ymax-ymin,.1)
  limits!(ax,xmin-.12dx,xmax+.12dx,ymin-.15dy,ymax+.2dy)
  text!(ax,xmin,ymax+.1dy,text="← Earth",fontsize=16)
  arrowpos=map(q->[j==1 ? Point2f(q.legs[1][1]...) : j==length(q.burns_m_s) ? Point2f(q.legs[end][end]...) : Point2f(q.legs[j][1]...) for j in eachindex(q.burns_m_s)],c)
  arrowdir=map(q->[Vec2f(v[1]*.2,v[2]*.2) for v in q.burns_m_s],c)
  arrows2d!(ax,arrowpos,arrowdir,color=:red,shaftwidth=1,tipwidth=8,tiplength=9)
  a=Axis(f[1,2],xlabel="Elapsed time, min",ylabel="Primer magnitude |p| (dimensionless)")
  lines!(a,map(q->[Point2f(t,p) for (t,p) in zip(q.time_min,q.primer)],c),color=BLUE,linewidth=2)
  hlines!(a,[1.],color=CORAL,linestyle=:dash)
  scatter!(a,map(q->[Point2f(t,1) for t in q.times_min],c),color=:white,strokecolor=CORAL,strokewidth=2,markersize=12)
  limits!(a,0,cases[1].time_min[end],0,maximum(maximum(q.primer) for q in cases)*1.08)
 elseif kind=="geo"
  for (j,k) in enumerate([2,3])
   ax=orbitaxis(f,(1,j);z=k==3)
   r1=cases[1].r1/1000;r2=cases[1].r2/1000;i=deg2rad(cases[1].inc)
   lines!(ax,r1*cos.(theta),r1*sin.(theta)*(k==2 ? cos(i) : sin(i)),color=:black,linewidth=.7)
   lines!(ax,r2*cos.(theta),k==2 ? r2*sin.(theta) : zeros(length(theta)),color=:black,linewidth=.7)
   lines!(ax,map(q->pts(q.xyz,k),c),color=CORAL,linewidth=2)
   motion!(ax,map(q->pts(q.xyz,k),c),CORAL)
   scatter!(ax,[Point2f(r1,0),Point2f(-r2,0)],color=:white,strokecolor=CORAL,strokewidth=1.5,markersize=10)
   limits!(ax,-46,46,-46,46)
  end
  ax=Axis(f[1,3],ylabel="Total ΔV, km/s",xticks=([1,2,3],["A","B","C"]))
  barplot!(ax,1:3,[q.dv for q in cases],color=[BLUE,GOLD,CORAL]);ylims!(ax,0,maximum(q.dv for q in cases)*1.15)
 elseif kind=="midcourse"
  ax=orbitaxis(f,(1,1))
  lines!(ax,pts(cases[1].reference),color=:black,linewidth=1,label="Reference")
  lines!(ax,pts(cases[1].uncorrected),color=GOLD,linewidth=1,linestyle=:dash,label="Uncorrected")
  lines!(ax,map(q->pts(q.before),c),color=BLUE,linewidth=2,label="Before burn")
  lines!(ax,map(q->pts(q.after),c),color=CORAL,linewidth=2,label="After burn")
  scatter!(ax,map(q->[last(pts(q.before))],c),color=:white,strokecolor=CORAL,strokewidth=2,markersize=11)
  scatter!(ax,[Point2f(-384.4,0)],marker=:cross,color=:black,markersize=13)
  motion!(ax,map(q->pts(q.after),c),CORAL)
  text!(ax,-380,78,text="Arrival waypoint",fontsize=14)
  limits!(ax,-410,25,-100,115);axislegend(ax,position=:lb,labelsize=12,nbanks=2)
  ax2=Axis(f[1,2],xlabel="Correction time after departure, h",ylabel="Correction ΔV, m/s")
  lines!(ax2,[q.hour for q in cases],[q.dv for q in cases],color=BLUE,linewidth=2)
  scatter!(ax2,map(q->[Point2f(q.hour,q.dv)],c),color=CORAL,markersize=16)
  hlines!(ax2,[cases[1].budget],color=GOLD,linestyle=:dash,label="ΔV budget");axislegend(ax2,position=:lt)
  ylims!(ax2,0,max(maximum(q.dv for q in cases),cases[1].budget)*1.15)
 elseif kind=="tour"
  ax=orbitaxis(f,(1,1));colors=[BLUE,CORAL,GOLD,"#008a45","#7030a0"]
  for r in values(cases[1].radii)
   lines!(ax,r/1000*cos.(theta),r/1000*sin.(theta),color=(:black,.5),linewidth=.6)
  end
  for j in 1:5
   lines!(ax,map(q->pts(q.legs[j]),c),color=colors[j],linewidth=2,label="Leg $j")
   motion!(ax,map(q->pts(q.legs[j]),c),colors[j])
   scatter!(ax,map(q->[first(pts(q.legs[j])),last(pts(q.legs[j]))],c),color=:white,strokecolor=colors[j],strokewidth=1.3,markersize=7)
  end
  limits!(ax,-46,46,-46,46)
  ax2=Axis(f[1,2],xlabel="Transfer flight time, h",ylabel="Total ΔV, km/s")
  scatter!(ax2,[q.hours for q in cases],[q.dv for q in cases],color=(BLUE,.6),markersize=10)
  scatter!(ax2,map(q->[Point2f(q.hours,q.dv)],c),color=CORAL,markersize=18)
  scatter!(ax2,[Point2f(cases[1].hours,cases[1].dv)],color=:transparent,strokecolor=:black,strokewidth=2,markersize=23)
 end
 f
end
function metric(kind,c)
 kind=="primer" && return @sprintf("Total ΔV %.3f m/s · max sampled |p| %.3f",c.dv,maximum(c.primer))
 kind=="geo" && return @sprintf("ΔV %.3f km/s · remaining mass %.1f kg",c.dv,c.mass)
 kind=="midcourse" && return @sprintf("ΔV %.3f m/s · verified miss %.4g km · within budget: %s",c.dv,c.error,string(c.feasible))
 @sprintf("ΔV %.3f km/s · flight %.2f h",c.dv,c.hours)
end
hints=Dict("primer"=>"Chief-centered rotating LVLH frame. Chief at (0,0). Red burn arrows: 0.2 km per m/s; open points mark burns.","geo"=>"Equatorial inertial x–y and x–z projections. A: LEO change; B: separate apogee change; C: combined insertion.",
 "midcourse"=>"Earth-centered ideal transfer plane. Fixed-time lunar-distance waypoint; no lunar gravity or capture. Burn: open circle.",
 "tour"=>"Coplanar orbit visits; phasing, service time and rendezvous are excluded. Colors indicate successive transfer legs.")
for kind in ["primer"]
 haskey(data,Symbol(kind)) || continue
 cases=data[Symbol(kind)];initial=kind=="geo" ? 3 : 1
 CairoMakie.activate!();f=figfor(kind,cases,Observable(initial))
 save(joinpath(out,kind*".png"),f,px_per_unit=2);save(joinpath(out,kind*".pdf"),f,pt_per_unit=1)
 WGLMakie.activate!()
 app=App(title=kind) do session
  slider=Bonito.Slider(1:length(cases),value=initial,style="width:330px",aria_label="Scenario")
  f=figfor(kind,cases,slider.value)
  summary=map(i->cases[i].label*" — "*metric(kind,cases[i]),slider.value)
  dom=DOM.div(DOM.style("body{margin:0;background:white;color:#303236;font-family:Helvetica,Arial,sans-serif}.controls{padding:7px 12px;font-size:15px}.metric{font-weight:600;margin-top:5px}input{vertical-align:middle}"),
   DOM.div("Case: ",slider,DOM.div(summary,class="metric"),class="controls"),f,
   DOM.div(hints[kind],class="controls"),DOM.div("Stored computed cases. Recalculate changed inputs in Colab and export again.",class="controls"))
  Bonito.record_states(session,dom)
 end
 Bonito.export_static(joinpath(out,kind*".html"),app);println("EXPORTED ",kind);flush(stdout)
end
