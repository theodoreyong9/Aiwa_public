from build import *
def S_(*a,**k): return scene(*a,**k)
# ---------------- HERO ----------------
hud='''<svg class="hud" viewBox="0 0 1000 1300" aria-hidden="true">
<circle cx="470" cy="250" r="6"/><path d="M470 250 L470 130 L700 130"/><text x="500" y="108">Context · yours</text>
<circle cx="765" cy="560" r="6"/><path d="M765 560 L930 560"/><text x="640" y="610" class="sm">One ear · yours</text>
<circle cx="380" cy="700" r="6"/><path d="M380 700 L380 930 L640 930"/><text x="400" y="975">Reads only what you tagged</text>
</svg>'''
hero='''<div class="hero full" id="top">
  <div class="bg" aria-hidden="true"><i></i><i></i><i></i></div>
  <canvas id="gl" aria-hidden="true"></canvas>
  <div class="pills" aria-hidden="true"><i></i><i></i><i></i></div>
  <canvas id="field" aria-hidden="true"></canvas>
  <div class="stagehero">
    %(kick)s
    <h1 class="mega kin"><span class="w1" %(l1)s>Take an</span><span class="w2 g s" %(l2)s>interview.</span></h1>
    <div class="face" aria-hidden="true"><canvas id="ring" style="position:absolute;left:-30%%;top:-10%%;width:160%%;height:130%%"></canvas><div class="rings"><i></i><i></i><i></i></div><img class="head" src="faces/agent.webp" alt="" width="1000" height="1300">%(hud)s</div>
    %(sub)s
  </div>
  <div class="herobot">
    <div></div>
    <div class="cta"><a class="btn main" href="#get" %(c1)s>Be among the first</a><a class="btn line" href="#exchange" %(c2)s>See one exchange</a></div>
  </div>
</div>
'''%dict(kick=e('p','You want an interview?','Tu veux un entretien&nbsp;?','kick'),l1=a('Passe un'),l2=a('entretien.'),hud=hud,
 sub='<p class="sub">%s<small %s>%s</small></p>'%(e('span','<b>Your AI works for you.</b> Even when it meets someone else\'s.','<b>Ton IA travaille pour toi.</b> Même quand elle rencontre celle d\'un autre.'),a('Aucun compte partagé. Aucune plateforme centrale. Tes fichiers ne sortent pas.'),'No shared account · no central platform · your files stay yours'),
 c1=a('Être parmi les premiers'),c2=a('Voir un échange'))
items=[("Contexting is the new messaging","Contexting is the new messaging"),("Your agent, your GitHub","Ton agent, ton GitHub"),("Interviews","Entretiens"),("Support","Support"),("Sales","Ventes"),("100% free","100&nbsp;% gratuit"),("In beta today","Aujourd'hui en bêta")]
strip='<div class="strip" aria-hidden="true"><div>'+''.join('<span %s>%s</span><b>✦</b>'%(a(fr),en) for en,fr in items)*2+'</div></div>\n'
# ---------------- THE EXCHANGE ----------------
def chip(t): return '<span class="chip">%s</span>'%t
exch='''<div class="ex2">
<div class="room a"><h4 %s>A company</h4><span class="own" %s>its own GitHub · private</span>
<div class="ai brief"><span class="orb"></span><p %s>writes the brief: mission, skills, questions</p></div>%s%s%s
<div class="res" %s>result · sealed for the company ✓</div></div>
<div class="mid"><div class="link3d"><div class="slab"><div class="f"><div><i class="lock"></i><span %s>context · one link</span></div></div><div class="f back"><div %s>sealed result</div></div></div></div><span class="lab" %s>only sealed things travel</span></div>
<div class="room b"><h4 %s>A candidate</h4><span class="own" %s>their own GitHub · private</span>
<div class="ai"><span class="orb"></span><p %s>their own AI works the brief with them</p></div>
<p class="q1" %s>› Why this role?</p><p class="q2" %s>› Walk me through a project.</p><p class="q3" %s>› What would you change?</p></div>
</div>'''%(a('Une entreprise'),a('son propre GitHub · privé'),a('écrit le brief : mission, compétences, questions'),chip('mission'),chip('skills'),chip('questions'),a('résultat · scellé pour l\'entreprise ✓'),a('contexte · un lien'),a('résultat scellé'),a('seul le scellé voyage'),a('Un candidat'),a('son propre GitHub · privé'),a('sa propre IA travaille le brief avec lui'),a('› Pourquoi ce poste ?'),a('› Raconte-moi un projet.'),a('› Que changerais-tu ?'))
exch=exch.replace('<span class="chip">mission</span><span class="chip">skills</span><span class="chip">questions</span>','<span class="chip">mission</span><span class="chip">skills</span><span class="chip">questions</span>')
S1=scene('exchange',360,headb(('One exchange','Un échange'),('Two people. Two AIs. <em class="s g">Two private spaces.</em>','Deux personnes. Deux IA. <em class="s g">Deux espaces privés.</em>')),exch,
 cap('<b>The company publishes a context:</b> a mission, the skills it needs, the questions it wants answered. It stays in its own GitHub.','<b>L\'entreprise publie un contexte :</b> une mission, les compétences cherchées, les questions à poser. Il reste dans son propre GitHub.')+
 cap('<b>The candidate opens the link.</b> Their own AI works the context with them, from what they know of themselves. Nothing to sign up for.','<b>Le candidat ouvre le lien.</b> Sa propre IA travaille le contexte avec lui, à partir de ce qu\'il sait de lui. Rien à créer comme compte.')+
 cap('<b>A conclusion is sealed</b> with a key made for this exchange, and sent back: score, strengths, reservations, the file.','<b>Une conclusion est scellée</b> avec une clé faite pour cet échange, et renvoyée : score, points forts, réserves, le dossier.')+
 cap('<b>Only the company can open it,</b> in its own repository. No platform in the middle. The same for support, and for sales.','<b>Seule l\'entreprise peut l\'ouvrir,</b> dans son propre dépôt. Aucune plateforme au milieu. Pareil pour le support et pour les ventes.'),'')
# ---------------- TAGS ----------------
files=[('brief.pdf','candidate','ok'),('offers.md','sales','ok'),('faq.md','support','ok'),('pricing.xlsx','sales','ok'),('diary.md','personal','no'),('photos/','personal','no'),('contract-draft','personal','no'),('cv-template','candidate','ok')]
fh='';oki=0
for n,t,k in files:
    st=''
    if k=='ok': st=' style="--i:%d"'%oki; oki+=1
    fh+='<div class="file %s"%s><span class="n">%s</span><span class="t">#%s</span></div>'%(k,st,n,t)
tagviz='<div class="files">%s<div class="beam" aria-hidden="true"></div></div><div class="legend"><span><i style="background:#f47bcb"></i>%s</span><span><i style="background:#5d5473"></i>%s</span></div>'%(fh,e('span','Worked by a visitor\'s AI','Travaillés par l\'IA d\'un visiteur'),e('span','Personal: only through a link you build','Perso : seulement par un lien que tu construis'))
S2=scene('tags',300,headb(('Access','Accès'),('Tags are the <em class="s g">only door.</em>','Les tags sont <em class="s g">la seule porte.</em>')),tagviz,
 cap('<b>Candidate, Support & Sales:</b> a visitor\'s AI can read the file and answer. The visitor never opens it themselves.','<b>Candidat, Support & Ventes&nbsp;:</b> l\'IA d\'un visiteur peut lire le fichier et répondre. Le visiteur ne l\'ouvre jamais lui-même.')+
 cap('<b>Personal</b> never shows on your page. It leaves only in a link you build, with a tag of yours, for one person, for a limited time.','<b>Perso</b> n\'apparaît jamais sur ta page. Cela ne sort que dans un lien que tu construis, avec un tag à toi, pour une personne, pour un temps limité.'))
# ---------------- THE WHISPER ----------------
def ex(q,qf,w,wf,tag):
    return '<div class="ex"><div>%s%s</div><div class="w">%s%s<br><span class="tag">%s</span></div></div>'%(e('span','The client','Le client','who'),e('p',q,qf,'q'),e('span','Aiwa whispers','Aiwa souffle','who'),e('span',w,wf),tag)
exs=ex('Can you do it by Friday?','Tu peux le faire pour vendredi&nbsp;?','Yes. Ask which scope first.','Oui. Demande d\'abord le périmètre.','#sales')+ex('And why you, and not them?','Et pourquoi vous, plutôt qu\'eux&nbsp;?','Tell them everyone brings their own AI. Then stop talking.','Dis-leur que chacun vient avec sa propre IA. Puis tais-toi.','#sales')+ex('Okay. We sign.','D\'accord. On signe.','Nice one.','Bien joué.','#sales')
callviz='<div class="call"><div class="top"><i class="dot"></i>%s<span class="wave" aria-hidden="true">%s</span></div><div class="exs">%s</div><div class="dots" aria-hidden="true"><i></i><i></i><i></i></div></div>'%(e('span','Live call · an example, drawn','Appel en direct · un exemple, dessiné'),'<i></i>'*14,exs)
S3=scene('whisper',300,headb(('The Soldier','Le Soldat'),('Someone whispers <em class="s g">the answer.</em>','Quelqu\'un te souffle <em class="s g">la réponse.</em>')),callviz,
 cap('The Soldier goes with you in your calls. It draws only on the tags you chose, and whispers while you talk.','Le Soldat t\'accompagne dans tes appels. Il ne puise que dans les tags que tu as choisis, et te souffle pendant que tu parles.'))
# ---------------- WHAT LEAVES, WHAT STAYS ----------------
def cell(no,h,hf,p,pf,cls=''):
    return '<div%s><span class="no">%s</span>%s%s</div>'%((' class="%s"'%cls) if cls else '',no,e('h3',h,hf),e('p',p,pf))
tg='<div class="tgrid rv">'+\
 cell('01','What the relay sees','Ce que voit le relais','Scrambled bytes. Messages cross a public relay already sealed, with keys the relay never holds. Nothing is stored there.','Des octets brouillés. Les messages traversent un relais public déjà scellés, avec des clés que le relais ne détient jamais. Rien n\'y est conservé.')+\
 cell('02','What we store','Ce que nous stockons','Nothing. No server of ours holds your contexts, your files or your results. What exists lives in your own GitHub account.','Rien. Aucun de nos serveurs ne détient tes contextes, tes fichiers ni tes résultats. Ce qui existe vit dans ton propre compte GitHub.')+\
 cell('03','Why GitHub','Pourquoi GitHub','Because it is a place you already control: readable, exportable, deletable. Not a database of ours that you rent.','Parce que c\'est un lieu que tu contrôles déjà : lisible, exportable, supprimable. Pas une base à nous que tu louerais.')+\
 cell('04','What a ranking is','Ce qu\'est un classement','A conclusion, not a decision. The candidate\'s AI interviews against your brief and writes a score, strengths and reservations. You read the reasoning; only you can open it.','Une conclusion, pas une décision. L\'IA du candidat l\'interroge sur ton brief et écrit un score, des points forts et des réserves. Tu lis le raisonnement ; toi seul peux l\'ouvrir.','w')+\
 cell('05','Your relations','Tes relations','The scores of the people you keep are computed on your phone, from what you gave Aiwa, and kept in your own data. You can blacklist, you can delete.','Les scores des gens que tu gardes sont calculés sur ton téléphone, à partir de ce que tu as donné à Aiwa, et gardés dans tes propres données. Tu peux mettre en liste noire, tu peux supprimer.','w')+\
 '</div>'
honest=sec(('What leaves, what stays','Ce qui sort, ce qui reste'),('Said plainly, <em class="s g">before you ask.</em>','Dit clairement, <em class="s g">avant que tu demandes.</em>'),None,tg,'honest')
# ---------------- USES ----------------
uses=sec(('Where it goes','Où ça mène'),('Interviews, support, <em class="s g">sales.</em>','Entretiens, support, <em class="s g">ventes.</em>'),
 ('One mechanism, three jobs. Free for the visitor, who comes with their own AI. Or carried by your phone with a portage, when the guest must read private files: your engine, your limits, cut at any moment.','Un mécanisme, trois métiers. Gratuit pour le visiteur, qui vient avec sa propre IA. Ou porté par ton téléphone avec un portage, quand l\'invité doit lire des fichiers privés : ton moteur, tes limites, coupé à tout moment.'),
 cards([(('Recruit','Recruter'),('Every candidate, interviewed.','Chaque candidat, interviewé.'),('A key on your page. Their AI interviews them; a sealed, ranked result comes back.','Une clé sur ta page. Leur IA les interviewe ; un résultat scellé et classé te revient.')),
 (('Support','Support'),('Every customer, answered.','Chaque client, répondu.'),('A link with a context and only the files you chose, for a time you set.','Un lien avec un contexte et seulement les fichiers choisis, pour une durée fixée.')),
 (('Sell','Vendre'),('Every question, answered.','Chaque question, répondue.'),('Your offers are a context. The proposals worth your time come back, ranked by your tags.','Tes offres sont un contexte. Les propositions qui valent ton temps reviennent, classées par tes tags.'))])+
 '<div id="positions" class="positions"></div>'+e('p','No open position on this page yet. Ask Aiwa: “open an interview for a baker, ten minutes, and put it on my profile”.','Aucun poste ouvert sur cette page pour l\'instant. Demande à Aiwa&nbsp;: « ouvre un entretien pour un boulanger, dix minutes, et mets-le sur mon profil ».','note','id="positions-empty"'),'uses')
# ---------------- FORGET + PAGE + GET ----------------
forget=[("Email","Email"),("Calendar","Agenda"),("Meetings","Réunions"),("CRM","CRM"),("Forms","Formulaires"),("Phone","Téléphone"),("Voicemail","Répondeur")]
cross=''.join(e('span',en,fr) for en,fr in forget)
rest='''<main>
%(uses)s
<section id="why">
  %(m1)s
  <div class="cross" id="cross">%(cross)s</div>
  <p class="ask"><em class="g s" %(ask)s>Forget. Ask.</em></p>
  %(l1)s
</section>
<section id="page">
  %(m2)s
  %(h2)s
  %(l2)s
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
'''%dict(uses=uses,m1=mono('Forget','Oublie'),cross=cross,ask=a('Oublie. Demande.'),
 l1=e('p','A whole new way to work: you ask, and the result moves forward with you. You want to meet, you want to build? Ask.','Une toute nouvelle façon de travailler : tu demandes, et le résultat avance avec toi. Tu veux rencontrer, tu veux construire&nbsp;? Demande.','lead rv'),
 m2=mono('Your page','Ta page'),h2=e('h2','A profile that adapts <em class="g s">to who looks.</em>',"Un profil qui s'adapte <em class=\"g s\">à qui regarde.</em>"),
 l2=e('p',"Your profile is a website that carries your context. It is adapted on the visitor's own phone by their own AI: skills first for a recruiter, another language for someone who prefers it. You never learn who is looking. Discover profiles, and change your look live. Create smart contracts and tokenise your assets, from your phone.","Ton profil est un site qui porte ton contexte. Il est adapté sur le téléphone du visiteur par sa propre IA&nbsp;: les compétences d'abord pour un recruteur, une autre langue pour qui la préfère. Tu ne sais jamais qui regarde. Découvre des profils, et change ton apparence en direct. Crée des smart contracts et tokenise tes actifs, depuis ton téléphone.",'lead rv'),
 m3=mono("In beta today","Aujourd'hui en bêta"),h3=e('h2','Do you want to be <em class="g s">among the first?</em>','Tu veux être parmi <em class="g s">les premiers&nbsp;?</em>'),
 l3=e('p','Aiwa is free: no account with us, no subscription. It works with the AI you already have, and you keep paying that provider the way you do today. On every device.',"Aiwa est gratuit&nbsp;: pas de compte chez nous, pas d'abonnement. Il marche avec l'IA que tu as déjà, et tu continues de payer ce fournisseur comme aujourd'hui. Sur tous tes appareils.",'lead'),
 m4=e('p','With the AIs you already use','Avec les IA que tu utilises déjà','mono" style="margin-top:28px'),note=e('p','Each build installs over the previous one.',"Chaque version s'installe par-dessus la précédente.",'note'))
body=hero+strip+S1+S2+S3+'<main>'+honest+'</main>'+rest+footer()
page('index.html',('Aiwa — take an interview','Aiwa — passe un entretien'),'Your AI works for you, even when it meets someone else\'s. Interviews, support, sales: each with their own AI. Contexting is the new messaging.','home',body,extra_js='<script>\n'+CONTACTS+'</script>\n')
print('home built')
