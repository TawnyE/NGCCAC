import json, subprocess, sys, pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"handler"))
from features import extract
from model import AimModel
from train import load, train

def test_synthetic_pipeline(tmp_path=None):
    out="/tmp/ngccac-open-synth.jsonl"
    subprocess.check_call([sys.executable,str(ROOT/"tools/generate_synthetic.py"),out,"400"])
    rows=load(out); model=train(rows)
    legit=[f for y,f in rows if y==0]; cheat=[f for y,f in rows if y==1]
    lf=sum(model.score_features(f)>=model.threshold for f in legit)
    cf=sum(model.score_features(f)>=model.threshold for f in cheat)
    assert lf<=len(legit)*0.05, lf
    assert cf>=len(cheat)*0.9, cf
    print(f"legit flagged {lf}/{len(legit)}, cheat flagged {cf}/{len(cheat)}")

def test_starter_model_loads():
    m=AimModel.load(str(ROOT/"handler/starter_model.json"))
    s=m.score_window({"yaw_deltas":[0]*50,"pitch_deltas":[0]*50,"hit_angle_errors":[1,2]})
    assert 0<=s<=1

if __name__=="__main__":
    test_synthetic_pipeline(); test_starter_model_loads(); print("OK")
