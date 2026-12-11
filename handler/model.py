"""Tiny logistic regression. No numpy, no sklearn, no magic.

Seven features, seven weights, one bias. You can read the whole model
in a text editor, which is exactly why it is a good starter: when it
false flags some poor legit player you can actually see why.
"""
import json, math
from features import FEATURES, extract

class AimModel:
    def __init__(self, weights, bias, means, scales, threshold=0.75):
        self.weights=weights; self.bias=bias
        self.means=means; self.scales=scales; self.threshold=threshold
    @classmethod
    def load(cls, path):
        d=json.load(open(path)); return cls(d["weights"],d["bias"],d["means"],d["scales"],d.get("threshold",0.75))
    def save(self, path):
        json.dump({"features":FEATURES,"weights":self.weights,"bias":self.bias,
                   "means":self.means,"scales":self.scales,"threshold":self.threshold},
                  open(path,"w"), indent=2)
    def score_features(self, feats):
        z=self.bias
        for i,name in enumerate(FEATURES):
            scale=self.scales[i] or 1.0
            z+=self.weights[i]*((feats[name]-self.means[i])/scale)
        return 1/(1+math.exp(-max(-30,min(30,z))))
    def score_window(self, window):
        return self.score_features(extract(window))
