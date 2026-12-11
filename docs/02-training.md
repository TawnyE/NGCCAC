# Training

    python3 tools/build_starter_model.py   # from the 32-window sample
    cd handler && python3 train.py data/labelled.jsonl my_model.json  # your data
    python3 server.py my_model.json 8765

That is genuinely it. Logistic regression on seven aim features:
snap size, rotation spread, dead-still share, hit angle error,
off-angle hit ratio, yaw/pitch coupling, mean rotation.

## Reading the output without fooling yourself

`train.py` prints flag rates on the training data. Those numbers are
optimistic by construction - the model just studied those exact
windows. A perfect score there usually means overfitting, not genius.

## Threshold

`threshold` in the model file (default 0.75) trades catches against
false flags. Raising it is almost always the right first move when
legit players complain. Chasing the last few cheat windows by
lowering it is how anti-cheats get a reputation, and not a good one.

## The starter model, honestly

The shipped `starter_model.json` is 8 parameters trained on a small
slice of real windows (69 legit, 8 aim-assist). That is a taste, not
a dataset. Aim assist in that slice looked *smoother* than legit -
less rotation spread, almost no near-still samples - which is why
some weights are negative. Your players will differ. Retrain on
them before you trust a single alert.
