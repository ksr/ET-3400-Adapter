#!/usr/bin/env python3
"""Put the three chip types back on the silkscreen of the imported KiCad board.

  python3 tools/values_to_silk.py hardware/eagle/v1.1/3400.brd hardware/kicad/v1.1/3400.kicad_pcb

In the Eagle board the VALUE text of IC1 (2732/2716), IC2 (74LS20N) and IC4 (74LS138N) is on layer 25
(tNames), which is printed: the built board has the three types inside the chip outlines. The values of
the other parts are on layer 27 (tValues), which is not printed. KiCad's import puts every value on
F.Fab, so the three types would not print. This script reads the Eagle board, finds the parts whose
VALUE text is on layer 25, and moves the layer of that one text in the KiCad board to F.SilkS. The text
keeps its place, size and angle; nothing else in the board file changes.
"""
import re
import sys
import xml.etree.ElementTree as ET

eagle, kicad = sys.argv[1:3]
printed = [e.get('name') for e in ET.parse(eagle).getroot().iter('element')
           for a in e.iter('attribute')
           if a.get('name') == 'VALUE' and a.get('layer') == '25' and a.get('display') != 'off']
text = open(kicad, encoding='utf-8').read()
for ref in printed:
    at = text.index('(property "Reference" "%s"' % ref)
    m = re.compile(r'(\(property "Value" "[^"]*"\s*\(at [^)]*\)\s*(?:\(unlocked \w+\)\s*)?\(layer ")([^"]*)(")').search(text, at)
    nxt = text.find('\n\t(footprint ', at)
    if not m or (nxt != -1 and m.start() > nxt):
        sys.exit('%s: value text not found in its footprint' % ref)
    if m.group(2) == 'F.SilkS':
        print('%s: value already on F.SilkS' % ref)
        continue
    text = text[:m.start()] + m.group(1) + 'F.SilkS' + m.group(3) + text[m.end():]
    print('%s: value text layer %s -> F.SilkS' % (ref, m.group(2)))
open(kicad, 'w', encoding='utf-8').write(text)
