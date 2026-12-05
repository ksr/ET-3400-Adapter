# ET-3400 EPROM adapter

An adapter to replace the original ROM in the Heathkit ET-3400 (a Motorola 6800 trainer) with a standard 2716 or
2732 EPROM. Using jumpers, the EPROM can be enabled in 1K blocks.

**Use V1.1.** V1 is kept only as a record: its connector placement makes the adapter board overlap the trainer's LEDs.

![The V1.1 adapter fitted in the ET-3400](photos/adapter-v1.1-fitted-in-et-3400.jpg)

## Status

- Designed in Eagle 9.6.2 in December 2020. V1 is dated 2020-12-08, V1.1 2020-12-15.
- V1.1 was made and built: the photo above (2020-12-26) shows it in the trainer with a 2716 fitted and the displays
  lit.
- This repository was made on 2026-12-05 as a clean copy of the project folder. The first repository of this name
  (2020, on GitHub) is private; nothing of its history is here.
- **This is a built board. Nothing in the design is to be changed without asking Ken first.**
- Ken asked on 2026-12-05 for a KiCad version of the V1.1 schematic and board. It is not in this repository yet.

## How it works

The adapter plugs into the trainer's 24-pin ROM socket and carries a 24-pin socket for the EPROM.

![Schematic, V1.1](docs/schematic-v1.1.png)

- **CONNECTOR** is the plug into the ROM socket. Pin 1 is GND, pins 2 to 9 are D0 to D7, pin 10 is `A12-C`, pin 11
  is `-ROM-EN`, pin 12 is VCC, pin 13 is A11, pin 14 is A10 and pins 15 to 24 are A9 down to A0 (the names are the
  schematic's).
- **IC1** is the EPROM. A0 to A11 and D0 to D7 go straight through from the connector.
- **IC4** (74LS138) decodes A10 and A11 into four 1K blocks. It is enabled when `A12-C` is high and `-ROM-EN` is low.
- **JP1 and JP2** together are four 3-pin jumper positions, one per block, labelled FC, F8, F4 and F0 on the board.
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

| Column | A11 | A10 | Part of a 2732 |
|---|---|---|---|
| F0 | 0 | 0 | 000 to 3FF |
| F4 | 0 | 1 | 400 to 7FF |
| F8 | 1 | 0 | 800 to BFF |
| FC | 1 | 1 | C00 to FFF |

In the photo above FC is on and the other three are off.

## Parts

| Reference | Part |
|---|---|
| CONNECTOR | 24-pin DIP footprint, 0.6 inch wide: the pins that plug into the trainer's ROM socket |
| IC1 | 2732 or 2716 EPROM, in a 24-pin socket |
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
| `hardware/gerbers-v1.1-2020/` | The gerbers and drill file exported from Eagle on 2020-12-15, the ones the V1.1 boards were made from |
| `docs/` | `schematic-v1.1.png` and `board-v1.1.png`, made from Eagle's PDF prints of 2020-12-31 |
| `photos/` | The V1.1 board fitted in the trainer, and the bare V1.1 board (2020-12-26) |

![The board, V1.1](docs/board-v1.1.png)

## How to build and use it

1. Have the board made from `hardware/gerbers-v1.1-2020/` (two layers).
2. Solder the two IC sockets or chips, the EPROM socket, the resistors, the capacitors and the two pin headers on
   the top. The CONNECTOR pins go on the bottom, so that the adapter plugs into the trainer's ROM socket.
3. Program a 2716 or 2732 with the image and put it in the IC1 socket.
4. Set the four jumpers: `Select` for each 1K block the EPROM is to answer in, `-Select` for the others.
5. Take the original ROM out of the trainer and plug the adapter into its socket.

## Not in this repository

- ROM images. The images used with the adapter hold Heathkit's code, so they are kept in the private repository
  `private-resources`, under `ET-3400-EPROM-Adapter/roms/`.
- Heathkit's manuals.

## Open questions

- **2716 and pin 21.** On a 2732, pin 21 is A11; on a 2716 it is VPP, which wants +5 V for reading. The board
  connects pin 21 to A11, so with a 2716 it is high only in the F8 and FC blocks. The photo shows a 2716 working with
  FC on. Which blocks work with a 2716 has not been written down.
- **What the labels stand for.** F0, F4, F8 and FC read as the high byte of each block's start address (F000, F400,
  F800, FC00). The original files say only "1K blocks".

## About these files

The design is Ken Rother's. Claude (Anthropic's AI assistant) made this clean copy from Ken's project folder and wrote
this README from his files.
