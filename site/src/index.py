from build import *
def scene(id,h,head,viz,caps,extra=''):
    return '<section class="scene full" id="%s" data-h="%d"><div class="stage">%s<div class="viz">%s</div>%s<div class="caps">%s</div></div></section>\n'%(id,h,head,viz,extra,caps)
def cap(en,fr): return e('p',en,fr,'cap')
def head(label,h2,lead=None):
    return '<div class="head">%s%s%s</div>'%(mono(*label),e('h2',h2[0],h2[1]),e('p',lead[0],lead[1],'lead') if lead else '')
S=[]
# ---- HERO
hero='''<div class="hero full" id="top">
  <div class="bg" aria-hidden="true"><i></i><i></i><i></i></div>
  <canvas id="field" aria-hidden="true"></canvas>
  <div class="stagehero">
    %(kick)s
    <h1 class="mega"><span class="w1" %(l1)s>Take an</span><span class="w2 g" %(l2)s>interview.</span></h1>
    <div class="face" aria-hidden="true"><div class="rings"><i></i><i></i><i></i></div><img class="head" src="faces/agent.webp" alt="" width="1000" height="1300"></div>
  </div>
  <div class="herobot">
    %(lead)s
    <div class="cta"><a class="btn main" href="#get" %(c1)s>Be among the first</a><a class="btn line" href="#contexting" %(c2)s>See how it works</a></div>
  </div>
</div>
'''%dict(kick=e('p','You want an interview?','Tu veux un entretien&nbsp;?','kick'),l1=a('Passe un'),l2=a('entretien.'),
 lead=e('p','An unlimited AI salesperson, free: everyone comes with their own AI. You want customers, candidates, tailored proposals? What if you could just ask?',"Un vendeur IA illimité, gratuit&nbsp;: chacun vient avec sa propre IA. Tu veux des clients, des candidats, des propositions adaptées&nbsp;? Et s'il suffisait de demander&nbsp;?",'lead'),
 c1=a('Être parmi les premiers'),c2=a('Voir comment ça marche'))
items=[("Contexting is the new messaging","Contexting is the new messaging"),("Interviews","Entretiens"),("Support","Support"),("Sales","Ventes"),("Your agent, your GitHub","Ton agent, ton GitHub"),("100% free","100&nbsp;% gratuit"),("In beta today","Aujourd'hui en bêta")]
strip='<div class="strip" aria-hidden="true"><div>'+''.join('<span %s>%s</span><b>✦</b>'%(a(fr),en) for en,fr in items)*2+'</div></div>\n'
# ---- A contexting
svgA='''<svg class="svgviz" viewBox="0 0 1000 420" role="img" aria-label="You give a context, their AI works it, a sealed context comes back">
<defs><linearGradient id="gA" x1="0" x2="1"><stop offset="0" stop-color="#f47bcb"/><stop offset=".55" stop-color="#8b50d8"/><stop offset="1" stop-color="#55d9ed"/></linearGradient>
<radialGradient id="oA"><stop offset="0" stop-color="#f47bcb" stop-opacity=".9"/><stop offset="1" stop-color="#8b50d8" stop-opacity=".05"/></radialGradient>
<clipPath id="cl1"><circle cx="110" cy="115" r="46"/></clipPath><clipPath id="cl2"><circle cx="890" cy="115" r="46"/></clipPath></defs>
<path d="M110 165 V 285" stroke="#2c2347" stroke-width="2" stroke-dasharray="3 7"/><path d="M890 165 V 285" stroke="#2c2347" stroke-width="2" stroke-dasharray="3 7"/>
<circle cx="110" cy="115" r="48" fill="none" stroke="url(#gA)" stroke-width="2"/><image href="faces/plain.webp" x="50" y="62" width="120" height="140" clip-path="url(#cl1)" preserveAspectRatio="xMidYMin slice"/>
<circle cx="890" cy="115" r="48" fill="none" stroke="url(#gA)" stroke-width="2"/><image href="faces/sunglasses.webp" x="830" y="62" width="120" height="140" clip-path="url(#cl2)" preserveAspectRatio="xMidYMin slice"/>
<g id="aiL"><circle cx="110" cy="310" r="64" fill="url(#oA)"/><circle cx="110" cy="310" r="26" fill="url(#gA)"/></g>
<g id="aiR"><circle id="aiRg" cx="890" cy="310" r="64" fill="url(#oA)"/><circle cx="890" cy="310" r="26" fill="url(#gA)"/></g>
<text x="110" y="40" text-anchor="middle">You</text><text x="890" y="40" text-anchor="middle">Them</text>
<text x="110" y="402" text-anchor="middle">Your AI, with you</text><text x="890" y="402" text-anchor="middle">Their AI, with them</text>
<path d="M230 205 H770" stroke="#2c2347" stroke-width="2" stroke-dasharray="3 9"/>
<g id="pk1" class="pk"><rect x="200" y="172" width="150" height="66" rx="16" fill="#12081c" stroke="#f47bcb" stroke-width="2"/><text x="275" y="212" text-anchor="middle" style="fill:#f4efe6">Context</text><g id="lock1"><rect x="330" y="160" width="26" height="22" rx="5" fill="#f47bcb"/><path d="M335 160 v-6 a8 8 0 0 1 16 0 v6" fill="none" stroke="#f47bcb" stroke-width="3"/></g></g>
<g id="pk2" class="pk"><rect x="200" y="172" width="150" height="66" rx="16" fill="url(#gA)"/><text x="275" y="212" text-anchor="middle" style="fill:#050408;font-weight:700">Sealed for you</text></g>
</svg>'''
S.append(scene('contexting',320,head(('The principle','Le principe'),('Contexting is the new <em class="g">messaging.</em>','Contexting is the new <em class="g">messaging.</em>')),svgA,
 cap('<b>You give context:</b> who you are, what you offer, what you ask.','<b>Tu donnes un contexte&nbsp;:</b> qui tu es, ce que tu offres, ce que tu demandes.')+
 cap('<b>They activate their own AI</b> on it, with themselves, whenever they want. No AI speaks in your place.','<b>Ils activent leur propre IA</b> dessus, avec eux-mêmes, quand ils veulent. Aucune IA ne parle à ta place.')+
 cap('<b>What comes back is a new context,</b> sealed for you and kept in your own GitHub. No server of ours holds it.','<b>Ce qui revient est un nouveau contexte,</b> scellé pour toi et gardé dans ton propre GitHub. Aucun de nos serveurs ne le détient.')))
# ---- B the whisper
def ex(q,qf,w,wf,tag,on=''):
    return '<div class="ex">%s</div>'%('<div>%s%s</div><div class="w">%s%s</div>'%(e('span','The client','Le client','who'),e('p',q,qf,'q'),e('span','Aiwa whispers','Aiwa souffle','who'),e('span',w,wf)+'<br><span class="tag">%s</span>'%tag))
exs=ex('Can you do it by Friday?','Tu peux le faire pour vendredi&nbsp;?','Yes. Ask which scope first: they said two sites on Monday.',"Oui. Demande d'abord le périmètre : ils ont dit deux sites lundi.",'#sales')+\
 ex('And what does it cost?','Et ça coûte combien&nbsp;?','Offer B. 40% less if they sign today. Do not say the old price.',"Offre B. 40&nbsp;% de moins s'ils signent aujourd'hui. Ne dis pas l'ancien prix.",'#offer-b')+\
 ex('Why you, and not them?','Pourquoi vous, et pas eux&nbsp;?','Say: unlimited interviews, each with their own AI. Free. Then stop talking.','Dis : entretiens illimités, chacun avec sa propre IA. Gratuit. Puis tais-toi.','#sales')
callviz='''<div class="call"><div class="top"><i class="dot"></i>%s<span class="wave" aria-hidden="true">%s</span></div><div class="exs">%s</div><div class="dots" aria-hidden="true"><i></i><i></i><i></i></div></div>'''%(e('span','Live call · the prompter','Appel en direct · le souffleur'),'<i></i>'*14,exs)
S.append(scene('whisper',300,head(('The prompter','Le souffleur'),('Someone whispers <em class="g">the answer.</em>','Quelqu\'un te souffle <em class="g">la réponse.</em>')),callviz,
 cap('A call, an example. The Soldier goes with you: it draws on the tags you chose and whispers while you talk.','Un appel, en exemple. Le Soldat t\'accompagne : il puise dans les tags que tu as choisis et te souffle pendant que tu parles.')))
# ---- C tags decide
files=[('brief.pdf','candidate','ok'),('offers.md','sales','ok'),('faq.md','support','ok'),('pricing.xlsx','sales','ok'),('diary.md','personal','no'),('photos/','personal','no'),('contract-draft','personal','no'),('cv-template','candidate','ok')]
fh=''
oki=0
for n,t,k in files:
    st=''
    if k=='ok': st=' style="--i:%d"'%oki; oki+=1
    fh+='<div class="file %s"%s><span class="n">%s</span><span class="t">#%s</span></div>'%(k,st,n,t)
tagviz='<div class="files">%s<div class="beam" aria-hidden="true"></div></div><div class="legend"><span><i style="background:#f47bcb"></i>%s</span><span><i style="background:#5d5473"></i>%s</span></div>'%(fh,e('span','Worked by a visitor\'s AI','Travaillés par l\'IA d\'un visiteur'),e('span','Personal: only through a link you build','Perso : seulement par un lien que tu construis'))
S.append(scene('tags',300,head(('Access','Accès'),('Tags are the <em class="g">only door.</em>','Les tags sont <em class="g">la seule porte.</em>')),tagviz,
 cap('<b>Candidate, Support & Sales:</b> a visitor\'s AI can read the file and answer. The visitor never opens it themselves.','<b>Candidat, Support & Ventes&nbsp;:</b> l\'IA d\'un visiteur peut lire le fichier et répondre. Le visiteur ne l\'ouvre jamais lui-même.')+
 cap('<b>Personal</b> never shows on your page. It leaves only in a link you build, with a tag of yours, for one person, for a limited time.','<b>Perso</b> n\'apparaît jamais sur ta page. Cela ne sort que dans un lien que tu construis, avec un tag à toi, pour une personne, pour un temps limité.')))
# ---- D results
cands=[('B','Candidate B',91,1),('D','Candidate D',85,3),('C','Candidate C',78,2),('A','Candidate A',62,0)]
rk=''
for i,(l,n,s,fr) in enumerate(cands):
    rk+='<div class="cand" style="--slot:%d;--from:%d;--s:%d"><span class="av">%s</span><span><span class="nm" %s>%s</span><span class="sub" %s>score · strengths · reservations · file</span></span><span><span class="sc"><i></i></span></span><span class="num">%d</span><span class="seal" %s>sealed</span></div>'%(i,fr,s,l,a('Candidat '+l),n,a('score · points forts · réserves · dossier'),s,a('scellé'))
rkviz='<div class="rank">%s</div>%s'%(rk,e('p','An illustration: candidates, scores and names are made up.','Une illustration : candidats, scores et noms sont inventés.','mono" style="margin-top:16px'))
S.append(scene('results',300,head(('Interviews','Entretiens'),('Every candidate, interviewed. <em class="g">Ranked, sealed.</em>','Chaque candidat, interviewé. <em class="g">Classé, scellé.</em>')),rkviz,
 cap('<b>They take your brief</b> and their own AI interviews them with it.','<b>Ils prennent ton brief</b> et leur propre IA les interviewe avec.')+
 cap('<b>You get a ranked context:</b> score, strengths, reservations, their file.','<b>Tu reçois un contexte classé&nbsp;:</b> score, points forts, réserves, leur dossier.')+
 cap('<b>Sealed for you.</b> Only you can open it, in your own repository. The same for support and for sales.','<b>Scellé pour toi.</b> Toi seul peux l\'ouvrir, dans ton propre dépôt. Pareil pour le support et pour les ventes.')))
# ---- E portage
svgE='''<svg class="svgviz" viewBox="0 0 1000 380" role="img" aria-label="A guest, a relay, your phone: only sealed messages cross">
<defs><linearGradient id="gE" x1="0" x2="1"><stop offset="0" stop-color="#f47bcb"/><stop offset=".55" stop-color="#8b50d8"/><stop offset="1" stop-color="#55d9ed"/></linearGradient></defs>
<rect x="30" y="90" width="230" height="200" rx="22" fill="none" stroke="#2c2347" stroke-width="2"/><rect x="30" y="90" width="230" height="38" rx="22" fill="#12081c"/><circle cx="56" cy="109" r="5" fill="#ff5f57"/><circle cx="76" cy="109" r="5" fill="#febc2e"/><circle cx="96" cy="109" r="5" fill="#28c840"/>
<text x="145" y="215" text-anchor="middle" style="fill:#f4efe6">Guest</text><text x="145" y="240" text-anchor="middle">a browser, one link</text>
<rect x="400" y="130" width="200" height="120" rx="60" fill="none" stroke="#2c2347" stroke-width="2" stroke-dasharray="3 7"/><text x="500" y="196" text-anchor="middle">Public relay</text><text x="500" y="216" text-anchor="middle" style="font-size:10px">scrambled bytes</text>
<rect x="740" y="60" width="230" height="260" rx="38" fill="none" stroke="url(#gE)" stroke-width="2.5"/><circle cx="855" cy="150" r="34" fill="url(#gE)"/>
<text x="855" y="228" text-anchor="middle" style="fill:#f4efe6">Your phone</text><text x="855" y="252" text-anchor="middle">your engine · your files</text><text x="855" y="276" text-anchor="middle" style="fill:#f47bcb">private repos readable</text>
<path d="M270 175 H 395" stroke="#2c2347" stroke-width="2"/><path d="M605 175 H 735" stroke="#2c2347" stroke-width="2"/>
<g opacity="0"><rect x="-23" y="-16" width="46" height="32" rx="7" fill="#12081c" stroke="#f47bcb" stroke-width="2"/><path d="M-23 -12 L0 4 L23 -12" fill="none" stroke="#f47bcb" stroke-width="2"/><animateMotion path="M280 175 H720" dur="4.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="4.6s" repeatCount="indefinite"/></g>
<g opacity="0"><rect x="-23" y="-16" width="46" height="32" rx="7" fill="url(#gE)"/><path d="M-23 -12 L0 4 L23 -12" fill="none" stroke="#050408" stroke-width="2"/><animateMotion path="M720 215 H280" dur="4.6s" begin="2.3s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.92;1" dur="4.6s" begin="2.3s" repeatCount="indefinite"/></g>
<g id="cutsw"><rect x="400" y="300" width="200" height="44" rx="22" fill="none" stroke="#2c2347" stroke-width="2"/><circle id="cutdot" cx="%(cx)s" cy="322" r="14" fill="#f47bcb"/><text x="500" y="368" text-anchor="middle">Cut the portage any time</text></g>
</svg>'''%dict(cx='428')
cssE='''
#cutdot{transform:translateX(calc(clamp(0,(var(--p) - .8)*9,1)*144px));fill:var(--pink)}
'''
S.append(scene('portage',300,head(('Portage','Portage'),('A door on your phone. <em class="g">One link, one guest.</em>','Une porte sur ton téléphone. <em class="g">Un lien, un invité.</em>')),svgE,
 cap('<b>The guest opens a personal link.</b> Its secret comes after the « # »: no server ever sees it.','<b>L\'invité ouvre un lien personnel.</b> Son secret vient après le « # » : aucun serveur ne le voit jamais.')+
 cap('<b>Sealed messages cross a public relay.</b> Your phone reads your private files and answers; the guest only ever gets answers, never the files.','<b>Des messages scellés traversent un relais public.</b> Ton téléphone lit tes fichiers privés et répond ; l\'invité ne reçoit jamais que des réponses, jamais les fichiers.')+
 cap('<b>You choose the length, the tokens, the days.</b> Cut the portage at any moment. Without it, the visitor uses their own AI, free.','<b>Tu choisis la durée, les tokens, les jours.</b> Coupe le portage à tout moment. Sans lui, le visiteur utilise sa propre IA, gratuitement.')))
# ---- forget + page + get
forget=[("Email","Email"),("Calendar","Agenda"),("Meetings","Réunions"),("CRM","CRM"),("Forms","Formulaires"),("Phone","Téléphone"),("Voicemail","Répondeur")]
cross=''.join(e('span',en,fr) for en,fr in forget)
rest='''<main>
<section id="why">
  %(m1)s
  <div class="cross" id="cross">%(cross)s</div>
  <p class="ask"><em class="g" %(ask)s>Forget. Ask.</em></p>
  %(l1)s
</section>
<section id="page">
  %(m2)s
  %(h2)s
  %(l2)s
  <div id="positions" class="positions"></div>
  %(posempty)s
  <div class="contacts" id="contacts" hidden><p class="mono">Contact</p><ul id="clist"></ul></div>
</section>
</main>
<section class="finale full" id="get">
  <img class="face2" src="faces/agent.webp" alt="" width="1000" height="1300" aria-hidden="true">
  <main><div style="padding:clamp(70px,10vw,150px) 0">
  %(m3)s
  %(h3)s
  %(l3)s
  <div class="dl">
    <a class="spot" href="https://github.com/theodoreyong9/Aiwa_public/releases/download/android-latest/Aiwa.apk"><span class="mono">Android</span><b>Aiwa.apk</b></a>
    <a class="spot" href="https://github.com/theodoreyong9/Aiwa_public/releases/download/android-latest/Aiwa.msi"><span class="mono">Windows</span><b>Aiwa.msi</b></a>
    <a class="spot" href="https://github.com/theodoreyong9/Aiwa_public/releases/download/android-latest/Aiwa.dmg"><span class="mono">macOS</span><b>Aiwa.dmg</b></a>
    <a class="spot" href="https://github.com/theodoreyong9/Aiwa_public/releases/download/android-latest/Aiwa.deb"><span class="mono">Linux</span><b>Aiwa.deb</b></a>
  </div>
  %(m4)s
  <div class="ais"><span>Claude</span><span>ChatGPT</span><span>Gemini</span><span>Grok</span><span>DeepSeek</span></div>
  %(note)s
  </div></main>
</section>
'''%dict(m1=mono('Forget','Oublie'),cross=cross,ask=a('Oublie. Demande.'),
 l1=e('p','A whole new way to work: you ask, and the result moves forward with you. You want to meet, you want to build? Ask.','Une toute nouvelle façon de travailler : tu demandes, et le résultat avance avec toi. Tu veux rencontrer, tu veux construire&nbsp;? Demande.','lead rv'),
 m2=mono('Your page','Ta page'),h2=e('h2','A profile that adapts <em class="g">to who looks.</em>',"Un profil qui s'adapte <em class=\"g\">à qui regarde.</em>"),
 l2=e('p',"Your profile is a website that carries your context. It is adapted on the visitor's own phone by their own AI: skills first for a recruiter, another language for someone who prefers it. You never learn who is looking. Discover profiles, and change your look live. Create smart contracts and tokenise your assets, from your phone.","Ton profil est un site qui porte ton contexte. Il est adapté sur le téléphone du visiteur par sa propre IA&nbsp;: les compétences d'abord pour un recruteur, une autre langue pour qui la préfère. Tu ne sais jamais qui regarde. Découvre des profils, et change ton apparence en direct. Crée des smart contracts et tokenise tes actifs, depuis ton téléphone.",'lead rv'),
 posempty=e('p','No open position on this page yet. Ask Aiwa: “open an interview for a baker, ten minutes, and put it on my profile”.',"Aucun poste ouvert sur cette page pour l'instant. Demande à Aiwa&nbsp;: « ouvre un entretien pour un boulanger, dix minutes, et mets-le sur mon profil ».",'note','id="positions-empty"'),
 m3=mono("In beta today","Aujourd'hui en bêta"),h3=e('h2','Do you want to be <em class="g">among the first?</em>','Tu veux être parmi <em class="g">les premiers&nbsp;?</em>'),
 l3=e('p','Aiwa is free: no account with us, no subscription. It works with the AI you already have, and you keep paying that provider the way you do today. On every device.',"Aiwa est gratuit&nbsp;: pas de compte chez nous, pas d'abonnement. Il marche avec l'IA que tu as déjà, et tu continues de payer ce fournisseur comme aujourd'hui. Sur tous tes appareils.",'lead'),
 m4=e('p','With the AIs you already use','Avec les IA que tu utilises déjà','mono" style="margin-top:28px'),note=e('p','Each build installs over the previous one.',"Chaque version s'installe par-dessus la précédente.",'note'))
body=hero+strip+''.join(S)+rest+footer()
extra='<style>'+cssE+'</style>'
page('index.html',('Aiwa — take an interview','Aiwa — passe un entretien'),'Interviews, support, sales: each with their own AI. Contexting is the new messaging. 100% free, in beta.','home',body,extra_js='<script>\n'+CONTACTS+'</script>\n')
print('home built')
