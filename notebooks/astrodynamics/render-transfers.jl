using CairoMakie, JSON3
records=JSON3.read(read(ARGS[1],String))
set_theme!(Theme(font="Helvetica",fontsize=18))
f=Figure(size=(1000,600));ax=Axis(f[1,1],xlabel="x, au",ylabel="y, au",aspect=DataAspect(),xminorgridvisible=true,yminorgridvisible=true,xminorticks=IntervalsBetween(5),yminorticks=IntervalsBetween(5))
for (i,d) in enumerate(records)
 p=d.xy;lines!(ax,[v[1] for v in p],[v[2] for v in p],label=String(d.name),linewidth=2)
 scatter!(ax,[p[1][1],p[end][1]],[p[1][2],p[end][2]],color=:white,strokecolor=:black,strokewidth=1)
end
scatter!(ax,[0.0],[0.0],color=:orange,markersize=12);axislegend(ax,position=:rt)
save("trajectory.png",f);save("trajectory.pdf",f)
