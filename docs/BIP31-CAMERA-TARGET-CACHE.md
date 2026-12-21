# BIP31: keep an unchanged target line during a camera turn
ANT.EYE keeps casting the full viewport at every accepted camera
angle. When an incremental turn keeps the same target, it no longer
uploads the same 20 AHEAD glyphs. A real target change still refreshes
the entire line, including trailing blanks. Existing ray/input cadence
and save/link formats are untouched.
