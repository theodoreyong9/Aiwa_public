/* the contacts: the e-mail and the social accounts she writes in the settings of Aiwa (the "contacts" of Profile/aiwa.json). The application gives them to the page when it shows it;
   served alone, the page reads aiwa.json beside it, then the one of the repository on GitHub. */
(function(){
  var box=document.getElementById('contacts'),list=document.getElementById('clist');
  if(!box||!list) return;
  var RAW="https://raw.githubusercontent.com/theodoreyong9/Test/main/Profile/aiwa.json";
  var DL='https://github.com/theodoreyong9/Aiwa_public/releases/tag/android-latest';
  function showPositions(keys){
    var box=document.getElementById('positions'),none=document.getElementById('positions-empty');
    if(!box) return;
    box.textContent='';
    if(none) none.hidden=keys.length>0;
    keys.forEach(function(key){
      var card=document.createElement('div'); card.className='pos';
      var kick=document.createElement('span'); kick.className='mono'; kick.textContent='Open position';
      var h=document.createElement('h3'); h.textContent='Interview';
      var go=document.createElement('a'); go.className='btn main'; go.textContent='Take this interview'; go.href='aiwa://interview?key='+encodeURIComponent(key);
      card.appendChild(kick); card.appendChild(h); card.appendChild(go);
      box.appendChild(card);
      var repo=key.split('~')[0],id=key.split('~')[1];
      fetch('https://raw.githubusercontent.com/'+repo+'/HEAD/Interviews/'+id+'.json').then(function(r){ return r.ok?r.json():null; }).then(function(o){
        if(!o) return;
        if(o.title) h.textContent=o.title;
        if(o.minutes) kick.textContent='Open position · '+o.minutes+' min · by voice or text';
      }).catch(function(){});
      /* Aiwa opens by itself; if it does not (not installed), the page says what to do instead of doing nothing */
      go.addEventListener('click',function(){
        var left=false,hide=function(){ if(document.hidden) left=true; };
        document.addEventListener('visibilitychange',hide);
        window.addEventListener('pagehide',hide);
        setTimeout(function(){
          document.removeEventListener('visibilitychange',hide); window.removeEventListener('pagehide',hide);
          if(left||card.querySelector('.nofall')) return;
          var n=document.createElement('div'); n.className='nofall';
          var p=document.createElement('p'); p.style.margin='0';
          p.appendChild(document.createTextNode('Aiwa did not open. If you do not have it yet, '));
          var a=document.createElement('a'); a.href=DL; a.textContent='get it, it is free'; p.appendChild(a);
          p.appendChild(document.createTextNode(', then paste this key in Aiwa (mode Interview):'));
          var line=document.createElement('div'); line.className='keyline';
          var code=document.createElement('code'); code.textContent=key;
          var btn=document.createElement('button'); btn.type='button'; btn.textContent='Copy';
          btn.addEventListener('click',function(){ try{ navigator.clipboard.writeText(key); btn.textContent='Copied'; }catch(e){ btn.textContent=key; } });
          line.appendChild(code); line.appendChild(btn);
          n.appendChild(p); n.appendChild(line); card.appendChild(n);
        },1800);
      });
    });
  }
  function render(c){
    if(!c) return false;
    var items=[];
    if(c.mail) items.push({href:'mailto:'+c.mail,label:c.mail});
    (c.social||[]).forEach(function(a){
      a=String(a).trim(); if(!a) return;
      if(/^https?:\/\//i.test(a)){ try{ var u=new URL(a); items.push({href:a,label:u.hostname.replace(/^www\./,'')+u.pathname.replace(/\/$/,'')}); }catch(e){ items.push({label:a}); } }
      else items.push({label:a});
    });
    var keys=(c.interviews||[]).filter(function(k){ return /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+~[a-z0-9]{6,20}$/.test(String(k)); }).slice(0,5);
    if(keys.length||(c.interviews&&c.interviews.length===0)) showPositions(keys);
    if(!items.length) return !!keys.length;
    list.textContent='';
    items.forEach(function(it){
      var li=document.createElement('li');
      if(it.href){ var a=document.createElement('a'); a.href=it.href; a.textContent=it.label; li.appendChild(a); } else li.textContent=it.label;
      list.appendChild(li);
    });
    box.hidden=false; return true;
  }
  window.setAiwaContacts=function(c){ render(c); };
  function read(url){ return fetch(url).then(function(r){ return r.ok?r.json():null; }).then(function(j){ return j?render(Object.assign({},j.contacts||{},{interviews:j.interviews||[]})):false; }).catch(function(){ return false; }); }
  read('aiwa.json').then(function(done){ if(!done) return read(RAW); });
})();
