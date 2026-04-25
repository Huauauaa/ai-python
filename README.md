# ai-python

Sample Python application managed with [uv](https://docs.astral.sh/uv/), plus Sphinx documentation deployed to GitHub Pages.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Run the app

```bash
uv sync
uv run python main.py
```

You should see `Hello, world!` in the terminal.

## Documentation (Sphinx)

Install dev dependencies and build HTML under `docs/_build/html`:

```bash
uv sync --group dev
uv run sphinx-build -b html docs docs/_build/html
```

Open `docs/_build/html/index.html` in your browser. The build includes API docs for `main` via autodoc.

## Published docs (GitHub Pages)

After you enable **Settings → Pages → Source: GitHub Actions** in this repository, pushes to `main` run `.github/workflows/deploy-pages.yml` and publish the Sphinx site.

For a project repository, the URL is typically:

`https://<github-username>.github.io/ai-python/`

Replace `<github-username>` with the repository owner name shown in GitHub.

## Project layout

| Path | Purpose |
|------|---------|
| `main.py` | Application entry |
| `docs/` | Sphinx source (`conf.py`, `.rst` files) |
| `pyproject.toml` | Project metadata and dependency groups |
