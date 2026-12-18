from build import *
def S_(*a,**k): return scene(*a,**k)
# ---------------- HERO ----------------
hero='''<section class="scene vhero full" id="top" data-h="190">
  <div class="stage">
    <div class="vground" aria-hidden="true"></div>
    <canvas class="vseq vhero-seq" data-seq="hook" data-n="31" data-from=".4" aria-hidden="true"></canvas>
    <div class="vhud" aria-hidden="true">
      <p class="vh1"><i></i><b %(h1a)s>AI · YOURS</b><small %(h1b)s>ONE PER PERSON</small></p>
      <p class="vh2"><i></i><b %(h2a)s>IT SPEAKS FOR YOU</b><small %(h2b)s>NOT FOR ANYONE ELSE</small></p>
    </div>
    <div class="vtext">
      %(kick)s
      <h1 class="vmega"><span class="a" %(l1)s>Your universe.</span><span class="b s g" %(l2)s>Your will.</span></h1>
      %(sub)s
      <div class="cta"><a class="btn main" href="#get" %(c1)s>Be among the first</a><a class="btn line" href="#exchange" %(c2)s>See one exchange</a></div>
    </div>
    <p class="vscroll mono" %(sc)s>Scroll</p>
  </div>
</section>
'''%dict(kick=e('p','You want an interview?','Tu veux un entretien&nbsp;?','vkick'),l1=a('Ton univers.'),l2=a('Ta volonté.'),
 h1a=a('IA · À TOI'),h1b=a('UNE PAR PERSONNE'),h2a=a('ELLE PARLE POUR TOI'),h2b=a('PAS POUR UN AUTRE'),sc=a('Défiler'),
 sub='<p class="vsub">%s<small %s>%s</small></p>'%(e('span','<b>Your AI works for you.</b> Even when it meets someone else\'s.','<b>Ton IA travaille pour toi.</b> Même quand elle rencontre celle d\'un autre.'),a('Aucun compte partagé. Aucune plateforme centrale.'),'No shared account. No central platform.'),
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
def vstage(seq,n,labels='',cls='',frm=''):
    return '<div class="vstage %s"><canvas class="vseq" data-seq="%s" data-n="%d"%s aria-hidden="true"></canvas>%s</div>'%(cls,seq,n,frm,labels)
def vl(txt,fr,cls): return '<span class="vl %s" %s>%s</span>'%(cls,a(fr),txt)
SR=scene('recruit',280,headb(('Recruit','Recruter'),('You recruit? <em class="s g">Every candidate, interviewed.</em>','Tu recrutes&nbsp;? <em class="s g">Chaque candidat, interviewé.</em>')),
 vstage('recruit',30,vl('YOU','TOI','l1')+vl('THEIR OWN AI','LEUR PROPRE IA','l2')),
 cap('<b>Unlimited interviews. Free.</b> A key on your page: each candidate is interviewed by their own AI.','<b>Des entretiens illimités. Gratuits.</b> Une clé sur ta page : chaque candidat est interviewé par sa propre IA.')+
 cap('<b>Your candidates come with their own AI.</b> It works the brief with them, from what they know of themselves.','<b>Tes candidats viennent avec leur propre IA.</b> Elle travaille le brief avec eux, à partir de ce qu\'ils savent d\'eux.')+
 cap('<b>A sealed, ranked result comes back.</b> Score, strengths, reservations. Only you can open it.','<b>Un résultat scellé et classé revient.</b> Score, points forts, réserves. Toi seul peux l\'ouvrir.'))
SS=scene('sell',280,headb(('Sell','Vendre'),('You sell? <em class="s g">Every question, answered.</em>','Tu vends&nbsp;? <em class="s g">Chaque question, répondue.</em>')),
 vstage('sell',30,vl('YOU','TOI','l1 r')+vl('THEIR OWN AI','LEUR PROPRE IA','l2 r')),
 cap('<b>An unlimited salesperson. Free.</b> Your offers are a context; your AI answers, day and night.','<b>Un vendeur illimité. Gratuit.</b> Tes offres sont un contexte ; ton IA répond, jour et nuit.')+
 cap('<b>Your customers come with their own AI.</b> Both sides talk with what they chose to show.','<b>Tes clients viennent avec leur propre IA.</b> Les deux côtés parlent avec ce qu\'ils ont choisi de montrer.')+
 cap('<b>The proposals worth your time come back,</b> ranked by your tags.','<b>Les propositions qui valent ton temps reviennent,</b> classées par tes tags.'))
S1=scene('exchange',360,headb(('One exchange','Un échange'),('Two people. Two AIs. <em class="s g">Two private spaces.</em>','Deux personnes. Deux IA. <em class="s g">Deux espaces privés.</em>')),vstage('give',25,vl('A COMPANY','UNE ENTREPRISE','l1')+vl('A CANDIDATE','UN CANDIDAT','l2')+'<span class="vchips"><i>READ</i><i>24 HOURS</i><i>NO COPY</i></span>'),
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
tagviz='<div class="files">%s<div class="beam" aria-hidden="true"></div></div><div class="legend"><span><i style="background:#f47bcb"></i>%s</span><span><i style="background:#5d5473"></i>%s</span></div>'%(fh,e('span','Worked by a visitor\'s AI','Travaillés par l\'IA d\'un visiteur'),e('span','Personal: you decide who follows it','Perso : tu décides qui le suit'))
S2=scene('tags',300,headb(('Access','Accès'),('Tags are the <em class="s g">only door.</em>','Les tags sont <em class="s g">la seule porte.</em>')),'<div class="vtags">'+vstage('each',30,vl('#candidate','#candidat','t1')+vl('#support · sales','#support · ventes','t2')+vl('#personal','#perso','t3'))+'<div class="vfiles">'+tagviz+'</div></div>',
 cap('<b>Candidate, Support & Sales:</b> a visitor\'s AI can read the file and answer. The visitor never opens it themselves.','<b>Candidat, Support & Ventes&nbsp;:</b> l\'IA d\'un visiteur peut lire le fichier et répondre. Le visiteur ne l\'ouvre jamais lui-même.')+
 cap('<b>Personal</b> stays yours to open: it reaches whoever follows its tag, or goes in a link you build with a tag of yours, for one person, for a limited time.','<b>Perso</b> reste à toi d\'ouvrir : il va à ceux qui suivent son tag, ou dans un lien que tu construis avec un tag à toi, pour une personne, pour un temps limité.'))
# ---------------- THE WHISPER ----------------
def ex(q,qf,w,wf,tag):
    return '<div class="ex"><div>%s%s</div><div class="w">%s%s<br><span class="tag">%s</span></div></div>'%(e('span','The client','Le client','who'),e('p',q,qf,'q'),e('span','Aiwa whispers','Aiwa souffle','who'),e('span',w,wf),tag)
exs=ex('Can you do it by Friday?','Tu peux le faire pour vendredi&nbsp;?','Yes. Ask which scope first.','Oui. Demande d\'abord le périmètre.','#sales')+ex('And why you, and not them?','Et pourquoi vous, plutôt qu\'eux&nbsp;?','Tell them everyone brings their own AI. Then stop talking.','Dis-leur que chacun vient avec sa propre IA. Puis tais-toi.','#sales')+ex('Okay. We sign.','D\'accord. On signe.','Nice one.','Bien joué.','#sales')
callviz='<div class="call"><div class="top"><i class="dot"></i>%s<span class="wave" aria-hidden="true">%s</span></div><div class="exs">%s</div><div class="dots" aria-hidden="true"><i></i><i></i><i></i></div></div>'%(e('span','Live call · an example, drawn','Appel en direct · un exemple, dessiné'),'<i></i>'*14,exs)
S3=scene('whisper',300,headb(('The Soldier','Le Soldat'),('Someone whispers <em class="s g">the answer.</em>','Quelqu\'un te souffle <em class="s g">la réponse.</em>')),callviz,
 cap('The Soldier goes with you in your calls. It draws only on the tags you chose, and whispers while you talk.','Le Soldat t\'accompagne dans tes appels. Il ne puise que dans les tags que tu as choisis, et te souffle pendant que tu parles.'))
NETW='''<section class="vnet full" id="network">
  <canvas id="net" aria-hidden="true"></canvas>
  <div class="vnt">
    %(m)s
    %(h)s
    %(l)s
    <p class="vcount mono" aria-hidden="true">NODES <b id="nn">000</b> · LINKS <b id="nl">000</b></p>
  </div>
  <div class="vphones" aria-hidden="false">
    <img class="p1" src="img/s1.webp" alt="%(alt1)s" width="432" height="960" loading="lazy">
    <img class="p2" src="img/s2.webp" alt="%(alt2)s" width="432" height="960" loading="lazy">
    <img class="p3" src="img/s3.webp" alt="%(alt3)s" width="432" height="960" loading="lazy">
  </div>
  <p class="vcred mono">3D rendered in Blender (HDRI Poly Haven, CC0) · lights followed in a night view of Chicago — Julian Boed, CC BY 2.0</p>
</section>
'''%dict(m=mono('The app','L\'app'),h=e('h2','A social and economic <em class="s g">operating system.</em>','Un système d\'exploitation <em class="s g">social et économique.</em>'),l=e('p','Every light is a person with their own AI. Contexts travel sealed between them; tags are the doors. The three screens are the real ones of the application.','Chaque lumière est une personne avec sa propre IA. Les contextes voyagent scellés entre elles ; les tags sont les portes. Les trois écrans sont ceux, réels, de l\'application.','lead'),alt1='Production: the categories of her files',alt2='Wallet',alt3='Power: the switches')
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
  <canvas class="vseq vfin" data-seq="aiwa" data-n="25" data-self="1" data-from=".2" aria-hidden="true"></canvas>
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
body=hero+SR+SS+S1+S2+S3+NETW+'<main>'+honest+'</main>'+rest+footer()
page('index.html',('Aiwa — take an interview','Aiwa — passe un entretien'),'Your AI works for you, even when it meets someone else\'s. Interviews, support, sales: each with their own AI. Contexting is the new messaging.','home',body,extra_js='<script>\n'+CONTACTS+'</script>\n',strip=True)
print('home built')
