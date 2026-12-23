"""Render README.md to a GitHub-like dark page for a local visual check."""

from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
html = markdown.markdown(
    (ROOT / "README.md").read_text(encoding="utf-8"),
    extensions=["tables", "fenced_code", "attr_list"],
)
page = f"""<!doctype html>
<html><head><meta charset="utf-8"><base href="../">
<style>
  body{{background:#0d1117;color:#e6edf3;font:16px/1.6 -apple-system,'Segoe UI',sans-serif;margin:0}}
  .box{{max-width:880px;margin:0 auto;padding:32px}}
  img{{max-width:100%}}
  h2{{border-bottom:1px solid #30363d;padding-bottom:.3em;margin-top:1.6em}}
  a{{color:#58a6ff}}
  table{{border-collapse:collapse;width:100%}}
  td{{padding:4px}}
  code{{background:#161b22;padding:.2em .4em;border-radius:6px}}
</style></head>
<body><div class="box">{html}</div></body></html>"""
(ROOT / ".preview" / "readme.html").write_text(page, encoding="utf-8")
print("wrote .preview/readme.html")
