#!/usr/bin/env python3
"""Render the public research note without reading private archive files."""

from pathlib import Path

import markdown


root = Path(__file__).resolve().parent
body = markdown.markdown(
    (root / "README.md").read_text(),
    extensions=["tables", "fenced_code", "toc"],
    output_format="html",
)
body = body.replace("<table>", '<div class="table-wrap"><table>')
body = body.replace("</table>", "</table></div>")
page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="HTC EVO 3D GSM hardware, stock recovery, firmware dependencies, and a modern Linux reassessment checklist.">
  <link rel="canonical" href="https://ryan.gamnation.net/htcevo3d/">
  <link rel="stylesheet" href="../styles.css">
  <title>HTC EVO 3D: recovery and Linux prospects</title>
</head>
<body>
  <main>
    <nav aria-label="Page links"><a href="../">Research notes</a> &middot;
      <a href="README.md">Markdown source</a></nav>
    <article>
{body}
    </article>
    <footer><p>Evidence-backed notes, not a supported firmware release.
      <a href="https://github.com/rggammon/rggammon.github.io/tree/master/htcevo3d">Edit history and source</a></p></footer>
  </main>
</body>
</html>
"""
(root / "index.html").write_text(page)
