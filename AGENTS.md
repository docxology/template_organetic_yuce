# AGENTS.md — template_organetic_yuce

Starting template for evidence-grounded projects built on YuCe. Read `README.md` and `docs/refunds.md` first.

## Layout

- `sources/` — input documents; treated as evidence bytes (LF endings).
- `manuscript/refunds.md` — example manuscript with tracked sentence locations.
- `evidence/` — bindings, receipts, and generated report fixture.
- `src/` — refund cases, journal wrapper, report rendering.
- `scripts/refund.py` — offline reproduction entry point.
- `tests/` — real-kernel integration tests (no mocks).

## Rules

- Every conclusion must rest on byte-exact quotes tracked through the YuCe journal; never hand-edit receipts or evidence to hide a source change.
- Keep `organetic-yuce` pinned in `pyproject.toml` and `uv.lock`; prepare with `uv sync --frozen`.
- Do not copy real customer data into this example. Use the curated sources and fixtures.
- Run `uv run --offline --frozen python -m scripts.refund` and `uv run --offline --frozen python -m unittest discover -s tests -v` before proposing changes.
