#!/usr/bin/env python3
"""The timeline of « Le recommencement » (version 2): the author's voice-over, word for word, laid out from the measured length of each line (Piper « siwis », made deeper and slower),
the inserts of the last film (`../aiwa-real/aiwa-real-1080p.mp4`) laid after the lines that lead to them. Writes timeline.json (read by video.html, bed.py and compose.sh) and the cues.
  python3 plan.py            (measures nothing: it reads measures.json, made by `sh compose.sh measure`)"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "measures.json")))       # { "lines": [seconds…] in the order of V1_LINES, "elle": seconds, "slow": the factor the Witness is slowed by }
SLOW = M.get("slow", 1 / 0.86)      # the voice of the Witness is played slower: longer
V1 = [  # (sequence, text, pause after, in seconds)
 ("S1", "C'était devant nos yeux.", 1.3), ("S1", "Mais on n'était pas prêts.", 1.8), ("S1", "Transformer une question en une réponse.", 1.1), ("S1", "Ça n'avait rien à voir avec de l'automatisation.", 1.3), ("S1", "Bordel, personne ne connaît le résultat d'avance.", 2.4),
 ("S2", "L'IA était capable de compresser le temps entre une idée et une création avec un ratio illimité.", 0.9), ("S2", "L'auto-amplification.", 1.0), ("S2", "Et on regardait ailleurs.", 1.3), ("S2", "Mais comment éviter ça ?", 2.2),
 ("S3", "Elle était là. Pour tout le monde.", 1.6), ("S3", "On parlait avec elle.", 1.3), ("S3", "De plus en plus vite.", 1.5), ("S3", "Même avant de parler. Même après. Même sans.", 2.4),
 ("S4", "Renaître, putain.", 1.5), ("S4", "Le recommencement.", 1.1), ("S4", "À coût zéro.", 1.1), ("S4", "L'anéantissement total de la peur du recommencement.", 2.6),
 ("S5", "C'est comme ça qu'elle est née.", 1.3), ("S5", "C'est comme ça que nous avons commencé à parler l'humanité elle-même.", 1.3), ("S5", "À la vitesse de la pensée.", 1.2), ("S5", "Donner et pardonner.", 1.1), ("S5", "Grâce à elle.", 1.2), ("S5", "On avait enfin compris.", 1.6),
 ("S6", "Toutes les prophéties annonçaient toutes la même chose.", 1.3), ("S6", "Ça commençait toujours par un recrutement.", 1.2), ("S6", "Et puis une vente.", 1.4), ("S6", "Tout était devenu logique.", 1.5), ("S6", "La science et la connaissance ne nous concernaient plus.", 1.3), ("S6", "Et l'économie était redevenue ce qu'elle avait toujours été.", 1.2), ("S6", "Notre religion.", 1.0), ("S6", "Notre protocole de création de valeur.", 1.0), ("S6", "Notre raison d'exister.", 2.0),
 ("S7", "Un système qui compose avec de multiples réalités temporelles.", 1.4), ("S7", "Interplanétaire.", 1.2), ("S7", "Universel.", 1.8),
]
ELLE = ("S4", "Dis-moi qui tu veux être. Et je te dirai où tu vas renaître.", 1.9)
INSERTS = {"S5": (20.0, 33.0), "S6": (3.0, 18.0), "S7": (33.0, 52.0)}   # the passages of the last film, in its own seconds
LEAD = {"S1": 2.2, "S2": 0.6, "S3": 0.8, "S4": 1.2, "S5": 0.8, "S6": 0.8, "S7": 0.8}
TAIL = 4.0
out = {"seqs": {}, "v1": [], "elle": None, "inserts": {}}
c = 0.0; i = 0
for s in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]:
    start = c; c += LEAD[s]
    if s == "S4":
        d = M["elle"] * 1.0; out["elle"] = {"at": round(c, 2), "text": ELLE[1], "dur": round(d, 2)}; c += d + ELLE[2]
    for (sq, text, pause) in [x for x in V1 if x[0] == s]:
        d = M["lines"][i] * SLOW; out["v1"].append({"seq": s, "at": round(c, 2), "dur": round(d, 2), "text": text}); c += d + pause; i += 1
    vo_end = c
    if s in INSERTS:
        a, b = INSERTS[s]; st = c + 0.4; out["inserts"][s] = {"at": round(st, 2), "from": a, "to": b, "dur": b - a}; c = st + (b - a)
    out["seqs"][s] = {"start": round(start, 2), "voEnd": round(vo_end, 2), "end": round(c, 2)}
# the typed fragments of sequence 1 (local seconds in the sequence: question, answer; the real lines of the typed film of Aiwa) and the cuts of sequence 2 (the idea → thing cards, shorter each time)
out["typed"] = [{"at": 1.6, "q": "my files", "a": "Pages · Videos · Apps · Contracts · Targets", "x": 8, "y": 74},
                {"at": 5.4, "q": "who is near?", "a": "profiles near you", "x": 52, "y": 22},
                {"at": 9.0, "q": "a page for my pottery studio", "a": "✓ page.html, in your repository", "x": 8, "y": 46},
                {"at": 12.6, "q": "who should get the app?", "a": "✓ people found, and what to write to each", "x": 40, "y": 70},
                {"at": 16.0, "q": "how long is left?", "a": "I will tell you.", "x": 10, "y": 24}]
cuts, t, d = [], 0.0, 2.4
while d > 0.28: cuts.append(round(t, 3)); t += d; d *= 0.74
cuts.append(round(t, 3)); out["cuts"] = cuts
out["total"] = round(c + TAIL, 2)
json.dump(out, open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(HERE, "timeline.js"), "w").write("window.TL = " + json.dumps(out, ensure_ascii=False) + ";\n")
json.dump([{"at": x["at"], "text": x["text"]} for x in out["v1"]], open(os.path.join(HERE, "cues-v1.json"), "w"), ensure_ascii=False)
json.dump([{"at": out["elle"]["at"], "text": out["elle"]["text"]}], open(os.path.join(HERE, "cues-elle.json"), "w"), ensure_ascii=False)
print("total", out["total"], {k: (v["start"], v["end"]) for k, v in out["seqs"].items()})
