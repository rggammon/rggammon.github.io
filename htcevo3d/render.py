#!/usr/bin/env python3
"""Render the public research note without reading private archive files."""

from pathlib import Path
import sys

import markdown


reports = {
    "htcevo3d": (
        "HTC EVO 3D: recovery and Linux prospects",
        "HTC EVO 3D GSM hardware, stock recovery, firmware dependencies, and a modern Linux reassessment checklist.",
    ),
    "nexus5x": (
        "Nexus 5X: hardware and Linux prospects",
        "Nexus 5X hardware evidence, vendor and mainline Linux support, documentation gaps, and safe bring-up priorities.",
    ),
    "lumia920": (
        "Nokia Lumia 920: hardware and experimental Linux support",
        "Nokia Lumia 920 hardware evidence, experimental Linux 6.6 port completeness, documentation gaps, and practical reuse limits.",
    ),
}
slug = sys.argv[1] if len(sys.argv) == 2 else "htcevo3d"
if len(sys.argv) > 2 or slug not in reports:
    raise SystemExit("Usage: python3 htcevo3d/render.py [htcevo3d|nexus5x|lumia920]")
title, description = reports[slug]
root = Path(__file__).resolve().parents[1] / slug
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
  <meta name="description" content="{description}">
  <link rel="canonical" href="https://ryan.gamnation.net/{slug}/">
  <link rel="stylesheet" href="../styles.css">
  <title>{title}</title>
</head>
<body>
  <main>
    <nav aria-label="Page links"><a href="../">Research notes</a> &middot;
      <a href="README.md">Markdown source</a></nav>
    <article>
{body}
    </article>
    <footer><p>Evidence-backed notes, not a supported firmware release.
      <a href="https://github.com/rggammon/rggammon.github.io/tree/master/{slug}">Edit history and source</a></p></footer>
  </main>
</body>
</html>
"""
(root / "index.html").write_text(page)
