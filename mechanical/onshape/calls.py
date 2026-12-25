"""How the scripts here ask Onshape: what they have read is kept, and every call is counted.

    call = calls.session()
    call("GET", f"/parts{model.BASE}/e/{tab}")          # the answer as lists and dictionaries

Onshape allows programs so many calls a year (https://onshape-public.github.io/docs/auth/limits), and in December 2026 these scripts used up a year's in three days. Therefore:

- What a script reads of the model stays in kept/ beside this file, under the number that Onshape gives to each state of a document. As long as nobody changes the model, the next
  script that wants the same takes it from there. That costs one call, for the number.
- From its own first change of the model on a script asks for everything anew, and keeps nothing.
- Whoever waits for a file asks after 3 s, and then less and less often.
- At its end each script says how many calls it took.

When the calls are used up, a script that only reads can go by a state that was kept. It says so when something is missing there:

    ONSHAPE_KEPT=mechanical/onshape/kept/<number> python3 mechanical/onshape/export.py

kept/ isn't in git, and only the three newest states stay. local.py builds the model without Onshape and lays its answers down in kept/here.
"""
import atexit
import functools
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import sys
import threading
import time

import layout

KEPT = pathlib.Path(__file__).resolve().parent / "kept"
STATES = 3
MODEL = f"/d/{layout.DOC}/w/{layout.WS}"


def place(folder, path):
    """The file for the answer to a question."""
    return folder / f"{hashlib.sha256(path.encode()).hexdigest()[:20]}.json.gz"


def keep(folder, path, answer):
    file = place(folder, path)
    half = file.with_name(f"{file.name}.{threading.get_ident()}")
    half.write_bytes(gzip.compress(json.dumps(answer).encode(), 5))
    half.replace(file)


def kept(folder, path):
    return json.loads(gzip.decompress(place(folder, path).read_bytes()))


class Session:
    def __init__(self):
        self.ask, self.lock = layout.session(), threading.RLock()
        self.asked = self.known = 0
        self.changed = False
        self.alone = "ONSHAPE_KEPT" in os.environ
        self.folder = pathlib.Path(os.environ["ONSHAPE_KEPT"]) if self.alone else None
        if self.alone and not self.folder.is_dir():
            sys.exit(f"ONSHAPE_KEPT: there is no folder {self.folder}")
        atexit.register(self.tell)

    def __call__(self, method, path, body=None):
        if method == "GET" and MODEL in path and not self.changed:
            return self.read(path)
        self.changed |= method != "GET" and not path.endswith("/translations")          # a translation makes a file, the model stays as it is
        return self.count(f"{method} {path}", lambda: self.ask(method, path, body))

    def read(self, path):
        folder = self.state()
        if place(folder, path).exists():
            with self.lock:
                self.known += 1
            return kept(folder, path)
        answer = self.count(f"GET {path}", lambda: self.ask("GET", path))
        keep(folder, path, answer)
        return answer

    def state(self):
        """The folder for the model as it is now."""
        with self.lock:
            if self.folder is None:
                path = f"/documents{MODEL}/currentmicroversion"
                self.folder = KEPT / self.count(f"GET {path}", lambda: self.ask("GET", path))["microversion"]
                self.folder.mkdir(parents=True, exist_ok=True)
                self.folder.touch()
                for old in sorted((p for p in KEPT.iterdir() if p.is_dir() and p.name != "here"), key=lambda p: p.stat().st_mtime)[:-STATES]:
                    shutil.rmtree(old)
            return self.folder

    def count(self, what, ask):
        if self.alone:
            sys.exit(f"{what} isn't among the answers in {self.folder}, and ONSHAPE_KEPT keeps this script from asking Onshape")
        with self.lock:
            self.asked += 1
        try:
            return ask()
        except SystemExit as stop:
            if ": 402 " in str(stop.code):
                sys.exit("Onshape answers no more calls this year (402). What works without them: mechanical/ONSHAPE.md")
            raise

    def send(self, path, form, files):
        """Upload files; the answer as lists and dictionaries."""
        self.changed = True
        return self.count(f"POST {path}", lambda: self.plain("post", path, "application/json;charset=UTF-8; qs=0.09", data=form, files=files, timeout=300)).json()

    def content(self, path):
        """A file, as it is."""
        return self.count(f"GET {path}", lambda: self.plain("get", path, "application/octet-stream", timeout=120)).content

    @staticmethod
    def plain(method, path, accept, **more):
        import requests
        r = requests.request(method, layout.API + path, headers={"Accept": accept, "Authorization": "Basic x"}, **more)
        if r.status_code >= 300:
            sys.exit(f"{method.upper()} {path}: {r.status_code} {r.text[:900]}")
        return r

    def finished(self, job):
        """Wait until Onshape has translated a file."""
        wait = 3
        while job["requestState"] == "ACTIVE":
            time.sleep(wait)
            wait = min(1.5 * wait, 20)
            job = self("GET", f"/translations/{job['id']}")
        if job["requestState"] != "DONE":
            sys.exit(f"Onshape could not translate it: {job.get('failureReason')}")
        return job

    def tell(self):
        if self.asked or self.known:
            print(f"Onshape: {self.asked} call{'s' * (self.asked != 1)}" + (f", {self.known} from what was kept in {self.folder}" if self.known else ""))


@functools.cache
def session():
    return Session()
