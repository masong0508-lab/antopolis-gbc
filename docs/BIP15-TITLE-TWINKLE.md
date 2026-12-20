# BIP 15: title animation

The title now updates its six bright stars directly instead of scanning 220
scene cells every 32 scripted title frames. Same coordinates, tile art and
animation phase; no extra WRAM, simulation rules, save or link changes.
The source test keeps the coordinates in sync with the real artwork.

In PyBoy the two ROMs delivered 186 pixel-identical frames out of a continuous
192-frame title sample. The six transition frames update three low stars a
refresh earlier in the new build, and converge the following frame. The title
prompt can also repaint earlier on those transitions.

Full host, UI-copy and art tests pass. The real cartridge passed the title/help
route, the three ANT.EYE entry comparisons against BIP14 (each still 10 setup
frames with unchanged completed screenshots/data as checked by the test), and
link/cursor/Orders checks with both host-version arrangements. Linker layout:
142 bytes before fixed CODE, 288 bytes after it versus 280 before; both switchable
bank 3 (199 spare) and static WRAM were unchanged. Physical hardware was not tested.
