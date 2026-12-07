# ET-3400 EPROM adapter

An adapter to replace the original ROM in the Heathkit ET-3400 (a Motorola 6800 trainer) with a standard 2716 or
2732 EPROM. Using jumpers, the EPROM can be enabled in 1K blocks.

**Use V1.1.** V1 is kept only as a record: its connector placement makes the adapter board overlap the trainer's LEDs.

![The V1.1 adapter fitted in the ET-3400](photos/adapter-v1.1-fitted-in-et-3400.jpg)

## Status

- Designed in Eagle 9.6.2 in December 2020. V1 is dated 2020-12-08, V1.1 2020-12-15.
- V1.1 was made and built: the photo above (2020-12-26) shows it in the trainer with a 2716 fitted and the displays
  lit.
- This repository was made on 2026-12-05 as a clean copy of the project folder. On GitHub it is
  `ksr/ET-3400-Adapter`, **public** since 2026-12-05. It holds Ken's own work only: nothing that is someone else's
  copyright (ROM images, manuals) is to be added to it. Those are kept privately, see
  [Not in this repository](#not-in-this-repository).
- The first repository of 2020 is private and is left as it is; nothing of its history is here.
- **This is a built board. Nothing in the design is to be changed without asking Ken first.**
- Ken asked on 2026-12-05 for a KiCad version of the V1.1 schematic and board. It is in `hardware/kicad/v1.1/`: a
  conversion only, see [KiCad version](#kicad-version) below.

## How it works

The adapter plugs into the trainer's 24-pin ROM socket and carries a 24-pin socket for the EPROM.

![Schematic, V1.1](docs/schematic-v1.1.png)

- **CONNECTOR** is the plug into the ROM socket. Pin 1 is GND, pins 2 to 9 are D0 to D7, pin 10 is `A12-C`, pin 11
  is `-ROM-EN`, pin 12 is VCC, pin 13 is A11, pin 14 is A10 and pins 15 to 24 are A9 down to A0 (the names are the
  schematic's).
- **IC1** is the EPROM. A0 to A11 and D0 to D7 go straight through from the connector.
- **IC4** (74LS138) decodes A10 and A11 into four 1K blocks. It is enabled when `A12-C` is high and `-ROM-EN` is low.
- **JP1 and JP2** together are four 3-pin jumper positions, one per block, labelled FC, F8, F4 and F0 on the board:
  the high byte of the address each block starts at in the trainer (FC00, F800, F400, F000).
- **IC2** (74LS20) combines the four blocks: when the address is in a block that is jumpered on, the EPROM's CE and OE
  go low together.
- **R1 to R4** (10k) pull up the inputs of the blocks that are jumpered off. **C1 to C3** (0.1 uF) are the bypass
  capacitors.

### Jumpers

Each of the four columns takes one jumper. Fit one in every column.

| Jumper position | What it does |
|---|---|
| Top two pins, the row marked `Select` | the block is on: the EPROM answers in it |
| Bottom two pins, the row marked `-Select` | the block is off |

| Column | Block in the trainer | A11 | A10 | Part of a 2732 | With a 2716 |
|---|---|---|---|---|---|
| F0 | F000 to F3FF | 0 | 0 | 000 to 3FF | does not work |
| F4 | F400 to F7FF | 0 | 1 | 400 to 7FF | does not work |
| F8 | F800 to FBFF | 1 | 0 | 800 to BFF | works: 000 to 3FF of the 2716 |
| FC | FC00 to FFFF | 1 | 1 | C00 to FFF | works: 400 to 7FF of the 2716 |

The labels are the high byte of each 1K block's start address: F000, F400, F800 and FC00 (Ken, 2026-12-06).

In the photo above FC is on and the other three are off.

### With a 2716

**A 2716 works in the F8 and FC blocks only; F0 and F4 do not work with a 2716** (Ken, 2026-12-06). The reason is
pin 21. On a 2732 it is A11; on a 2716 it is VPP, which wants +5 V for reading. The board connects pin 21 to A11,
so a 2716 has +5 V there only while A11 is high, which is in the F8 and FC blocks. With a 2716, leave the F0 and F4
jumpers on `-Select`. A 2716 has no A11 of its own, so by the circuit its lower half (000 to 3FF) is read in the F8
block and its upper half (400 to 7FF) in the FC block. A 2732 works in all four blocks.

## Parts

| Reference | Part |
|---|---|
| CONNECTOR | 24-pin DIP footprint, 0.6 inch wide: the pins that plug into the trainer's ROM socket |
| IC1 | 2732 or 2716 EPROM, in a 24-pin socket (a 2716 works in the F8 and FC blocks only) |
| IC2 | 74LS20 |
| IC4 | 74LS138 (the built board has a 74HC138) |
| JP1 | 2 x 4 pin header |
| JP2 | 1 x 4 pin header, in line with JP1 |
| R1, R2, R3, R4 | 10k |
| C1, C2, C3 | 0.1 uF |
|  | four jumpers |

The board is 66.02 x 36.5 mm, two layers. Its silkscreen reads `3400-2732 Adapter KSR V1.1`.

## What is in each folder

| Folder | Contents |
|---|---|
| `hardware/eagle/v1.1/` | The current design: `3400.sch` and `3400.brd` (Eagle 9.6.2), unchanged from 2020 |
| `hardware/eagle/v1.0-do-not-use/` | V1's `3400.sch` and `3400.brd`, kept as a record. The circuit is the same as V1.1; the connector sits 3.81 mm from where V1.1 has it, and the adapter overlaps the trainer's LEDs. No gerbers are kept for it |
| `hardware/kicad/v1.1/` | V1.1 converted to KiCad 10 on 2026-12-05: project, schematic, board, the symbols the import made, KiCad's ERC and DRC reports, and `CONVERSION.md`, which lists everything checked and every difference |
| `hardware/gerbers-v1.1-2020/` | The gerbers and drill file exported from Eagle on 2020-12-15, the ones the V1.1 boards were made from |
| `docs/` | `schematic-v1.1.png` and `board-v1.1.png`, made from Eagle's PDF prints of 2020-12-31; `schematic-v1.1-kicad.pdf` and `board-v1.1-kicad-top.png` / `-bottom.png`, made from the KiCad files |
| `photos/` | The V1.1 board fitted in the trainer, and the bare V1.1 board (2020-12-26) |
| `tools/` | The scripts used for the KiCad conversion: two that compare the KiCad files with the Eagle files, two that made the changes listed below |

![The board, V1.1](docs/board-v1.1.png)

## KiCad version

`hardware/kicad/v1.1/` holds V1.1 as a KiCad 10 project, converted from the Eagle files on 2026-12-05. The Eagle
files are unchanged and stay the originals.

- **It is a conversion only.** No part was moved and no track was re-routed. Ken's layout rules for new boards
  were not applied to it: this is a built board, and the KiCad files describe it as it is.
- **Nothing in it was made for a fab.** There are no gerbers from KiCad. A board is made from
  `hardware/gerbers-v1.1-2020/`, the files the built boards came from.
- **Checked against Eagle:** the same 13 parts; all 104 pads and 18 vias at the same positions with the same
  drills; the same 273 track segments; the same 38 nets, pad for pad, on the board and on the schematic; the same
  outline, 66.02 x 36.5 mm.
- **Three things were put right after the import**, because the import lost them: the supply pins of IC1, IC2 and
  IC4 are now drawn on the schematic (Eagle connects them without drawing them, KiCad does not); IC2 and IC4 read
  `74LS20N` and `74LS138N` again; and the three chip types are back on the silkscreen layer, where the built board
  has them.
- **One visible difference remains:** KiCad wants a number at the end of a reference, so `CONNECTOR` became
  `CONNECTOR0`, on the schematic and on the board's silkscreen. Ken decided on 2026-12-05 to leave it so.
- KiCad's ERC and DRC have findings (41 and 377, plus 51 where schematic and board are named differently). None
  is a wrong or missing connection; most are the 6 mil tracks of 2020 against KiCad's default minimum of 0.2 mm.

[`hardware/kicad/v1.1/CONVERSION.md`](hardware/kicad/v1.1/CONVERSION.md) has the full list: how it was made, what
was changed and why, every difference, and every finding of KiCad's checks.

![The KiCad board, top, bare](docs/board-v1.1-kicad-top.png)

## How to build and use it

1. Have the board made from `hardware/gerbers-v1.1-2020/` (two layers).
2. Solder the two IC sockets or chips, the EPROM socket, the resistors, the capacitors and the two pin headers on
   the top. The CONNECTOR pins go on the bottom, so that the adapter plugs into the trainer's ROM socket.
3. Program a 2716 or 2732 with the image and put it in the IC1 socket.
4. Set the four jumpers: `Select` for each 1K block the EPROM is to answer in, `-Select` for the others. With a
   2716 only F8 and FC can be on `Select`: see [With a 2716](#with-a-2716).
5. Take the original ROM out of the trainer and plug the adapter into its socket.

## Not in this repository

The material that is someone else's copyright is not published. Ken keeps it in his private repository
`private-resources`, under `ET-3400-EPROM-Adapter/`:

- ROM images. The images used with the adapter hold Heathkit's code.
- Heathkit's manuals.

## Licence

Ken's design, documents and photos are CC BY 4.0, the scripts in `tools/` MIT; the Eagle library parts inside the
design files are other people's: [`LICENSE.md`](LICENSE.md).

## About these files

The design is Ken Rother's. Claude (Anthropic's AI assistant) made this clean copy from Ken's project folder and wrote
this README from his files. Claude also made the KiCad conversion and its checks.
