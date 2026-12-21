# CI/CD Setup Guide

This repository uses GitHub Actions for Continuous Integration, automated publishing to Test PyPI, and tag-driven releases to PyPI.

There are two workflows:
- `ci-publish.yml`: tests every PR and publishes each merge to `main` to Test PyPI
- `pypi-release.yml`: publishes to PyPI and creates the GitHub Release when a version tag is pushed (see [Releasing](#releasing))

## Workflow Overview

`ci-publish.yml` consists of two jobs:

### 1. Test Job
- **Triggers**: On pull requests to `main` and pushes to `main`
- **Matrix Strategy**: Tests against currently supported Python versions: 3.11, 3.12, 3.13, 3.14, and 3.15
- **Steps**:
  - Code checkout
  - Python setup with Poetry
  - Dependency caching for faster builds
  - Code linting with Ruff (checking and formatting)
  - Unit test execution (integration tests are excluded)
  - Package building verification

### 2. Publish Job
- **Triggers**: Only when code is pushed to `main` (i.e., after PR merge)
- **Dependencies**: Requires the test job to pass
- **Steps**:
  - Code checkout
  - Python setup with Poetry
  - Package building
  - Publishing to Test PyPI

## Required GitHub Configuration

### Trusted Publishing Setup
This repository uses PyPI's Trusted Publishing feature, which eliminates the need for API tokens. The publishing is authenticated using GitHub's OIDC tokens.

**No secrets configuration required!** The workflow uses trusted publishing with the following setup:
- Publisher: GitHub Actions
- Repository: `RvanMiller/robinhood-client` 
- Workflow: `ci-publish.yml` (Test PyPI) and `pypi-release.yml` (PyPI)
- Environment: Not specified

## How It Works

### For Pull Requests
- The workflow runs tests and linting on every PR
- Tests must pass before the PR can be merged
- No publishing occurs on PRs

### For Main Branch Pushes (After PR Merge)
- All tests run again to ensure main branch stability
- If tests pass, the package is automatically built and published to Test PyPI using trusted publishing
- No manual token management required - authentication happens automatically via GitHub OIDC
- Version bumping is handled by Poetry based on `pyproject.toml`

## Local Development

### Running Tests Locally
```bash
# Run unit tests only (same as CI)
poetry run pytest tests/unit/

# Run with verbose output
poetry run pytest tests/unit/ -v

# Run specific test file
poetry run pytest tests/unit/common/clients_tests.py
```

### Linting Locally
```bash
# Check for issues
poetry run ruff check .

# Auto-fix issues
poetry run ruff check . --fix

# Check formatting
poetry run ruff format --check .

# Apply formatting
poetry run ruff format .
```

### Building Package Locally
```bash
# Build wheel and source distribution
poetry build

# Check built package
ls dist/
```

## Releasing

Releases are cut by pushing a version tag. There is no need to create the release manually on GitHub.

1. Bump `version` in `pyproject.toml` (following [Semantic Versioning](https://semver.org)) as part of a PR, and merge it. The merge publishes that version to Test PyPI.
2. Tag the merged commit on `main` with the matching version, prefixed with `v`, and push the tag:
   ```bash
   git checkout main && git pull
   git tag v1.2.3
   git push origin v1.2.3
   ```
3. The tag push runs `pypi-release.yml`, which:
   - builds the package and publishes it to PyPI
   - creates a GitHub Release for the tag with auto-generated release notes

Notes:
- The tag must match the pattern `v*.*.*` to trigger the workflow, and should match the version in `pyproject.toml` (e.g. version `1.2.3` → tag `v1.2.3`).
- Release notes are generated from the pull requests merged since the previous tag. Commits pushed directly to `main` without a PR won't appear in them.
- The GitHub Release is created only after the PyPI publish succeeds. If publishing fails, fix the problem and re-run the workflow from the Actions tab.
- To edit the notes after the fact, edit the release on the GitHub Releases page.

## Test PyPI vs PyPI

| | Test PyPI | PyPI |
|---|---|---|
| Workflow | `ci-publish.yml` | `pypi-release.yml` |
| Trigger | Push to `main` (PR merge) | Push of a `v*.*.*` tag |
| Package URL | https://test.pypi.org/project/robinhood-client/ | https://pypi.org/project/robinhood-client/ |

Both use trusted publishing via GitHub OIDC, so no API tokens are needed.

## Troubleshooting

### Tests Failing
- Check the Actions tab in GitHub for detailed error messages
- Run tests locally to debug: `poetry run pytest tests/unit/ -v`

### Publishing Failing
- Verify that trusted publishing is correctly configured in your Test PyPI or PyPI account settings, for the matching workflow file
- Ensure the repository name, workflow name, and branch match your trusted publishing configuration
- Check that the version in `pyproject.toml` hasn't been published to PyPI before (Test PyPI skips versions that already exist, so merges without a version bump don't fail)
- Verify that the package name `robinhood-client` is available on Test PyPI
- If the PyPI publish succeeded but no GitHub Release was created, make sure `pypi-release.yml` has `contents: write` permissions
- Make sure the workflow has `id-token: write` permissions

### Linting Errors
- Run `poetry run ruff check . --fix` to auto-fix issues
- Run `poetry run ruff format .` to fix formatting
