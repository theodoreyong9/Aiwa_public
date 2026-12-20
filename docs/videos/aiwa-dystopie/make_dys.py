#!/usr/bin/env python3
"""Writes dys.html: the page of the scenes of « Le recommencement » that are not the presentation film, made with the page of the presentation film itself (aiwa-real/video.html): its own drawing
functions (orbs, sealed contexts, rings, brackets, tracked lights), its own grain, vignette, shake and header, over the same kind of picture: the 3D shots of the kit (Blender, shots.py), graded by the
same chain. Nothing is imitated: what is drawn here is drawn by the same code, on the same kind of base.
  python3 make_dys.py        -> dys.html (reads ../aiwa-real/video.html)"""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(HERE, "..", "aiwa-real", "video.html")).read().split("\n")

def block(name):
    for i, l in enumerate(L):
        if l.startswith("function " + name + "("):
            j = i + 1
            while j < len(L) and (L[j].startswith(" ") or L[j].startswith("\t")): j += 1
            return "\n".join(L[i:j])
    raise KeyError(name)

consts = "\n".join(L[14:19]) + "\n" + [l for l in L if l.startswith("const E=")][0] + "\n"
noise = [l for l in L if l.startswith("const noise=")][0]
wipes = [l for l in L if l.startswith("const WIPES=")][0]
helpers = "const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));\n" + wipes + "\n" + "\n".join(block(n) for n in ["glowRect", "orb", "font", "T", "strike", "link", "packet", "ring", "chip", "backdrop", "hud", "post", "shake", "ctr", "baseDraw", "glowBase", "shade", "bracket", "callout", "tracksNow", "netLinks", "liquidWipe"])

page = '''<!doctype html>
<!-- « Le recommencement » : les scènes des voix, faites avec la page de la vidéo de présentation (aiwa-real/video.html) : ses fonctions de dessin, son grain, sa vignette, ses secousses, son en-tête,
     sur des plans 3D rendus par le même outil (Blender, shots.py) et étalonnés par la même chaîne. Ecrit par make_dys.py. Le plan (quelle scène, quand) vient de anim-plan.js (remix2.py).
     Rendu : node skills/kit/video-kit/src/cli.js render docs/videos/aiwa-dystopie/dys.html OUT --seconds=TOTAL --fps=24 --width=1920 --height=1080 -->
<html lang="en"><head><meta charset="utf-8">
<style>
@font-face{font-family:'Geist';font-weight:600;src:url(../aiwa-real/fonts/geist-sans-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Geist';font-weight:500;src:url(../aiwa-real/fonts/geist-sans-latin-500-normal.woff2) format('woff2')}
@font-face{font-family:'GeistMono';font-weight:400;src:url(../aiwa-real/fonts/geist-mono-latin-400-normal.woff2) format('woff2')}
html,body{margin:0;background:#050408;overflow:hidden}canvas{display:block}
</style></head><body><canvas id="c" width="1920" height="1080"></canvas>
<script src="../aiwa-real/tracks.js"></script>
<script src="anim-plan.js"></script>
<script>
''' + consts + noise + '''
let HITS=[];let TOTAL=60;
const loadImg=src=>new Promise(r=>{const im=new Image();im.onload=()=>r(im);im.onerror=()=>r(null);im.src=src});
let BASE=null;
window.READY=Promise.all([document.fonts.load('600 40px Geist'),document.fonts.load('400 30px GeistMono')]);
''' + helpers + '''
// ---------- the scenes: the 3D shot of each line, and what the page of the presentation film puts over its own (nothing but its light, grain, vignette, shake and header)
const SCN={
  interface:{dir:'base-dys',n:78},direct:{dir:'base-dys',n:88},vanish:{dir:'base-dys',n:73},itself:{dir:'base-dys',n:83},server:{dir:'base-dys',n:153},inference:{dir:'base-dys',n:63},
  unpredictable:{dir:'base-dys',n:53},science:{dir:'base-dys',n:78},economy:{dir:'base-dys',n:68},amplify:{dir:'base-dys',n:68},
  give:{dir:'../aiwa-real/base-metal',name:'give',n:125,off:.8},begin:{dir:'../aiwa-real/base-metal',name:'aiwa',n:125,off:.4},everyone:{dir:'../aiwa-real/base',name:'os',n:186,off:.3}};
function drawScene(name,l,t){
  if(name==='everyone'){baseDraw();c.fillStyle='rgba(5,4,8,.2)';c.fillRect(0,0,W,H);glowBase(.5,20);
    const ns=tracksNow(TRACKS.chi,l);c.save();netLinks(ns,3,260,t,CYAN,.5);
    for(const n of ns){const col=[PINK,CYAN,VIOLET,GOLD][n.id%4],r=6+Math.min(8,(n.b-150)/12);orb(n.x,n.y,r,col,{a:n.a*E.o3(P(l,n.id*.004,n.id*.004+.3)||1),t:t+n.id,amp:1,glow:.9})}c.restore();return}
  baseDraw();glowBase(.35,24);shade(0,260,.3,0);shade(H*.7,H,0,.5)}
window.TOTAL_SECONDS=(window.APLAN&&window.APLAN.total)||60;
const baseOf=async(w,t)=>{const sc=SCN[w.scene],l=t-w.t0,li=Math.max(0,Math.min(sc.n-1,Math.round((l+(sc.off||0))*30)));return loadImg(`${sc.dir}/${sc.name||w.scene}/${String(li).padStart(5,'0')}.jpg`)};
window.render=async function(t){c.setTransform(1,0,0,1,0,0);c.fillStyle='#050408';c.fillRect(0,0,W,H);
  const A=window.APLAN||{windows:[]};TOTAL=A.total||60;HITS=A.windows.map(w=>w.t0);
  const ws=A.windows,HW=.22;let k=-1;for(let j=1;j<ws.length;j++){if(Math.abs(t-ws[j].t0)<HW&&Math.abs(ws[j].t0-ws[j-1].t1)<.6){k=j;break}}
  const w=ws.find(x=>t>=x.t0&&t<x.t1);if(!w&&k<0)return;
  const [sx,sy]=shake(t);
  const mk=(ww,img)=>()=>{BASE=img;const l=Math.max(0,t-ww.t0);c.save();c.translate(sx,sy);const z=1+.014*l;c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2);drawScene(ww.scene,l,t);c.restore()};
  if(k>0){const a=await baseOf(ws[k-1],t),b=await baseOf(ws[k],t);liquidWipe(mk(ws[k-1],a),mk(ws[k],b),(t-(ws[k].t0-HW))/(2*HW),k+2,t)}
  else{const img=await baseOf(w,t);mk(w,img)()}
  post(t);hud(t)};
</script></body></html>
'''
open(os.path.join(HERE, "dys.html"), "w").write(page)
print("dys.html", len(page))
