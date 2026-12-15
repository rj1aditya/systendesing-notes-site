#!/usr/bin/env python3
"""Add HTML notes to index.html and publish them to GitHub Pages.

Run it inside your notes repo folder:
    python3 add.py my_note.html
    python3 add.py note1.html note2.html
    python3 add.py ~/Downloads/new_note.html     (it is copied into the repo)
    python3 add.py my_note.html --no-git         (update index.html only)

What it does:
  1. Copies the file into this folder if it is somewhere else.
  2. Adds a link to index.html (title is read from the <title> tag).
  3. Runs: git add, git commit, git push.
"""
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

files = [a for a in sys.argv[1:] if not a.startswith("--")]
no_git = "--no-git" in sys.argv

if not files:
    print(__doc__)
    sys.exit(1)

root = Path.cwd()
index = root / "index.html"
if not index.exists():
    print("index.html not found here. Go to your notes repo folder first")
    print("(or run make_index.py once to create it).")
    sys.exit(1)

page = index.read_text(encoding="utf-8")
to_commit = []
titles = []

for arg in files:
    src = Path(arg).expanduser().resolve()
    if not src.is_file() or src.suffix.lower() != ".html":
        print(f"Skipped (not an .html file): {arg}")
        continue

    try:
        rel = src.relative_to(root)
    except ValueError:  # file is outside the repo folder, copy it in
        dest = root / src.name
        shutil.copy2(src, dest)
        rel = dest.relative_to(root)
        print(f"Copied {src.name} into {root}")

    if rel.name == "index.html" and len(rel.parts) == 1:
        continue

    to_commit.append(str(rel))
    href = "/".join(quote(p) for p in rel.parts)
    text = (root / rel).read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    title = html.unescape(match.group(1)).strip() if match else ""
    if not title:
        title = rel.stem.replace("_", " ").replace("-", " ")
    titles.append(title)

    if f'href="{href}"' in page:
        print(f"Already in index (file will still be updated): {rel}")
        continue

    li = f'      <li><a href="{href}">{html.escape(title)}</a></li>\n'
    folder = "Notes" if len(rel.parts) == 1 else str(rel.parent)
    heading = f"<h2>{html.escape(folder)}</h2>"
    pos = page.find(heading)
    if pos != -1:
        end = page.find("</ul>", pos)
        line_start = page.rfind("\n", 0, end) + 1
        page = page[:line_start] + li + page[line_start:]
    else:  # new section for a new folder
        section = (
            f"  <section>\n    {heading}\n    <ul>\n{li}    </ul>\n  </section>\n"
        )
        page = page.replace("</main>", section + "</main>", 1)
    print(f"Added to index: {title}")

total = len(re.findall(r"<li><a href=", page))
page = re.sub(r'(<p class="sub">)\d+ notes(</p>)', rf"\g<1>{total} notes\g<2>", page)
index.write_text(page, encoding="utf-8")

if not to_commit:
    print("Nothing to add.")
    sys.exit(0)

if no_git:
    print("Done (git skipped). Remember: git add, commit, push.")
    sys.exit(0)

message = "Add note: " + ", ".join(titles)
subprocess.run(["git", "add", "index.html", *to_commit], check=False)
subprocess.run(["git", "commit", "-m", message], check=False)
result = subprocess.run(["git", "push"], check=False)
if result.returncode == 0:
    print("Pushed. The site updates in a few minutes.")
else:
    print("Push failed. Try: git pull --rebase   and then   git push")
