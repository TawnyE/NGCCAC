"""Build the starter aim model yourself. That is the point.

    python3 tools/build_starter_model.py

Trains 8 parameters (7 weights + bias) on handler/data/sample.jsonl:
32 real windows, 24 legit from 3 sessions, 8 aim-assist. Deliberately
little data. It is enough to learn the pipeline and nowhere near
enough to ban anyone, and anyone telling you their tiny dataset is
enough is selling you a false-flag machine.

Prints honest held-out numbers first (leave-one-legit-session-out),
then trains on everything and writes handler/my_model.json. Compare
it with the shipped starter_model.json, then go collect your own
players and beat both. GitHub file limits are not the reason the
sample is small - teaching is. A finished model teaches nothing.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "handler"))
from features import extract
from train import train

rows = [json.loads(l) for l in open(ROOT / "handler/data/sample.jsonl") if l.strip()]
data = [(r["label"], r["session"], extract(r["window"])) for r in rows]
def as_rows(ds): return [(1 if l == "cheat" else 0, f) for l, _, f in ds]

print(f"sample: {len(data)} windows "
      f"({sum(l=='legit' for l,_,_ in data)} legit, {sum(l=='cheat' for l,_,_ in data)} aim-assist)")
for held in sorted({s for l, s, _ in data if l == "legit"}):
    m = train(as_rows([d for d in data if d[1] != held]))
    te = [d for d in data if d[1] == held]
    flagged = sum(m.score_features(f) >= 0.75 for _, _, f in te)
    print(f"held-out {held}: {flagged}/{len(te)} legit flagged at 0.75")
model = train(as_rows(data))
model.save(str(ROOT / "handler/my_model.json"))
for label in ("legit", "cheat"):
    sub = [f for l, _, f in data if l == label]
    flagged = sum(model.score_features(f) >= model.threshold for f in sub)
    print(f"training {label}: {flagged}/{len(sub)} flagged (optimistic, it studied these)")
print("wrote handler/my_model.json - now collect your own data and retrain")
