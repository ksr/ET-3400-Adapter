"""Compare an Eagle .brd (XML) with the KiCad board imported from it. Read-only."""
import sys, math, xml.etree.ElementTree as ET
import pcbnew
eagle, kicad = sys.argv[1], sys.argv[2]
root = ET.parse(eagle).getroot()
brd = root.find('.//board')
# --- Eagle side
pk = {}
for lib in brd.iter('library'):
    for p in lib.iter('package'):
        pk[(lib.get('name'), p.get('name'))] = p
def rot(x, y, r):
    mirror = 'M' in r
    a = float(r.replace('M','').replace('S','').replace('R','') or 0)
    if mirror: x = -x
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return x*c - y*s, x*s + y*c
e_el, e_pads = {}, {}
for e in brd.iter('element'):
    name = e.get('name'); ex, ey = float(e.get('x')), float(e.get('y')); r = e.get('rot','R0')
    e_el[name] = (ex, ey, r, e.get('package'), e.get('value'))
    p = pk[(e.get('library'), e.get('package'))]
    for pad in p.iter('pad'):
        dx, dy = rot(float(pad.get('x')), float(pad.get('y')), r)
        e_pads[(name, pad.get('name'))] = (round(ex+dx,3), round(ey+dy,3), float(pad.get('drill')))
e_net = {}
for s in brd.iter('signal'):
    for c in s.iter('contactref'):
        e_net[(c.get('element'), c.get('pad'))] = s.get('name')
e_vias = sorted((round(float(v.get('x')),3), round(float(v.get('y')),3), float(v.get('drill'))) for v in brd.iter('via'))
e_wires = sum(1 for s in brd.iter('signal') for w in s.iter('wire') if w.get('layer') in ('1','16'))
ol = [w for w in brd.find('plain').iter('wire') if w.get('layer') == '20']
exs = [float(w.get(k)) for w in ol for k in ('x1','x2')]; eys = [float(w.get(k)) for w in ol for k in ('y1','y2')]
# --- KiCad side
b = pcbnew.LoadBoard(kicad)
bb = b.GetBoardEdgesBoundingBox()
mm = pcbnew.ToMM
k_el, k_pads, k_net = {}, {}, {}
RENAME = {}
for f in b.GetFootprints():
    ref = f.GetReference()
    if ref not in e_el and ref.rstrip('0123456789') in e_el:
        RENAME[ref.rstrip('0123456789')] = ref; ref = ref.rstrip('0123456789')
    k_el[ref] = (round(mm(f.GetPosition().x),3), round(mm(f.GetPosition().y),3), f.GetOrientationDegrees(), f.GetFPID().GetUniStringLibItemName(), f.GetValue())
    for p in f.Pads():
        k_pads[(ref, p.GetNumber())] = (round(mm(p.GetPosition().x),3), round(mm(p.GetPosition().y),3), round(mm(p.GetDrillSize().x),3), round(mm(p.GetSize(pcbnew.F_Cu).x) if hasattr(p,'GetSize') else 0,3))
        k_net[(ref, p.GetNumber())] = p.GetNetname()
k_vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
k_trk = [t for t in b.GetTracks() if t.GetClass() != 'PCB_VIA']
print('references  eagle', sorted(e_el), '\n            kicad', sorted(k_el))
print('same references:', sorted(e_el) == sorted(k_el), ' renamed by KiCad:', RENAME)
print('values:'); 
for r in sorted(e_el): print('  %-10s eagle %-12s %-10s | kicad %-22s %s' % (r, e_el[r][3], e_el[r][4], k_el[r][3], k_el[r][4]))
print('pads  eagle %d  kicad %d  same keys: %s' % (len(e_pads), len(k_pads), set(e_pads)==set(k_pads)))
# KiCad Y is flipped: find the offset from one pad
k0 = sorted(e_pads)[0]
ox = k_pads[k0][0] - e_pads[k0][0]; oy = k_pads[k0][1] + e_pads[k0][1]
print('offset eagle->kicad: x+%.3f, y = %.3f - y_eagle' % (ox, oy))
bad = 0; drills = {}
for k in sorted(e_pads):
    ex, ey, ed = e_pads[k]; kx, ky, kd, ks = k_pads[k]
    if abs(kx-(ex+ox)) > 0.002 or abs(ky-(oy-ey)) > 0.002 or abs(kd-ed) > 0.002:
        bad += 1; print('  PAD DIFF', k, e_pads[k], k_pads[k])
    drills[ed] = drills.get(ed, 0) + 1
print('pad position/drill differences:', bad, ' eagle pad drills (mm: count):', drills)
kd = {}
for k,v in k_pads.items(): kd[v[2]] = kd.get(v[2],0)+1
print('kicad pad drills (mm: count):', kd)
# nets
def groups(m):
    g = {}
    for k, n in m.items():
        if n: g.setdefault(n, set()).add(k)
    return g
eg, kg = groups(e_net), groups(k_net)
print('nets  eagle %d  kicad %d' % (len(eg), len(kg)))
print('same pad groups per net:', set(map(frozenset, eg.values())) == set(map(frozenset, kg.values())))
ren = [(n, [m for m, s in kg.items() if s == eg[n]]) for n in sorted(eg)]
print('net names changed:', [(n, m) for n, m in ren if m != [n]])
unconn_e = sorted(set(e_pads) - set(e_net)); unconn_k = sorted(k for k, n in k_net.items() if not n)
print('pads with no net: eagle %d kicad %d same: %s' % (len(unconn_e), len(unconn_k), unconn_e == unconn_k))
# vias
kv = sorted((round(mm(v.GetPosition().x)-ox,3), round(oy-mm(v.GetPosition().y),3), round(mm(v.GetDrillValue()),3)) for v in k_vias)
print('vias  eagle %d kicad %d  same positions and drills: %s' % (len(e_vias), len(kv), e_vias == kv))
if e_vias != kv: print('  eagle', e_vias, '\n  kicad', kv)
print('copper wire segments  eagle %d  kicad tracks %d' % (e_wires, len(k_trk)))
widths = {}
for t in k_trk: widths[round(mm(t.GetWidth()),4)] = widths.get(round(mm(t.GetWidth()),4),0)+1
ew = {}
for s in brd.iter('signal'):
    for w in s.iter('wire'):
        if w.get('layer') in ('1','16'): ew[float(w.get('width'))] = ew.get(float(w.get('width')),0)+1
print('track widths  eagle', ew, ' kicad', widths)
print('outline eagle  %.3f x %.3f mm (%d segments)' % (max(exs)-min(exs), max(eys)-min(eys), len(ol)))
print('outline kicad  %.3f x %.3f mm (bounding box incl. line width)' % (mm(bb.GetWidth()), mm(bb.GetHeight())))
edge = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
print('kicad Edge.Cuts items:', len(edge), [ (round(mm(d.GetStart().x)-ox,3), round(oy-mm(d.GetStart().y),3), round(mm(d.GetEnd().x)-ox,3), round(oy-mm(d.GetEnd().y),3)) for d in edge])
print('eagle outline segs:', [(float(w.get('x1')),float(w.get('y1')),float(w.get('x2')),float(w.get('y2'))) for w in ol])
print('kicad silk texts:', sorted(d.GetText() for d in b.GetDrawings() if d.GetClass()=='PCB_TEXT'))
print('copper layers:', b.GetCopperLayerCount(), ' thickness mm:', mm(b.GetDesignSettings().GetBoardThickness()))
