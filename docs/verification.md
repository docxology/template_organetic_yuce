# Verification — template_organetic_yuce

Run these checks from a clean checkout at the project root. The package
supports Python 3.10, but the full verification sequence uses Python 3.11 or
newer because the version checker imports `tomllib`.

Prepare the locked verification environment once with network access using
`uv sync --frozen --python 3.11`. This also installs the `dev` group with
`coverage` and `pyyaml`.

```bash
# 1. Reproduce the example offline; prints the report and writes output/refund-*
uv run --offline --frozen python -m scripts.refund

# 2. Real-kernel test suite with the repository coverage gate (≥90% on src/ and scripts/)
uv run --offline --frozen coverage run -m unittest discover -s tests -v
uv run --offline --frozen coverage report

# 3. Version consistency (pyproject, CITATION.cff, CHANGELOG.md)
uv run --offline --frozen python scripts/check_versioning.py

# 4. Manuscript validation, offline render, and manifest check
uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --offline --frozen python scripts/render_manuscript.py --root . --check
```

`run.sh` runs the same sequence.

| Surface | Verified by | Expected result |
| --- | --- | --- |
| Example reproduction | `python -m scripts.refund` | all three journals verify against pinned receipts; report written under `output/refund-*/report.md` and matches `evidence/refunds/report.md` |
| Tests | `coverage run -m unittest discover -s tests -v` | 13 tests pass against the actual `organetic-yuce==0.3.3` binary; branch coverage ≥ 90% |
| Versioning | `scripts/check_versioning.py` | `2026.12.29` consistent in `pyproject.toml`, `CITATION.cff`, and `CHANGELOG.md` |
| Manuscript sources | `scripts/render_manuscript.py` validation | `docs/manuscript/refunds.md` exists, is non-empty, and has no unresolved placeholders; byte-identical to `manuscript/refunds.md` |
| Manuscript render | render then `--check` | deterministic manifest in `output/manuscript/`; sources and outputs match digests |
| Compliance | `check_compliance.py --root .` from `template_docxology_public` | all required checks pass |

Pinned receipts (`evidence/receipts.json`) and the reviewed report
(`evidence/refunds/report.md`) are never refreshed to pass checks; an
intentional fixture change requires review and new receipts.
