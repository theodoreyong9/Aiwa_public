# Facts: what is true and may be shown (stage 0)

Sources: the copy given by the user (the lines below, in French, verbatim), the product (README, docs/specification.md, the application's code), the site `site/`, the real renders `site/faces/*.webp`.

## The user's copy (verbatim, the film's text)
« Tu veux un entretien ? Alors passe un entretien. / Tu veux un vendeur IA illimité gratuitement ? Aucun problème. / Tu veux plus d'autonomie et libérer tes relations ? / Découvre le système d'exploitation social et économique pour la coopération humain-IA. / Tu veux rencontrer, tu veux construire ? Demande le résultat. Il avance avec toi. / Oublie email, agenda, meetings, CRM, formulaire, téléphone, répondeur. Oublie. / Découvre une toute nouvelle façon de travailler. / Tu veux des clients, des candidats, des propositions adaptées ? Et s'il suffisait de demander ? / Découvre des profils et personnalise totalement ton apparence en live. / Créer des smart contrats gratuitement et tokenise n'importe quel actif. / Contexting is the new messaging. / Avec les systèmes et outils que tu utilises déjà. / 100 % gratuit. / Aujourd'hui en bêta. / Tu veux être parmi les premiers ? / Et là une scène avec un commercial, le téléphone à l'oreille, et l'oreillette dans l'autre oreille qui lui souffle les réponses. / Commente aiwa. »

## What the product really does (each line of the copy → where it is true)
- **Entretien / vendeur IA illimité gratuit**: a key or a link; the visitor works the owner's context with their own AI (free for both, public files), or through a portage carried by the owner's phone. Results come back sealed. (spec §4)
- **Autonomie, relations**: the Angel watches the relationships and tells the next move; relations are the people kept, their GitHub name is a tag. (spec §3)
- **Le souffleur**: in a call (normal, WhatsApp, Telegram) the Soldier whispers the answer from the tags chosen. (spec §3, Call) The scene asked for is exactly this.
- **Oublie email, agenda, CRM, formulaire, téléphone, répondeur**: the user's claim; what Aiwa does in their place is the agent, the agenda, the interview forms replaced by interviews, the prompter. Said as the user's promise.
- **Personnalise ton apparence en live**: the face wears accessories (mohawk, monocle, sunglasses…), chosen per character; the profile page adapts to who looks. (faces/, spec §3)
- **Smart contrats, tokenise**: wallet, contracts as plain reducers, shares; the yellow paper says the legal layer stays outside the protocol. The word « gratuitement » and « n'importe quel actif » are the user's claims; to be checked by the user (network costs, legal layer) before any paid diffusion.
- **Contexting is the new messaging**, **systèmes et outils que tu utilises déjà**: any AI as the brain (Claude, ChatGPT, Gemini, Grok, DeepSeek), any MCP service as a tool; works with the user's own GitHub.
- **100 % gratuit, bêta**: no subscription at Aiwa; the AI provider stays paid by the user as today. In beta.
- **Commente aiwa**: a call to action for a social post (a comment word); the film ends on it. Nothing is shown that the product cannot do.

## Illustration, not testimony
The call (Léa, the client, the questions, « le devis », « vendredi ») is an invented scene, drawn, announced as an illustration by its drawing style. No figure, client, result or percentage is shown as real. The prices and names in it are not displayed as facts.

## Material and rights
- The face: the application's own head render, `site/faces/agent.webp` and the accessory renders. Ours.
- Fonts: Geist, Geist Mono (SIL OFL), from the application.
- Music: a track of the registry, credited in brief.md. Voice: synthesised (Piper, `voice.py`) if the model can be downloaded, otherwise none.
- Footage: none. The registry (NASA, Internet Archive) holds nothing of a person on a call, and a drawn person is not presented as a recording.
