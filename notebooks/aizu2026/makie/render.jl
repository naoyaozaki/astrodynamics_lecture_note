using CairoMakie, WGLMakie, Bonito, JSON3
using Printf
const BLUE="#287eac"; const CORAL="#df7855"; const GOLD="#a88a24"
const DATAPATH=length(ARGS)>0 ? ARGS[1] : joinpath(@__DIR__,"results.json")
const OUT=length(ARGS)>1 ? ARGS[2] : joinpath(@__DIR__,"output")
mkpath(OUT)
data=JSON3.read(read(DATAPATH,String))
set_theme!(Theme(font="Helvetica",fontsize=18,figure_padding=10,
    Axis=(xgridcolor=(:black,0.15),ygridcolor=(:black,0.15),xgridwidth=0.6,ygridwidth=0.6,
    xminorgridvisible=true,yminorgridvisible=true,xminorgridcolor=(:black,0.06),yminorgridcolor=(:black,0.06),
    xminorticks=IntervalsBetween(4),yminorticks=IntervalsBetween(4),spinewidth=0.7)))
points(x)=[Point2f(v[1],v[2]) for v in x]
function earth!(ax)
    poly!(ax,Circle(Point2f(0,0),6378f0),color="#d6edf7",strokecolor=BLUE,strokewidth=1)
    text!(ax,0,-12000;text="Earth",align=(:center,:top),fontsize=16)
end
function orbitaxis(fig,place)
    ax=Axis(fig[place...];xlabel="x, km",ylabel="y, km",aspect=DataAspect())
    earth!(ax);return ax
end
function metrics(kind,c)
    kind=="hohmann" && return @sprintf("ΔV %.3f km/s  ·  flight %.2f h  ·  remaining mass %.1f kg",c.dv,c.hours,c.mass)
    kind=="propagation" && return @sprintf("Final displacement: X %.3f, Y %.3f, Z %.3f km",c.endpoint...)
    kind=="correction" && return @sprintf("Verified endpoint error %.6g km  ·  total initial ΔV %.3f m/s",c.error,c.dv)
    return "Optimal cost $(c.value.S)  ·  route "*join(c.route," → ")
end
function figure_for(kind,cases,index)
    selected=map(i->cases[i],index)
    f=Figure(size=(1040,350))
    if kind=="hohmann"
        ax=orbitaxis(f,(1,1));rmax=maximum(c.r2 for c in cases)*1.1
        theta=range(0,2pi,length=241)
        lines!(ax,cases[1].r1.*cos.(theta),cases[1].r1.*sin.(theta),color=:black,linewidth=1)
        lines!(ax,map(c->[Point2f(c.r2*cos(t),c.r2*sin(t)) for t in theta],selected),color=:gray,linewidth=1)
        lines!(ax,map(c->points(c.xy),selected),color=CORAL,linewidth=3)
        scatter!(ax,map(c->[Point2f(c.r1,0),Point2f(-c.r2,0)],selected),color=:white,strokecolor=CORAL,strokewidth=2,markersize=10)
        scatter!(ax,map(c->[points(c.xy)[100]],selected),rotation=map(c->[atan(c.xy[106][2]-c.xy[100][2],c.xy[106][1]-c.xy[100][1])-pi/2],selected),marker=:utriangle,color=CORAL,markersize=12)
        limits!(ax,-rmax,rmax,-rmax,rmax)
        a=Axis(f[1,2],xlabel="Final circular radius, km",ylabel="Total ΔV, km/s",xticks=20000:10000:50000)
        lines!(a,[c.r2 for c in cases],[c.dv for c in cases],color=BLUE,linewidth=2)
        scatter!(a,map(c->[Point2f(c.r2,c.dv)],selected),color=CORAL,markersize=17)
        limits!(a,10000,60000,2,4.3)
    elseif kind=="propagation"
        ax=orbitaxis(f,(1,1));lines!(ax,points(cases[1].reference),color=:gray,linewidth=1)
        lines!(ax,map(c->points(c.xy),selected),color=BLUE,linewidth=2)
        scatter!(ax,map(c->[last(points(c.xy))],selected),color=CORAL,markersize=10)
        scatter!(ax,map(c->[points(c.xy)[100]],selected),rotation=map(c->[atan(c.xy[106][2]-c.xy[100][2],c.xy[106][1]-c.xy[100][1])-pi/2],selected),marker=:utriangle,color=BLUE,markersize=12)
        limits!(ax,-47000,47000,-47000,47000)
        a=Axis(f[1,2],xlabel="Elapsed time, h",ylabel="Displacement from reference, km")
        for (j,col) in enumerate([CORAL,BLUE,GOLD])
            lines!(a,map(c->[Point2f(t,d[j]) for (t,d) in zip(c.hours,c.displacement)],selected),color=col,linewidth=2,label=["X","Y","Z"][j])
        end
        limits!(a,0,12,-650,1400);axislegend(a,position=:lt)
    elseif kind=="correction"
        target=cases[1].target
        offsets=[Point2f(c.endpoint[1]-target[1],c.endpoint[2]-target[2]) for c in cases]
        ax=Axis(f[1,1],xlabel="Endpoint x − target x, km",ylabel="Endpoint y − target y, km",aspect=DataAspect())
        lines!(ax,offsets,color=:gray,linewidth=1)
        scatter!(ax,offsets,color=:white,strokecolor=BLUE,strokewidth=2,markersize=10)
        scatter!(ax,[Point2f(0,0)],color=CORAL,marker=:cross,markersize=17)
        text!(ax,0,-100,text="Target",align=(:center,:top),fontsize=18)
        scatter!(ax,map(i->[offsets[i]],index),color=BLUE,markersize=18)
        limits!(ax,-180,1180,-550,550)
        a=Axis(f[1,2],xlabel="Corrections applied",ylabel="Verified position error, km",yscale=log10,xticks=0:3)
        lines!(a,0:3,[c.error for c in cases],color=:gray,linewidth=2)
        scatter!(a,map(i->[Point2f(i-1,cases[i].error)],index),color=BLUE,markersize=15)
        hlines!(a,[1e-3],color=CORAL,linestyle=:dash,label="Tolerance: 0.001 km");axislegend(a,position=:rt)
        limits!(a,-.2,3.2,1e-7,1e4)
    else
        ax=Axis(f[1,1],aspect=DataAspect());hidedecorations!(ax);hidespines!(ax)
        pos=Dict("S"=>Point2f(0,1),"A"=>Point2f(1,2),"B"=>Point2f(1,1),"C"=>Point2f(1,0),"D"=>Point2f(2,1.7),"E"=>Point2f(2,.3),"G"=>Point2f(3,1))
        for (u,edges) in pairs(cases[1].graph), (v,_) in pairs(edges)
            us=string(u);vs=string(v);p=pos[us];q=pos[vs];d=q-p
            arrows2d!(ax,[p+.12d],[Vec2f(.76d)],color="#aab5ba",shaftwidth=1,tipwidth=8,tiplength=9)
            midpoint=(us=="A" && vs=="E") || (us=="C" && vs=="D") ? p+.25d-Point2f(.08,0) : (p+q)/2
            dy=(us=="B" ? .08 : .12)
            text!(ax,midpoint[1],midpoint[2]+dy,text=map(c->string(c.graph[u][v]),selected),fontsize=18,align=(:center,:center))
        end
        routepts=map(c->reduce(vcat,[[pos[string(u)],pos[string(v)]] for (u,v) in zip(c.route[1:end-1],c.route[2:end])]),selected)
        linesegments!(ax,routepts,color=CORAL,linewidth=4)
        for name in ["S","A","B","C","D","E","G"]
            p=pos[name];scatter!(ax,[p],color=:white,strokecolor=BLUE,strokewidth=2,markersize=37)
            text!(ax,p[1],p[2],text=name,align=(:center,:center),fontsize=20)
            text!(ax,p[1],p[2]+(name in ["A","D"] ? .25 : -.25),text=map(c->"V = $(c.value[Symbol(name)])",selected),align=(:center,name in ["A","D"] ? :bottom : :top),fontsize=17)
        end
        limits!(ax,-.3,3.3,-.5,2.6)
    end
    return f
end
names=Dict("hohmann"=>"Hohmann transfer","propagation"=>"Velocity perturbation","correction"=>"STM correction","dp"=>"Dynamic programming")
for kind in ["hohmann","propagation","correction","dp"]
    haskey(data,Symbol(kind)) || continue
    cases=data[Symbol(kind)];initial=kind=="hohmann" ? findfirst(c->c.r2==42164,cases) : kind=="correction" ? length(cases) : kind=="dp" ? 3 : 3
    initial=something(initial,1);initial=min(initial,length(cases))
    CairoMakie.activate!();f=figure_for(kind,cases,Observable(initial))
    save(joinpath(OUT,kind*".png"),f,px_per_unit=2);save(joinpath(OUT,kind*".pdf"),f)
    WGLMakie.activate!()
    app=App(title=names[kind]) do session
        slider=Bonito.Slider(1:length(cases),value=initial,style="width:360px;accent-color:#287eac",aria_label="Scenario")
        f=figure_for(kind,cases,slider.value)
        summary=map(i->cases[i].label*" — "*metrics(kind,cases[i]),slider.value)
        hint=kind=="dp" ? "Drag the slider to change B → E cost. Orange: selected optimal route. Ties can admit other optimal actions." : kind=="correction" ? "Drag the slider to inspect successive corrections. Endpoint offsets use the same Earth-centered inertial axes." : "Drag the slider to compare computed cases. Earth-centered inertial x–y plane; illustrative initial state, no calendar epoch."
        dom=DOM.div(DOM.style("body{margin:0;background:white;color:#303236;font-family:Helvetica,Arial,sans-serif} .controls{padding:8px 14px;font-size:16px} input{vertical-align:middle} canvas{max-width:100%} .metric{font-weight:600;margin:8px 0}"),
            DOM.div("Case: ",slider,DOM.div(summary,class="metric"),DOM.div(hint),class="controls"),f,
            DOM.div("Computed cases are stored in this HTML. Recompute changed inputs in Colab, then export again.",class="controls"))
        return Bonito.record_states(session,dom)
    end
    Bonito.export_static(joinpath(OUT,kind*".html"),app)
    println("EXPORTED ",kind);flush(stdout)
end
