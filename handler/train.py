"""Train the aim model from labelled windows.

    python3 train.py data/labelled.jsonl starter_model.json

Each line: {"label": "legit"|"cheat", "window": {...}}
Read docs/02-training.md before you trust the numbers this prints.
Accuracy on your own training data means almost nothing.
"""
import json, math, statistics, sys
from features import FEATURES, extract
from model import AimModel

def load(path):
    rows=[]
    for line in open(path):
        line=line.strip()
        if not line: continue
        d=json.loads(line)
        rows.append((1 if d["label"]=="cheat" else 0, extract(d["window"])))
    return rows

def train(rows, epochs=800, lr=0.1):
    if len(rows)<20: raise SystemExit("need at least 20 labelled windows, got %d"%len(rows))
    if len({y for y,_ in rows})<2: raise SystemExit("need both legit AND cheat examples")
    means=[statistics.mean(f[n] for _,f in rows) for n in FEATURES]
    scales=[statistics.pstdev([f[n] for _,f in rows]) or 1.0 for n in FEATURES]
    X=[[ (f[n]-means[i])/scales[i] for i,n in enumerate(FEATURES)] for _,f in rows]
    y=[r[0] for r in rows]; w=[0.0]*len(FEATURES); b=0.0
    for epoch in range(epochs):
        gw=[0.0]*len(w); gb=0.0
        for xi,yi in zip(X,y):
            p=1/(1+math.exp(-max(-30,min(30,b+sum(a*c for a,c in zip(w,xi))))))
            e=p-yi; gb+=e
            for i in range(len(w)): gw[i]+=e*xi[i]
        for i in range(len(w)): w[i]-=lr*(gw[i]/len(X)+0.001*w[i])  # tiny L2, keeps weights sane
        b-=lr*gb/len(X)
    return AimModel(w,b,means,scales)

if __name__=="__main__":
    rows=load(sys.argv[1]); model=train(rows); model.save(sys.argv[2])
    for name in ("legit","cheat"):
        sub=[f for y,f in rows if (y==1)==(name=="cheat")]
        flagged=sum(1 for f in sub if model.score_features(f)>=model.threshold)
        print(f"{name}: {flagged}/{len(sub)} flagged (training data, optimistic!)")
    print("saved",sys.argv[2])
