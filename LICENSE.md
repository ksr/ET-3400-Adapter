# Licence

The ET-3400 EPROM adapter is Ken Rother's work, 2020–2026, except for the parts listed under "Not Ken's" below.

| What | Licence |
|---|---|
| The hardware design (the Eagle schematics and boards, the gerbers and drill file, the KiCad conversion), the documents (this repository's README, `CONVERSION.md` and the reports beside it), the drawings, photos and renders | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Software: the scripts in `tools/` | [MIT](LICENSES/MIT.txt) |

To credit the design or a document under CC BY 4.0: "ET-3400 EPROM adapter by Ken Rother, cottageworker.com", with a
link to this repository.

## Not Ken's

- **Eagle library parts.** The symbols and footprints inside the Eagle files came with Eagle (its libraries
  `74xx-us`, `Connector`, `ic-package`, `memory`, `rcl` and `supply1`) and keep their makers' terms. So do the
  copies of them that the KiCad conversion made: `hardware/kicad/v1.1/3400-eagle-import.kicad_sym` and the
  footprints inside `3400.kicad_pcb`.

The ROM images used with the adapter and Heathkit's manuals are not in this repository: they carry no permission to
publish them.
