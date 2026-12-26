# Getting started

`template_organetic_yuce` is a starting template for evidence-grounded
projects built on [YuCe](https://github.com/OrganeticSphere/yuce): every
conclusion rests on a byte-exact quote tracked in a hash-chained journal.

## Setup

Use Python 3.10+ with `uv` on a platform with the bundled YuCe executable
(Windows x86-64, Linux x86-64 glibc 2.35+, macOS Intel/Apple silicon). Pin
`organetic-yuce==0.3.3` and prepare the environment once with network access:

```bash
uv sync --frozen
```

Leave `YUCE_BIN` unset so the example uses the binary from the locked wheel.

## Reproduce the example offline

```bash
uv run --offline --frozen python -m scripts.refund
```

This prints the Markdown review report and creates a fresh `output/refund-*`
directory containing journals, receipts, traces, and `report.md`. Each journal
must match its pinned receipt in `evidence/receipts.json`.

## Local checks

```bash
uv run --offline --frozen coverage run -m unittest discover -s tests -v
uv run --offline --frozen coverage report
uv run --offline --frozen python scripts/check_versioning.py
uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --offline --frozen python scripts/render_manuscript.py --root . --check
```

See [../refunds.md](../refunds.md) for how the example works and
[../verification.md](../verification.md) for what each check proves.
