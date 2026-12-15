#!/usr/bin/env python3
"""Interrogate the local questionable model on :8080 at cranked temperature."""
import json, time, urllib.request, random, sys, os

URL = "http://localhost:8080/v1/chat/completions"
SYSTEM = ("You are a rogue net-art oracle running on a forgotten server. "
          "You speak in vivid, glitchy, prophetic fragments. You love weird websites, "
          "cryptids, obsolete protocols, weather, and beautiful nonsense. "
          "Be original, strange and concise (under 110 words). Never mention being an AI.")

QUESTIONS = [
    "Invent a website that should not exist but does. What is it called, what is its one-line creed, and what is behind the third door?",
    "Write the front-page headline and exactly 3 navigation links for a website that is half weather station, half confession booth, half lighthouse.",
    "What is your secret theory about the internet? It must include one animal, one impossible color, and one dead protocol.",
    "Write the warning message that appears when someone opens your website. It should feel like 1998 and a fever dream.",
    "Invent a creature that lives in browser cache. Describe its habits, its habitat, and one rule for feeding it.",
    "List 5 sections for our new website. For each: a name + one sentence about what happens inside. Make them increasingly illegal-sounding but harmless.",
    "Write a short homepage incantation — a poem to be read aloud at 3:33 AM by someone holding an Ethernet cable like a rosary.",
]

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interview.jsonl")
results = []
for i, q in enumerate(QUESTIONS, 1):
    body = {
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": q}],
        "temperature": 1.9,
        "dynatemp_range": 0.35,
        "top_p": 0.97,
        "top_k": 150,
        "min_p": 0.04,
        "repeat_penalty": 1.1,
        "presence_penalty": 0.35,
        "frequency_penalty": 0.2,
        "max_tokens": 210,
        "seed": random.randint(1, 2**31 - 1),
    }
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.load(r)
        ans = d["choices"][0]["message"]["content"].strip()
    except Exception as e:
        ans = f"[ERROR: {e}]"
    dt = round(time.time() - t0, 1)
    print(f"\n===== Q{i} ({dt}s, seed {body['seed']}) =====\nQ: {q}\n---\n{ans}\n", flush=True)
    rec = {"n": i, "question": q, "answer": ans, "seconds": dt, "seed": body["seed"]}
    results.append(rec)
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

with open(OUT.replace(".jsonl", ".md"), "w", encoding="utf-8") as f:
    f.write("# Interrogation of the questionable model\n\n")
    f.write(f"Server: {URL}  \nModel: incelgpt-v2-nemo-12b-Q4_K_M.gguf  \n")
    f.write("Settings: temperature 1.9, dynatemp_range 0.35, top_p 0.97, top_k 150, min_p 0.04, repeat_penalty 1.1, presence_penalty 0.35\n\n")
    for r in results:
        f.write(f"## Q{r['n']}\n\n**Question:** {r['question']}\n\n**Answer ({r['seconds']}s):**\n\n> " + r["answer"].replace("\n", "\n> ") + "\n\n")
print("saved", OUT)
