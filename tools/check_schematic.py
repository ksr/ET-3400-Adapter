"""Compare a KiCad netlist (kicad-cli sch export netlist, kicadsexpr) with the Eagle schematic and board. Read-only.
usage: cmp_sch.py <eagle.sch> <eagle.brd> <kicad.net>"""
import sys, re, xml.etree.ElementTree as ET
esch, ebrd, knet = sys.argv[1:4]
# --- Eagle schematic: parts, values, and nets as (part, pad) via deviceset connects
root = ET.parse(esch).getroot()
libs = {}
for lib in root.iter('library'):
    for ds in lib.iter('deviceset'):
        for dev in ds.iter('device'):
            m = {}
            for c in dev.iter('connect'):
                for pad in c.get('pad').split():
                    m.setdefault((c.get('gate'), c.get('pin')), []).append(pad)
            libs[(lib.get('name'), ds.get('name'), dev.get('name'))] = m
parts = {}
for p in root.iter('part'):
    parts[p.get('name')] = (p.get('library'), p.get('deviceset'), p.get('device'), p.get('value'))
real = {n for n, v in parts.items() if libs.get(v[:3])}          # parts with pads (not supply symbols)
e_sch = {}
for n in root.iter('net'):
    for r in n.iter('pinref'):
        pn = r.get('part')
        if pn not in real: continue
        for pad in libs[parts[pn][:3]].get((r.get('gate'), r.get('pin')), []):
            e_sch.setdefault(n.get('name'), set()).add((pn, pad))
# --- Eagle board nets
e_brd = {}
for s in ET.parse(ebrd).getroot().iter('signal'):
    for c in s.iter('contactref'):
        e_brd.setdefault(s.get('name'), set()).add((c.get('element'), c.get('pad')))
# --- KiCad netlist
t = open(knet).read()
k = {}
comps = dict(re.findall(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "([^"]*)"\)', t))
for m in re.finditer(r'\(net\s*\(code "?\d+"?\)\s*\(name "([^"]*)"\)(.*?)(?=\(net\s*\(code|\Z)', t, re.S):
    for ref, pin in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m.group(2)):
        k.setdefault(m.group(1), set()).add((ref, pin))
def norm(g, ren):  # apply KiCad's reference renames to an Eagle net set
    return set(frozenset((ren.get(r, r), p) for r, p in s) for s in g.values() if len(s) > 0)
ren = {r: r2 for r in real for r2 in comps if r2 != r and r2.rstrip('0123456789') == r and r not in comps}
print('eagle schematic parts with pads:', sorted(real))
print('kicad components:              ', sorted(comps))
print('renamed by KiCad:', ren)
print('same parts:', sorted(ren.get(r, r) for r in real) == sorted(comps))
for r in sorted(real):
    kv = comps.get(ren.get(r, r))
    flag = '' if (parts[r][3] or '') == (kv or '') else '   <-- value differs'
    print('  %-10s eagle value %-12s kicad value %-12s%s' % (r, parts[r][3], kv, flag))
A, B, K = norm(e_sch, ren), norm(e_brd, ren), set(frozenset(s) for s in k.values())
multi = lambda g: set(s for s in g if len(s) > 1)
print('nets (2+ pins): eagle sch %d, eagle brd %d, kicad sch %d' % (len(multi(A)), len(multi(B)), len(multi(K))))
print('eagle sch == eagle brd:', multi(A) == multi(B))
print('kicad sch == eagle sch:', multi(K) == multi(A))
print('kicad sch == eagle brd:', multi(K) == multi(B))
for name, g, h in (('in eagle sch, not kicad', A, K), ('in kicad, not eagle sch', K, A)):
    for s in sorted(multi(g) - multi(h), key=sorted): print('  ', name, sorted(s))
names_e = {frozenset((ren.get(r, r), p) for r, p in s): n for n, s in e_sch.items()}
names_k = {frozenset(s): n for n, s in k.items()}
diff = sorted((names_e[s], names_k[s]) for s in names_e if s in names_k and names_e[s] != names_k[s].lstrip('/'))
print('net names that differ (eagle, kicad):', diff)
for name, g, h in (('in eagle brd, not kicad sch', B, K), ('in kicad sch, not eagle brd', K, B)):
    for s in sorted(multi(g) - multi(h), key=sorted): print('  ', name, sorted(s))
names_b = {frozenset((ren.get(r, r), p) for r, p in s): n for n, s in e_brd.items()}
print('kicad sch pins:', sum(len(s) for s in K), ' eagle sch pins:', sum(len(s) for s in A), ' eagle brd pads on nets:', sum(len(s) for s in B))
allk = set().union(*K) if K else set(); allb = set().union(*B)
print('pads on a board net but on no KiCad schematic net:', sorted(allb - allk))
print('pins in the KiCad schematic netlist but on no board net:', sorted(allk - allb))
