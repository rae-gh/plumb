# Run PLUMB locally

All commands are run from the top `plumb/` folder, because the app uses paths like `apps/structures/static/` and `apps/structures/data/` (set once in `apps/structures/shared/config.py`), and Streamlit reads the theme from `.streamlit/` in the folder you run from.

## 1. Create a fresh environment

Use Python 3.12. Biopython 1.81 is built from source on 3.12, so the Xcode command line tools (or another C compiler) must be installed.

```bash
conda create -n plumb python=3.12 -y
conda activate plumb
```

## 2. Install

```bash
pip install -r requirements.txt
pip check
```

`requirements.txt` installs the app's packages and, through the `.` line, the PLUMB library from `src/plumb/`. `pip check` should report no broken requirements.

## 3. Check the library is the local one

```bash
python -c "import plumb.geo; print(plumb.geo.__file__)"
```

The path must be inside `plumb/src/plumb/geo/` (or, for a non-editable install, the environment's `site-packages/plumb/geo/`), never a `maptial` folder.

For development, install the library in editable mode so code changes show up without reinstalling:

```bash
pip install -e .
```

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

## Troubleshooting

- `ModuleNotFoundError: No module named 'plumb'`: the environment is not activated, or the install step was skipped. Run `conda activate plumb` and step 2 again.
- `ModuleNotFoundError: No module named 'maptial'`: a file still imports the old library name; change it to `plumb`.
- `requires a different Python`: the environment is not Python 3.12. Create it again as in step 1.
- Biopython fails to build: install the Xcode command line tools with `xcode-select --install` and run step 2 again.
