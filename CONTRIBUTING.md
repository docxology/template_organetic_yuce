# Contributing to template_organetic_yuce

1. Read [AGENTS.md](AGENTS.md), [docs/README.md](docs/README.md), and
   [docs/repository-standard.md](docs/repository-standard.md). Remember that
   every conclusion must rest on byte-exact quotes tracked through the YuCe
   journal; never hand-edit receipts or evidence to hide a source change.
2. Create a focused branch from `main`.
3. Keep `sources/`, `evidence/`, `manuscript/refunds.md` and its canonical
   copy `docs/manuscript/refunds.md`, `src/`, `scripts/`, tests, docs, and
   `CHANGELOG.md` in sync. Do not commit `output/`, `.yuce/`, `.yuce-env/`,
   `*.subjects.json`, or scratch journals.
4. Run the local checks in [docs/verification.md](docs/verification.md):

   ```bash
   uv run --offline --frozen python -m scripts.refund
   uv run --offline --frozen coverage run -m unittest discover -s tests -v
   uv run --offline --frozen coverage report
   uv run --offline --frozen python scripts/check_versioning.py
   uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
   uv run --offline --frozen python scripts/render_manuscript.py --root . --check
   ```

5. Open a pull request with problem, change, and validation evidence. Required
   CI checks must pass; do not bypass gates. Never force-push, move tags, or
   commit machine-local absolute paths or secrets.
