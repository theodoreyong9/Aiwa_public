(function(){
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,root=document.documentElement;
  var $=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s));};
  /* language: English by default, French with the button (remembered); every text with a French twin is swapped */
  var btn=document.getElementById('lang');
  function apply(lang){
    $('[data-fr]').forEach(function(el){
      if(el.getAttribute('data-en')===null) el.setAttribute('data-en',el.innerHTML);
      el.innerHTML=lang==='fr'?el.getAttribute('data-fr'):el.getAttribute('data-en');
    });
    root.lang=lang; if(window.AIWA_TITLE) document.title=window.AIWA_TITLE[lang];
    if(window.AIWA_KIN) window.AIWA_KIN();
    if(btn) btn.textContent=lang==='fr'?'EN':'FR';
  }
  var now='en'; try{ if(localStorage.getItem('aiwa.lang')==='fr') now='fr'; }catch(e){}
  if(now==='fr') apply('fr');
  if(btn) btn.addEventListener('click',function(){ now=now==='fr'?'en':'fr'; apply(now); try{ localStorage.setItem('aiwa.lang',now); }catch(e){} });
  /* reveal on scroll */
  var rv=$('.rv,.cross');
  if(!('IntersectionObserver' in window)||reduce){ rv.forEach(function(t){t.classList.add('in');}); }
  else{ var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.15}); rv.forEach(function(t){io.observe(t);}); }
  /* pointer: the whole page leans a little toward it (the face, the words) */
  var tx=0,ty=0,cx=0,cy=0,raf=0;
  function lean(){ cx+=(tx-cx)*.08; cy+=(ty-cy)*.08; root.style.setProperty('--mx',cx.toFixed(3)); root.style.setProperty('--my',cy.toFixed(3)); raf=(Math.abs(tx-cx)+Math.abs(ty-cy)>.002)?requestAnimationFrame(lean):0; }
  if(!reduce) addEventListener('pointermove',function(e){ tx=e.clientX/innerWidth*2-1; ty=e.clientY/innerHeight*2-1; if(!raf) raf=requestAnimationFrame(lean); var s=e.target.closest&&e.target.closest('.spot'); if(s){ var r=s.getBoundingClientRect(); s.style.setProperty('--sx',(e.clientX-r.left)+'px'); s.style.setProperty('--sy',(e.clientY-r.top)+'px'); } },{passive:true});
  /* scenes: the scroll plays them (--p from 0 to 1 while the stage is pinned) */
  var scenes=$('.scene'),bar=document.getElementById('bar'),tick=false;
  scenes.forEach(function(s){ if(s.getAttribute('data-h')){ var dh=parseFloat(s.getAttribute('data-h')); s.style.setProperty('--h',dh+'vh'); s.style.setProperty('--w','calc(100vw + '+(dh-100)+'vh)'); } });
  /* one scene at one value of p: the captions, the examples and the dots follow it */
  function setP(s,p){
    s.style.setProperty('--p',p.toFixed(4));
    var caps=$('.cap',s),exs=$('.ex',s),n=Math.max(caps.length,exs.length),i=Math.min(n-1,Math.floor(p*n*.999));
    if(reduce) i=n-1;
    caps.forEach(function(c,k){c.classList.toggle('on',k===i);});
    exs.forEach(function(c,k){c.classList.toggle('on',k===i);});
    $('.dots i',s).forEach(function(d,k){d.classList.toggle('on',k<=i);});
  }
  var HS=/\bh(strip|cols)\b/.test(root.className);
  function frame(){
    tick=false;
    var h=HS?root.scrollWidth-innerWidth:root.scrollHeight-innerHeight,sc=HS?scrollX:scrollY; if(bar) bar.style.transform='scaleX('+(h>0?Math.min(1,sc/h):0)+')';
    if(HS) return;
    scenes.forEach(function(s){
      var r=s.getBoundingClientRect(),span=r.height-innerHeight,p=span>0?Math.min(1,Math.max(0,-r.top/span)):1;
      if(reduce) p=1;
      setP(s,p);
    });
  }
  /* the strip: a scene is one screen and plays by itself, in time, while it is in front: the scroll is never held back by an animation (it goes where the finger goes, and snaps to a screen) */
  if(HS){
    scenes.forEach(function(s){ setP(s,reduce?1:0); });
    (function loopHS(now){
      scenes.forEach(function(s){
        var r=s.getBoundingClientRect();
        if(r.left>=innerWidth||r.right<=0){ if(s._t0!=null){ s._t0=null; setP(s,reduce?1:0); } return; }
        if(reduce) return;
        if(r.left<innerWidth*.7&&r.right>innerWidth*.3){
          if(s._t0==null) s._t0=now;
          var n=Math.max($('.cap',s).length,$('.ex',s).length,1),dur=Math.max(5200,n*3300);
          setP(s,Math.min(1,(now-s._t0)/dur));
        }
      });
      window.dispatchEvent(new Event('aiwa-tick'));
      requestAnimationFrame(loopHS);
    })(performance.now());
  }
  addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(frame); } },{passive:true}); addEventListener('resize',frame); frame();
  /* the field: contexts drifting in the dark, drawn toward whoever looks */
  var cv=document.getElementById('field');
  if(cv&&cv.getContext){
    var g=cv.getContext('2d'),W=0,H=0,dpr=Math.min(devicePixelRatio||1,1.5),P=[],run=true,N=70;
    function size(){ var b=cv.getBoundingClientRect(); W=b.width; H=b.height; cv.width=W*dpr; cv.height=H*dpr; g.setTransform(dpr,0,0,dpr,0,0); }
    function init(){ size(); P=[]; for(var i=0;i<N;i++) P.push({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.25,vy:(Math.random()-.5)*.25,c:Math.random()<.5?'244,123,203':(Math.random()<.5?'139,80,216':'85,217,237')}); }
    function draw(){
      if(!run){ return; }
      g.clearRect(0,0,W,H);
      var mx=(cx+1)/2*W,my=(cy+1)/2*H;
      for(var i=0;i<P.length;i++){ var a=P[i]; a.x+=a.vx; a.y+=a.vy; var dx=mx-a.x,dy=my-a.y,d=Math.sqrt(dx*dx+dy*dy)+1; if(d<260){ a.x+=dx/d*.35; a.y+=dy/d*.35; }
        if(a.x<0)a.x=W; if(a.x>W)a.x=0; if(a.y<0)a.y=H; if(a.y>H)a.y=0;
        g.fillStyle='rgba('+a.c+',.85)'; g.beginPath(); g.arc(a.x,a.y,1.6,0,6.3); g.fill();
        for(var j=i+1;j<P.length;j++){ var b=P[j],ex=a.x-b.x,ey=a.y-b.y,dd=ex*ex+ey*ey; if(dd<16000){ g.strokeStyle='rgba('+a.c+','+(0.22*(1-dd/16000)).toFixed(3)+')'; g.lineWidth=1; g.beginPath(); g.moveTo(a.x,a.y); g.lineTo(b.x,b.y); g.stroke(); } } }
      requestAnimationFrame(draw);
    }
    init(); addEventListener('resize',init);
    if('IntersectionObserver' in window) new IntersectionObserver(function(es){ var v=es[0].isIntersecting; if(v&&!run){ run=true; draw(); } run=v; }).observe(cv);
    if(reduce){ run=true; draw(); run=false; } else draw();
  }
})();
/* ===== second pass: WebGL ground, ring of particles, kinetic letters, intro, cursor ===== */
(function(){
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,root=document.documentElement;
  var $=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s));};
  /* intro: a counter, once per visit (never with reduced motion) */
  var hero=document.querySelector('.hero');
  var seen=false; try{ seen=sessionStorage.getItem('aiwa.intro')==='1'; }catch(e){}
  if(hero&&!seen&&!reduce&&window.top===window){
    var iv=document.createElement('div'); iv.id='intro'; iv.innerHTML='<span class="n">000</span><span class="l">'+(document.documentElement.lang==='fr'?'contextes · scellés · à toi':'contexts · sealed · yours')+'</span>'; document.body.appendChild(iv);
    var n=iv.querySelector('.n'),t0=performance.now();
    setTimeout(function(){ if(iv.parentNode){ iv.classList.add('gone'); setTimeout(function(){ if(iv.parentNode){ iv.remove(); kin(); } },900); } },2400); /* never keeps the screen: a page that is not drawn yet (a pager, a hidden view) must not stay covered */
    (function step(now){ var p=Math.min(1,(now-t0)/1100); n.textContent=String(Math.round(p*100)).padStart(3,'0'); if(p<1) requestAnimationFrame(step); else { iv.classList.add('gone'); setTimeout(function(){ iv.remove(); kin(); },850); try{ sessionStorage.setItem('aiwa.intro','1'); }catch(e){} } })(t0);
  }
  /* kinetic letters on the headline */
  function kin(){ $('.kin').forEach(function(k){ if(!k.dataset.split){ k.dataset.split=1; walk(k); } requestAnimationFrame(function(){ k.classList.add('in'); }); }); }
  function gcol(p){ var a=[244,123,203],b=[139,80,216],c=[85,217,237],u=p<.55?[a,b,p/.55]:[b,c,(p-.55)/.45]; var x=u[0],y=u[1],k=u[2]; return 'rgb('+Math.round(x[0]+(y[0]-x[0])*k)+','+Math.round(x[1]+(y[1]-x[1])*k)+','+Math.round(x[2]+(y[2]-x[2])*k)+')'; }
  var CI=0;
  function walk(el){
    var inG=!!(el.closest&&el.closest('.g')); var total=(el.textContent||'').replace(/\s/g,'').length,idx=0;
    (function go(node){
      Array.prototype.slice.call(node.childNodes).forEach(function(nd){
        if(nd.nodeType===3){ var f=document.createDocumentFragment(); nd.textContent.split('').forEach(function(c){ if(/\s/.test(c)){ f.appendChild(document.createTextNode(c)); return; } var w=document.createElement('span'); w.className='ch'; w.textContent=c; w.style.transitionDelay=((CI++)*0.03)+'s'; if(inG) w.style.color=gcol(idx/Math.max(1,total-1)); idx++; f.appendChild(w); }); nd.parentNode.replaceChild(f,nd); }
        else if(nd.nodeType===1&&!nd.classList.contains('ch')) go(nd);
      });
    })(el);
  }
  window.AIWA_KIN=function(){ $('.kin').forEach(function(k){ k.removeAttribute('data-split'); k.classList.remove('in'); }); kin(); };
  if(!document.getElementById('intro')) kin();
  /* the cursor */
  var cur=document.getElementById('cur');
  if(cur&&!reduce&&matchMedia('(hover:hover)').matches){
    var cx=0,cy=0,tx=0,ty=0; addEventListener('pointermove',function(e){ tx=e.clientX; ty=e.clientY; cur.classList.add('on'); var a=e.target.closest&&e.target.closest('a,button,.face,.spot,.file,.cand'); cur.classList.toggle('big',!!a); },{passive:true});
    (function mv(){ cx+=(tx-cx)*.22; cy+=(ty-cy)*.22; cur.style.transform='translate('+cx+'px,'+cy+'px)'; requestAnimationFrame(mv); })();
  }
  /* WebGL ground of the hero: a slow warped field of the three colours, leaning toward the pointer */
  var gl=document.getElementById('gl');
  if(gl&&!reduce){
    var ctx=gl.getContext('webgl',{antialias:false,alpha:false});
    if(ctx){
      var vs='attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
      var fs='precision mediump float;uniform vec2 r;uniform float t;uniform vec2 m;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.02;a*=.5;}return v;}void main(){vec2 uv=gl_FragCoord.xy/r;vec2 p=(uv-.5)*vec2(r.x/r.y,1.);p+=(m-.5)*.18;float q=fbm(p*2.2+t*.05);float w=fbm(p*2.2+q*2.4+vec2(t*.07,-t*.05));vec3 pink=vec3(.96,.48,.8),vio=vec3(.55,.31,.85),cy=vec3(.33,.85,.93),ink=vec3(.02,.016,.03);vec3 c=mix(ink,vio,smoothstep(.35,.9,w)*.85);c=mix(c,pink,smoothstep(.5,1.,q)*.6*smoothstep(.1,.8,1.-uv.x+.2));c=mix(c,cy,smoothstep(.72,1.,w*q*1.9)*.3);float v=smoothstep(1.25,.15,length(uv-.5)*1.45);gl_FragColor=vec4(c*v+ink*(1.-v),1.);}';
      function sh(type,src){ var s=ctx.createShader(type); ctx.shaderSource(s,src); ctx.compileShader(s); return s; }
      var pr=ctx.createProgram(); ctx.attachShader(pr,sh(ctx.VERTEX_SHADER,vs)); ctx.attachShader(pr,sh(ctx.FRAGMENT_SHADER,fs)); ctx.linkProgram(pr);
      if(ctx.getProgramParameter(pr,ctx.LINK_STATUS)){
        ctx.useProgram(pr); var buf=ctx.createBuffer(); ctx.bindBuffer(ctx.ARRAY_BUFFER,buf); ctx.bufferData(ctx.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),ctx.STATIC_DRAW);
        var loc=ctx.getAttribLocation(pr,'a'); ctx.enableVertexAttribArray(loc); ctx.vertexAttribPointer(loc,2,ctx.FLOAT,false,0,0);
        var ur=ctx.getUniformLocation(pr,'r'),ut=ctx.getUniformLocation(pr,'t'),um=ctx.getUniformLocation(pr,'m'),on=true,st=performance.now();
        function fit(){ var b=gl.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,1.25)*0.6; gl.width=Math.max(2,b.width*d); gl.height=Math.max(2,b.height*d); ctx.viewport(0,0,gl.width,gl.height); }
        fit(); addEventListener('resize',fit); root.classList.add('gl');
        if('IntersectionObserver' in window) new IntersectionObserver(function(es){ on=es[0].isIntersecting; }).observe(gl);
        (function draw(){ if(on){ ctx.uniform2f(ur,gl.width,gl.height); ctx.uniform1f(ut,(performance.now()-st)/1000); var mxv=parseFloat(getComputedStyle(root).getPropertyValue('--mx'))||0,myv=parseFloat(getComputedStyle(root).getPropertyValue('--my'))||0; ctx.uniform2f(um,(mxv+1)/2,1-(myv+1)/2); ctx.drawArrays(ctx.TRIANGLE_STRIP,0,4); } requestAnimationFrame(draw); })();
      }
    }
  }
  /* the ring: particles breathing around the face, like a voice */
  var rc=document.getElementById('ring');
  if(rc&&rc.getContext&&!reduce){
    var g=rc.getContext('2d'),dpr=Math.min(devicePixelRatio||1,1.5),W=0,H=0,P=[],run=true;
    function size(){ var b=rc.getBoundingClientRect(); W=b.width; H=b.height; rc.width=W*dpr; rc.height=H*dpr; g.setTransform(dpr,0,0,dpr,0,0); }
    size(); addEventListener('resize',size);
    for(var i=0;i<160;i++) P.push({a:Math.random()*6.283,r:.42+Math.random()*.16,s:(Math.random()-.5)*.003,z:Math.random(),c:Math.random()<.6?'244,123,203':(Math.random()<.5?'139,80,216':'85,217,237')});
    if('IntersectionObserver' in window) new IntersectionObserver(function(es){ run=es[0].isIntersecting; }).observe(rc);
    (function d(tm){ if(run){ g.clearRect(0,0,W,H); var cx=W*.5,cy=H*.4,R=Math.min(W,H)*.5,tt=tm/1000; var breathe=1+.05*Math.sin(tt*2.2)+.03*Math.sin(tt*5.1);
      P.forEach(function(p){ p.a+=p.s; var rr=R*p.r*breathe*(1+.06*Math.sin(tt*3+p.a*5)); var x=cx+Math.cos(p.a)*rr*1.0,y=cy+Math.sin(p.a)*rr*1.12; g.fillStyle='rgba('+p.c+','+(0.25+.6*p.z).toFixed(2)+')'; g.beginPath(); g.arc(x,y,.8+p.z*1.8,0,6.3); g.fill(); }); }
      requestAnimationFrame(d); })(0);
  }
})();

/* ===== the 3D sequences: images rendered in Blender, played by the scroll (cross-faded so that few images move smoothly) ===== */
(function(){
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  var cvs=Array.prototype.slice.call(document.querySelectorAll('canvas.vseq'));
  function pad(i){ return (i<10?'0':'')+i; }
  cvs.forEach(function(cv){
    var dir=cv.getAttribute('data-seq'),n=parseInt(cv.getAttribute('data-n'),10)||1,from=parseFloat(cv.getAttribute('data-from')||'0'),self=cv.getAttribute('data-self')==='1';
    var scene=cv.closest('.scene'),host=scene||cv.closest('section')||cv.parentNode,ctx=cv.getContext('2d'),imgs=[],started=false,p=reduce?1:0,dpr=Math.min(devicePixelRatio||1,1.5),W=0,H=0;
    function size(){ var b=cv.getBoundingClientRect(); W=Math.max(2,Math.round(b.width*dpr)); H=Math.max(2,Math.round(b.height*dpr)); if(cv.width!==W||cv.height!==H){ cv.width=W; cv.height=H; } }
    function draw(){
      if(!started) return; size(); ctx.clearRect(0,0,W,H);
      var q=from+(1-from)*p, f=Math.max(0,Math.min(1,q))*(n-1), i=Math.floor(f), t=f-i;
      function put(im,a){ if(!im||!im.complete||!im.naturalWidth) return; ctx.globalAlpha=a; var r=Math.max(W/im.naturalWidth,H/im.naturalHeight),w=im.naturalWidth*r,h=im.naturalHeight*r; ctx.drawImage(im,(W-w)/2,(H-h)/2,w,h); }
      put(imgs[i],1); if(t>.02&&i+1<n) put(imgs[i+1],t); ctx.globalAlpha=1;
    }
    function load(){ if(started) return; started=true; for(var i=0;i<n;i++){ var im=new Image(); im.decoding='async'; im.onload=draw; im.src='seq/'+dir+'/'+pad(i)+'.webp'; imgs.push(im); } draw(); }
    cv._set=function(np){ p=np; draw(); };
    if('IntersectionObserver' in window){ new IntersectionObserver(function(es){ if(es[0].isIntersecting) load(); },{rootMargin:/\bh(strip|cols)\b/.test(document.documentElement.className)?'0px 160%':'160% 0px'}).observe(host); } else load();
    addEventListener('resize',draw);
    if(self){ cv._self=function(){ var r=host.getBoundingClientRect(),v=/\bh(strip|cols)\b/.test(document.documentElement.className)?(innerWidth-r.left)/(r.width+innerWidth):(innerHeight-r.top)/(r.height+innerHeight); cv._set(Math.max(0,Math.min(1,v*1.2))); }; }
  });
  var tick=false,tc=document.getElementById('tc');
  function upd(){
    tick=false;
    document.querySelectorAll('.scene').forEach(function(s){ var v=parseFloat(s.style.getPropertyValue('--p'))||0; Array.prototype.forEach.call(s.querySelectorAll('canvas.vseq'),function(c){ if(c._set) c._set(reduce?1:v); }); });
    cvs.forEach(function(c){ if(c._self) c._self(); });
    if(tc){ var HS2=/\bh(strip|cols)\b/.test(document.documentElement.className),h=HS2?document.documentElement.scrollWidth-innerWidth:document.documentElement.scrollHeight-innerHeight,s=Math.round((h>0?Math.min(1,(HS2?scrollX:scrollY)/h):0)*5900); tc.textContent='00:'+String(Math.floor(s/100)).padStart(2,'0')+':'+String(s%100).padStart(2,'0'); }
    var ph=document.querySelector('.vphones'); if(ph){ var r=ph.getBoundingClientRect(),k=Math.max(0,Math.min(1,/\bh(strip|cols)\b/.test(document.documentElement.className)?(innerWidth-r.left)/(innerWidth*.8):(innerHeight-r.top)/(innerHeight*.8))); ph.style.setProperty('--k',k.toFixed(3)); Array.prototype.forEach.call(ph.children,function(im){ im.style.setProperty('--k',k.toFixed(3)); }); }
  }
  addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(upd); } },{passive:true}); addEventListener('aiwa-tick',function(){ if(!tick){ tick=true; requestAnimationFrame(upd); } }); addEventListener('resize',upd); setTimeout(upd,60); upd();
})();

/* ===== the network: the lights of a night view of a city, followed one by one, become the AIs of people, linked, with messages between them ===== */
(function(){
  var cv=document.getElementById('net'); if(!cv||!cv.getContext||!window.AIWA_NET) return;
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,g=cv.getContext('2d'),dpr=Math.min(devicePixelRatio||1,1.5),W=0,H=0,run=false,T=window.AIWA_NET,N=T[0].length,cols=['244,123,203','85,217,237','139,80,216','255,196,110'];
  var nn=document.getElementById('nn'),nl=document.getElementById('nl');
  function size(){ var b=cv.getBoundingClientRect(); W=b.width; H=b.height; cv.width=W*dpr; cv.height=H*dpr; g.setTransform(dpr,0,0,dpr,0,0); }
  function pos(i,f){ var a=Math.floor(f)%N,b=(a+1)%N,t=f-Math.floor(f),A=T[i][a],B=T[i][b]; return [(A[0]+(B[0]-A[0])*t)*W,(A[1]+(B[1]-A[1])*t)*H*.9+H*.05]; }
  function draw(ts){
    if(!run) return; var f=(ts/1000*3)%N,P=T.map(function(_,i){ return pos(i,f); }),links=0;
    g.clearRect(0,0,W,H);
    for(var i=0;i<P.length;i++){ var near=[]; for(var j=i+1;j<P.length;j++){ var d=Math.hypot(P[i][0]-P[j][0],P[i][1]-P[j][1]); if(d<W*.17) near.push([j,d]); } near.sort(function(a,b){return a[1]-b[1];}); near.slice(0,3).forEach(function(o){ var j=o[0],a=P[i],b=P[j]; g.strokeStyle='rgba(85,217,237,'+(.42*(1-o[1]/(W*.17))).toFixed(3)+')'; g.lineWidth=1; g.beginPath(); g.moveTo(a[0],a[1]); g.lineTo(b[0],b[1]); g.stroke(); links++;
        if((i+j)%3===0){ var q=((ts/1000*.45+(i*7+j*3)*.137)%1); g.fillStyle='rgba('+cols[i%2]+',.95)'; g.fillRect(a[0]+(b[0]-a[0])*q-2.5,a[1]+(b[1]-a[1])*q-2.5,5,5); } }); }
    for(var k=0;k<P.length;k++){ var c=cols[k%4],r=2.6+(k%5)*.9; var gr=g.createRadialGradient(P[k][0],P[k][1],0,P[k][0],P[k][1],r*5); gr.addColorStop(0,'rgba('+c+',.55)'); gr.addColorStop(1,'rgba('+c+',0)'); g.fillStyle=gr; g.fillRect(P[k][0]-r*5,P[k][1]-r*5,r*10,r*10); g.fillStyle='rgba('+c+',1)'; g.beginPath(); g.arc(P[k][0],P[k][1],r,0,6.3); g.fill(); }
    if(nn) nn.textContent=String(P.length).padStart(3,'0'); if(nl) nl.textContent=String(links).padStart(3,'0');
    if(!reduce) requestAnimationFrame(draw);
  }
  size(); addEventListener('resize',size);
  if('IntersectionObserver' in window) new IntersectionObserver(function(es){ var v=es[0].isIntersecting; if(v&&!run){ run=true; requestAnimationFrame(draw); } run=v; }).observe(cv); else { run=true; requestAnimationFrame(draw); }
  if(reduce){ run=true; draw(2000); run=false; }
})();


/* ===== the strip, as a carousel: each screen leans while it passes (depth), and a line of dots says where she is and takes her anywhere ===== */
(function(){
  var root=document.documentElement; if(!/\bh(strip|cols)\b/.test(root.className)) return;
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
  var panes=[].slice.call(document.querySelectorAll('.scene, main section > *, .rows > *, .cards > *, .cols > *, footer, .vnet, .finale'));
  var chapters=[].slice.call(document.querySelectorAll('.scene, main section, footer, .vnet, .finale'));
  function box(el){
    var r=el.getBoundingClientRect(); if(r.width>0) return {l:r.left,r:r.right};
    var kids=[].slice.call(el.children).map(box).filter(Boolean); if(!kids.length) return null;
    return {l:Math.min.apply(null,kids.map(function(k){return k.l;})),r:Math.max.apply(null,kids.map(function(k){return k.r;}))};
  }
  var bar=document.createElement('nav'); bar.id='sdots'; bar.setAttribute('aria-label','Sections');
  var dots=chapters.map(function(ch,i){
    var d=document.createElement('button'); d.type='button'; d.setAttribute('aria-label',String(i+1));
    d.addEventListener('click',function(){ var b=box(ch); if(b) root.scrollTo({left:root.scrollLeft+b.l,behavior:reduce?'auto':'smooth'}); });
    bar.appendChild(d); return d;
  });
  document.body.appendChild(bar);
  var tick=false;
  function lean(){
    tick=false; var W=innerWidth;
    panes.forEach(function(p){ var r=p.getBoundingClientRect(); if(r.width<=0) return; var o=Math.max(-1,Math.min(1,r.left/W)); p.style.setProperty('--o',o.toFixed(3)); p.style.setProperty('--oa',Math.abs(o).toFixed(3)); });
    var here=-1,best=1e9; chapters.forEach(function(ch,i){ var b=box(ch); if(!b) return; var mid=(b.l+b.r)/2, d=(b.l<=W/2&&b.r>=W/2)?0:Math.min(Math.abs(b.l-W/2),Math.abs(b.r-W/2)); if(d<best){best=d;here=i;} });
    dots.forEach(function(d,i){ d.classList.toggle('on',i===here); });
  }
  addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(lean); } },{passive:true}); addEventListener('resize',lean); setTimeout(lean,80); lean();
})();
