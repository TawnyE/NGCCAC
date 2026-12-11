# NGCCAC Open

The open version of NGCCAC. Not the closed one with the serial numbers
filed off - a smaller, honest pipeline you can actually read end to
end in an afternoon, customise, and train on your own players.

This repo is here for giving you tools to make your own cloud checks, AI models, whatever floats your boat. Contribute something new if you want, or keep it secret. Doesn't really matter. This project is unlicensed - nobody is governing you to hide your projects, keep them private, or not sell them.

## What you get

- `plugin/` - a Paper collector jar. Watches combat rotations and
  hits, sends 10-second windows to the handler, alerts staff.
- `handler/` - a Python server (standard library only) that scores
  windows with a tiny aim model and stores labelled training data.
- A **starter aim model**: 8 parameters (7 weights + bias), aim-assist
  only, trained on a small slice of real collected windows - 69 legit
  from 3 sessions and 8 aim-assist. Held out honestly it flagged
  0/69 legit (leave-one-session-out) and caught 2/4 aim-assist
  windows it had never seen, at threshold 0.75. Small data, small
  claims. It does not prove anyone is cheating. Read that sentence
  again before you ban somebody with it.
- `docs/` - how to collect data, train, test without lying to
  yourself, and customise the whole thing.

## Quick start

    # 1. build the model yourself (32 sample windows, on purpose)
    python3 tools/build_starter_model.py

    # 2. handler
    cd handler && python3 server.py my_model.json 8765

    # 3. plugin
    cd plugin && mvn package   # drop target/NGCCAC-Open.jar in plugins/

    # 4. in game
    /ngccacopen status

Then go read `docs/01-collecting-data.md`. The model is only ever as
good as the data you feed it, and feeding it garbage is the number
one way people build an anti-cheat that flags their own staff.

## The rules that matter

1. **Never auto-ban off a starter model.** Alerts mean "a human
   should look", nothing more.
2. **Legit data is worth more than cheat data.** Everyone records
   cheats. The legit players with weird mice, high ping, and
   controller aim are the ones who save you from false flags.
3. **Test on players the model has never seen.** See docs/03.

## Why so little data?

`handler/data/sample.jsonl` is 32 windows. That is deliberate, and
not just GitHub file limits: a finished model teaches you nothing.
Build it, read the 8 weights, watch it held-out flag 1/24 legit,
then collect your own players and make a better one. That process
is the product here.
