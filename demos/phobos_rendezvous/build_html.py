from pathlib import Path
import base64,json
W=Path(__file__).resolve().parent;d=json.loads((W/'result.json').read_text())
images=['data:image/png;base64,'+base64.b64encode((W/f'figures/{n}.png').read_bytes()).decode() for n in ['capture','rendezvous']]
html='''<!doctype html><html lang="en"><meta charset="utf-8"><title>MMX-inspired Phobos co-orbit insertion</title>
<style>body{margin:0;background:white;color:#303236;font:17px Helvetica,Arial}header{display:flex;gap:14px;align-items:center;padding:8px 18px}select,button{font:inherit;background:#eef7fa;border:1px solid #8cbccc;border-radius:4px;padding:5px}img,canvas{width:100%;height:430px;object-fit:contain}p{font-size:14px;margin:5px 18px}input{width:250px}</style>
<header><select id="view"><option>Animate three-burn capture</option><option>CairoMakie: capture geometry</option><option>CairoMakie: rendezvous approach</option></select><button id="play">Pause</button><input id="time" aria-label="Trajectory time" type="range" min="0" max="801" value="0"><span id="status"></span></header><canvas id="canvas" width="1120" height="430"></canvas><img id="image" alt="CairoMakie computed trajectory" hidden>
<p>Mars-centered inertial xy projection; ideal Phobos orbital plane. Model: Mars point mass, circular Phobos, 3 impulses. Target: 100 km trailing co-orbit; the exercise ends at co-orbit insertion.</p>
<script>const d=DATA,images=IMAGES,c=document.getElementById('canvas'),ctx=c.getContext('2d'),slider=document.getElementById('time'),view=document.getElementById('view'),img=document.getElementById('image');let running=true,last=0,index=0;
const trail=d.incoming.xyz_km.slice(0,-1).concat(d.xyz_km),times=d.incoming.times_hours.slice(0,-1).concat(d.times_hours),moon=d.incoming.phobos_km.slice(0,-1).concat(d.phobos_km);slider.max=trail.length-1;
// All trajectory coordinates are km. Fit the full path with one equal-axis scale.
const xs=trail.map(p=>p[0]),ys=trail.map(p=>p[1]);
const xmin=Math.min(-9376,...xs),xmax=Math.max(9376,...xs),ymin=Math.min(-9376,...ys),ymax=Math.max(9376,...ys);
const scale=Math.min((c.width-150)/(xmax-xmin),(c.height-110)/(ymax-ymin));
const plotLeft=(c.width-(xmax-xmin)*scale)/2,plotTop=50+(c.height-110-(ymax-ymin)*scale)/2;
const px=x=>plotLeft+(x-xmin)*scale,py=y=>plotTop+(ymax-y)*scale;
function line(points,color,width){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(px(p[0]),py(p[1])):ctx.moveTo(px(p[0]),py(p[1])));ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()}
function dot(p,r,color){ctx.beginPath();ctx.arc(px(p[0]),py(p[1]),r,0,7);ctx.fillStyle=color;ctx.fill()}
function draw(){ctx.clearRect(0,0,1120,430);ctx.font='17px Helvetica';ctx.fillStyle='#303236';for(let x=Math.ceil(xmin/20000)*20000;x<=xmax;x+=20000){line([[x,ymin],[x,ymax]],'#e7e9eb',1);ctx.fillText(x/1000,px(x)-14,c.height-24)}for(let y=Math.ceil(ymin/10000)*10000;y<=ymax;y+=10000){line([[xmin,y],[xmax,y]],'#e7e9eb',1);ctx.fillText(y/1000,plotLeft-40,py(y)+5)}
let circle=Array.from({length:361},(_,k)=>[9376*Math.cos(k*Math.PI/180),9376*Math.sin(k*Math.PI/180)]);line(circle,'#aaa',1);dot([0,0],3389.5*scale,'#c58a67');line(d.incoming.xyz_km,'#4d9b97',2);line(d.xyz_km.slice(0,401),'#409bd3',2);line(d.xyz_km.slice(401),'#ee8965',2);dot(moon[index],4,'#555');dot(trail[index],6,'#111');ctx.fillStyle='#303236';ctx.fillText('x, 1000 km',500,c.height-4);ctx.fillText('y, 1000 km · equal axis scale',20,25);ctx.fillText('MOI-2',px(d.xyz_km[401][0])+10,py(d.xyz_km[401][1])-15);ctx.fillText('Mars / Phobos co-orbit',px(0)-110,py(0)+80);document.getElementById('status').textContent=times[index].toFixed(2)+' h';}
slider.oninput=()=>{index=+slider.value;draw()};document.getElementById('play').onclick=()=>{running=!running;document.getElementById('play').textContent=running?'Pause':'Play'};view.onchange=()=>{let k=view.selectedIndex;c.hidden=k!==0;img.hidden=k===0;if(k)img.src=images[k-1];slider.hidden=k!==0;document.getElementById('play').hidden=k!==0};
function tick(t){if(running&&view.selectedIndex===0&&t-last>35){index=(index+1)%trail.length;slider.value=index;draw();last=t}requestAnimationFrame(tick)}draw();requestAnimationFrame(tick);</script></html>'''.replace('DATA',json.dumps(d)).replace('IMAGES',json.dumps(images))
(W/'preview.html').write_text(html)
