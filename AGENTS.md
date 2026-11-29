# Owner's development policy — 2026-11-29

The owner requests continuing Antopolis / Empire Ants development directly on
`main`. Start from the latest remote `main`, preserve all existing game modes,
artwork, audio, maps, controls and compatible saves, then push verified changes
with a normal fast-forward push. Do not create new feature branches or pull
requests unless the owner requests them or repository protection requires them.
Never force-push or discard newer remote work.

Before publishing, run `make test`, the UI/art checks, build the actual GBC
cartridge, verify its ROM-bank layout, and exercise the affected gameplay through
the existing PyBoy tools. Check the GitHub workflow for the exact published
commit. Advance the matching-ROM link handshake when shared simulation changes.
Keep build artifacts out of source control; provide the verified ROM package to
the owner.

Historical branch names can remain after a squash. Compare their content before
trying to merge them again. Keep the fixed-bank trampoline and code boundaries
valid. Update implementation/verification notes with the exact revision and
remaining limitations. Report physical-hardware FPS only when measured.
