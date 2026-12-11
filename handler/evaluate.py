"""Score a labelled file with an existing model. Use data the model
has NEVER seen, ideally from different players. See docs/03-testing.md."""
import sys
from model import AimModel
from train import load
if __name__=="__main__":
    model=AimModel.load(sys.argv[1]); rows=load(sys.argv[2])
    for name in ("legit","cheat"):
        sub=[f for y,f in rows if (y==1)==(name=="cheat")]
        flagged=sum(1 for f in sub if model.score_features(f)>=model.threshold)
        print(f"{name}: {flagged}/{len(sub)} flagged")
