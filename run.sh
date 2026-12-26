#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

uv run --offline --frozen python -m scripts.refund
uv run --offline --frozen coverage run -m unittest discover -s tests -v
uv run --offline --frozen coverage report
uv run --offline --frozen python scripts/check_versioning.py
uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --offline --frozen python scripts/render_manuscript.py --root . --check
