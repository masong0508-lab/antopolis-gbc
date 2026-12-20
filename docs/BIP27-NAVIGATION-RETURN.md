# BIP 27: ANT.EYE brings the route guide back after action feedback

A blocked step, bite, worker switch, scent, pickup or delivery can
temporarily use the existing guide row. Standing still no longer leaves
the warning on screen indefinitely. After about three seconds of LCD
VBlank time, the guide returns in place; a fresh action starts a fresh
notice. A blocked re-press gets a fresh timer without redrawing the
same text; held auto-repeat does not keep reclaiming the guide. No ray sweep, extra food search, map change or simulated step is
started by that HUD refresh. There is no new save or link protocol.

`tools/gbc_eye_notice_smoke.py` checks stationary guide restoration and
refresh on repeated action via the actual cartridge, with empty and
food-carrying workers. It compares live viewport tiles and attributes
and counts ray and food-search hooks over notice expiry.
