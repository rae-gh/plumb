# Run the PLUMB Geometry webserver locally

Commands are run from the top `plumb/` folder, except the app itself, which is run from `apps/structures/`: Streamlit reads the theme from `.streamlit/` in the folder you run from, and each app has its own (PLUMB plum, FATHOM blue).

## 1. Create a fresh environment

Use Python 3.13.

```bash
conda create -n plumb python=3.13 -y
conda activate plumb
```

## 2. Install

```bash
pip install -e ".[dev]"
pip check
```

This installs the PLUMB library from `src/plumb/` in editable mode, so code changes show up without reinstalling, together with the app's packages and pytest (the `dev` extra in `pyproject.toml`, which includes the `app` extra). All dependencies are listed in `pyproject.toml`: the Dockerfiles install `.[app]`, and `requirements.txt` is the single line `.[app]` for Streamlit Cloud. `pip check` should report no broken requirements.

## 3. Check the library is the local one

```bash
python -c "import plumb.geometry; print(plumb.geometry.__file__)"
```

The path must be inside `plumb/src/plumb/geometry/`, never a `maptial` folder.

## 4. Run the app

```bash
cd apps/structures
python -m streamlit run app.py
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

This runs an app in a clean container, the same way a server would, so it catches anything your own environment hides. Each app has its own Dockerfile in its folder, built from the `plumb` folder so the image can include the library. Start Docker Desktop first, then from the `plumb` folder:

```bash
docker build -f apps/structures/Dockerfile -t plumb .
docker run --rm -p 8502:8501 plumb
```

or for FATHOM:

```bash
docker build -f apps/density/Dockerfile -t fathom .
docker run --rm -p 8503:8501 fathom
```

PLUMB opens at http://localhost:8502 and FATHOM at http://localhost:8503. Stop either with Ctrl+C.

Docker uses 8502 so it can run alongside a local `streamlit run` on 8501. In `-p 8502:8501`, the first number is the port on your Mac and the second is the port inside the container: change only the first.

- Rebuild after any code change; the image holds a copy of the code, not a link to it.
- Each image holds the library and its own app only.
- Downloaded structures and uploads live only inside the container and are gone when it stops.
- `.dockerignore` keeps docs, examples, tests, old pages and locally downloaded structures out of the image.
- The app listens on `PORT` if the host sets it (Render does), otherwise on 8501.

### Published image

The `Docker image` workflow builds both images on GitHub and pushes them to `ghcr.io/rae-gh/plumb` and `ghcr.io/rae-gh/fathom` on every push to `main` (tag `latest`), on version tags such as `v0.1.0` (tag `0.1.0`), and on request from the Actions tab. Every image is also tagged with its short commit id. To run the published image locally:

```bash
docker run --rm -p 8502:8501 ghcr.io/rae-gh/plumb:latest
docker run --rm -p 8503:8501 ghcr.io/rae-gh/fathom:latest
```

## Troubleshooting

- `ModuleNotFoundError: No module named 'plumb'`: the environment is not activated, or the install step was skipped. Run `conda activate plumb` and step 2 again.
- `ModuleNotFoundError: No module named 'maptial'`: a file still imports the old library name; change it to `plumb`.
- `requires a different Python`: the environment is not Python 3.13. Create it again as in step 1.
- `Cannot connect to the Docker daemon`: Docker Desktop is not running. Start it and try again.
- `port is already allocated`: something else is using 8502. Stop it, or pick another free port on the left, e.g. `-p 8503:8501`, and open http://localhost:8503.
