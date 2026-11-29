from pathlib import Path
import base64,json
W=Path(__file__).resolve().parent
D=json.loads((W/'eigenmode_results.json').read_text())
img=base64.b64encode((W/'figures/eigenmodes.png').read_bytes()).decode()
html='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Eigenvalues and orbital stability</title><style>body{margin:0;background:white;color:#303236;font:17px Helvetica,Arial}button{font:inherit;padding:5px 12px;margin:8px 20px;background:#eff7fa;border:1px solid #80b7cd}#frame{height:390px;overflow:auto}img{width:100%;max-height:390px;object-fit:contain}p{margin:6px 20px}</style><button id="zoom">Enlarge plot</button><span>Computed HCW modes · OFFSET m initial radial offset</span><div id="frame"><img id="plot" alt="Eigenvalue spectrum, bounded relative ellipse and along-track drift" src="data:image/png;base64,IMAGE"></div><p>Chief-centered rotating frame: radial x, along-track y. Earth is off-plot toward negative x. Linear-model comparison, not a nonlinear stability certificate.</p><script>let big=false;document.getElementById('zoom').onclick=()=>{big=!big;const p=document.getElementById('plot');p.style.width=big?'160%':'100%';p.style.maxHeight=big?'none':'390px';document.getElementById('zoom').textContent=big?'Fit plot':'Enlarge plot'};</script></html>'''.replace('IMAGE',img).replace('OFFSET',str(D['length_m']))
(W/'eigenmodes.html').write_text(html)
