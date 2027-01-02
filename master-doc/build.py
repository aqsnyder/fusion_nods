#!/usr/bin/env python3
"""Builds the master document, one PDF about the whole project, from the files of this repository.

    python3 master-doc/build.py              write master-doc/out/fusion-nods.pdf
    python3 master-doc/build.py --check      is everything in it, and does it still agree with the repository?
    python3 master-doc/build.py --changed    what changed in the sources of each chapter since it was last read
    python3 master-doc/build.py --read 05    note that chapter 05 was read again and agrees with its sources
    python3 master-doc/build.py --states     write the list at the top of docs/proof.md anew from its rows

Tables, pictures, study results and lists come out of the repository at every build. The text in chapters/ is
written by hand; README.md says how the checks keep it true. Needs the packages in requirements.txt and Chromium.
"""
import argparse
import datetime
import difflib
import fnmatch
import hashlib
import html
import io
import json
import logging
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tomllib

import jinja2
from markdown_it import MarkdownIt
from PIL import Image

import figures
import repo
from repo import ROOT

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
PDF = OUT / "fusion-nods.pdf"
SITE = "https://aqsnyder.github.io/fusion_nods/"
HUB = "https://github.com/aqsnyder/fusion_nods/blob/main/"
NEWEST = "https://github.com/aqsnyder/fusion_nods/releases/download/master-document/fusion-nods.pdf"
READ = HERE / "read.json"
PROOF = ROOT / "docs/proof.md"
STATES = "Drawn", "Calculated", "Simulated", "Falls short", "Open", "Rule"
TITLES = {}           # headings by their place in the document
PLATES = {}           # the shop drawings by the fingerprint of the plate that keeps their place in the print
DPI = 230
COVER = ("docs/assets/img/exploded/cover.png", "width: 8.3in; right: -0.3in; top: 0.5in")

md = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


# ---- chapters ----------------------------------------------------------------------------------------------------------

class Chapter:
    def __init__(self, file):
        self.file = file
        self.key = file.stem.split("-")[0]
        head, self.text = re.match(r"\A\+\+\+\n(.*?)\n\+\+\+\n(.*)", file.read_text(encoding="utf-8"), re.S).groups()
        meta = tomllib.loads(head)
        self.title, self.lead = meta["title"], meta.get("lead", "")
        self.reads, self.own = meta.get("reads", []), meta.get("own_numbers", [])
        self.appendix = self.key.isalpha()

    @property
    def label(self):
        return self.key if self.appendix else str(int(self.key))


def chapters():
    return [Chapter(f) for f in sorted((HERE / "chapters").glob("*.md"), key=lambda f: (f.stem[0].isalpha(), f.stem))]


# ---- links and Markdown --------------------------------------------------------------------------------------------------

ID = re.compile(r"\b((?:D|Q|SYS|LAT|THM|LL|DSP|REG|PWR|MEC|ENV|AIM|EXP)-\d+)\b")


def public(url, base="docs/"):
    """A link inside the repository as one that works for someone without it."""
    if re.match(r"[a-z]+:|#", url):
        return url
    target, _, anchor = url.partition("#")
    where = os.path.normpath(os.path.join(base, target))
    anchor = f"#{anchor}" if anchor else ""
    if where.startswith("docs/") and where.endswith(".md"):
        return SITE + ("" if where == "docs/index.md" else where[5:-3] + ".html") + anchor
    return SITE + where[5:] if where.startswith("docs/") else HUB + where + anchor


def links(text, base):
    return re.sub(r'(<a href=")([^"]+)"', lambda m: f'{m[1]}{html.escape(public(html.unescape(m[2]), base))}"', text)


def inline(text, base="docs/"):
    return links(md.renderInline(text), base)


def cross(text):
    """D-29, Q-21 or SYS-2 anywhere in the text leads to its row in the appendix."""
    parts = re.split(r"(<a\b.*?</a>|<[^>]+>)", text, flags=re.S)
    return "".join(p if p.startswith("<") else ID.sub(r'<a class="id" href="#\1">\1</a>', p) for p in parts)


# ---- what the chapters can call --------------------------------------------------------------------------------------------

class Tools:
    """Functions for the chapters. Each takes its content from the repository."""

    def __init__(self, printing=True):
        self.figures, self.printing = 0, printing
        (OUT / "img").mkdir(parents=True, exist_ok=True)

    def image(self, name, inches=9.7, crop=None, height=None):
        """Copy a picture for printing: no larger than it needs to be. Returns its address."""
        src = repo.path(name)
        stamp = hashlib.sha256(src.read_bytes() + f"{inches:g} {crop} {height}".encode()).hexdigest()[:10]
        stem = f"{src.stem}-{stamp}"
        for kind in (".svg", ".png", ".jpg"):
            if (OUT / "img" / (stem + kind)).exists():
                return f"img/{stem}{kind}"
        if src.suffix == ".svg":
            text = src.read_text(encoding="utf-8")
            if crop:                                    # a part of the drawing: the name of its <view>, or shares of its size
                x, y, w, h = map(float, re.search(rf'<view id="{crop}" viewBox="([^"]+)"' if isinstance(crop, str) else r'viewBox="([^"]+)"', text)[1].split())
                box = (x, y, w, h) if isinstance(crop, str) else (x + crop[0] * w, y + crop[1] * h, (crop[2] - crop[0]) * w, (crop[3] - crop[1]) * h)
                text = re.sub(r'(<svg\b[^>]*?) width="[^"]*"', r"\1", text, count=1)
                text = re.sub(r'(<svg\b[^>]*?) height="[^"]*"', r"\1", text, count=1)
                text = re.sub(r'viewBox="[^"]+"', f'viewBox="{" ".join(f"{b:g}" for b in box)}" width="{box[2]:g}" height="{box[3]:g}"', text, count=1)
            (OUT / "img" / f"{stem}.svg").write_text(text, encoding="utf-8")
            return f"img/{stem}.svg"
        im = Image.open(src)
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im.convert("RGBA")).convert("RGB")
        if crop:
            im = im.crop([round(c * s) for c, s in zip(crop, im.size * 2)])
        if height:
            inches = min(inches, height * im.width / im.height)
        if im.width > inches * DPI:
            im = im.resize((round(inches * DPI), round(im.height * inches * DPI / im.width)), Image.LANCZOS)
        png, jpg = io.BytesIO(), io.BytesIO()
        im.quantize(255, dither=Image.Dither.NONE).save(png, "PNG", optimize=True)
        im.save(jpg, "JPEG", quality=88, subsampling=0, optimize=True)
        drawn = len(im.resize((im.width // 4, im.height // 4)).getcolors(1 << 24) or []) < 4000     # a drawing, not a render
        kind, raw = (".png", png) if drawn or png.tell() < jpg.tell() * 1.2 else (".jpg", jpg)
        (OUT / "img" / (stem + kind)).write_bytes(raw.getvalue())
        return f"img/{stem}{kind}"

    def fig(self, name, caption="", inches=9.7, cls="", crop=None, height=None, link=None):
        self.figures += 1
        style = f' style="max-height:{height}in"' if height else ""
        tall = height or (5.4 if "first" in cls else 6.55 if "page" in cls.split() else None)            # as style.css has it
        pic = f'<img src="{self.image(name, inches, crop, tall)}" alt="{html.escape(re.sub("[*_`]", "", caption), quote=True)}"{style}>'
        if link:
            if link.startswith("assets/"):
                repo.path(f"docs/{link}")
            pic = f'<a href="{html.escape(public(link))}">{pic}</a>'
        return self.figure(pic, caption, cls)

    def figure(self, inner, caption, cls):
        return f'<figure class="{cls}">{inner}<figcaption><b>{self.figures}</b> {inline(caption)}</figcaption></figure>'

    def draw(self, name, caption="", cls="", **more):
        """A diagram of figures.py, drawn from the repository's numbers."""
        self.figures += 1
        return self.figure(getattr(figures, name)(**more), caption, cls)

    def table(self, head, rows, cls="", base="docs/", anchor=None):
        def cell(tag, text, i):
            return f"<{tag}>{inline(str(text), base)}</{tag}>"
        out = [f'<table class="{cls}"><thead><tr>{"".join(cell("th", h, i) for i, h in enumerate(head))}</tr></thead><tbody>']
        for r in rows:
            at = ""
            if anchor is not None and (m := ID.search(r[anchor])):
                at = f' id="{m[1]}"'
            out.append(f'<tr{at}>{"".join(cell("td", c, i) for i, c in enumerate(r))}</tr>')
        return "".join(out) + "</tbody></table>"

    def page_table(self, name, heading=None, nth=0, cols=None, head=None, cls="", skip=None, anchor=None):
        """A table of a page, or some of its columns."""
        h, rows = repo.table(name, heading, nth)
        keep = cols if cols is not None else range(len(h))
        rows = [[r[i] if i < len(r) else "" for i in keep] for r in rows if not (skip and skip(r))]
        return self.table(head or [h[i] for i in keep], rows, cls, os.path.dirname(name) + "/", anchor)

    def stand(self, part):
        """The requirements of one part, and beside each what docs/proof.md says of it."""
        head, rows = repo.table("docs/requirements.md", part)
        more, says = repo.table("docs/proof.md", part)
        says = {r[0]: r[1:] for r in says}
        return self.table(head + more[1:], [r + says[r[0]] for r in rows], "tight stand", anchor=0)

    def page_text(self, name, heading):
        """A page's words. Its pictures stay behind: a chapter shows them by fig()."""
        text = re.sub(r"^(\{: .*?\}|!\[.*?\]\(.*?\))\n", "", repo.section(name, heading), flags=re.M)
        return links(md.render(text), os.path.dirname(name) + "/")

    # -- boards and studies

    def facts(self, folder, names):
        got = repo.board_facts(folder)
        return self.table(["", ""], [[f"**{n}**", got[n]] for n in names if n in got], "facts", f"hw/{folder}/")

    def results(self, folder, kinds=None):
        """Every study result of a board, under one heading per kind."""
        out, last = ['<table class="results"><tbody>'], None
        for s in repo.studies(folder):
            if kinds and s["kind"] not in kinds:
                continue
            if s["kind"] != last:
                last = s["kind"]
                out.append(f'<tr class="kind"><th colspan="2">{repo.KINDS[last]}</th><th>Limit</th><th></th></tr>')
            mark = "" if not repo.judged(s) else "✓" if s["passed"] else "<b>not met</b>"
            name = s["name"] + (f" ({s['also']})" if s.get("also") else "")
            if s["kind"] == "loops":                         # on one line: without the capacitor's size, or what hangs on the chip's ball
                name = re.sub(r"( at \w+ \w+),.*", r"\1", re.sub(r" \([^()]*\)$", "", name))
            limit = inline(s["limit"]) or ("" if repo.judged(s) else "none")
            out.append(f'<tr><td>{inline(name)}</td><td>{inline(s["result"])}</td><td>{limit}</td><td>{mark}</td></tr>')
        return "".join(out) + "</tbody></table>"

    def totals(self):
        grid, rows = repo.study_totals(), []
        kinds = list(repo.KINDS)
        for folder, letter, name, _ in repo.BOARDS:
            row = [f"{letter + '. ' if letter else ''}{name}"]
            for k in kinds:
                n = grid.get(folder, {}).get(k)
                row.append("" if not n else f"{n[1]} of {n[0]}")
            rows.append(row)
        every = [sum(g.get(k, [0, 0])[0] for g in grid.values()) for k in kinds]
        rows.append(["**All boards**"] + [f"**{n}**" for n in every])
        return self.table([""] + [repo.KINDS[k] for k in kinds], rows, "totals")

    def study_count(self, passed=False):
        return sum(n[1 if passed else 0] for g in repo.study_totals().values() for n in g.values())

    def compared(self):
        """How many results are only there to compare, without a limit."""
        return sum(not repo.judged(s) for folder, *_ in repo.BOARDS for s in repo.studies(folder))

    def plot(self, folder, name, caption, **more):
        """The picture of one study, found by the study's name, so that a study run again brings its new picture. In the caption
        {result} and {limit} stand for what the study found and for what it allows."""
        for s in repo.studies(folder):
            for p in s.get("plots") or [s["plot"]]:
                if p and (s["name"] == name or p.endswith(f"/{name}")):
                    return self.fig(p, caption.replace("{result}", s["result"]).replace("{limit}", s["limit"]), **more)
        raise KeyError(f"{folder} has no study '{name}'")

    # -- status

    def todo(self, *headings, done=None, limit=None):
        """Tasks of the roadmap under the given headings; done=False only the open ones."""
        out = []
        for h in headings:
            for t in re.split(r"\n(?=- \[)", repo.section("docs/roadmap.md", h)):
                m = re.match(r"- \[(.)\] (.*?)(?=\n\s*\n|\n#|\n- |\Z)", t, re.S)
                if m and (done is None or done == (m[1] == "x")):
                    text = re.sub(r"\s+", " ", m[2])
                    out.append(f'<li class="{"done" if m[1] == "x" else "open"}">{inline(text)}</li>')
        return f'<ul class="tasks">{"".join(out[:limit])}</ul>'

    def count(self, what):
        if what == "open questions":
            return sum(1 for _, rows in repo.tables(repo.body("docs/open-questions.md")) for r in rows if not r[0].startswith("~~"))
        if what == "answered questions":
            return sum(1 for _, rows in repo.tables(repo.body("docs/open-questions.md")) for r in rows if r[0].startswith("~~"))
        if what == "decisions":
            return len(repo.table("docs/decisions.md")[1])
        if what == "confirmed decisions":
            return sum("Confirmed" in r[2] for r in repo.table("docs/decisions.md")[1])
        if what == "requirements":
            return sum(len(rows) for _, rows in repo.tables(repo.body("docs/requirements.md")))
        if what == "part numbers":
            return len(repo.goggle_parts())
        raise KeyError(what)

    def programme_rows(self):
        return [[r["stage"].capitalize(), r["item"], r["qty"], r["low_usd"], r["high_usd"], r["checked"], r["notes"]] for r in repo.rows("bom/parts.csv")]

    def order_table(self):
        rows = [[r["Manufacturer"], r["Part number"], r["Value"], r["Package"], r["Used on"], r["Need"]] for r in repo.rows("order/parts.csv")]
        return self.table(["Maker", "Part number", "Value", "Package", "Used on", "Needed"], rows, "tight order")

    def supplies_table(self):
        rows = [[r["Item"], r["What it is for"], r["Quantity"], r["Part number or product"], r["Where"], r["Note"]] for r in repo.rows("order/supplies.csv")]
        return self.table(["Item", "For", "Order", "Build", "Where", "Note"], rows, "tight")

    def drawings(self):
        """The shop drawings, each sheet on a page of its own. What is printed is a plate of one colour; put_in() lays the sheet over it."""
        names, out = {p["part"]: p["name"] for p in repo.goggle_parts()}, []
        sheets = [(pdf, n, of) for pdf in sorted((ROOT / "mechanical/parts").glob("*.pdf")) for of in [len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", pdf.read_bytes()))] for n in range(1, of + 1)]
        for n, (pdf, sheet, of) in enumerate(sheets):
            to = OUT / "img" / (f"{pdf.stem}-{sheet}.png" if of > 1 else f"{pdf.stem}.png")
            if self.printing:
                import pikepdf
                with pikepdf.open(pdf) as p:
                    size = tuple(round(float(s)) for s in p.pages[sheet - 1].mediabox[2:])
                plate = Image.new("RGB", size, (n, 255 - n, 200))
                plate.save(to, optimize=True)
                PLATES[hashlib.sha256(plate.tobytes()).digest()] = pdf, sheet
            repo.path(str(pdf.relative_to(ROOT)))
            self.figures += 1
            out.append(self.figure(f'<img src="img/{to.name}" alt="Drawing {pdf.stem}">', f"{pdf.stem}, {names[pdf.stem][0].lower()}{names[pdf.stem][1:]}" + f", sheet {sheet} of {of}" * (of > 1),
                                   "page" if out else "page first"))
        return "".join(out)

    def board_drawings(self):
        """For each board its architecture, then where every component goes."""
        out = []
        for folder, letter, name, _ in repo.BOARDS:
            out.append(self.fig(f"hw/{folder}/architecture/{folder}_architecture.svg", f"{name}, architecture", cls="page" if out else "page first"))
            for svg in sorted((ROOT / f"hw/{folder}/assembly").glob("*.svg"), reverse=True):
                side = svg.stem.rsplit("_", 1)[1]
                out.append(self.fig(str(svg.relative_to(ROOT)), f"{name}, {side} side", cls="page"))
        return "".join(out)

    def gateware_blocks(self):
        """The blocks of the FPGA design, from the folder list in gateware/README.md."""
        rows = re.findall(r"^    (\w+)/ +(\S.*)$", repo.section("gateware/README.md", "Layout"), re.M)
        return self.table(["Block", "What it does"], [[f"`{name}`", what] for name, what in rows], "tight")

    def history_table(self, count):
        return self.table(["Date", "Change"], repo.history(count), "tight")

    # -- building

    def steps(self, unit, start=1, across=4):
        """The steps of building one unit, each with its picture."""
        out, inches = [], (9.7 - 0.17 * (across - 1)) / across           # the page without the gaps between them, as style.css has it
        for i, s in enumerate(repo.build_steps(unit), start):
            still = f"docs/assets/img/steps/{unit}-{i:02d}.jpg"
            pic = f'<img src="{self.image(still, inches)}" alt="">' if (ROOT / still).exists() else ""
            out.append(f'<li>{pic}<b>{i}. {html.escape(s["do"])}</b> {html.escape(s.get("say", ""))}</li>')
        return f'<ol class="steps" style="--across: {across}">{"".join(out)}</ol>'

    def parts_list(self, made=None):
        rows = []
        for p in repo.goggle_parts():
            is_made = p["part"].startswith("FN-1")
            if made is None or made == is_made:
                price = p["price"]
                rows.append([p["part"], p["name"], p["from"], p["ask_for"], price])
        return self.table(["Part", "Name", "Where from", "What to ask for", "Price seen"], rows, "parts")


# ---- putting it together -----------------------------------------------------------------------------------------------------

def build_html(pages=None, printing=True):
    tools = Tools(printing)
    env = jinja2.Environment(undefined=jinja2.StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.globals.update({n: getattr(tools, n) for n in dir(tools) if not n.startswith("_") and callable(getattr(tools, n))})
    v = repo.version()
    today = datetime.date.fromisoformat(v["date"]) if v["date"] else datetime.date.today()
    env.globals.update(repo=repo, version=v, date=f"{today.day} {today:%B %Y}", newest=NEWEST, site=SITE, film=lambda f: f"{SITE}assets/video/{f}.mp4")
    behind = stale()
    parts, contents, names = [], [], []
    for c in chapters():
        try:
            text = md.render(env.from_string(c.text).render(chapter=c))
        except FileNotFoundError as gone:
            sys.exit(f"Chapter {c.key} shows something that is gone: {gone}. Correct chapters/{c.key}-*.md.")
        late = ", ".join(html.escape(s) for s in behind.get(c.key, []))
        note = f"<p class='stale'><b>This chapter is behind the repository.</b> Changed since it was last read: {late}.</p>" if late else ""
        ident = f"c-{c.key}"
        names.append((ident, c))
        subs = []

        def number(m):
            slug = f"{ident}-{len(subs) + 1}"
            subs.append((slug, re.sub("<[^>]+>", "", m[1])))
            return f'<h2 id="{slug}">{m[1]}</h2>'
        text = re.sub(r"<h2>(.*?)</h2>", number, text)
        contents.append((ident, c, subs))
        kind = "Appendix " if c.appendix else ""
        parts.append(f'<section class="chapter" id="{ident}" style="page:{ident}"><header class="opener"><p class="number">{kind}{c.label}</p>'
                     f'<h1>{html.escape(c.title)}</h1><p class="lead">{inline(c.lead)}</p></header>{note}{cross(links(text, "docs/"))}</section>')
    env.globals.update(contents=contents, page=lambda ident: (pages or {}).get(ident, "00"), cover_picture=COVER[0], cover_style=COVER[1])
    front = env.from_string((HERE / "front.html").read_text(encoding="utf-8")).render()
    foot = f"Built from version {v['commit']}{' with changes' if v['dirty'] else ''}, {env.globals['date']}"
    rules = "\n".join(f'@page {i} {{ @top-left {{ content: "{"Appendix " if c.appendix else ""}{c.label}   {c.title}" }} }}' for i, c in names)
    css = (HERE / "style.css").read_text(encoding="utf-8").replace("BUILT-FROM", foot) + rules
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Fusion NODs: master document</title><style>{css}</style></head><body>{front}{"".join(parts)}</body></html>'


def chromium():
    for c in (os.environ.get("CHROMIUM"), "/opt/pw-browsers/chromium", "google-chrome", "chromium", "chromium-browser", "chrome"):
        if c and shutil.which(c):
            return shutil.which(c)
    sys.exit("No Chromium found. Set CHROMIUM to its path.")


def print_pdf(text, to):
    page = OUT / "master.html"
    page.write_text(text, encoding="utf-8")
    subprocess.run([chromium(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer",
                    "--disable-component-update", "--disable-background-networking", "--generate-pdf-document-outline", "--virtual-time-budget=60000", f"--print-to-pdf={to}", page.as_uri()],
                   check=True, capture_output=True, timeout=600)


def unswell(w):
    """Chromium unpacks every PNG to full colour. Put each back as its file holds it: a fifth less to send by mail, and no pixel changes."""
    from pypdf.generic import ArrayObject, ByteStringObject, DictionaryObject, NameObject, NumberObject, StreamObject
    held = {}
    for name in set(re.findall(r'img/([^"]+\.png)"', (OUT / "master.html").read_text(encoding="utf-8"))):
        raw, at, chunks = (OUT / "img" / name).read_bytes(), 8, {}
        while at < len(raw):
            size, kind = struct.unpack(">I4s", raw[at:at + 8])
            chunks[kind] = chunks.get(kind, b"") + raw[at + 8:at + 8 + size]
            at += 12 + size
        if b"PLTE" in chunks:
            held[hashlib.sha256(Image.open(OUT / "img" / name).convert("RGB").tobytes()).digest()] = chunks
    for o in w._objects:
        if isinstance(o, StreamObject) and o.get("/Subtype") == "/Image" and o.get("/Filter") == "/FlateDecode":
            png = held.get(hashlib.sha256(o.get_data()).digest())
            if png:
                bits, colours = NumberObject(png[b"IHDR"][8]), png[b"PLTE"]
                o._data = png[b"IDAT"]
                o[NameObject("/BitsPerComponent")] = bits
                o[NameObject("/ColorSpace")] = ArrayObject([NameObject("/Indexed"), o.raw_get("/ColorSpace"), NumberObject(len(colours) // 3 - 1), ByteStringObject(colours)])
                o[NameObject("/DecodeParms")] = DictionaryObject({NameObject("/Predictor"): NumberObject(15), NameObject("/Colors"): NumberObject(1), NameObject("/BitsPerComponent"): bits,
                                                                  NameObject("/Columns"): o["/Width"]})


def put_in(p):
    """Each shop drawing over its plate, as its own file holds it: Chromium would turn its letters into outlines, three times as heavy and not to be searched."""
    import pikepdf
    left = dict(PLATES)
    for page in p.pages:
        pictures = page.obj.Resources.get("/XObject", {})
        for name, o in list(pictures.items()):
            if o.get("/Subtype") == "/Image" and o.get("/Filter") == "/FlateDecode" and (held := left.pop(hashlib.sha256(o.read_bytes()).digest(), None)):
                with pikepdf.open(held[0]) as drawing:
                    sheet = drawing.pages[held[1] - 1]
                    w, h = (float(s) for s in sheet.mediabox[2:])
                    form = p.copy_foreign(sheet.as_form_xobject())
                form["/Matrix"] = pikepdf.Array([1 / w, 0, 0, 1 / h, 0, 0])         # a picture's place is a square of 1 by 1
                pictures[name] = form
    if left:
        sys.exit(f"Not in the print: {', '.join(f'{pdf.stem} sheet {sheet}' for pdf, sheet in left.values())}.")


def finish(pdf, to, pages):
    """Bookmarks of our own, because Chromium's repeat some headings, the title, the shop drawings, and the pictures as small as they were."""
    import pikepdf
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter(clone_from=PdfReader(pdf))
    unswell(w)
    w._root_object.pop("/Outlines", None)
    for c in chapters():
        top = w.add_outline_item(f"{'Appendix ' if c.appendix else ''}{c.label}. {c.title}", pages[f"c-{c.key}"] - 1)
        for n in range(1, 40):
            if f"c-{c.key}-{n}" in pages:
                w.add_outline_item(TITLES[f"c-{c.key}-{n}"], pages[f"c-{c.key}-{n}"] - 1, parent=top)
    w.add_metadata({"/Title": "Fusion NODs: master document", "/Author": "Aaron Snyder", "/Subject": f"Built from version {repo.version()['commit']}"})
    w.write(to)
    with pikepdf.open(to, allow_overwriting_input=True) as p:
        put_in(p)                                                   # then thousands of small objects, packed together: a tenth less to send
        p.save(to, object_stream_mode=pikepdf.ObjectStreamMode.generate)


def headings(pdf, text):
    """The page each heading landed on, from the outline of the first print."""
    from pypdf import PdfReader
    reader = PdfReader(pdf)
    found = []

    def walk(items):
        for i in items:
            if isinstance(i, list):
                walk(i)
            else:
                found.append((re.sub(r"\s+", " ", i.title).strip(), reader.get_destination_page_number(i) + 1))
    walk(reader.outline)
    squash = lambda s: re.sub(r"\s+", "", s)
    want = []
    for m in re.finditer(r'<section class="chapter" id="([^"]+)"[^>]*>.*?<h1>(.*?)</h1>|<h2 id="([^"]+)">(.*?)</h2>', text, re.S):
        want.append((m[1] or m[3], re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", m[2] or m[4]))).strip()))
    pages, at = {}, 0
    for ident, title in want:
        for k in range(at, len(found)):
            if squash(title) in squash(found[k][0]):     # Chromium writes a heading twice when it is laid out twice
                pages[ident], at = found[k][1], k + 1
                TITLES[ident] = title
                break
    return pages, len(reader.pages)


# ---- checks ------------------------------------------------------------------------------------------------------------------

def read_marks():
    return json.loads(READ.read_text()) if READ.exists() else {}


def stale():
    """Chapters whose sources changed since the chapter was last read: {chapter: [source, ...]}."""
    marks, out = read_marks(), {}
    for c in chapters():
        got = marks.get(c.key, {})
        late = [s for s in c.reads if got.get(s, {}).get("version") != repo.mark(s)]
        if late:
            out[c.key] = late
    return out


UNITS = ("mm2 mm cm nm um µm m kg g mV V mA A mW W Wh Ah mAh kHz MHz GHz Hz ms us µs ns ps s min minutes hours hour h mK K °C C % "
         "mΩ Ω ohm nH uH uF pF degrees degree deg ° arcminutes arcminute pixels pixel px mlux lux Gbit/s Mbit/s Gbit rows cd/m2 weeks "
         "lanes way layers parts components cells dioptres bit bits W/sr W/m2 mg oz °").split()
SAME = {"ohm": "Ω", "C": "°C", "degree": "°", "degrees": "°", "deg": "°", "um": "µm", "us": "µs", "hours": "h", "hour": "h", "pixel": "px", "pixels": "px", "minutes": "min", "arcminute": "arcminutes", "bits": "bit"}
UNIT = "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True))
NUMBER = re.compile(rf"(?<![\w.,-])\$?(\d[\d,]*(?:\.\d+)?)(k?)(?:[ \u00a0]?-?({UNIT})(?![\w/]))?")
JOIN = re.compile(r"^[\s\u00a0]*(?:-|–|to|x|×|by|and|or|,|/|\+/-|±)[\s\u00a0]*$")


def numbers(text):
    """Every number in a text with its unit. In '72 x 49 degrees' both numbers get the unit."""
    text = re.sub(r"(?<=\d)x(?=\d)", " x ", re.sub(r"(?<=[\s(|])[-−](?=\d)", " ", text))
    text = re.sub(r"(?<=\d)[-–](?=\d)", " - ", re.sub(r"[*_`~]|\]\([^)]*\)|https?://\S+", " ", text))
    text = re.sub(r"<[^>]+>|\{[{%].*?[%}]\}", " ", text, flags=re.S)
    found = [[m[1].replace(",", ""), SAME.get(m[3], m[3]) or "", m.start(), m.end()] for m in NUMBER.finditer(text)]
    for a, b in zip(reversed(found[:-1]), reversed(found[1:])):
        if not a[1] and JOIN.match(text[a[3]:b[2]].replace("$", "")):
            a[1] = b[1]
    return [(n, u) for n, u, *_ in found]


def unsourced(text, sources, own=()):
    """Numbers in a text that none of these sources holds."""
    known = {n for s in sources for n in numbers(s)}
    bare = {n for n, _ in known}
    out = []
    for n, u in numbers(text):
        if (not u and float(n) < 13) or f"{n} {u}".strip() in own:
            continue
        if (n, u) in known or (n, "") in known or (not u and n in bare):
            continue
        out.append(f"{n} {u}".strip())
    return sorted(set(out))


def inventory():
    """Everything in the repository that the document must show or say why not."""
    names = []
    for pattern in ("README.md", "docs/*.md", "hw/*/README.md", "docs/assets/img/**/*.png", "docs/assets/img/**/*.svg", "docs/assets/img/**/*.jpg", "docs/assets/video/*.mp4", "hw/*/*.physics/*/summary.json",
                    "hw/*/*.spice/*/summary.json", "mechanical/*.md", "mechanical/*/README.md", "mechanical/optics/results/*.json", "mechanical/*/results.json",
                    "mechanical/parts/*.pdf", "bom/*.csv", "order/*.csv", "gateware/README.md", "firmware/README.md", "hw/lib/CHECKED.md"):
        names += [str(p.relative_to(ROOT)) for p in ROOT.glob(pattern)]
    return sorted(set(names))


def led_to(text):
    """What the links of a text on a page of docs/ lead to in this repository: whole pages, or the sections that they name."""
    out = []
    for name, at in re.findall(r"\]\(([^)#]*)#?([^)]*)\)", text):
        if "://" in name and not name.startswith(HUB):
            continue
        file = ROOT / (name[len(HUB):] if "://" in name else f"docs/{name}")
        page = file.read_text(encoding="utf-8") if file.is_file() else ""
        names = {re.sub(r"[^\w -]", "", h.replace("_", "").lower()).replace(" ", "-"): h for h in re.findall(r"^#+[ \t]+(.*?)[ \t]*$", page, re.M)}
        if not page or at and at not in names:
            raise KeyError(f"{name}#{at}")
        out.append(repo.section_of(page, names[at]) if at else page)
    return out


def stands():
    """docs/proof.md: {state: the requirements that stand there by its rows}, and what is wrong with the rows."""
    asked = {m[1]: m[0] for m in re.finditer(r"^\| ([A-Z]+-\d+) \|.*", (ROOT / "docs/requirements.md").read_text(encoding="utf-8"), re.M)}
    rows = [[c.strip() for c in m[1].split("|")] for m in re.finditer(r"^\|( [A-Z]+-\d+ \|.*)\|$", PROOF.read_text(encoding="utf-8"), re.M)]
    wrong, found = [], {state: [] for state in STATES}
    for name, state, why, rest in rows:
        if state in found:
            found[state].append(name)
        else:
            wrong.append(f"docs/proof.md says of {name} that it is \"{state}\". It knows {', '.join(STATES)}.")
        try:
            led_to(rest)
            if miss := unsourced(why, [asked.get(name, ""), *led_to(why)]):
                wrong.append(f"docs/proof.md, {name}: {', '.join(miss)} can't be found where its links lead.")
        except KeyError as e:
            wrong.append(f"docs/proof.md, {name}: {e.args[0]} doesn't exist.")
    if [name for name, *_ in rows] != list(asked):
        odd = sorted(set(asked) ^ {name for name, *_ in rows})
        wrong.append(f"docs/proof.md needs one row for each requirement, in their order{': see ' + ', '.join(odd) if odd else ''}.")
    return found, wrong


def listed(text, found):
    """docs/proof.md with the list at its top as its rows have it."""
    for state, names in found.items():
        text, n = re.subn(rf"^(\| \*\*{state}\*\* \| .* \|)[^|]*\|$", lambda m: f"{m[1]} {len(names)}: {', '.join(names)} |", text, flags=re.M)
        if n != 1:
            sys.exit(f"docs/proof.md has no line for \"{state}\" in the list at its top.")
    return text


def check():
    """All reasons why the document and the repository don't agree."""
    wrong = []
    repo.used.clear()
    build_html(printing=False)              # needs nothing but Python and git
    for c in chapters():
        for s in c.reads:
            repo.source_text(s)
    left = tomllib.loads((HERE / "left-out.toml").read_text(encoding="utf-8"))["left_out"]
    names = inventory()
    for n in names:
        if n not in repo.used and not any(fnmatch.fnmatch(n, p) for p in left):
            wrong.append(f"{n} is not in the document. Show it in a chapter, or give the reason in left-out.toml.")
    for p in left:
        got = fnmatch.filter(names, p)
        if not got:
            wrong.append(f"left-out.toml names {p}, which does not exist.")
        wrong += [f"left-out.toml names {n}, but the document uses it." for n in got if n in repo.used]
    for key, late in stale().items():
        wrong.append(f"Chapter {key} was written from another version of {', '.join(late)}. See --changed, correct the text, then --read {key}.")
    for c in chapters():
        if miss := unsourced(c.lead + "\n" + c.text, [repo.source_text(s) for s in c.reads], c.own):
            wrong.append(f"Chapter {c.key} has numbers that none of its sources holds: {', '.join(miss)}.")
    found, odd = stands()
    wrong += odd
    if listed(text := PROOF.read_text(encoding="utf-8"), found) != text:
        wrong.append("The list at the top of docs/proof.md doesn't fit its rows: --states writes it.")
    # the README is the front door on GitHub: it leads to every page and shows the model as it is now
    front = (ROOT / "README.md").read_text(encoding="utf-8")
    wrong += [f"README.md doesn't lead to docs/{p.name}." for p in sorted((ROOT / "docs").glob("*.md")) if f"(docs/{p.name})" not in front]
    versions = re.findall(r"^\| (v[\d.]+) \|(?!.*\| Not used)", (ROOT / "mechanical/ONSHAPE.md").read_text(encoding="utf-8"), re.M)
    if f"Model {versions[-1]}, " not in front:
        wrong.append(f"README.md doesn't name the newest model, {versions[-1]}.")
    return wrong


def changed():
    """For every chapter that is behind: the difference in its sources since it was last read."""
    marks = read_marks()
    for key, late in stale().items():
        for s in late:
            was = marks.get(key, {}).get(s)
            print(f"\n=== chapter {key}: {s}" + (f", read {was['on']}" if was else ", never read"))
            if not was:
                continue
            for old in repo.older(s):
                if repo.fingerprint(old) == was["version"]:
                    print("\n".join(difflib.unified_diff(old.splitlines(), repo.source_text(s).splitlines(), "then", "now", lineterm="", n=1)))
                    break
            else:
                print("(the version it was read in is not in the history)")


def note_read(keys):
    marks, today = read_marks(), datetime.date.today().isoformat()
    for c in chapters():
        if c.key in keys or "all" in keys:
            marks[c.key] = {s: {"version": repo.mark(s), "on": today} for s in c.reads}
            print(f"chapter {c.key} read against {len(c.reads)} sources")
    marks = {k: v for k, v in marks.items() if k in {c.key for c in chapters()}}
    READ.write_text(json.dumps(marks, indent=1, sort_keys=True) + "\n")


def main():
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="is everything in it, and does it agree with the repository?")
    ap.add_argument("--changed", action="store_true", help="what changed in the sources since each chapter was read")
    ap.add_argument("--read", nargs="+", metavar="CHAPTER", help="note that these chapters agree with their sources, or 'all'")
    ap.add_argument("--states", action="store_true", help="write the list at the top of docs/proof.md anew")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.read:
        return note_read(args.read)
    if args.changed:
        return changed()
    if args.states:
        found, wrong = stands()
        PROOF.write_text(listed(PROOF.read_text(encoding="utf-8"), found), encoding="utf-8")
        print("\n".join([*wrong, *(f"{state}: {len(names)}" for state, names in found.items())]))
        sys.exit(bool(wrong))
    if args.check:
        wrong = check()
        print("\n".join(wrong) or "The master document covers the repository and agrees with it.")
        sys.exit(bool(wrong))
    text = build_html()
    print_pdf(text, OUT / "first.pdf")
    pages, count = headings(OUT / "first.pdf", text)
    missing = [i for i in re.findall(r'id="(c-[\w-]+)"', text) if i not in pages]
    if missing:
        sys.exit(f"No page found for {', '.join(missing)}")
    print_pdf(build_html(pages), OUT / "first.pdf")
    finish(OUT / "first.pdf", PDF, pages)
    (OUT / "first.pdf").unlink()
    size = PDF.stat().st_size / 1e6
    print(f"{PDF.relative_to(ROOT)}  {count} pages, {size:.1f} MB{', too large for many mailboxes (25 MB)' if size > 25 else ''}")
    if shutil.which("fc-list") and not re.search("Arial Narrow|Liberation Sans Narrow", subprocess.run(["fc-list"], capture_output=True, text=True).stdout):
        print("The boards' architecture drawings are set in Liberation Sans Narrow, which is not installed: some of their words now run into each other.")


if __name__ == "__main__":
    main()
