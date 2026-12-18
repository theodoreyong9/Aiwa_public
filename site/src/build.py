import html,re,json,os
here=os.path.dirname(os.path.abspath(__file__))
rd=lambda f:open(os.path.join(here,f)).read()
CSS=rd('base.css'); HEADJS=rd('head.js'); BASEJS=rd('base.js'); CONTACTS=rd('contacts.js')
NETJSON=rd('net.json')
def a(fr): return 'data-fr="%s"'%html.escape(fr,quote=True)
def e(tag,en,fr,cls='',extra=''):
    return '<%s%s %s%s>%s</%s>'%(tag,(' class="%s"'%cls) if cls else '',a(fr),(' '+extra) if extra else '',en,tag)
def mono(en,fr): return e('p',en,fr,'mono')
def page(fname,title,desc,active,body,extra_js='',head_extra='',strip=False):
    nav='<a href="product.html"%s>Product</a><a href="architecture.html"%s>Architecture</a>'%(' class="on"' if active=='product' else '',' class="on"' if active=='arch' else '')
    out='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#000">
%s<link rel="icon" type="image/png" href="favicon.png"><link rel="apple-touch-icon" href="icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Geist:wght@300;500;700;800&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<style>
%s</style>
<script>%s</script>
</head>
<body>
<div class="bar" id="bar"></div>
<div class="cur" id="cur" aria-hidden="true"></div>
<header>
  <a class="logo" href="index.html">AIWA</a>
  <nav class="hn">%s</nav>
  <span class="hr"><span class="tc" id="tc" aria-hidden="true">00:00:00</span><button class="pill" id="lang" type="button" aria-label="Français / English">FR</button>%s</span>
</header>
%s
<script>window.AIWA_TITLE=%s;window.AIWA_NET=__NET__;</script>
<script>
%s</script>
%s</body>
</html>
'''%(title[0],html.escape(desc,quote=True),('<meta name="aiwa-strip" content="%s">\n' % ('cols' if strip == 'cols' else '1')) if strip else '',CSS,HEADJS,nav,e('a','Get it free','Gratuit','pill','href="index.html#get"'),body,json.dumps({'en':title[0],'fr':title[1]}),BASEJS,extra_js)
    out=out.replace('__NET__',NETJSON if 'id="net"' in out else 'null')
    open(os.path.join(here,'..',fname),'w').write(out)
def footer():
    return '''<footer>
  <p class="huge" %s>Contexting is the new <em class="g">messaging.</em></p>
  %s
  <nav><a href="index.html">Home</a><a href="product.html">Product</a><a href="architecture.html">Architecture</a><a href="https://github.com/theodoreyong9/Aiwa_public" %s>Source and releases</a><a href="https://www.linkedin.com/in/jeandacunha/" target="_blank" rel="noopener">LinkedIn</a></nav>
</footer>'''%(a('Contexting is the new <em class="g">messaging.</em>'),e('p','Your agent, your GitHub, your authority.','Ton agent, ton GitHub, ton autorité.'),a('Code et versions'))

def scene(id,h,head_html,viz,caps,extra=''):
    return '<section class="scene full" id="%s" data-h="%d"><div class="stage">%s<div class="viz">%s</div>%s<div class="caps">%s</div></div></section>\n'%(id,h,head_html,viz,extra,caps)
def cap(en,fr): return e('p',en,fr,'cap')
def headb(label,h2,lead=None):
    return '<div class="head">%s%s%s</div>'%(mono(*label),e('h2',h2[0],h2[1]),e('p',lead[0],lead[1],'lead') if lead else '')
def rows(items):
    return '<div class="rows">\n'+''.join('<div class="row spot rv">%s%s%s</div>\n'%(mono(*m),e('h3',*h),e('p',*p)) for m,h,p in items)+'</div>\n'
def cards(items):
    return '<div class="cards">\n'+''.join('<div class="card spot rv">%s%s%s</div>\n'%(mono(*m),e('h3',*h),e('p',*p)) for m,h,p in items)+'</div>\n'
def cols(items):
    return '<div class="cols">\n'+''.join('<div class="col rv"><span class="n">%02d</span>%s%s</div>\n'%(i+1,e('h3',*h),e('p',*p)) for i,(h,p) in enumerate(items))+'</div>\n'
def sec(label,h2,lead,body,id=''):
    return '<section%s>\n  %s\n  %s\n  %s\n%s</section>\n'%((' id="%s"'%id) if id else '',mono(*label),e('h2',h2[0],h2[1]),e('p',lead[0],lead[1],'lead rv') if lead else '',body)
def phero(label,l1,l2,lead,seq=None):
    cv='<canvas class="vseq pseq" data-seq="%s" data-n="%d" data-self="1" data-from=".15" aria-hidden="true"></canvas>'%seq if seq else ''
    return '<main><div class="phero"><div class="pglow" aria-hidden="true"></div>%s%s<h1 class="mega2"><span %s>%s</span><span class="g s" %s>%s</span></h1>%s</div></main>\n'%(cv,mono(*label),a(l1[1]),l1[0],a(l2[1]),l2[0],e('p',lead[0],lead[1],'lead'))

PORTAGE_SVG='<svg class="svgviz" viewBox="0 0 1000 380" role="img" aria-label="A guest, a relay, your phone: only sealed messages cross">\n<defs><linearGradient id="gE" x1="0" x2="1"><stop offset="0" stop-color="#f47bcb"/><stop offset=".55" stop-color="#8b50d8"/><stop offset="1" stop-color="#55d9ed"/></linearGradient></defs>\n<rect x="30" y="90" width="230" height="200" rx="22" fill="none" stroke="#2c2347" stroke-width="2"/><rect x="30" y="90" width="230" height="38" rx="22" fill="#12081c"/><circle cx="56" cy="109" r="5" fill="#ff5f57"/><circle cx="76" cy="109" r="5" fill="#febc2e"/><circle cx="96" cy="109" r="5" fill="#28c840"/>\n<text x="145" y="215" text-anchor="middle" style="fill:#f4efe6">Guest</text><text x="145" y="240" text-anchor="middle">a browser, one link</text>\n<rect x="400" y="130" width="200" height="120" rx="60" fill="none" stroke="#2c2347" stroke-width="2" stroke-dasharray="3 7"/><text x="500" y="196" text-anchor="middle">Public relay</text><text x="500" y="216" text-anchor="middle" style="font-size:10px">scrambled bytes</text>\n<rect x="740" y="60" width="230" height="260" rx="38" fill="none" stroke="url(#gE)" stroke-width="2.5"/><circle cx="855" cy="150" r="34" fill="url(#gE)"/>\n<text x="855" y="228" text-anchor="middle" style="fill:#f4efe6">Your phone</text><text x="855" y="252" text-anchor="middle">your engine · your files</text><text x="855" y="276" text-anchor="middle" style="fill:#f47bcb">private repos readable</text>\n<path d="M270 175 H 395" stroke="#2c2347" stroke-width="2"/><path d="M605 175 H 735" stroke="#2c2347" stroke-width="2"/>\n<g opacity="0"><rect x="-23" y="-16" width="46" height="32" rx="7" fill="#12081c" stroke="#f47bcb" stroke-width="2"/><path d="M-23 -12 L0 4 L23 -12" fill="none" stroke="#f47bcb" stroke-width="2"/><animateMotion path="M280 175 H720" dur="4.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="4.6s" repeatCount="indefinite"/></g>\n<g opacity="0"><rect x="-23" y="-16" width="46" height="32" rx="7" fill="url(#gE)"/><path d="M-23 -12 L0 4 L23 -12" fill="none" stroke="#000" stroke-width="2"/><animateMotion path="M720 215 H280" dur="4.6s" begin="2.3s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="4.6s" begin="2.3s" repeatCount="indefinite"/></g>\n<g id="cutsw"><rect x="400" y="300" width="200" height="44" rx="22" fill="none" stroke="#2c2347" stroke-width="2"/><circle id="cutdot" cx="428" cy="322" r="14" fill="#f47bcb"/><text x="500" y="368" text-anchor="middle">Cut the portage any time</text></g>\n</svg>'
