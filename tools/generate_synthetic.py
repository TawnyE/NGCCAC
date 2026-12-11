"""Fake windows so you can see the pipeline work before collecting real data.

Legit = smooth noisy rotations. Cheat = long dead-still stretches then
one fat snap onto target. Real cheats are subtler than this and real
legit players are weirder, so a model trained ONLY on this will
false flag real people. It exists to test plumbing, not to ban anyone.
"""
import json, random, sys
random.seed(42)
def legit():
    yaw=[random.gauss(0,4) for _ in range(120)]
    pitch=[random.gauss(0,2) for _ in range(120)]
    hits=[abs(random.gauss(8,5)) for _ in range(10)]
    return {"yaw_deltas":yaw,"pitch_deltas":pitch,"hit_angle_errors":hits}
def cheat():
    yaw=[0.0]*100+[random.uniform(25,45) for _ in range(6)]+[random.gauss(0,0.5) for _ in range(14)]
    pitch=[0.0]*100+[random.uniform(-8,8) for _ in range(6)]+[random.gauss(0,0.3) for _ in range(14)]
    hits=[abs(random.gauss(2,1.5)) for _ in range(10)]
    return {"yaw_deltas":yaw,"pitch_deltas":pitch,"hit_angle_errors":hits}
if __name__=="__main__":
    n=int(sys.argv[2]) if len(sys.argv)>2 else 200
    with open(sys.argv[1],"w") as fh:
        for _ in range(n//2):
            fh.write(json.dumps({"label":"legit","window":legit()})+"\n")
            fh.write(json.dumps({"label":"cheat","window":cheat()})+"\n")
    print("wrote",n,"synthetic windows to",sys.argv[1])
