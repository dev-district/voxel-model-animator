#!/usr/bin/env python3
"""Voxel Model Animator viewer by Dev District. Python stdlib only, no Node.
python viewer.py [rig.json] [--models DIR] [--port 5180] [--no-open]
Opens a rig.json, a Sqilh <pet>.json or a <Pet>Data.luau and reloads it when the file changes.
The model menu lists every model under DIR (default: the opened file's folder), newest first."""
import argparse, json, os, pathlib, sys, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'scripts'))
from bridge_sqilh import convert, read_luau

ap = argparse.ArgumentParser(); ap.add_argument('rig', nargs='?', default='rig.json')
ap.add_argument('--models', type=pathlib.Path)
ap.add_argument('--port', type=int, default=5180); ap.add_argument('--no-open', action='store_true')
A = ap.parse_args(); RIG = pathlib.Path(A.rig).resolve(); ROOT = (A.models or RIG.parent).resolve()
BRAND = {'/logo.png', '/favicon.png'}
SEEN = {}                                                # path -> (mtime, name, part count), or None when it is no model

def stamp(path):
    """Newest change to the model; a Luau model is several files."""
    files = path.parent.glob(path.stem.removesuffix('Data') + 'Clip*.luau') if path.suffix == '.luau' else ()
    return max(f.stat().st_mtime for f in (path, *files))

def read(path, clips=True):
    if path.suffix == '.luau': return convert(read_luau(path, clips))
    j = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(j, dict) or 'bones' not in j or not ('parts' in j or 'boxes' in j): raise ValueError('not a model file')
    if 'boxes' in j: return convert(j)
    left = {b['mirrorOf']: b['name'] for b in j['bones'] if b.get('mirrorOf')}    # stud-rig stores only the right side of mirrored parts
    j['parts'] += [{**p, 'bone': left.get(p['bone'], p['bone']), 'pos': [-p['pos'][0], *p['pos'][1:]], 'rot': [a * b for a, b in zip(p.get('rot') or [0, 0, 0], (1, -1, -1))]}
                   for p in j['parts'] if p.get('mirror') or p['bone'] in left]
    return j

def models():
    """Every model under ROOT. Copies of one model (same name and part count) show once: the opened file, else the newest."""
    paths = {RIG}
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d[0] != '.' and d not in ('node_modules', '__pycache__')]
        paths |= {pathlib.Path(folder, f) for f in files if f.endswith(('.json', 'Data.luau'))}
    best = {}
    for path in paths:
        try:
            time = stamp(path)
            if path not in SEEN or SEEN[path][0] != time:
                SEEN[path] = (time, None, 0)
                j = read(path, clips=False); SEEN[path] = (time, (j.get('meta') or {}).get('name') or path.stem, len(j['parts']))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError): continue   # some other json, or half written
        time, name, parts = SEEN[path]
        if name and parts and ((name, parts) not in best or (path == RIG, time) > best[name, parts][0]): best[name, parts] = ((path == RIG, time), path)
    out = [{'id': str(p), 'name': n, 'parts': k, 'time': t, 'folder': p.parent.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.parent.name}
           for (n, k), ((_, t), p) in best.items()]
    return sorted(out, key=lambda m: -m['time'])

def model(id, since):
    path = pathlib.Path(id) if id else RIG
    if path != RIG and not (SEEN.get(path) or (0, None))[1]: raise ValueError('unknown model')   # only files the menu listed
    time = stamp(path)
    if str(time) == since: return {'same': True}
    return {**read(path), '_mtime': str(time), '_id': str(path)}

PAGE = r"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Voxel Viewer</title><link rel=icon href=/favicon.png>
<style>
:root{--stage:#ccd7ee;--text:#0b1020;--muted:#4d5670;--line:#dfe5f2;--soft:#f0f4ff;--accent:#2456e6}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;overflow:hidden;background:var(--stage);color:var(--text);font:500 14px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}
canvas{position:fixed;inset:0;width:100%;height:100%;touch-action:none;cursor:grab}canvas:active{cursor:grabbing}
button{font:inherit;color:inherit;background:none;border:0;border-radius:10px;cursor:pointer}button:hover:not(:disabled){background:var(--soft)}button:disabled{opacity:.35;cursor:default}
.brand{position:fixed;right:24px;top:22px}.brand img{display:block;height:28px;width:auto;color:#2a1aa8;font-weight:800}
.panel{background:#fff;border:1px solid var(--line);border-radius:18px;box-shadow:0 14px 34px rgb(10 30 80/.13)}
.top{position:fixed;left:16px;top:14px;width:min(360px,calc(100% - 250px))}h1{margin:0;font-size:22px;line-height:1.2;font-weight:800;letter-spacing:-.02em}
#pick{display:flex;align-items:center;gap:8px;max-width:100%;min-height:44px;padding:4px 10px;text-align:left}#pick:hover,#pick[aria-expanded=true]{background:#fff}#name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#pick svg{flex:none}
#info{margin:0;padding:0 10px;color:var(--muted)}
#menu{width:min(360px,calc(100vw - 32px));margin-top:8px;padding:8px}#menu>p{margin:4px 10px 8px;color:var(--muted);font-size:13px}
#list{list-style:none;margin:0;padding:0;max-height:min(420px,calc(100vh - 330px));min-height:112px;overflow-y:auto}#list li{display:flex;gap:4px;border-radius:10px}#list li.on{background:var(--soft)}
.go{flex:1;min-width:0;padding:7px 10px;text-align:left}.go b,.go small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.go b{font-weight:650}.go small{color:var(--muted);font-size:12px}
.add{flex:none;width:44px;color:var(--accent);display:grid;place-items:center}#list button:hover:not(:disabled){background:#e3eaff}
.dock{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);width:min(720px,calc(100% - 24px));padding:8px}
#clips{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
#clips button{flex:1 0 auto;min-height:40px;padding:0 16px;text-transform:capitalize;color:var(--muted);font-weight:600}#clips button[aria-pressed=true]{background:var(--accent);color:#fff}
.row{display:flex;align-items:center;gap:12px;margin-top:4px}#play{flex:none;width:40px;height:40px;display:grid;place-items:center;color:var(--accent)}
#scrub{flex:1;min-width:60px;height:40px;margin:0;accent-color:var(--accent);cursor:pointer}#time{flex:none;min-width:76px;text-align:right;font-variant-numeric:tabular-nums;color:var(--muted)}
.opts{display:flex;gap:14px;padding:0 10px}label{display:flex;align-items:center;gap:6px;min-height:40px;cursor:pointer}input[type=checkbox]{width:16px;height:16px;margin:0;accent-color:var(--accent)}
:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
@media(max-width:560px){.brand{right:16px;top:24px}.brand img{height:20px}.top{left:6px;width:calc(100% - 176px)}#menu{margin-left:10px}h1{font-size:18px}.row{flex-wrap:wrap;gap:0 12px}#scrub{flex:1 1 40%}}
</style>
<canvas id=c aria-label="3D stage. Drag to turn, scroll to zoom."></canvas>
<a class=brand href="https://devdistrict.xyz/" target=_blank rel=noopener><img src=/logo.png alt="Dev District" width=1018 height=144></a>
<div class=top><h1><button id=pick aria-expanded=false aria-controls=menu title="Choose models"><span id=name>Loading</span><svg width=14 height=14 viewBox="0 0 14 14" fill=none stroke=currentColor stroke-width=2.4 stroke-linecap=round stroke-linejoin=round aria-hidden=true><path d="M2.5 5 7 9.5 11.5 5"/></svg></button></h1><p id=info role=status></p>
<div id=menu class=panel hidden><p id=hint></p><ul id=list></ul></div></div>
<div class="dock panel" id=dock><div id=clips role=group aria-label=Animations></div>
<div class=row><button id=play aria-label=Pause><svg width=18 height=18 viewBox="0 0 18 18" fill=currentColor aria-hidden=true><path id=icon /></svg></button>
<input id=scrub type=range min=0 max=1 step=.001 value=0 aria-label="Position in animation"><span id=time></span>
<div class=opts><label><input id=studs type=checkbox checked>Studs</label><label><input id=bones type=checkbox>Bones</label></div></div></div>
<script>
const $=id=>document.getElementById(id),cv=$('c'),gl=cv.getContext('webgl2',{antialias:true});
// stage: the models on show, each {id,rig,mtime,box,off}
let stage=[],clip=null,t=0,playing=true,yaw=2.3,pitch=.38,zoom=0,fit=0,zoomed=false,mid=[0,0,0],box=null,last=performance.now();
// mat3 helpers (row-major arrays)
const I=[1,0,0,0,1,0,0,0,1];
const mul=(a,b)=>a.map((_,i)=>{let r=(i/3)|0,c=i%3;return a[r*3]*b[c]+a[r*3+1]*b[3+c]+a[r*3+2]*b[6+c]});
const mv=(m,v)=>[m[0]*v[0]+m[1]*v[1]+m[2]*v[2],m[3]*v[0]+m[4]*v[1]+m[5]*v[2],m[6]*v[0]+m[7]*v[1]+m[8]*v[2]];
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]);
function euler(d){let[x,y,z]=d.map(a=>a*Math.PI/180),cx=Math.cos(x),sx=Math.sin(x),cy=Math.cos(y),sy=Math.sin(y),cz=Math.cos(z),sz=Math.sin(z);
 return mul([cz,-sz,0,sz,cz,0,0,0,1],mul([cy,0,sy,0,1,0,-sy,0,cy],[1,0,0,0,cx,-sx,0,sx,cx]))}
function quat(q){let[x,y,z,w]=q,n=Math.hypot(x,y,z,w)||1;x/=n;y/=n;z/=n;w/=n;
 return[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]}
const slerp=(a,b,f)=>{let d=a.reduce((s,x,i)=>s+x*b[i],0);if(d<0){b=b.map(x=>-x);d=-d}
 if(d>.9995)return a.map((x,i)=>x+f*(b[i]-x));let th=Math.acos(Math.min(1,d)),s=Math.sin(th);
 return a.map((x,i)=>(Math.sin((1-f)*th)*x+Math.sin(f*th)*b[i])/s)};
const lerp=(a,b,f)=>a+(b-a)*f;
function poseAt(c,time){let k=c.keyframes;if(!k.length)return{root:[0,0,0],rot:{}};
 let tt=c.loop?time%c.duration:Math.min(time,c.duration),i=0,scl={};
 while(i<k.length-2&&k[i+1].t<tt)i++;let a=k[i],b=k[Math.min(i+1,k.length-1)];
 let f=b.t>a.t?Math.max(0,Math.min(1,(tt-a.t)/(b.t-a.t))):0,f2=f*f*(3-2*f),rot={};
 let names=new Set([...Object.keys(a.bones||{}),...Object.keys(b.bones||{}),...Object.keys(a.quats||{}),...Object.keys(b.quats||{})]);
 for(let n of names){if(a.quats||b.quats)rot[n]=quat(slerp((a.quats||{})[n]||[0,0,0,1],(b.quats||{})[n]||[0,0,0,1],f2));
  else{let ea=(a.bones||{})[n]||[0,0,0],eb=(b.bones||{})[n]||[0,0,0];rot[n]=euler(ea.map((x,j)=>lerp(x,eb[j],f2)))}}
 for(let n in a.scales||{})scl[n]=lerp(a.scales[n],(b.scales||{})[n]??1,f2);
 return{scl,root:(a.rootOffset||[0,0,0]).map((x,j)=>lerp(x,(b.rootOffset||[0,0,0])[j],f2)),rot}}
// ---------- drawing: every part becomes 12 triangles in one buffer, lit here, studded in the shader ----------
const STAGE=[204/255,215/255,238/255],SUN=[-.42,.8,-.43];                      // light from above, front and side
const CORNERS=[];for(let x of[-1,1])for(let y of[-1,1])for(let z of[-1,1])CORNERS.push([x,y,z]);
const QUADS=[[2,6,7,3],[0,2,6,4],[4,6,7,5],[1,5,7,3],[0,1,3,2],[0,4,5,1]];
let verts=new Float32Array(0),count=0,prog,skel,loc=n=>gl.getUniformLocation(prog,n);
function program(v,f){let p=gl.createProgram();for(let[k,src]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){let s=gl.createShader(k);gl.shaderSource(s,'#version 300 es\nprecision highp float;precision highp int;'+src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(p,s)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
if(gl){prog=program(`layout(location=0)in vec3 pos;layout(location=1)in vec4 face;layout(location=2)in vec4 col;
uniform mat3 cam;uniform vec3 mid,view;uniform float shift;uniform int mode;out vec4 f,c;out vec3 w;
void main(){vec3 p=pos;if(mode==1){p.xz+=max(p.y,0.)*vec2(.52,.54);p.y=0.;}w=p;f=face;c=col;p=cam*(p-mid);gl_Position=vec4(p.x*view.x,p.y*view.y+shift,-p.z*view.z,1);gl_PointSize=5.;}`,
`in vec4 f,c;in vec3 w;uniform int mode;uniform float studs,reach;uniform vec3 mid,stage;out vec4 o;
void main(){vec3 k=c.rgb;
 if(mode==1)k=stage*.82;
 else if(mode==2){vec2 g=w.xz/4.,d=fwidth(g),l=1.-smoothstep(vec2(0),d*1.4,abs(fract(g-.5)-.5));float near=1.-smoothstep(.35,1.,length(w.xz-mid.xz)/reach);k=mix(stage,stage*1.07-max(l.x,l.y)*.07*(1.-smoothstep(.1,.4,max(d.x,d.y))),near);}
 else if(mode==0&&c.a*studs>.5){vec2 n=floor(f.zw+.35);if(min(n.x,n.y)>0.){vec2 q=(f.xy/f.zw)*n,e=fract(q)-.5;float px=max(fwidth(q.x),fwidth(q.y)),d=max(abs(e.x),abs(e.y)),
  rim=smoothstep(.24-px,.24+px,d)*(1.-smoothstep(.29-px,.29+px,d));k*=1.+((1.-smoothstep(.24-px,.24+px,d))*.09-rim*.16)*(1.-smoothstep(.12,.4,px));}}
 o=vec4(k,1);}`);
 for(let[i,n,at]of[[0,3,0],[1,4,12],[2,4,28]]){if(!i)gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,44,at)}}
else $('info').textContent='This preview needs WebGL 2. Turn on hardware acceleration in your browser.';
function prepare(j){for(let p of j.parts){let a=p.axes,h=(j.palette||{})[p.color]||p.color||'#ccc';if(!/^#[0-9a-f]{6}$/i.test(h))h='#cccccc';
  p.R=a?[a[0][0],a[1][0],a[2][0],a[0][1],a[1][1],a[2][1],a[0][2],a[1][2],a[2][2]]:euler(p.rot||[0,0,0]);p.rgb=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255)}}
const clipOf=m=>{let c=m.rig.clips||{};return c[clip]||c.idle||Object.values(c)[0]};                 // no such clip: idle along
function solve(rig,c,time){let pose=c?poseAt(c,time):{root:[0,0,0],rot:{}},world={};
 for(let b of rig.bones){let local=pose.rot[b.name]||I,piv=b.pivot,k=(pose.scl||{})[b.name]??1;
  if(b.parent&&world[b.parent]){let pw=world[b.parent];world[b.name]={R:mul(pw.R,local),p:add(pw.p,mv(pw.R,sub(piv,pw.piv).map(x=>x*pw.k))),piv,k:k*pw.k}}
  else world[b.name]={R:local,p:add(piv,pose.root),piv,k}}
 return world}
function room(list){let n=list.reduce((a,m)=>a+m.rig.parts.length*396,0);if(verts.length<n)verts=new Float32Array(n)}
function build(rig,world,off,n){
 rig.parts.forEach(part=>{let w=world[part.bone]||{R:I,p:[0,0,0],piv:[0,0,0],k:1};if(w.k<.02)return;
  let R=mul(w.R,part.R),mid=add(add(w.p,off),mv(w.R,sub(part.pos,w.piv).map(x=>x*w.k))),wedge=part.shape=='Wedge',s=part.size.map(x=>x/2*w.k);
  let P=CORNERS.map(([x,y,z])=>add(mid,mv(R,[x*s[0],(wedge&&y>0&&z<0?-1:y)*s[1],z*s[2]])));
  for(let q of QUADS){let[a,b,c,d]=q.map(k=>P[k]),e=sub(c,a),g=sub(d,b),N=[e[1]*g[2]-e[2]*g[1],e[2]*g[0]-e[0]*g[2],e[0]*g[1]-e[1]*g[0]],len=Math.hypot(...N);if(len<1e-9)continue;
   let out=a.reduce((v,x,k)=>v+((x+c[k])/2-mid[k])*N[k],0)<0?-1:1;N=N.map(x=>x/len*out);
   let light=part.material=='Neon'?1.08:.6+.46*Math.max(0,N[0]*SUN[0]+N[1]*SUN[1]+N[2]*SUN[2])+.1*N[1],U=Math.hypot(...sub(b,a))/w.k,V=Math.hypot(...sub(d,a))/w.k,uv=[[0,0],[U,0],[U,V],[0,V]],pts=[a,b,c,d];
   for(let k of[0,1,2,0,2,3]){verts.set(pts[k],n);verts[n+3]=uv[k][0];verts[n+4]=uv[k][1];verts[n+5]=U;verts[n+6]=V;for(let m=0;m<3;m++)verts[n+7+m]=part.rgb[m]*light;verts[n+10]=part.studs&&!wedge?1:0;n+=11}}});
 return n}
function measure(m){                                                         // room for every clip, so nothing leaves the frame
 let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],all=Object.values(m.rig.clips||{});room([m]);
 for(let c of all.length?all:[null])for(let f of[0,.25,.5,.75]){let n=build(m.rig,solve(m.rig,c,c?f*c.duration:0),[0,0,0],0);for(let i=0;i<n;i+=11)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],verts[i+k]);hi[k]=Math.max(hi[k],verts[i+k])}}
 m.box=[lo,hi]}
function arrange(){                                                          // side by side at true size, one gap apart
 let x=0,gap=Math.max(1,...stage.map(m=>(m.box[1][0]-m.box[0][0])*.15));
 for(let m of stage){let[lo,hi]=m.box;m.off=[x-lo[0],0,-(lo[2]+hi[2])/2];x+=hi[0]-lo[0]+gap}
 box=[0,1].map(e=>[0,1,2].map(k=>Math[e?'max':'min'](...stage.map(m=>m.box[e][k]+m.off[k]))));mid=box[0].map((v,i)=>(v+box[1][i])/2);room(stage);zoomed=false}
function draw(now){requestAnimationFrame(draw);let dt=(now-last)/1000;last=now;if(!stage.length||!gl)return;
 let c=clipOf(stage[0]),r=devicePixelRatio,W=cv.clientWidth,H=cv.clientHeight,dock=$('dock').offsetHeight+20,top=70,free=H-dock-top;if(playing&&c)t+=dt;
 let at=c?.duration?t%c.duration:0;$('scrub').value=c?.duration?at/c.duration:0;$('time').textContent=c?`${at.toFixed(1)} / ${c.duration.toFixed(1)} s`:'';
 if(cv.width!=Math.round(W*r)||cv.height!=Math.round(H*r)){cv.width=Math.round(W*r);cv.height=Math.round(H*r)}
 let cam=mul(euler([pitch*57.3,0,0]),euler([0,yaw*57.3,0])),span=Math.hypot(...sub(box[1],box[0]));
 let pts=CORNERS.map(q=>mv(cam,q.map((v,i)=>v*(box[1][i]-box[0][i])/2))),wide=k=>2*Math.max(...pts.map(p=>p[k]));
 if(!zoomed)zoom=fit=Math.min(W*.92/wide(0),free/wide(1));
 let worlds=stage.map(m=>solve(m.rig,clipOf(m),t)),end=0;stage.forEach((m,i)=>end=build(m.rig,worlds[i],m.off,end));count=end/11;gl.viewport(0,0,cv.width,cv.height);gl.clearColor(...STAGE,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.useProgram(prog);
 gl.uniformMatrix3fv(loc('cam'),true,cam);gl.uniform3fv(loc('mid'),mid);gl.uniform3f(loc('view'),2*zoom/W,2*zoom/H,1/(span*6));gl.uniform1f(loc('shift'),(dock-top)/H);
 gl.uniform3fv(loc('stage'),STAGE);gl.uniform1f(loc('studs'),+$('studs').checked);gl.uniform1f(loc('reach'),span*1.6);
 let show=(mode,data,n,kind=gl.TRIANGLES)=>{gl.uniform1i(loc('mode'),mode);if(data)gl.bufferData(gl.ARRAY_BUFFER,data,gl.DYNAMIC_DRAW);gl.drawArrays(kind,0,n)};
 let flat=(p,c=[0,0,0])=>[...p,0,0,0,0,...c,0];
 gl.disable(gl.DEPTH_TEST);
 if(pitch>0){let e=span*2,q=[[-e,-e],[e,-e],[e,e],[-e,-e],[e,e],[-e,e]].flatMap(([x,z])=>flat([mid[0]+x,0,mid[2]+z]));show(2,new Float32Array(q),6)}
 gl.bufferData(gl.ARRAY_BUFFER,verts.subarray(0,count*11),gl.DYNAMIC_DRAW);if(pitch>0)show(1,null,count);
 gl.enable(gl.DEPTH_TEST);show(0,null,count);
 if($('bones').checked){gl.disable(gl.DEPTH_TEST);let ink=[.04,.06,.13],dots=[],lines=[];stage.forEach((m,i)=>{let at=n=>add(worlds[i][n].p,m.off);for(let b of m.rig.bones){dots.push(...flat(at(b.name),ink));if(worlds[i][b.parent])lines.push(...flat(at(b.name),ink),...flat(at(b.parent),ink))}});
  show(3,new Float32Array(lines),lines.length/11,gl.LINES);show(3,new Float32Array(dots),dots.length/11,gl.POINTS)}}
function setPlaying(on){playing=on;$('play').setAttribute('aria-label',on?'Pause':'Play');$('icon').setAttribute('d',on?'M4 2h4v14H4zM10 2h4v14h-4z':'M4 2l12 7-12 7z')}
const say=text=>$('info').textContent=text;
async function get(url){let j=await(await fetch(url)).json();if(j.error)throw Error(j.error);return j}
async function fill(m){                                                      // read or refresh one model; true when it changed
 let j=await get('/model?'+new URLSearchParams({id:m.id,since:m.mtime||''}));if(j.same)return false;
 prepare(j);Object.assign(m,{rig:j,mtime:j._mtime,id:j._id});measure(m);return true}
function refresh(){                                                          // stage changed: positions, title, clip buttons, menu ticks
 arrange();let names=stage.map(m=>(m.rig.meta||{}).name||'Voxel'),clips=[...new Set(stage.flatMap(m=>Object.keys(m.rig.clips||{})))];
 $('name').textContent=names.length>1?names.length+' models':names[0];document.title=names.join(', ')+' · Dev District';
 if(!clips.includes(clip))clip=clips[0];
 $('clips').replaceChildren(...clips.map(n=>{let b=document.createElement('button');b.textContent=n;b.setAttribute('aria-pressed',n==clip);
  b.onclick=()=>{clip=n;t=0;setPlaying(true);for(let x of $('clips').children)x.setAttribute('aria-pressed',x==b)};return b}));
 tick()}
const summary=()=>stage.reduce((a,m)=>a+m.rig.parts.length,0)+' parts'+(stage.length>1?': '+stage.map(m=>(m.rig.meta||{}).name).join(', '):', '+stage[0].rig.bones.length+' bones');
async function show(id,beside){try{let m={id};await fill(m);stage=beside?[...stage.filter(x=>x.id!=m.id),m]:[m];refresh();say(summary())}catch(e){say("Couldn't open that model: "+e.message)}}
let lost=false;
async function poll(){
 try{if(!stage.length)await show('');else{let changed=false;for(let m of[...stage])changed=await fill(m)||changed;if(changed)refresh();if((changed||lost)&&gl)say(summary());lost=false}}
 catch(e){lost=true;say(e instanceof TypeError?'Lost the viewer server. Run viewer.py again.':"Can't read the model yet: "+e.message)}
 setTimeout(poll,600)}
// ---------- model menu ----------
function el(tag,cls,text){let e=document.createElement(tag);e.className=cls;e.textContent=text;return e}
function tick(){for(let li of $('list').children){let on=stage.some(m=>m.id==li.dataset.id),[go,add]=li.children,name=go.firstChild.textContent;li.className=on?'on':'';go.setAttribute('aria-current',on);
 add.disabled=on&&stage.length==1;add.setAttribute('aria-label',(on?'Remove ':'Add ')+name);add.title=on?'Remove from the stage':'Add beside the others';add.firstChild.firstChild.setAttribute('d',on?'M3 8h10':'M8 3v10M3 8h10')}}
async function menu(open){$('menu').hidden=!open;$('pick').setAttribute('aria-expanded',open);if(!open)return;
 if(!$('list').children.length)$('hint').textContent='Looking for models';
 try{let all=await get('/models');$('hint').textContent=all.length>1?'Pick a model to switch to it, or + to add it beside the others.':'No other models in this folder. Start viewer.py with --models and a folder to see more.';
  $('list').replaceChildren(...all.map(m=>{let li=el('li','',''),go=el('button','go',''),add=el('button','add','');li.dataset.id=m.id;
   go.append(el('b','',m.name),el('small','',`${new Date(m.time*1000).toLocaleDateString(undefined,{day:'numeric',month:'short'})}, ${m.parts} parts, ${m.folder=='.'?'this folder':m.folder.split('/').pop()}`));go.title=m.folder;
   add.innerHTML='<svg width=16 height=16 viewBox="0 0 16 16" fill=none stroke=currentColor stroke-width=2.4 stroke-linecap=round aria-hidden=true><path /></svg>';
   go.onclick=()=>{show(m.id);menu(false);$('pick').focus()};
   add.onclick=()=>{if(stage.some(x=>x.id==m.id)){stage=stage.filter(x=>x.id!=m.id);refresh();say(summary())}else show(m.id,true)};
   li.append(go,add);return li}));tick()}
 catch(e){$('hint').textContent="Couldn't list the models: "+e.message}}
$('pick').onclick=()=>menu($('menu').hidden);addEventListener('keydown',e=>{if(e.key=='Escape'&&!$('menu').hidden){menu(false);$('pick').focus()}});
setPlaying(true);poll();requestAnimationFrame(draw);
let drag=null;cv.onpointerdown=e=>{menu(false);drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)};cv.onpointerup=cv.onpointercancel=()=>drag=null;
cv.onpointermove=e=>{if(drag){zoomed=true;yaw+=(e.clientX-drag[0])*.01;pitch=Math.max(-.2,Math.min(1.3,pitch+(e.clientY-drag[1])*.01));drag=[e.clientX,e.clientY]}};
cv.onwheel=e=>{e.preventDefault();zoomed=true;zoom=Math.max(fit*.4,Math.min(fit*12,zoom*(e.deltaY<0?1.1:.9)))};
$('play').onclick=()=>setPlaying(!playing);
$('scrub').oninput=e=>{let c=stage.length&&clipOf(stage[0]);if(c){t=e.target.value*c.duration*.9999;setPlaying(false)}};   // .9999: the very end would wrap to the start
</script>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        url = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(url.query).items()}; kind = 'application/json'
        if url.path in ('/models', '/model'):
            try: body = models() if url.path == '/models' else model(q.get('id'), q.get('since'))
            except Exception as e: body = {'error': str(e)}
            body = json.dumps(body).encode()
        elif url.path in BRAND and (HERE / 'assets/brand' / url.path[1:]).is_file():
            body = (HERE / 'assets/brand' / url.path[1:]).read_bytes(); kind = 'image/png'
        elif url.path == '/': body = PAGE.encode(); kind = 'text/html; charset=utf-8'
        else: return self.send_error(404)
        self.send_response(200); self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', str(len(body)))
        self.end_headers(); self.wfile.write(body)

if __name__ == '__main__':
    url = f'http://127.0.0.1:{A.port}'
    print(f'Voxel viewer {url}  rig={RIG}  (Ctrl+C stop)')
    if not A.no_open: webbrowser.open(url)
    ThreadingHTTPServer(('127.0.0.1', A.port), H).serve_forever()
