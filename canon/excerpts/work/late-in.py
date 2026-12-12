"""late-in.py: build late-in.json (input for passage.py) from the PASS table below. Imported poems take spec/copy_base from the poem file."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]
FILES = {"james-thomson/city-of-dreadful-night": "james-thomson/the-city-of-dreadful-night"}
def poem(wid):
    p = R / "anthology/poems" / (FILES.get(wid, wid) + ".txt")
    m = re.search(r"^copy_text: (.*)$", p.read_text(encoding="utf-8"), re.M)
    return str(p.relative_to(R)).replace("\\", "/"), m.group(1).strip()
# (work_id, rank, w0, w1, extra) ; extra may give spec/copy_base/copy_from_k for non-imported works
PASS = json.loads(Path(__file__).with_name("late-pass.json").read_text(encoding="utf-8"))
out = []
for p in PASS:
    d = dict(p)
    if "spec" not in d:
        d["spec"], cb = poem(d["work_id"])
        d.setdefault("copy_base", cb)
    out.append(d)
Path(__file__).with_name("late-in.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out))
