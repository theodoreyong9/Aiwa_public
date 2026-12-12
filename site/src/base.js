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
