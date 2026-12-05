#!/usr/bin/env python3
"""Finish the KiCad import of the V1.1 schematic: the two things the import left different from Eagle.

  python3 tools/place_power_units.py hardware/kicad/v1.1/3400.kicad_sch

1. Supply pins. In Eagle the supply pins of IC1 (12, 24), IC2 (7, 14) and IC4 (8, 16) are a separate
   gate "P" of each chip. Ken never drew those gates: Eagle connects an undrawn supply gate to the nets
   named like its pins (GND, VCC), and the board has those six pads on GND and VCC. KiCad has no such
   rule: a unit that is not on the sheet is not connected, so the import as it came left the three chips
   without supply. This script draws the three supply units in the empty area left of C1 and puts a GND
   and a VCC symbol on their pins. Nothing that was on the sheet is moved or changed.

2. Two values. Eagle shows IC2 as 74LS20N and IC4 as 74LS138N (device set "74*20", technology LS,
   device N); the import wrote them as 7420NLS and 74138NLS. This script puts Eagle's text back.

It refuses to run twice. tools/check_schematic.py shows the result: the KiCad schematic's nets are then
the same as the Eagle board's, pad for pad.
"""
import re
import sys
import uuid

# chip reference: (unit number of its supply unit, x, y of the unit on the sheet in mm, half its height)
POWER_UNITS = {'IC1': (2, 48.26, 142.24, 7.62),
               'IC2': (3, 58.42, 142.24, 10.16),
               'IC4': (2, 68.58, 142.24, 10.16)}
VALUES = {'IC2': ('7420NLS', '74LS20N'), 'IC4': ('74138NLS', '74LS138N')}


def block_end(text, start):
    """Index just past the bracket that closes the one opening at start."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == '(':
            depth += 1
        elif text[i] == ')':
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError('unbalanced brackets')


def instances(text):
    """The symbols drawn on the sheet, as (start, end, text); not the library copies inside lib_symbols."""
    out = []
    for m in re.finditer(r'\n\t\(symbol\n', text):
        start = m.start() + 2
        end = block_end(text, start)
        out.append((start, end, text[start:end]))
    return out


def ref_of(block):
    return re.search(r'\(property "Reference" "([^"]*)"', block).group(1)


def new_uuids(block):
    return re.sub(r'\(uuid "[^"]*"\)', lambda m: '(uuid "%s")' % uuid.uuid4(), block)


def set_property(block, name, at, hide):
    """Move one property of a symbol and show or hide it."""
    m = re.search(r'\(property "%s" "[^"]*"\s*\(at [^)]*\)(\s*\(hide yes\))?' % re.escape(name), block)
    head = block[m.start():m.end()]
    head = re.sub(r'\(at [^)]*\)(\s*\(hide yes\))?', '(at %s)%s' % (at, '\n\t\t\t(hide yes)' if hide else ''), head)
    return block[:m.start()] + head + block[m.end():]


def move_hidden_properties(block, x, y):
    """Hidden properties sit at the symbol's own place."""
    def fix(m):
        return m.group(1) + '(at %s %s 0)' % (x, y) + m.group(2)
    return re.sub(r'(\(property "[^"]*" "[^"]*"\s*)\(at [^)]*\)(\s*\(hide yes\))', fix, block)


def power_unit(template, ref, unit, x, y):
    b = new_uuids(template)
    b = re.sub(r'\(at [^)]*\)', '(at %s %s 0)' % (x, y), b, count=1)
    b = re.sub(r'\(unit \d+\)', '(unit %d)' % unit, b)          # the symbol's unit and its instance's
    b = move_hidden_properties(b, x, y)
    b = set_property(b, 'Reference', '%s %s 90' % (round(x - 0.635, 3), round(y + 2.54, 3)), hide=False)
    b = set_property(b, 'Value', '%s %s 0' % (x, y), hide=True)
    return b


def supply_symbol(template, ref, x, y, value_at):
    b = new_uuids(template)
    old = ref_of(template)
    b = b.replace('"%s"' % old, '"%s"' % ref)
    b = re.sub(r'\(at [^)]*\)', '(at %s %s 0)' % (x, y), b, count=1)
    b = move_hidden_properties(b, x, y)
    b = set_property(b, 'Value', value_at, hide=False)
    return b


def main(path):
    text = open(path, encoding='utf-8').read()
    drawn = instances(text)
    by_ref = {}
    for start, end, block in drawn:
        by_ref.setdefault(ref_of(block), []).append(block)
    for ref, (unit, x, y, half) in POWER_UNITS.items():
        if any('(unit %d)' % unit in b for b in by_ref[ref]):
            sys.exit('%s unit %d is already on the sheet: nothing done' % (ref, unit))

    # 2. the two values, on the units already drawn
    for ref, (old, new) in VALUES.items():
        for block in by_ref[ref]:
            fixed = block.replace('(property "Value" "%s"' % old, '(property "Value" "%s"' % new)
            if fixed == block:
                sys.exit('%s has no value %s' % (ref, old))
            text = text.replace(block, fixed)
            by_ref[ref][by_ref[ref].index(block)] = fixed
        print('%s value %s -> %s' % (ref, old, new))

    # 1. the supply units, each with a VCC symbol on its upper pin and a GND symbol on its lower pin
    vcc = next(b for b in by_ref['#P+3'])
    gnd = next(b for b in by_ref['#GND3'])
    n_vcc = max(int(r[3:]) for r in by_ref if r.startswith('#P+'))
    n_gnd = max(int(r[4:]) for r in by_ref if r.startswith('#GND'))
    added = []
    for ref, (unit, x, y, half) in POWER_UNITS.items():
        n_vcc += 1
        n_gnd += 1
        top, bottom = round(y - half, 3), round(y + half, 3)      # the pin ends; on the sheet Y grows downwards
        added.append(power_unit(by_ref[ref][0], ref, unit, x, y))
        # the VCC symbol's pin is 2.54 below its origin, the GND symbol's 2.54 above (as on #P+3 and #GND3)
        added.append(supply_symbol(vcc, '#P+%d' % n_vcc, x, round(top - 2.54, 3),
                                   '%s %s 90' % (round(x - 2.54, 3), top)))
        added.append(supply_symbol(gnd, '#GND%d' % n_gnd, x, round(bottom + 2.54, 3),
                                   '%s %s 0' % (round(x - 2.54, 3), round(bottom + 5.08, 3))))
        print('%s unit %d at (%s, %s): pin ends at y %s (VCC, #P+%d) and y %s (GND, #GND%d)'
              % (ref, unit, x, y, top, n_vcc, bottom, n_gnd))

    at = text.index('\n\t(sheet_instances')
    text = text[:at] + ''.join('\n\t' + b for b in added) + text[at:]
    open(path, 'w', encoding='utf-8').write(text)
    print('%s written: %d symbols added' % (path, len(added)))


if __name__ == '__main__':
    main(sys.argv[1])
