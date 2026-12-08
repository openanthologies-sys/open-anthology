import sys, json
for fn in sys.argv[1:]:
    for l in open(fn, encoding="utf-8"):
        if l.startswith("WORK"): print("##", l.strip()); continue
        try: r = json.loads(l)
        except Exception: print(l.strip()[:200]); continue
        print(f'{r["anth"]:>28} h{r["hits"]:<4} w{r["w0"]}-{r["w1"]} a{r["a0"]}-{r["a1"]} | {r["afirst"][:50]} ... {r["alast"][:40]} | above: {" / ".join(x[:40] for x in r["above"][-3:])}')
