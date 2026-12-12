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
  scenes.forEach(function(s){ if(s.getAttribute('data-h')) s.style.setProperty('--h',s.getAttribute('data-h')+'vh'); });
  function frame(){
    tick=false;
    var h=root.scrollHeight-innerHeight; if(bar) bar.style.transform='scaleX('+(h>0?Math.min(1,scrollY/h):0)+')';
    scenes.forEach(function(s){
      var r=s.getBoundingClientRect(),span=r.height-innerHeight,p=span>0?Math.min(1,Math.max(0,-r.top/span)):1;
      if(reduce) p=1;
      s.style.setProperty('--p',p.toFixed(4));
      var caps=$('.cap',s),exs=$('.ex',s),n=Math.max(caps.length,exs.length),i=Math.min(n-1,Math.floor(p*n*.999));
      if(reduce) i=n-1;
      caps.forEach(function(c,k){c.classList.toggle('on',k===i);});
      exs.forEach(function(c,k){c.classList.toggle('on',k===i);});
      $('.dots i',s).forEach(function(d,k){d.classList.toggle('on',k<=i);});
    });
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
