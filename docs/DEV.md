# Run the PLUMB Geometry webserver locally

All commands are run from the top `plumb/` folder, because the app uses paths like `apps/structures/static/` and `apps/structures/data/` (set once in `apps/structures/shared/config.py`), and Streamlit reads the theme from `.streamlit/` in the folder you run from.

## 1. Create a fresh environment

Use Python 3.12. Biopython 1.81 is built from source on 3.12, so the Xcode command line tools (or another C compiler) must be installed.

```bash
conda create -n plumb python=3.12 -y
conda activate plumb
```

## 2. Install

```bash
pip install -e ".[dev]"
pip check
```

This installs the PLUMB library from `src/plumb/` in editable mode, so code changes show up without reinstalling, together with the app's packages and pytest (the `dev` extra in `pyproject.toml`, which includes the `app` extra). All dependencies are listed in `pyproject.toml`: the Dockerfile installs `.[app]`, and `requirements.txt` is the single line `.[app]` for Streamlit Cloud. `pip check` should report no broken requirements.

## 3. Check the library is the local one

```bash
python -c "import plumb.geom; print(plumb.geom.__file__)"
```

The path must be inside `plumb/src/plumb/geom/`, never a `maptial` folder.

## 4. Run the app

```bash
python -m streamlit run apps/structures/app.py
```

It opens at http://localhost:8501.

## 5. Run the tests

```bash
python -m pytest tests
```

## 6. Preview the documentation

```bash
pip install "mkdocs<2" "mkdocs-material<10"
mkdocs serve
```

It opens at http://127.0.0.1:8000 and reloads as you edit `docs/`. On GitHub, the site is rebuilt and published automatically when `docs/` or `mkdocs.yml` changes on `main`.

## 7. Run the app in Docker

This runs the app in a clean container, the same way a server would, so it catches anything your own environment hides. Start Docker Desktop first, then from the `plumb` folder:

```bash
docker build -t plumb .
docker run --rm -p 8502:8501 plumb
```

It opens at http://localhost:8502. Stop it with Ctrl+C.

Docker uses 8502 so it can run alongside a local `streamlit run` on 8501. In `-p 8502:8501`, the first number is the port on your Mac and the second is the port inside the container: change only the first.

- The first build takes a few minutes: on Apple Silicon, Biopython 1.81 is compiled from source.
- Rebuild after any code change; the image holds a copy of the code, not a link to it.
- Downloaded structures and uploads live only inside the container and are gone when it stops.
- `.dockerignore` keeps docs, examples, tests, old pages and locally downloaded structures out of the image.
- The app listens on `PORT` if the host sets it (Render does), otherwise on 8501.

### Published image

The `Docker image` workflow builds the image on GitHub and pushes it to `ghcr.io/rae-gh/plumb` on every push to `main` (tag `latest`), on version tags such as `v0.1.0` (tag `0.1.0`), and on request from the Actions tab. Every image is also tagged with its short commit id. To run the published image locally:

```bash
docker run --rm -p 8502:8501 ghcr.io/rae-gh/plumb:latest
```

## Troubleshooting

- `ModuleNotFoundError: No module named 'plumb'`: the environment is not activated, or the install step was skipped. Run `conda activate plumb` and step 2 again.
- `ModuleNotFoundError: No module named 'maptial'`: a file still imports the old library name; change it to `plumb`.
- `requires a different Python`: the environment is not Python 3.12. Create it again as in step 1.
- Biopython fails to build: install the Xcode command line tools with `xcode-select --install` and run step 2 again.
- `Cannot connect to the Docker daemon`: Docker Desktop is not running. Start it and try again.
- `port is already allocated`: something else is using 8502. Stop it, or pick another free port on the left, e.g. `-p 8503:8501`, and open http://localhost:8503.
