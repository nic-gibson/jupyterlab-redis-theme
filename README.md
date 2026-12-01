# jupyterlab-redis-theme

Redis Light and Redis Dark themes for JupyterLab 4, built from the
`redis-brand-ui` guidelines (brand.redis.io).

## Install

From PyPI (no Node.js needed; the extension is prebuilt):

```bash
pip install jupyterlab-redis-theme
jupyter labextension list   # should show jupyterlab-redis-theme enabled
```

From a checkout (needs Python 3.9+, Node.js and JupyterLab 4):

```bash
pip install .
```

Then in JupyterLab: **Settings → Theme → Redis Light / Redis Dark**.

Development: `pip install -e . && jupyter labextension develop . --overwrite`,
then `jlpm watch`. Regenerate the CSS with `jlpm css` (needs `python` on PATH); the generated file is committed so normal builds do not need it.

## How it works

Each theme loads JupyterLab's built-in Light/Dark theme first (so every
`--jp-*` variable stays defined and tracks JupyterLab upgrades), then
`style/index.css`, which overrides colours, fonts and a few widgets. That file
is **generated** — edit `scripts/generate_css.py` and run `jlpm css`.
The generator also checks WCAG contrast for every text/background pair and
fails the build if one drops below AA.

## Design decisions

- **Hyper `#FF4438` is an accent, not a fill for text.** White on Hyper/Deep
  Hyper fails AA, so selected file rows and primary dialog buttons use
  navy/neutral fills with a Hyper edge, per the brand guide's button pattern.
  Hyper drives tab indicators, the cursor, focus rings and active cell borders.
- **No generated red scale.** Selections and tints are mixes of `#B9C2C6`.
- **Fonts:** Space Grotesk (UI) and Space Mono (code), loaded from Google Fonts.
  For offline use, download the woff2 files into `style/`, add `@font-face`
  rules and drop the `@import` in `scripts/generate_css.py`.
- **Logo:** not shipped (brand guide: never recreate it). Download the official
  `Redis_Mark_*_RGB.svg` from <https://brand.redis.io/document/18>, save as
  `style/redis-mark.svg`, and uncomment the logo block in the generator.
- **Deviations from the web brand guide:** the 44px target applies to dialog
  buttons only (JupyterLab toolbars are dense by design); spacing is JupyterLab's
  own grid, not 8px.

## Provisional values — needs design review

- Dark palette uses the guide's *product extension* tokens, not official brand colours.
- Syntax-highlight hues (violet, teal, blue, green) are **not** from the brand
  guide, which defines none; they are chosen to pass 4.5:1 and live in one dict
  in the generator.
- Neutral tints (`bg2`, editor background, selections) are computed mixes.
- This theme has not been reviewed against `redis-product-ui`, which the brand
  guide says governs developer-tool UIs.

## Releasing

1. Bump `version` in `package.json` (the Python version is derived from it) and
   add an entry to `CHANGELOG.md`.
2. Commit, then tag and push: `git tag v0.1.1 && git push origin main v0.1.1`.
3. The `Release` workflow builds the sdist and wheel and publishes to PyPI via
   trusted publishing. One-time setup: on PyPI, add a trusted publisher for this
   repository with workflow `release.yml` and environment `pypi`.

Check a build locally first with `python -m build && twine check dist/*`.
