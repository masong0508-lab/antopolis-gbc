# BIP 25: return to the map without finishing abandoned 3D columns

Within ANT.EYE, START already took priority over marking scent and other
actions, but the current two-column slice always completed before that
priority was handled. The existing three sampling points now stop that
work as soon as START is pending. The view switches at the existing
exit, including restoring VRAM bank 0. Commands other than START still
use the existing complete-column and sweep scheduling. No save or link
rules changed.

An actual PyBoy cartridge test sends SELECT + START at the first sample
within a view slice. From this guest input sample to the exit release
fence, the baseline took 479,600 guest cycles and the new cartridge took
237,020 (50.6% fewer in this case). The first visible map frame moved from
9 to 7. The two packing calls, two pattern uploads, and one subsequent
ray after the old input are all skipped now. Scent stays unmodified at
the exit fence and VRAM bank is 0. This is an observed exit route, not
a claim about all controls or physical device lag.
