# Manuscript — template_organetic_yuce

Sources for the evidence-grounded refund review example manuscript:

- `config.yaml` — paper metadata (`paper.title`, `paper.version` `2026.12.29`,
  authors, publication) and the ordered `files` list (`refunds.md`)
- `references.bib` — bibliography
- `refunds.md` — the two-sentence refund manuscript rendered with tracked
  sentence locations
- `figures/` — figure registry note (no figure assets in this example)

## Equivalence with top-level `manuscript/`

`docs/manuscript/refunds.md` is a byte-identical copy of
[`../../manuscript/refunds.md`](../../manuscript/refunds.md). The top-level
path is referenced by `src/refunds.py` (`MANUSCRIPT = "manuscript/refunds.md"`),
`tests/test_refund.py`, and the generated
[`../../evidence/refunds/report.md`](../../evidence/refunds/report.md) links, so
it remains in place. This equivalence is also declared in
`compliance_profile.yaml` (`manuscript.equivalence`). Keep both copies in sync
when editing the example.

## Validate, render, and check

```bash
uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --offline --frozen python scripts/render_manuscript.py --root . --check
```

`--check` verifies that the configuration, bibliography, and manuscript
sections still match the inputs recorded by the render.

Rendered output belongs under `output/manuscript/` (ignored by Git) and is
never hand-edited.
