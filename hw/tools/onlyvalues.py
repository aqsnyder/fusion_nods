# -*- coding: utf-8 -*-
"""onlyvalues.py: has more than the values and part numbers of its components changed on a board? Or at least nothing but its copper?

Another resistor or capacitor on the same pads can't be seen. A picture or a 3D file of the board then stays as it is, and only has to
note the board's new state. boardphotos.py --values and mechanical/onshape/export.py --values ask here. After new tracks every part
still stands where it did, so the 3D file only needs new pictures of the bare board: export.py --copper asks for that. The board that
they were made from comes out of git's history.
"""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]


def plain(raw):
    """A board file without the values, part numbers and descriptions of its components: all that its shape and its picture are made from.
    What stands in the board's print stays."""
    def bare_of(m):
        layer = re.search(r'\(layer "([^"]+)"', m[3])
        seen = '(hide yes)' not in m[3] and (layer is None or layer[1].endswith('SilkS'))
        return m[0] if m[1] == 'Reference' or seen else '\n\t\t(property "%s" ""%s\n\t\t)' % (m[1], m[3])
    return re.sub(r'\n\t\t\(property "([^"]+)" "((?:[^"\\]|\\.)*)"(.*?)\n\t\t\)', bare_of, raw.decode().replace('\r\n', '\n'), flags=re.S)


def shape(raw):
    """All that a board's 3D model is made from, but for its thickness: the outline, and each component with its place, its pads and
    holes and its 3D model. Not the copper between them, nor which net a pad belongs to and how it is joined to a plane, nor how large
    a pad without a hole is, nor how far the solder mask is open round a pad, nor where its name is printed and how large, nor the name and
    the notes of the footprint that it comes from."""
    left_out = (r'\n\t+\((?:net|uuid|pinfunction|pintype|zone_connect|thermal_\w+|solder_mask_margin) [^\n]*\)(?=\n)',
                r'(?<=^\(footprint) "[^"]*"',
                r'\n\t\t\((?:descr|tags) "(?:[^"\\]|\\.)*"\)',
                r'\n\t\t\(fp_\w+\n(?:\t\t\t(?!\(layer)[^\n]*\n)*\t\t\t\(layer "Cmts\.User"\)\n(?:\t\t\t[^\n]*\n)*\t\t\)')
    flat = r'(\n\t\t\(pad "[^"]*" (?:smd|connect) \w+\n\t\t\t\(at [^\n]*\))\n\t\t\t\(size [^\n]*\)'

    def body(block):
        for what in left_out:
            block = re.sub(what, '', block)
        block = re.sub(r'(\n\t\t\(property "[^"]+" "(?:[^"\\]|\\.)*").*?\n\t\t\)', r'\1)', block, flags=re.S)
        return re.sub(flat, r'\1', block)

    blocks = re.split(r'\n\t(?=\()', plain(raw))
    return sorted(body(b) for b in blocks if b.startswith('(footprint') or (b.startswith('(gr_') and '(layer "Edge.Cuts")' in b))


def thickness(raw):
    """What a board's layers add up to, mm: KiCad draws it as thick as that."""
    text = raw.decode()
    layers = re.search(r'\n\t\t\(stackup(.*?)\n\t\t\)', text, re.S)
    return sum(float(t) for t in re.findall(r'\(thickness ([\d.]+)', layers[1] if layers else text))


def git(*what):
    return subprocess.run(['git', *what], cwd=ROOT, capture_output=True, check=True).stdout


def refused(path, made_from, same=plain):
    """Why the old picture won't do for the board file path (from the repository's top), or None when it does.
    made_from(raw): was it made from this version of the file? same: plain, or shape when only the copper may be new"""
    versions = (git('show', '%s:%s' % (commit, path)) for commit in git('rev-list', 'HEAD', '--', path).decode().split())
    old = next((raw for raw in versions if made_from(raw)), None)
    if old is None:
        return "the board it was made from isn't in git's history"
    new = (ROOT / path).read_bytes()
    if same(old) != same(new):
        return 'more than %s has changed' % ('values and part numbers' if same is plain else 'copper, print, values and part numbers')
    if abs(thickness(old) - thickness(new)) > 0.1:              # less than that no picture shows
        return 'it is %.2f mm thick now, not %.2f' % (thickness(new), thickness(old))
    return None
