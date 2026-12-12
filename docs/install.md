# Install the library

PLUMB needs Python 3.8 to 3.13.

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

## Check it works

```bash
python -c "import plumb.geometry; print('PLUMB is installed')"
```
