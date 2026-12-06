# Install the library

PLUMB needs Python 3.8 to 3.12.

## From GitHub

```bash
pip install git+https://github.com/rae-gh/plumb
```

## From PyPI or Bioconda

Coming soon:

```bash
pip install plumb-bio
conda install -c bioconda plumb-bio
```

The package is called `plumb-bio`, but in Python it is imported as `plumb`.

## Settings

- **Data folder:** downloaded structures are kept in `~/.plumb/data`. Set the `PLUMB_DATA_DIR` environment variable to use another folder.
- **DSSP:** secondary structure in geometry tables is off. It needs the `mkdssp` program; switch it on with `PLUMB_USE_DSSP=1` or `plumb.USE_DSSP = True`.

## Electron density (optional)

The density modules (`plumb.dmap`, `plumb.ipol`, `plumb.gemi`) are included, but the extra they need is not installed by default:

```bash
pip install "plumb-bio[density]"
```

## Check it works

```bash
python -c "import plumb.geom; print('PLUMB is installed')"
```
