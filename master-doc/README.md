# The master document

One PDF that tells the whole project to someone without GitHub: what the goggle is, how it works, every render, every study result,
every drawing, all requirements, decisions and open questions.

**Newest copy:** <https://github.com/aqsnyder/fusion_nods/releases/download/master-document/fusion-nods.pdf>. The link never changes and
needs no account. The [master-document workflow](../.github/workflows/master-document.yml) builds it again after every change on `main`.
In a pull request the PDF hangs on the workflow run, and the check below has to pass.

## How it stays in step

| What | How |
|---|---|
| Tables, pictures, study results, parts, tasks, decisions | Read from the repository at every build. Nothing is copied by hand |
| The text in `chapters/` | Written by hand. Each chapter names its sources in its first lines (`reads`). When a source changes, the check names the chapter until someone has read it again. A PDF built before that says so on the chapter's first page |
| Numbers in the text | Every number has to stand in one of the chapter's sources |
| The README on GitHub | The check asks that it leads to every page of `docs/` and names the newest model |
| New pages, pictures, studies, films | The check asks for them until a chapter shows them or [`left-out.toml`](left-out.toml) says why not |
| [Where each requirement stands](../docs/proof.md) | Each requirement needs its row there. The numbers in it have to stand where its links lead, and the list at the top has to say what the rows say |

## Working on it

```bash
pip install -r master-doc/requirements.txt     # to print it also Chromium (or its path in CHROMIUM), poppler-utils and the font fonts-liberation-sans-narrow
python3 master-doc/build.py                    # master-doc/out/fusion-nods.pdf, a minute. It should stay below 25 MB, to go by mail
python3 master-doc/build.py --check            # what is missing, behind or without a source
python3 master-doc/build.py --changed          # for each chapter that is behind: what changed in its sources
python3 master-doc/build.py --read 05 07       # after reading and correcting: these chapters agree with their sources
python3 master-doc/build.py --states           # after a change of a row of docs/proof.md: the list at its top
```

After any change in the repository: `--check`. If it names a chapter, look at `--changed`, correct the text, then `--read` it. Never
`--read` a chapter that was not read.

| File | What it holds |
|---|---|
| `chapters/` | The text, one Markdown file per chapter, `01` to `16` and the appendices `A` to `H`. `{{ ... }}` calls a function of `build.py` or `figures.py` |
| `build.py` | Puts it together, prints it, checks it |
| `repo.py` | Reads the repository: tables, study records, parts, history |
| `figures.py` | Diagrams drawn from the repository's numbers |
| `style.css`, `front.html`, `fonts/` | The look. IBM Plex, under the Open Font License |
| `read.json` | Which version of its sources each chapter was last read against |

It is written for someone who has never seen the project: short sentences, no word that isn't explained in the text or in appendix H.
What must not be in the public repository must not be in it either: no vendor's confidential papers, no quotes, no private address.
