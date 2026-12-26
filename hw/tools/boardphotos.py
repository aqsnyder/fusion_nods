#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""boardphotos.py: a picture of every board, both sides, drawn by KiCad from the board file. Needs kicad-cli and Pillow.

    python3 hw/tools/boardphotos.py                 docs/assets/img/boards/<board>.png for every board, and all.png with
                                                    all of them at one scale
    python3 hw/tools/boardphotos.py main-board      only this board, and all.png, which is put together from the boards' own pictures:
                                                    a minute for two boards instead of four
    python3 hw/tools/boardphotos.py --values        no drawing: after other values or part numbers on a board and nothing else, its
                                                    picture stays and only notes the board's new state
    python3 hw/tools/boardphotos.py --check         no drawing: names the boards whose picture is missing or was drawn
                                                    from another state of the board file, and exits with 1

KICAD_CLI is the program to call where kicad-cli is not on the path. It has to find KiCad's own 3D models
(KICAD10_3DMODEL_DIR). A part whose maker's model may not be passed on has our own instead, of the right size and colours:
hw/lib/3d_models/*_standin.step, drawn by standins.py.

Every picture carries a SHA-256 in a PNG text field called "board": of the board file it was drawn from and our own 3D models
on it, with line ends as in the repository, so --check gives the same answer on Windows.
"""
import concurrent.futures
import hashlib
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs' / 'assets' / 'img' / 'boards'
CLI = os.environ.get('KICAD_CLI', 'kicad-cli')

# the order and the names used in docs/boards.md
BOARDS = {
    'main-board': 'Main board (A)', 'sensor-board': 'Camera sensor board (B), two', 'display-board': 'Screen board (D), two',
    'ui-board': 'Button and infrared driver board (F)', 'battery-board': 'Battery board (E)',
    'thermal-adapter': 'Thermal adapter (C), bench only', 'screen-adapter': 'Screen adapter, bench only', 'thermal-flex': 'Thermal flex', 'camera-flex': 'Camera flex, two',
    'led-boards': 'Infrared light boards, three',
}
RENDER = 1500, 2400      # pixels a side of KiCad's picture, before it is cut to the board: most boards, wide boards
WIDTH = 1600             # pixels of a finished picture, at most
PAPER, INK, FAINT = (255, 255, 255), (28, 33, 40), (96, 104, 114)


def board_file(name):
    return ROOT / 'hw' / name / (name + '.kicad_pcb')


def state(name, raw=None):
    text = (raw or board_file(name).read_bytes()).replace(b'\r\n', b'\n')
    sha = hashlib.sha256(text)
    for model in sorted(set(re.findall(rb'/lib/3d_models/([^"]+)"', text))):
        sha.update((ROOT / 'hw' / 'lib' / '3d_models' / model.decode()).read_bytes().replace(b'\r\n', b'\n'))
    return sha.hexdigest()


def drawn_from(name):
    from PIL import Image
    path = OUT / (name + '.png')
    if not path.is_file():
        return None
    with Image.open(path) as im:
        im.load()
        return im.text.get('board', '')


def outline(name):
    """Width and height of the board's outline in mm, from the numbers on Edge.Cuts. Arcs count by their three points."""
    text = board_file(name).read_text(encoding='utf-8')
    xs, ys = [], []
    for kind, body in re.findall(r'\n\t\(gr_(line|arc|rect|circle|poly)\n(.*?)\n\t\)', text, re.S):
        if '(layer "Edge.Cuts")' not in body:
            continue
        pts = [(float(x), float(y)) for x, y in re.findall(r'\((?:start|mid|end|center|xy) ([-\d.]+) ([-\d.]+)\)', body)]
        if kind == 'circle':
            (cx, cy), (ex, ey) = pts[:2]
            r = ((ex - cx) ** 2 + (ey - cy) ** 2) ** 0.5
            pts = [(cx - r, cy - r), (cx + r, cy + r)]
        xs += [p[0] for p in pts]
        ys += [p[1] for p in pts]
    return max(xs) - min(xs), max(ys) - min(ys)


def wide(name):
    w, h = outline(name)
    return w > 1.7 * h


def render(name, side, folder):
    out = pathlib.Path(folder) / ('%s-%s.png' % (name, side))
    px = str(RENDER[wide(name)])
    r = subprocess.run([CLI, 'pcb', 'render', '--side', side, '--quality', 'high', '--use-board-stackup-colors',
                        '--background', 'transparent', '-w', px, '-h', px, '--zoom', '1',
                        '-o', str(out), str(board_file(name))], capture_output=True, text=True, cwd=str(ROOT))
    if r.returncode or not out.is_file():
        raise SystemExit('kicad-cli pcb render failed on %s:\n%s%s' % (name, r.stdout, r.stderr))
    return out


def fonts(size):
    from PIL import ImageFont
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'C:/Windows/Fonts/segoeui.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def cut(path):
    """KiCad's picture on white, cut to the board, without the shadow KiCad draws round it."""
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda a: max(0, min(255, (a - 170) * 3))))
    im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 127 else 0).getbbox())
    paper = Image.new('RGBA', im.size, PAPER + (255,))
    paper.alpha_composite(im)
    return paper.convert('RGB')


def compose(name, top, bottom):
    """Front and back at one scale: side by side, or one above the other when the board is wide."""
    from PIL import Image, ImageDraw
    stack = wide(name)
    gap, edge, line = 56, 28, 44
    room = WIDTH - 2 * edge if stack else (WIDTH - 2 * edge - gap) // 2
    k = min(1.0, room / max(top.width, bottom.width), 1100 / max(top.height, bottom.height))
    a, b = (im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS) for im in (top, bottom))
    if stack:
        w, h = max(a.width, b.width) + 2 * edge, a.height + b.height + 2 * line + gap + edge
        places = [(edge, line), (edge, line + a.height + gap + line)]
    else:
        w, h = a.width + b.width + gap + 2 * edge, max(a.height, b.height) + line + edge
        places = [(edge, line), (edge + a.width + gap, line)]
    sheet = Image.new('RGB', (w, h), PAPER)
    draw = ImageDraw.Draw(sheet)
    for im, at, text in ((a, places[0], 'Front'), (b, places[1], 'Back')):
        draw.text((at[0], at[1] - 34), text, font=fonts(22), fill=FAINT)
        sheet.paste(im, at)
    return sheet


def front(name):
    """The front out of a board's own finished picture: it begins at (28, 44) and ends where a white strip follows."""
    from PIL import Image
    path = OUT / (name + '.png')
    if drawn_from(name) != state(name):
        print('%s: all.png shows an older state of it' % name)
    with Image.open(path) as im:
        im = im.convert('RGB').crop((28, 44) + im.size)
    along = im.transpose(Image.TRANSPOSE) if wide(name) else im             # the back stands below a wide board, else beside it
    ink = along.convert('L').point(lambda v: 255 if v < 250 else 0)
    columns = ''.join('1' if v else '0' for v in ink.getprojection()[0]) + '0' * 30
    ink = ink.crop((0, 0, columns.find('0' * 30), ink.height))
    along = along.crop((0, 0) + ink.getbbox()[2:])
    return along.transpose(Image.TRANSPOSE) if wide(name) else along


def together(parts):
    """All fronts at one scale, in rows."""
    from PIL import Image, ImageDraw
    k = 13.0                                          # pixels per mm
    gap, edge, line = 60, 40, 62
    rows, row, x = [], [], 0
    for name, im, mm in parts:
        f = k / min(im.width / mm[0], im.height / mm[1])                 # a connector may stand out over one edge, not over both
        s = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
        label = fonts(22)
        w = max(s.width, round(label.getlength(BOARDS[name])))
        if row and x + w > 1900:
            rows.append(row)
            row, x = [], 0
        row.append((x, s, name, mm))
        x += w + gap
    rows.append(row)
    width = max(r[-1][0] + max(r[-1][1].width, round(fonts(22).getlength(BOARDS[r[-1][2]]))) for r in rows) + 2 * edge
    height = sum(max(s.height for _, s, _, _ in r) + line + gap for r in rows) + 2 * edge - gap
    sheet = Image.new('RGB', (width, height), PAPER)
    draw = ImageDraw.Draw(sheet)
    y = edge
    for r in rows:
        for x, s, name, mm in r:
            draw.text((edge + x, y), BOARDS[name], font=fonts(22), fill=INK)
            draw.text((edge + x, y + 28), '%.1f x %.1f mm' % mm, font=fonts(18), fill=FAINT)
            sheet.paste(s, (edge + x, y + line))
        y += max(s.height for _, s, _, _ in r) + line + gap
    return sheet


def save(image, path, **text):
    from PIL import PngImagePlugin
    info = PngImagePlugin.PngInfo()
    for key, value in text.items():
        info.add_text(key, value)
    path.parent.mkdir(parents=True, exist_ok=True)
    (image if image.mode == 'P' else image.quantize(256)).save(path, pnginfo=info)
    print('%s  %d x %d, %d KB' % (path.relative_to(ROOT), *image.size, path.stat().st_size // 1024))


def new_values():
    import onlyvalues
    from PIL import Image
    for name in BOARDS:
        was, path = drawn_from(name), OUT / (name + '.png')
        if was == state(name):
            continue
        why = 'it has no picture' if was is None else onlyvalues.refused(board_file(name).relative_to(ROOT).as_posix(), lambda raw: state(name, raw) == was)
        if why:
            raise SystemExit('%s: %s, so it has to be drawn' % (name, why))
        with Image.open(path) as im:
            im.load()
        save(im, path, board=state(name))
    return 0


def main(argv):
    if '--check' in argv:
        old = [n for n in BOARDS if drawn_from(n) != state(n)]
        for n in old:
            print('%s: its picture is missing or older than the board or its 3D models' % n)
        return 1 if old else 0
    if '--values' in argv:
        return new_values()
    wanted = [a for a in argv if not a.startswith('-')] or list(BOARDS)
    for n in wanted:
        if n not in BOARDS:
            raise SystemExit('no board called %s; there are %s' % (n, ', '.join(BOARDS)))
    with tempfile.TemporaryDirectory(dir=os.environ.get('BOARDPHOTOS_TMP')) as folder:
        jobs = [(n, side) for n in wanted for side in ('top', 'bottom')]
        with concurrent.futures.ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
            done = dict(zip(jobs, pool.map(lambda j: cut(render(*j, folder)), jobs)))
    for n in wanted:
        save(compose(n, done[n, 'top'], done[n, 'bottom']), OUT / (n + '.png'), board=state(n))
    save(together([(n, front(n), outline(n)) for n in BOARDS]), OUT / 'all.png')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
