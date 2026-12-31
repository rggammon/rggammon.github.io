# Research notes

Static site for <https://ryan.gamnation.net/>. The separate
<https://blog.gamnation.net/> site is maintained in
[`rggammon/gamnation-blog`](https://github.com/rggammon/gamnation-blog).

- `index.html` is the hand-maintained research index.
- `htcevo3d/README.md` is the editable, sanitized EVO 3D report.
- `htcevo3d/index.html` is generated from that Markdown.
- `nexus5x/README.md` and `nexus5x/index.html` are the Nexus 5X report and its generated page.
- `lumia920/README.md` and `lumia920/index.html` are the Lumia 920 assessment and its generated page.
- `styles.css` is shared presentation.
- `CNAME` must remain `ryan.gamnation.net`.

To regenerate the reports with Python-Markdown installed:

```sh
python3 htcevo3d/render.py
python3 htcevo3d/render.py nexus5x
python3 htcevo3d/render.py lumia920
```

The shared renderer remains at its original path so the existing EVO command
continues to work; its optional argument selects another report.

Debian packages the renderer as `python3-markdown`. Commit both the Markdown
and generated HTML. GitHub Pages serves the files directly; no JavaScript,
CMS or server-side build is required.

Do not add firmware images, unlock tokens, raw phone logs, per-device
calibration, credentials or private archive manifests. The public report
contains generic model identifiers and source links, not unique unit IDs.

The unused Publii publication history was backed up privately before this
replacement history was published in December 2026.
