---
name: interview
description: Interviews, and how to use them on her own page or profile so that a visitor talks with HIS OWN Aiwa, with his own engine, about her.
---

# Interviews, and « talk with your own Aiwa » on her page

An interview is a short talk that the VISITOR's own agent has with him, on his phone and with his own engine (his model, his key: none of it ever reaches her),
following a brief that she wrote. At the end the conclusion goes back to her, sealed with her public key, as a note in the issues of her public repository.
It is the same system whether a recruiter interviews candidates or she lets the visitors of her page meet their Aiwa through hers.

## When she asks for it

Understand it without the word « interview ». She means this when she says that a visitor of her page or profile should be able to: talk with his own Aiwa,
see the real face of his own agent, use his own engine, « do like the interviews », or use on her page the same system that her Aiwa has.
Do not build a chat that calls a model with her key (that is the portage, with her engine and her tokens). Here the visitor's engine speaks.

## The agent of her page (nothing to set up)

Her own profile already has one, made by itself: an interview named « Aiwa page », shown first on her profile (a button for the visitors who open it in Aiwa, and the link below).
Its brief is her page itself, taken by the visitor's own application from her repository: do not write a brief for it, and do not ask her for a key. Her only setting is
« Record the applications of my page » (Received, the « Profile » key, block « On Page »; also in Agent, Soldier): on, the conclusion of each talk comes back to her; off, the visitor still talks with his own agent and his own engine
and nothing is sent to her. The setting is published in the offer, so it holds while her phone is off. Tell her so when she asks for this.
The steps below are for ANOTHER interview of hers (a recruiter's, with its own brief).

## How to set it up

1. **The offer.** An interview key is made in the application (Agent, Interview, the keys; or by asking the agent): a title, a brief, the minutes (2 to 60) and the days kept.
   The offer is published as `Interviews/<name>.json` in her public repository (the application does it; never write it by hand, it holds the public key).
   The key is written `owner/repository~name`.
2. **The brief is for the visitor's agent**, not for the visitor: who she is, what the page offers, what the agent should ask the visitor and what to tell him, in her words,
   up to 8000 characters. It is public: no secret, no private fact. Tell the agent what it may NOT do (it carries out nothing, it only talks).
3. **The page.** One plain link, with words that say what it does (the page skill applies; at a visitor's the page runs no script):

   `<a href="aiwa://interview?key=owner/repository~name">Talk with your own Aiwa</a>`

   In the Aiwa application the link opens the interview in his own agent. Where the application is not installed it does nothing: also write the key as text next to it
   and say that it is read in Aiwa (Agent, Interview). When the visitor opens her profile in Aiwa, the application itself shows a button for the first interview she published.
4. **What comes back.** The conclusion of each talk is read in the tab Received (the key « Profile »; for another interview, in Search, Candidates), and kept for the days she chose. Say so to her; never promise more
   (no transcript of what the visitor said to his own agent, only the conclusion his agent chose to give).

## Limits to say plainly

- The visitor needs the application and an engine of his own. The real, animated face is the application's: a web page cannot show it, and a still image is only a picture.
- The talk happens in his application, not in the page. The page only holds the link and the words around it.
- Several offers can exist; the profile shows the first one as a button, links to the others can be put in the page.
- Never put her key, her engine or her tokens in the page. What the visitor's agent knows of her is the brief.

## The tab « Received » and her Aiwa address

Everyone who uses Aiwa has an Aiwa address (shown at the top of Received, in Soldier and in « Me » in Search: a touch copies it). Another user can send her, from her profile sheet,
one of the four mandates that can be reached from outside, with its context: the interpreter, the call, the portage (an invitation link) and the interview (a key). It is left as a note
named `aiwa:share` in the issues of her profile repository, so it waits there while her phone is off. The tab Received (bottom bar, red dot when something waits) lists them with one key
per mandate (interpreter, call, portage, interview, and « Profile » for the visitors of her page) and a key to search (field, filters, orders, labels). A sender is marked known when her address
is one of her favourites or of the people met. Refusing closes the note. Nothing is verified about who sends: the address in the note is only what the sender wrote.
She sends from the profile sheet of a favourite (Search, Favourites): the agent has no way to send it for her; say where to do it.

## When a mandate is on and she is looking at a page

On Home, when a mandate is on, a round pill with the agent's face (or light) shows in a corner of the page, and a touch on it opens the ear of the agent; the page itself keeps no face.
