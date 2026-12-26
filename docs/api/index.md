# API index — template_organetic_yuce

The example is split across flat modules under `src/` and the runner
`scripts/refund.py`. All journal operations call the real
`organetic-yuce==0.3.3` binary resolved by `yuce.binary_path()`;
`YUCE_BIN` overrides are rejected.

## `src/journal.py`

| Symbol | Signature | Contract |
| --- | --- | --- |
| `save` | `save(path, value)` | Write deterministic UTF-8 JSON (`indent=2`, sorted keys, trailing newline, LF). |
| `Journal` | `Journal(folder: Path)` | Bind to a folder and resolve the bundled binary; raises if `YUCE_BIN` is set, the binary is missing, or `yuce.__version__ != "0.3.3"`. |
| `Journal.call` | `call(*args)` | Run a `yuce` subcommand with `--wal run.wal` in the folder (30 s timeout); raise `RuntimeError` on nonzero exit; return parsed JSON. |
| `Journal.stream` | `stream(step, *args)` | Run `audit-stream <step> --actor agent …`. |
| `Journal.put` | `put(path, doc_id="refund-policy.md")` | Reject CRLF bytes, then `audit-stream put` the file under `doc_id`. |
| `Journal.submit` | `submit(name, records)` | Write `lines-<name>.json`, submit under task `main`, require `COMMITTED` with all records accepted; return local-id → accepted-id map. |
| `Journal.read` | `read(query, *options)` | Run `audit-read <query>`; raise if the response is `truncated`. |
| `Journal.verify` | `verify(expected)` | Write `expected.json` and run `audit-verify --expect expected.json --at-end`; require `VERIFIED` and `expected.at_end`; save `verification.json`. |

## `src/refunds.py`

| Symbol | Signature | Contract |
| --- | --- | --- |
| `ROOT`, `SOURCES`, `MANUSCRIPT`, `CASES` | constants | Repository root, `sources/`, `manuscript/refunds.md`, and the three scenarios `("withdrawal", "hours", "shortened")`. |
| `locate` | `locate(bindings, manuscript)` | Require each sentence to occur on exactly one manuscript line; set `item["line"]` (1-based) and return `bindings`. |
| `record` | `record(journal, bindings, version, path)` | Byte-search each quote in `path`; reject ambiguous matches; submit observe/claim pairs under task `main`; return refs with source, offset, local IDs, claim ID, and quote ID. |
| `snapshot` | `snapshot(journal, refs, stage)` | Cross-check latest bindings against `audit-read record`, `active-claims`, and `fallen`; reject mislinked claims, omitted active sentences, or wrong lost-passage offsets; return stage rows with `cause` and `grounded`. |
| `scenario` | `scenario(folder, case, bindings)` | Start a fresh journal and run the original, withdrawal/replacement, and optional recheck steps; return `(steps, refs)`. |
| `bindings` | `bindings()` | Load `evidence/bindings.json`. |

## `src/report.py`

| Symbol | Signature | Contract |
| --- | --- | --- |
| `render` | `render(bindings, traces)` | Render the Markdown review queue: per-source-change state table, sentences to check with manuscript line links and original evidence, and reading notes. Output matches `evidence/refunds/report.md` byte for byte. |

## `scripts/refund.py`

| Symbol | Signature | Contract |
| --- | --- | --- |
| `main` | `main(output=ROOT / "output")` | Create a fresh `output/refund-*` directory, run all three scenarios, verify each journal against `evidence/receipts.json`, write `report.md`, print the report and verified count, return the run directory. Entry point: `uv run --offline --frozen python -m scripts.refund`. |
