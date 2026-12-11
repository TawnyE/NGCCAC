# Testing honestly

    python3 evaluate.py my_model.json data/held-out.jsonl

Rules:

1. **Held-out means held out.** Different recording session at
   minimum, different players if you can manage it.
2. **Watch the legit number first.** Cheat catch rate is vanity;
   legit flag rate is whether your server trusts the thing.
3. **Session-split, not window-split.** Windows from the same fight
   look alike. Splitting randomly leaks near-duplicates into both
   sides and inflates every score.
4. **Shadow mode before alerts.** Run it, log flags, tell nobody,
   review a week of them by hand. If you would not ban off the
   evidence, the model is not ready, whatever the percentages say.

Worked example, the starter model: training on all 77 windows
flags 0/69 legit and 5/8 aim-assist, which sounds great and means
little. Leave-one-legit-session-out flagged 0/69 legit at 0.75,
and a time-split aim-assist holdout caught 2/4. Those held-out
numbers are the ones worth quoting, and even they rest on 3 legit
sessions. More legit players is the whole game.
