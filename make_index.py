#!/usr/bin/env python3
"""Build index.html (a home page with links) for all HTML notes in a folder.

Usage:
    cd /Users/rj1aditya/Desktop/T1/system_desing_notes
    python3 make_index.py            # scans the current folder
    python3 make_index.py /some/dir  # or give a folder
"""
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SKIP_DIRS = {".git", "node_modules"}

notes = []
for path in sorted(root.rglob("*.html")):
    rel = path.relative_to(root)
    if rel.name == "index.html" and len(rel.parts) == 1:
        continue
    if any(part in SKIP_DIRS or part.startswith(".") for part in rel.parts):
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    title = html.unescape(match.group(1)).strip() if match else ""
    if not title:
        title = path.stem.replace("_", " ").replace("-", " ")
    folder = str(rel.parent) if len(rel.parts) > 1 else "Notes"
    notes.append((folder, title, "/".join(quote(p) for p in rel.parts)))

notes.sort(key=lambda n: (n[0].lower(), n[1].lower()))

groups = {}
for folder, title, href in notes:
    groups.setdefault(folder, []).append((title, href))

sections = []
for folder, items in groups.items():
    links = "\n".join(
        f'      <li><a href="{href}">{html.escape(title)}</a></li>'
        for title, href in items
    )
    sections.append(
        f'  <section>\n    <h2>{html.escape(folder)}</h2>\n    <ul>\n{links}\n    </ul>\n  </section>'
    )

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>My Notes</title>
<style>
  :root {{ --bg:#ffffff; --fg:#1f2937; --muted:#6b7280; --card:#f3f4f6; --accent:#2563eb; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#0f172a; --fg:#e5e7eb; --muted:#94a3b8; --card:#1e293b; --accent:#60a5fa; }}
  }}
  body {{ margin:0; background:var(--bg); color:var(--fg);
         font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; line-height:1.5; }}
  main {{ max-width:760px; margin:0 auto; padding:1.5rem 1rem 3rem; }}
  h1 {{ margin:.2rem 0 .2rem; }}
  .sub {{ color:var(--muted); margin:0 0 1rem; }}
  input {{ width:100%; box-sizing:border-box; padding:.7rem .9rem; font-size:1rem;
          border:1px solid var(--muted); border-radius:10px; background:var(--card); color:var(--fg); }}
  h2 {{ margin:1.6rem 0 .5rem; font-size:1.1rem; color:var(--accent); }}
  ul {{ list-style:none; padding:0; margin:0; }}
  li {{ margin:.35rem 0; }}
  a {{ display:block; padding:.6rem .8rem; background:var(--card); border-radius:8px;
      color:var(--fg); text-decoration:none; }}
  a:hover {{ outline:2px solid var(--accent); }}
  .hidden {{ display:none; }}
</style>
</head>
<body>
<main>
  <h1>My Notes</h1>
  <p class="sub">{len(notes)} notes</p>
  <input id="q" type="search" placeholder="Search notes..." autocomplete="off">
{chr(10).join(sections)}
</main>
<script>
  var q = document.getElementById('q');
  q.addEventListener('input', function () {{
    var term = q.value.toLowerCase();
    document.querySelectorAll('li').forEach(function (li) {{
      li.classList.toggle('hidden', li.textContent.toLowerCase().indexOf(term) === -1);
    }});
    document.querySelectorAll('section').forEach(function (s) {{
      s.classList.toggle('hidden', s.querySelectorAll('li:not(.hidden)').length === 0);
    }});
  }});
</script>
</body>
</html>
"""

(root / "index.html").write_text(page, encoding="utf-8")
(root / ".nojekyll").write_text("", encoding="utf-8")
print(f"Wrote {root / 'index.html'} with {len(notes)} notes.")
for folder, title, href in notes:
    print(f"  [{folder}] {title}  ->  {href}")
