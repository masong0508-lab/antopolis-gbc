# Stable ANT EYE bearing writes
The ray pose has 16 headings, but the compass shows eight glyph pairs.
Skip formatting and VRAM writes when neither the target nor compass glyphs
change, and write only the changed row when one does. Visual ray and compass
output, input, simulation, saves and link data stay the same.
