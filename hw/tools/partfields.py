#!/usr/bin/env python3
"""partfields: bring the part numbers on a finished board up to its schematic, and touch nothing else.

usage (from the repository root, with KiCad's Python and kicad-cli):
  python3 hw/tools/partfields.py PROJECT_DIR...

A capacitor that is swapped for one of the same size needs no new layout. gen/gen_sch.py writes its number into the schematic, this script
copies value, MPN, Manufacturer and the other fields onto the board's footprints. It stops when a part, a footprint or a net differs: then
gen/layout.py has to run.
"""
import glob
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pcbnew

TYPES = {'Datasheet': pcbnew.FIELD_T_DATASHEET, 'Description': pcbnew.FIELD_T_DESCRIPTION}


def netlist(sch):
    """ref -> value, footprint, fields and the net on every pin."""
    with tempfile.TemporaryDirectory() as tmp:
        xml = os.path.join(tmp, 'netlist.xml')
        subprocess.run([os.environ.get('KICAD_CLI', 'kicad-cli'), 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xml, sch], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        root = ET.parse(xml).getroot()
    parts = {}
    for c in root.iter('comp'):
        if any(p.get('name') == 'exclude_from_board' for p in c.iter('property')):
            continue
        fields = {f.get('name'): f.text or '' for f in c.iter('field')}
        fields['Datasheet'], fields['Description'] = c.findtext('datasheet') or '', c.findtext('description') or ''
        parts[c.get('ref')] = dict(value=c.findtext('value'), footprint=c.findtext('footprint') or '', fields=fields, pins={})
    for net in root.iter('net'):
        for node in net.iter('node'):
            if node.get('ref') in parts:
                parts[node.get('ref')]['pins'][node.get('pin')] = net.get('name')
    return parts


def bring(folder):
    pro = glob.glob(os.path.join(folder, '*.kicad_pro'))[0][:-len('.kicad_pro')]
    parts = {r: p for r, p in netlist(pro + '.kicad_sch').items() if p['footprint']}
    board = pcbnew.LoadBoard(pro + '.kicad_pcb')
    prints = {f.GetReference(): f for f in board.GetFootprints()}
    if set(prints) != set(parts):
        raise SystemExit('%s: not the same parts: %s' % (folder, ' '.join(sorted(set(prints) ^ set(parts)))))
    changed = []
    for ref, part in sorted(parts.items()):
        f = prints[ref]
        if f.GetFPIDAsString() != part['footprint']:
            raise SystemExit('%s: %s has another footprint now' % (folder, ref))
        for p in f.Pads():
            if p.GetNumber() in part['pins'] and p.GetNetname() != part['pins'][p.GetNumber()]:
                raise SystemExit('%s: %s pin %s is on another net now' % (folder, ref, p.GetNumber()))
        new = []
        if f.GetValue() != part['value']:
            f.SetValue(part['value'])
            new.append('Value')
        for name, text in part['fields'].items():
            if name in ('Reference', 'Value', 'Footprint'):
                continue
            field = f.GetField(TYPES[name]) if name in TYPES else f.GetField(name) if f.HasField(name) else None
            if field is None:
                raise SystemExit('%s: %s has a new field, %s' % (folder, ref, name))
            if field.GetText() != text:
                field.SetText(text)
                new.append(name)
        if new:
            changed.append('%s (%s)' % (ref, ', '.join(new)))
    if changed:
        pcbnew.SaveBoard(pro + '.kicad_pcb', board)
    print('%s: %s' % (folder, '; '.join(changed) or 'nothing to change'))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for a in sys.argv[1:]:
        bring(a.rstrip('/'))
