# -*- coding: utf-8 -*-
"""onlyvalues.py: has more than the values and part numbers of its components changed on a board?

Another resistor or capacitor on the same pads can't be seen. A picture or a 3D file of the board then stays as it is, and only has to
note the board's new state. boardphotos.py --values and mechanical/onshape/export.py --values ask here. The board that they were made
from comes out of git's history.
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


def git(*what):
    return subprocess.run(['git', *what], cwd=ROOT, capture_output=True, check=True).stdout


def refused(path, made_from):
    """Why the old picture won't do for the board file path (from the repository's top), or None when it does.
    made_from(raw): was it made from this version of the file?"""
    versions = (git('show', '%s:%s' % (commit, path)) for commit in git('rev-list', 'HEAD', '--', path).decode().split())
    old = next((raw for raw in versions if made_from(raw)), None)
    if old is None:
        return "the board it was made from isn't in git's history"
    if plain(old) != plain((ROOT / path).read_bytes()):
        return 'more than values and part numbers has changed'
    return None
