# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper metadata (`paper.title`,
  `template_organetic_yuce: Evidence-Grounded Refund Review Example`,
  `paper.version` `2026.12.29`, authors, publication) and ordered `files`
- `references.bib` — bibliography (YuCe, this template, docxology/template,
  software citation principles)
- `refunds.md` — the two-sentence refund manuscript with tracked sentence
  locations
- `figures/` — figure registry note

## Equivalence with top-level `manuscript/`

`docs/manuscript/refunds.md` is a byte-identical copy of
`manuscript/refunds.md`. The top-level path is referenced by
`src/refunds.py`, `tests/test_refund.py`, and the generated
`evidence/refunds/report.md` links, so it remains in place. The equivalence
is recorded in `docs/manuscript/config.yaml`, `docs/manuscript/README.md`,
and `compliance_profile.yaml`. Keep both files identical when editing.

## Offline validate, render, and check

```bash
uv run --offline --frozen python scripts/render_manuscript.py --root . --formats md,html --output-dir output/manuscript
uv run --offline --frozen python scripts/render_manuscript.py --root . --check
```

Validation checks that `refunds.md` exists, is non-empty, and contains no
unresolved placeholders (`{{token}}` or `<<TOKEN>>`). Rendering writes
`_combined_manuscript.md`, `manuscript.html`, and a deterministic
`render_manifest.json` under `output/manuscript/` (ignored by Git; never
hand-edited).
