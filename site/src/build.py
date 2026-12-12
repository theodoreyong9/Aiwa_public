import html,re,json,os
here=os.path.dirname(os.path.abspath(__file__))
rd=lambda f:open(os.path.join(here,f)).read()
CSS=rd('base.css'); HEADJS=rd('head.js'); BASEJS=rd('base.js'); CONTACTS=rd('contacts.js')
def a(fr): return 'data-fr="%s"'%html.escape(fr,quote=True)
def e(tag,en,fr,cls='',extra=''):
    return '<%s%s %s%s>%s</%s>'%(tag,(' class="%s"'%cls) if cls else '',a(fr),(' '+extra) if extra else '',en,tag)
def mono(en,fr): return e('p',en,fr,'mono')
def page(fname,title,desc,active,body,extra_js='',head_extra=''):
    nav='<a href="product.html"%s>Product</a><a href="architecture.html"%s>Architecture</a>'%(' class="on"' if active=='product' else '',' class="on"' if active=='arch' else '')
    out='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#050408">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Geist:wght@300;500;700;800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
%s</style>
<script>%s</script>
</head>
<body>
<div class="bar" id="bar"></div>
<header>
  <a class="logo" href="index.html">AIWA</a>
  <nav class="hn">%s</nav>
  <span class="hr"><button class="pill" id="lang" type="button" aria-label="Français / English">FR</button>%s</span>
</header>
%s
<script>window.AIWA_TITLE=%s;</script>
<script>
%s</script>
%s</body>
</html>
'''%(title[0],html.escape(desc,quote=True),CSS,HEADJS,nav,e('a','Get it free','Gratuit','pill','href="index.html#get"'),body,json.dumps({'en':title[0],'fr':title[1]}),BASEJS,extra_js)
    open(os.path.join(here,'..',fname),'w').write(out)
def footer():
    return '''<footer>
  <p class="huge" %s>Contexting is the new <em class="g">messaging.</em></p>
  %s
  <nav><a href="index.html">Home</a><a href="product.html">Product</a><a href="architecture.html">Architecture</a><a href="https://github.com/theodoreyong9/Aiwa_public" %s>Source and releases</a></nav>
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
def phero(label,l1,l2,lead):
    return '<main><div class="phero"><div class="pglow" aria-hidden="true"></div>%s<h1 class="mega2"><span %s>%s</span><span class="g" %s>%s</span></h1>%s</div></main>\n'%(mono(*label),a(l1[1]),l1[0],a(l2[1]),l2[0],e('p',lead[0],lead[1],'lead'))
