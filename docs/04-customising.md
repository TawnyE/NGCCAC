# Customising

- **New features:** add them in `handler/features.py`, add the name
  to `FEATURES`, retrain. The plugin only sends raw deltas, so most
  ideas need zero Java changes.
- **Packet rotations:** the collector uses Bukkit move events, so
  silent packet aim is mostly invisible. Add PacketEvents as a
  separate dependency and feed its rotation packets into the same
  window lists. Do not shade GPL code into a closed jar; depend on
  the standalone plugin like the closed NGCCAC does.
- **Clicks / triggerbot / reach:** deliberately not in the starter.
  Add one family at a time, with its own labelled data, or you will
  never know which part is false flagging.
- **Your own handler:** the wire format is plain JSON
  (`POST /v1/windows`). Rewrite the handler in whatever you like;
  the plugin does not care.
