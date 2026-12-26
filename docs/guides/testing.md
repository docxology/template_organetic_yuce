# Testing

Tests live in `tests/test_refund.py` and use the standard-library `unittest`
runner against the actual `organetic-yuce==0.3.3` binary (no mocks):

```bash
uv run --offline --frozen coverage run -m unittest discover -s tests -v
uv run --offline --frozen coverage report
```

The suite has 13 real-kernel integration and negative-control checks,
including:

- report bytes and tracked sentence locations match `evidence/refunds/report.md`;
- exact grounded/withdrawn/version-replaced states for the withdrawal,
  hours-added, and shortened-policy scenarios;
- fresh claim/quote IDs on recheck while historical losses stay in `fallen`;
- pinned receipts reject a valid-but-truncated journal prefix;
- the real kernel rejects an invented quote (`QUOTE_NOT_FOUND_IN_BYTES`);
- ambiguous or missing manuscript lines, mislinked claims, omitted active
  sentences, incomplete queries, wrong lost-passage offsets, `YUCE_BIN`
  overrides, and CRLF line endings all fail fast.

Coverage settings live in `pyproject.toml` (`source = ["src", "scripts"]`,
branch coverage, `fail_under = 90`). CI in `.github/workflows/ci.yml` runs
`uv sync --frozen`, the offline example, the unit test suite, version
consistency, and manuscript validate/render/check with SHA-pinned actions.
