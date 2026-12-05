# V1.1 in KiCad: what was converted, what was checked, what differs

Ken asked on 2026-12-05 for a KiCad version of the V1.1 schematic and board. This folder is that conversion, made
the same day with KiCad 10.0.6 from `hardware/eagle/v1.1/3400.sch` and `3400.brd`, which are unchanged.

**It is a conversion only.** No part was moved, no track was re-routed, and Ken's layout rules for new boards were
not applied: this is a built board and the KiCad files are meant to describe it as it is. Nothing here was made
for a fab: there are no gerbers from KiCad. The gerbers the boards were made from are in
`hardware/gerbers-v1.1-2020/`.

## How it was made

| Step | How | Commit |
|---|---|---|
| Schematic | KiCad's standalone Schematic Editor, File > Import > Non-KiCad Schematic, then Save | `23d15ec` (as imported) |
| Board | `kicad-cli pcb import --format eagle` | `23d15ec` (as imported) |
| Supply pins of IC1, IC2 and IC4 drawn; IC2's and IC4's type text put back | `tools/place_power_units.py` | the commit after `23d15ec` |
| The three chip types put back on the silkscreen layer | `tools/values_to_silk.py` | the commit after `23d15ec` |

The first commit is the import exactly as KiCad produced it, so `git diff 23d15ec -- hardware/kicad` shows
everything that was changed afterwards.

## What was changed after the import, and why

1. **Supply pins of the three chips (schematic).** In Eagle the supply pins of IC1 (12, 24), IC2 (7, 14) and IC4
   (8, 16) are a separate gate of each chip. Those gates are not drawn on the Eagle schematic: Eagle connects an
   undrawn supply gate to GND and VCC by its pin names, and the board has all six pads on GND and VCC. KiCad does
   not do that, so the import as it came left the three chips with no supply (KiCad's ERC: 3 errors, "input power
   pins in units that are not placed"). The three supply units (IC1B, IC2C, IC4B) are now drawn in the empty area
   left of C1, each with a VCC and a GND symbol. Nothing that was already on the sheet was moved.
2. **Type text of IC2 and IC4 (schematic).** Eagle shows `74LS20N` and `74LS138N`. The import wrote `7420NLS` and
   `74138NLS` (it put the pieces of Eagle's name together in the wrong order). Eagle's text is back.
3. **Chip types on the silkscreen (board).** On the Eagle board the type texts of IC1 (`2732/2716`), IC2
   (`74LS20N`) and IC4 (`74LS138N`) are on layer 25 (tNames), which is printed: the built board has them inside
   the chip outlines (see `photos/adapter-v1.1-bare-board.jpg`). The import put every value text on KiCad's F.Fab
   layer, which is not printed. Those three texts are back on F.SilkS, at the same place, size and angle. The
   values of the resistors and capacitors are on Eagle's layer 27 (tValues), which was not printed, and stay on
   F.Fab.

## What was checked

`tools/check_board.py` compares the KiCad board with the Eagle board; `tools/check_schematic.py` compares KiCad's
netlist of the schematic with the Eagle schematic and the Eagle board.

| Check | Result |
|---|---|
| Parts | 13 in Eagle, 13 in KiCad, same references except `CONNECTOR` (see below) |
| Pads | 104, every one at the same position with the same drill: 92 of 0.813 mm, 12 of 1.016 mm |
| Vias | 18, same positions, 0.35 mm drill |
| The 2020 drill file | 122 holes, each at a pad or via of the board: 92 + 12 + 18 |
| Tracks | 273 segments in both, all 0.1524 mm (6 mil) wide |
| Board nets | 38, the same pads on each, the same names; 6 pads with no net in both |
| Outline | 66.02 x 36.5 mm, 4 lines |
| Board texts | the same 7 (`3400-2732 Adapter KSR V1.1`, `Select`, `-Select`, `FC`, `F8`, `F4`, `F0`) |
| Schematic nets against the Eagle schematic, as imported | the same on all 38 nets |
| Schematic nets against the Eagle board, after step 1 | the same on all 38 nets, pad for pad, supply pins included |

## Differences that remain

- **`CONNECTOR` is `CONNECTOR0`.** KiCad wants a reference to end in a number, so both imports added a 0. On the
  KiCad board's silkscreen the text therefore reads `CONNECTOR0`; the built board reads `CONNECTOR`. Not changed:
  it is Ken's choice whether to leave it, or to give the part a reference KiCad accepts and print `CONNECTOR` as
  plain text.
- **Net names.** Ten nets that Eagle named itself (`N$1` ... `N$14`) have Eagle's names on the KiCad board and
  KiCad's own names on the KiCad schematic (`Net-(IC2A-O)` and the like). The connections are the same.
- **Lettering.** KiCad draws text with its own font, so silkscreen letters are not stroke for stroke Eagle's.
- **The fab's code** `2000765A_Y27` on the built boards was added by the fab; it is in no design file.
- **Sheet position.** The board sits above the sheet's origin in KiCad (negative Y), as the import placed it.
- **No footprint library.** Each schematic symbol names its footprint as `3400:<package>`. The import makes no
  such library; the footprints themselves are inside the board file.
- **No 3D models.** The renders show the bare board.

## KiCad's own checks

The reports are beside this file: `erc.rpt` and `drc.rpt`. KiCad's default rules were used, unchanged. Nothing was
altered to make a finding go away.

**ERC, 41 findings** (after step 1; the import as it came had 44, 3 of them the supply-pin errors):

| Count | Finding | What it is |
|---|---|---|
| 17 | footprint library `3400` not in KiCad's configuration | see "No footprint library" above |
| 18 | unconnected wire endpoint | Eagle's short wires at CONNECTOR pins 15 to 24 and IC1's O0 to O7 run on past their label. The nets are right |
| 4 | pin not connected | IC4's Y4 to Y7, unused in the design |
| 2 | power pin not driven | GND and VCC come in on CONNECTOR pins 1 and 12, which KiCad does not know as a supply |

**DRC, 377 findings, 0 unconnected, 0 clearance errors, 0 shorts.** All come from how the board was drawn in 2020
against KiCad's default rules:

| Count | Finding | What it is |
|---|---|---|
| 199 | track width | the 6 mil (0.1524 mm) tracks against KiCad's default minimum of 0.2 mm |
| 117 | silkscreen clipped by solder mask | part outlines and texts that cross pads |
| 53 | silkscreen clearance | silkscreen items close to each other |
| 4 + 4 | text height, text thickness | the small `FC` `F8` `F4` `F0` labels |

**Schematic against board, 51 findings**, none of them a wrong connection:

| Count | Finding | What it is |
|---|---|---|
| 24 | "no corresponding pin found in schematic" | the pads on the ten nets whose names differ (see "Net names") |
| 13 | footprint does not match the symbol's | the board says `DIL14`, the symbol says `3400:DIL14`: the same footprint, with and without a library name |
| 13 | symbol field missing in footprint | Eagle's `POPULARITY` and `CATEGORY` attributes, kept on the symbols only |
| 1 | value of CONNECTOR0 | empty on the board, `DIL24-6` on the schematic, as in the Eagle files |

KiCad's "Update PCB from Schematic" would rename the ten nets and add the fields. It was not run: the board file
is the import plus step 3 only.

## Files

| File | What it is |
|---|---|
| `3400.kicad_pro` | the KiCad project |
| `3400.kicad_sch` | the schematic |
| `3400.kicad_pcb` | the board |
| `3400-eagle-import.kicad_sym`, `sym-lib-table` | the symbols the import made from Eagle's libraries |
| `erc.rpt`, `drc.rpt` | KiCad's reports of 2026-12-05 |
| `../../../docs/schematic-v1.1-kicad.pdf` | the KiCad schematic as a PDF |
| `../../../docs/board-v1.1-kicad-top.png`, `board-v1.1-kicad-bottom.png` | renders of the KiCad board, bare |

To repeat the checks (KiCad's own Python is needed for the board check):

```
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 tools/check_board.py hardware/eagle/v1.1/3400.brd hardware/kicad/v1.1/3400.kicad_pcb
kicad-cli sch export netlist --format kicadsexpr -o /tmp/3400.net hardware/kicad/v1.1/3400.kicad_sch
python3 tools/check_schematic.py hardware/eagle/v1.1/3400.sch hardware/eagle/v1.1/3400.brd /tmp/3400.net
```
