# Deploy PLUMB

PLUMB and FATHOM each run from their own Docker image, built from `apps/structures/Dockerfile` and `apps/density/Dockerfile`. Both are built from the `plumb` folder, so each image holds the library and its own app. The same images are used locally, on Render and, later, on the Birkbeck server.

## Where it runs

| Host | Status | Notes |
|---|---|---|
| Streamlit Community Cloud | Temporary link: plumb-bio.streamlit.app | Slow (small shared CPU and memory, sleeps when idle), data folder wiped on restart. Builds from `requirements.txt`, not the Docker image. |
| Render | Current: plumb-3wcb.onrender.com | Builds from `apps/structures/Dockerfile` and redeploys on every push to `main`. |
| Birkbeck, ShinyProxy | Target for the NAR paper | One container per user, so even the disk is private to that user and gone when they leave. |
| Azure | Fallback | A container behind our own domain. |

## The published image

Not needed for Render, which builds its own. It is for hosts that pull a ready-made image, such as ShinyProxy, and for fixed versions to roll back to or cite.

The `Docker image` workflow (`.github/workflows/docker.yml`) builds both images on GitHub and pushes them to `ghcr.io/rae-gh/plumb` and `ghcr.io/rae-gh/fathom`. No secrets are needed: it uses GitHub's built-in token.

| Trigger | Image tags |
|---|---|
| Push to `main` (not docs-only changes) | `latest` and the short commit id |
| Push a version tag, e.g. `v0.1.0` | `0.1.0` and the short commit id |
| Run by hand from the Actions tab | as for the branch it runs on |

To release a version, bump it in `pyproject.toml` and `src/plumb/__init__.py`, commit, then:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The image is built for `linux/amd64`, which is what Render and most servers run. On an Apple Silicon Mac it still runs under Docker Desktop, more slowly.

The first time the workflow runs, each package appears under Packages on the GitHub repo, private. Make it public (Package settings, Change visibility) so hosts can pull it without a token, or give each host a GitHub token with `read:packages`.

## Render

Live at https://plumb-3wcb.onrender.com.

Dashboard: [service settings](https://dashboard.render.com/web/srv-dcaooh97lnhs73ca350g/settings). The Render account is Rachel's, signed in with her ICR GitHub login.

Render builds the image itself from the GitHub repo, using `apps/structures/Dockerfile` (service Settings, Build & Deploy: Language Docker, Dockerfile Path `./apps/structures/Dockerfile`, Docker Build Context Directory `.`), and redeploys on every push to `main`. It does not use the image from the workflow above.

### Settings

- Repository: `rae-gh/plumb`, branch `main`.
- Language: Docker. Dockerfile Path: `./apps/structures/Dockerfile`. Docker Build Context Directory: `.` (the repo root).
- FATHOM, if deployed on Render: a second web service with Dockerfile Path `./apps/density/Dockerfile` and the same context.
- Health check path: `/_stcore/health`.
- No start command or port setting: the Dockerfile's `CMD` starts the app, and it listens on the `PORT` Render sets.

### Updating

Push to `main`; Render rebuilds and redeploys. Watch progress under Events. To roll back, redeploy an earlier deploy from Events.

### Things to know

- **Free plan:** sleeps after about 15 minutes idle (the first visit then takes a minute to wake) and has 512 MB of memory, enough for a few structures but tight for large sets. A paid plan removes both limits.
- **Keep awake:** the `Keep awake` workflow (`.github/workflows/keep-awake.yml`) requests `/_stcore/health` every 10 minutes so the free plan does not sleep. GitHub can delay scheduled runs, so the app is mostly, not always, awake. Scheduled workflows run only from `main`, and GitHub turns them off after 60 days without activity in the repo (turn back on from the Actions tab). The run never fails, even if the app is down: check the log for the status code. Delete the workflow on a paid plan or at Birkbeck.
- **Storage:** downloaded structures and uploads live only inside the running container and are gone on every redeploy or restart. This matches the privacy statement on the Help page.
- **Privacy:** all users share one container. Uploads are safe because they are held in each user's session in memory, never on disk. Do not add anything that writes user data to disk while PLUMB runs on a shared host.

## The Python library on PyPI

The `PyPI release` workflow (`.github/workflows/pypi.yml`) builds plumb-bio and publishes it:

| Trigger | Publishes to |
|---|---|
| Push a version tag, e.g. `v0.1.0` | PyPI, https://pypi.org/p/plumb-bio |
| Run by hand from the Actions tab | TestPyPI, https://test.pypi.org/p/plumb-bio, to try a release first |

It checks that the tag matches the version in `pyproject.toml`, and stops if not. It uses PyPI trusted publishing, so no token is stored in GitHub.

### Set up once

1. On PyPI (signed in), Your account, Publishing, add a pending publisher: project `plumb-bio`, owner `rae-gh`, repository `plumb`, workflow `pypi.yml`, environment `pypi`.
2. Do the same on TestPyPI (a separate account), with environment `testpypi`.
3. On GitHub, repo Settings, Environments: create `pypi` and `testpypi`. Optionally require your approval on `pypi`, so nothing publishes without a click.

### Release a version

1. Bump the version in `pyproject.toml` and `src/plumb/__init__.py`, commit and push.
2. Optionally run the workflow by hand and check the TestPyPI page and `pip install -i https://test.pypi.org/simple/ plumb-bio`.
3. Tag and push the tag:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The same tag also builds a versioned Docker image. A version can be published to PyPI only once: to fix a release, bump the version.

## Birkbeck with ShinyProxy

ShinyProxy starts a fresh container from the image for each user and removes it when they leave. To do:

- Agree the server and domain with Birkbeck IT.
- Add a ShinyProxy spec for `ghcr.io/rae-gh/plumb:<version>` on port 8501.
- Check how Streamlit runs under ShinyProxy's path (it may need `--server.baseUrlPath`), and test websockets through the proxy.
- Update the Help page privacy line about server logs to say exactly what Birkbeck keeps.

## Checks after any deploy

- Home opens, and the header, sidebar and theme look right.
- Structure Choice: a gene search (BRCA1, 9606), a PDB search (X-ray, 0.8 Å) and an upload all add to the sidebar list.
- Correlation calculates and plots for the chosen structures.
- The Help and Citations pages open.

If the browser shows `Failed to fetch dynamically imported module`, it is holding JavaScript from an older deployment: hard-refresh with Cmd+Shift+R.
