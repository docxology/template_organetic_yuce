# Versioning and releases

`template_organetic_yuce` uses calendar versioning (`YYYY.MM.DD[.N]`). The version must agree
in:

1. `pyproject.toml` → `[project].version` (`2026.12.29`)
2. `CITATION.cff` → `version` (`2026.12.29`)
3. newest numbered `CHANGELOG.md` heading (`## [2026.12.29]`)

`scripts/check_versioning.py` verifies these locations and checks
`CHANGELOG.md` keeps an `Unreleased` section. The repository has no
`src/<package>/__init__.py`; `src/` is a flat package of modules
(`src/journal.py`, `src/refunds.py`, `src/report.py`) with no package
`__version__`.

The development version is `2026.12.29`. The template uses the MIT license and
the pinned YuCe dependency (`organetic-yuce==0.3.3`) remains Apache-2.0.

Before release:

1. Update the version in `pyproject.toml`, `CITATION.cff`, and
   `docs/manuscript/config.yaml` (`paper.version`).
2. Replace the planned marker with the actual release date, set
   `date-released` in `CITATION.cff` and add
   `docs/releases/v<version>.md` with validation evidence.
3. Run the commands in [../verification.md](../verification.md). Never refresh
   pinned receipts to make a check pass.
4. Tag and publish only with maintainer authorization. Never move or delete
   tags, receipts, or minted identifiers.
