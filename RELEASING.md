# Releasing to PyPI

The SDK is published to PyPI as [`froala-editor-python-sdk`](https://pypi.org/project/froala-editor-python-sdk/).
Install it with `pip install froala-editor-python-sdk` and import it as `froala_editor`.

## Before a release

- The version lives in two places, `bower.json` and `pyproject.toml`, and they must match.
  The Sync Version workflow updates both when it opens the release PR.
- PyPI never accepts the same version twice, even after a file is deleted. Check the version
  before uploading.

## Build and check locally

From the repo root, with Python 3.10 or later:

```bash
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

`python -m build` writes a source archive and a wheel to `dist/`. Delete `dist/` before
building again so an old file isn't uploaded with the new one.

## Try it on TestPyPI first

```bash
python -m twine upload --repository testpypi dist/*
python -m pip install --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple/ froala-editor-python-sdk
```

The extra index is there because Wand, the SDK's one dependency, isn't on TestPyPI.

## Upload to PyPI

```bash
python -m twine upload dist/*
```

twine asks for credentials. Use `__token__` as the username and a PyPI API token as the
password, or set them in `~/.pypirc`. Never commit a token or a `.pypirc`.

## Which version, and from which branch

The first PyPI release is the version on `master` after the release branch merges (6.0.0 for
the current RC). Sync Version sets that version in both `bower.json` and `pyproject.toml` when
it opens the release PR against `master`, so nothing needs bumping by hand before the upload.

A workflow that's only started by hand shows up in the Actions tab once it's on the default
branch, so the upload is run from `master`, after the release is merged and the GitHub release
is created. Merging a release PR doesn't publish to PyPI by itself.

## From GitHub Actions

The **Publish to PyPI** workflow builds and checks the package and runs the tests on Python
3.10, 3.12 and 3.15 on every pull request that touches it. To upload, run it by hand from the
Actions tab on `master` and pick `testpypi` or `pypi`. The upload job refuses to run from any
other branch.

It uploads with [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/), so there's
no API token stored in the repository. Set up once by a maintainer:

- On PyPI and on TestPyPI, add a trusted publisher for `froala/wysiwyg-editor-python-sdk`, workflow
  `publish-pypi.yml`, with the environment `pypi` (on PyPI) or `testpypi` (on TestPyPI). Before the
  first upload the project doesn't exist yet, so add it as a "pending" publisher.
- In the repository settings, create the environments `pypi` and `testpypi`, each with required
  reviewers and limited to the `master` branch, so every upload waits for an approval.
