# Collecting data

Your model learns the difference between YOUR legit players and the
cheats YOU recorded. Nothing else. So collect like it matters,
because it is the entire product.

## Legit data (collect more than you think)

    /ngccacopen record legit

Fight normally. Get different people: high sens, low sens, high ping,
trackpad gremlins, the one friend who plays like a washing machine.
Ten windows from ten players beats a thousand windows from you,
because a model trained on one legit player learns "not me = cheat"
and that shit will false flag everyone.

## Cheat data

    /ngccacopen record cheat

Use a test server, never your live one. Record each cheat type
separately if you can, and write down settings. Low-setting aim
assist is the hard case; blatant snap aura teaches the model almost
nothing it did not already know.

## Where it lands

`plugins/NGCCAC-Open/recordings/labelled.jsonl`, one window per line.
Copy it to `handler/data/labelled.jsonl` when you are ready to train.
Keep a chunk aside, untouched, for testing (docs/03). If training
eats every window you own, you have no honest way to measure anything.

Aim assist specifically: record it at the settings people actually
use, not maxed-out meme settings. Subtle assist is mostly
smoothness, and smoothness only shows up against legit players who
are also smooth. If your legit set is all shaky beginners, your
model will learn "good aim = cheat" and you will ban your best
player first. Ask me how I know that pattern.
