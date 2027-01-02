# API reference — template_organetic_yuce

This repository is a small example template with four Python units under
`src/` and `scripts/` (no installed console entry point; run with
`python -m scripts.refund` from the project root). It wraps the published
`organetic-yuce==0.3.3` binary and never starts a server or model.

- [index.md](index.md) — module, class, function, and script reference.
- [../refunds.md](../refunds.md) — how the example works end to end.

Run `uv run --offline --frozen python -m unittest discover -s tests -p test_api.py` to check the signature tables against the refund runner and journal sources. Update the contract descriptions when evidence handling changes.
