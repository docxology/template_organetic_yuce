# Rechecking two sentences

Run `uv sync --frozen` once with network access. From the repository root,
`uv run --offline --frozen python -m scripts.refund` prints a Markdown report
and the location of the new run. Compare it with the [reviewed report](../evidence/refunds/report.md).

The source files use LF endings. They are part of the evidence. A fresh
checkout respects `.gitattributes`. When applying a patch that introduces
the attributes on Windows, use `git -c core.autocrlf=false apply` in a
clean LF checkout. Never regenerate receipts to hide a line-ending change.

## From a sentence to a record

[bindings.json](../evidence/bindings.json) assigns each sentence an editorial
ID, its exact text and one supporting quote. The example locates each sentence
on a unique line in [the manuscript](../manuscript/refunds.md). Moving the
sentence changes its line number, not its ID. An edit or a duplicate needs
human reconciliation. The example stops if the sentence cannot be uniquely located.

The policy keeps the document ID `refund-policy.md` across versions. Each
scenario has its own WAL. Explicit withdrawal in one run cannot influence the
two replacement runs. Each submission uses task `main`. For example:

| Editorial ID | Initial claim | Rechecked claim |
|---|---|---|
| `refund-window` | `c-refund-window-v1` | `c-refund-window-v2` if the quote is still present |
| `order-number` | `c-order-number-v1` | `c-order-number-v2` |

The corresponding observation IDs start with `q-`. The actual claim and
observation IDs come from the accepted batch in submission order. Each
`trace.json` records those IDs, local labels, source file, and zero-based
UTF-8 byte offset at each step. The script cross-checks each claim's basis
against `audit-read record`, `active-claims`, and `fallen`. A historical
loss stays visible in the journal even after a new claim earns support.

## What changes

- **Withdrawal.** A notice withdraws the exact refund line. Only the payment
  sentence loses support. The original text remains in the journal.
- **Hours added.** Replacing the document invalidates both old observations.
  Both quotes occur in the revision, so new observations can support both sentences.
- **Refund line removed.** Replacement again invalidates both observations.
  Only the order-number passage is available to recheck.

The recheck is a byte search over these small, curated fixtures. It rejects
ambiguous matches. A retained passage can change meaning in a new context.
A person still needs to review what a quote means. Losing support does not
prove a sentence false. This example makes no decision about issuing a refund.

## Reproduction and custody

Each run writes separate `withdrawal/`, `hours/` and `shortened/` folders.
Inspect `lines-*.json`, `run.wal`, `trace.json`, `receipt.json` and
`verification.json` in each. The example seals and closes each journal and
runs `audit-verify --expect expected.json --at-end` using an expected audit
root and WAL head from [the reviewed receipts](../evidence/receipts.json).
The command never refreshes these pins. Keep a trusted copy separately if
the writer can change the repository. Local matching is not a signature.
An intentional fixture change calls for a separate review of the inputs,
new receipts, and report. Do not copy real customer data into this example.

## Tests

```sh
uv run --offline --frozen coverage run -m unittest discover -s tests -v
uv run --offline --frozen coverage report
```

The threshold is 90% across `src/` and `scripts/`, with branches enabled.
Tests exercise the installed binary without mocks. One submits an invented
90-day policy. Another checks that dropping the last complete frame leaves
a replayable prefix that fails verification against the pinned final receipt.
