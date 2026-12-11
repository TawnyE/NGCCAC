"""Aim features. One window in, one flat dict out.

A window is 10 seconds of one player fighting. The plugin sends raw
rotation deltas and hit angles; everything clever happens here so you
can change features without touching the jar. That split is the whole
point of this project, do not weld them back together.
"""
import math, statistics

FEATURES = ["snap_max","rot_std","still_share","hit_err_mean",
            "off_angle_ratio","yaw_pitch_corr","rot_mean"]

def _std(xs): return statistics.pstdev(xs) if len(xs)>1 else 0.0
def _mean(xs): return sum(xs)/len(xs) if xs else 0.0

def extract(window):
    yaw = [float(x) for x in window.get("yaw_deltas",[])]
    pitch = [float(x) for x in window.get("pitch_deltas",[])]
    hits = [float(x) for x in window.get("hit_angle_errors",[])]
    rot = [math.hypot(y,p) for y,p in zip(yaw,pitch)] or [0.0]
    # yaw/pitch correlation: humans couple them loosely, some aim
    # assists drive one axis and barely touch the other.
    corr = 0.0
    if len(yaw)>2 and _std(yaw)>0 and _std(pitch)>0:
        my,mp=_mean(yaw),_mean(pitch)
        corr=sum((a-my)*(b-mp) for a,b in zip(yaw,pitch))/(len(yaw)*_std(yaw)*_std(pitch))
    return {
      "snap_max": max(rot),
      "rot_std": _std(rot),
      "still_share": sum(1 for r in rot if r<0.5)/len(rot),
      "hit_err_mean": _mean(hits),
      "off_angle_ratio": (sum(1 for h in hits if h>25)/len(hits)) if hits else 0.0,
      "yaw_pitch_corr": corr,
      "rot_mean": _mean(rot),
    }
