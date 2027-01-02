# template_organetic_yuce

**A starting template for evidence-grounded projects built on
[YuCe](https://github.com/OrganeticSphere/yuce)** — the deterministic evidence
control kernel for AI agent teams. Every conclusion rests on a byte-exact
quote; when a source is withdrawn, the kernel names the conclusions that lost
their support, from the record rather than from a model.

### Which sentence needs another look?

The [refund manuscript](manuscript/refunds.md) promises a payment window
and asks for an order number. Withdraw the payment terms and only the first
sentence needs review. Replace the policy with one that adds opening hours
and both sentences need checking until their evidence is recorded again.

[Read the generated report](evidence/refunds/report.md) or reproduce it with
Python 3.14+ and [uv](https://docs.astral.sh/uv/). Run these commands from
the project root. Prepare the locked dependencies once with network access:

```sh
uv sync --frozen
```

Then run the example offline with one command:

```sh
uv run --offline --frozen python -m scripts.refund
```

This prints the report and creates a fresh directory under `output/`.
Each of the three journals must match its committed final receipt before the
report is printed. No API key, model, or background server is required.
See [how the example works](docs/refunds.md) for the checks, coverage
command, and the difference between a missing passage and a revised source.

## When to use this template

Use this template when every statement in your deliverable should trace to a
source — a literature review, evidence report, audit, or research note — and
when those sources can be corrected, replaced, or withdrawn while the work is
under way. It fits a single agent on a folder as well as a team of readers on a
shared audit server.

Do not use it for free writing, or for projects with no source files: the
kernel has nothing to bind claims to. For search-and-synthesis pipelines
without the evidence kernel, see
[`template_search_project`](https://github.com/docxology/template_search_project);
for frozen analysis plans and deviation ledgers, see
[`template_registered_report`](https://github.com/docxology/template_registered_report).

## What YuCe does

Models write fluently from documents that later turn out to be wrong, outdated,
or withdrawn. The prose stays; nobody knows which sentences stood on the part
that changed. YuCe puts a deterministic record around that work.

| Property | What it means for your project |
| --- | --- |
| **Exact quotes** | An `observe` is accepted only when the quote's bytes occur in the source document the agent was leased. |
| **Grounds** | A `claim` names the quotes it rests on; it can also rest on other claims. New journals in 0.3.3 default to `r2r-audit-rules/5`. All named grounds are required by default. With two or more alternatives, `basis_rule: "any"` allows a surviving ground to keep the claim standing. |
| **Withdrawal with cascade** | Withdraw a quote or a passage of text: every claim resting on it loses its support at once, while independently grounded claims stay standing. History is not rewritten. |
| **Hash-chained journal** | Every accepted step is a frame in an append-only journal, written and synced before state changes. Reopening replays the journal to the same roots. |
| **No model in the kernel** | Rust, Apache-2.0. Agents of any model connect over MCP, the `yuce` CLI, or the thin Python client (`import yuce`). |

The kernel adds the record, not the score. It checks bytes and registered
grounds, not meaning: a quote that exists is not proof that a claim follows
from it. See [Limits to carry into your project](#limits-to-carry-into-your-project).

## Quick start

To start a project, fork or copy this repository, put your UTF-8 sources under
`sources/`, and follow these steps.

### 1. Use the prepared environment

The example pins `organetic-yuce==0.3.3` in `pyproject.toml`. For the
manual commands below, activate the environment created by `uv sync --frozen`
(`source .venv/bin/activate` in Bash or `.venv\Scripts\Activate.ps1` in
PowerShell). Check that `yuce --version` reports `yuce 0.3.3`.

Use a platform with a bundled executable: Windows x86-64, Linux x86-64
(glibc 2.35+), or macOS on Intel or Apple silicon. The client-only wheel
does not include the executable required here. Leave `YUCE_BIN` unset so the
example uses the binary from the locked package.

### 2. Pick how agents connect

| Mode | Start it with | Journal location |
| --- | --- | --- |
| **One agent, one folder** (MCP client) | `yuce mcp --docs ./sources --ask "..."` | `sources/.yuce/run.wal` |
| **Step by step, no server** | `yuce audit-stream ...` | the `--wal` path you give |
| **Shared team server** | `yuce audit-serve ...` plus `yuce mcp-bridge` or `yuce.Client` | the `--wal` path you give |

For the one-agent MCP route, add an entry to your client's `.mcp.json` (or
equivalent) and let the client start the server:

```json
{
  "mcpServers": {
    "yuce": {
      "command": "yuce",
      "args": ["mcp", "--docs", "./sources", "--ask", "What do these documents say about refunds?"]
    }
  }
}
```

The first start reads the folder and records the question; every later start on
the same folder resumes that run and question. Delete `sources/.yuce/run.wal`
(or pass a new `--wal`) to start over. Without `--subjects`, the server writes
`agent` and `owner` tokens to `sources/.yuce/run.wal.subjects.json`: keep that
file to yourself.

### 3. Worked example: quote, claim, withdrawal, verification

For a manual walkthrough, use an **empty scratch directory** after activating
the environment. The following Bash commands write their own fixture files.
The offline command above already runs this case and both replacements.

```bash
mkdir -p sources evidence
cat > sources/refund-policy.md <<'EOF'
Refunds are paid within 14 days.
The customer gives the order number.
EOF

yuce audit-stream start --wal evidence/run.wal --run-id demo --actor agent
yuce audit-stream put --wal evidence/run.wal --actor agent \
  --doc-id refund-policy.md --file sources/refund-policy.md
```

Record two quotes and two claims that rest on them in `evidence/lines-1.json`
(a quote must match the source byte for byte, including its punctuation):

```json
[
  {"kind": "observe", "local_id": "q1", "doc_id": "refund-policy.md", "exact_quote": "Refunds are paid within 14 days."},
  {"kind": "observe", "local_id": "q2", "doc_id": "refund-policy.md", "exact_quote": "The customer gives the order number."},
  {"kind": "claim", "local_id": "c1", "text": "A refund is paid within 14 days.", "subject": "refund window", "object": "14 days", "stance": "reported", "based_on": ["q1"]},
  {"kind": "claim", "local_id": "c2", "text": "An order number is required.", "subject": "order number", "object": "required", "stance": "reported", "based_on": ["q2"]}
]
```

```bash
yuce audit-stream submit --wal evidence/run.wal --actor agent --task main --lines evidence/lines-1.json
yuce audit-read active-claims --wal evidence/run.wal
```

Both claims stand. Now withdraw the first line of the policy and ask what fell:

```bash
printf 'Correction notice: the 14-day refund line is withdrawn.\n' > sources/notice.md
yuce audit-stream put --wal evidence/run.wal --actor agent --doc-id notice.md --file sources/notice.md
printf 'Refunds are paid within 14 days.' > evidence/withdraw-1.txt
yuce audit-stream withdraw --wal evidence/run.wal --actor agent --doc-id refund-policy.md \
  --file evidence/withdraw-1.txt --reason-source-id notice.md
yuce audit-read fallen --wal evidence/run.wal
```

`c1` falls with its quote; `c2` keeps its ground and still stands. A withdrawal
is not an erasure — the journal keeps the withdrawn text, and the report says
so. Seal, close, and check the journal offline:

```bash
yuce audit-stream seal --wal evidence/run.wal --actor agent
yuce audit-stream close --wal evidence/run.wal --actor agent
yuce audit-verify --wal evidence/run.wal
```

`audit-verify` prints `"status":"VERIFIED"` and exits 0. Without `--checkpoint`
or `--expect receipt.json` it also prints `"external_checkpoint":false`: a
journal cut back to an earlier frame boundary would verify like the whole one.
Keep a receipt or signed checkpoint where the journal's writer cannot rewrite
it (for example a protected git commit or a CI artifact) — see
[Custody notes](#custody-notes).

### 4. Shared team server (optional)

Write questions and per-agent tokens (at least 16 bytes each), then start the
server. `--profile solo` runs one reading agent without a graph builder; leave
it off for the measured three-or-more-reader profile.

```bash
cat > evidence/questions.json <<'EOF'
[{"id": "q1", "text": "What do these documents say about refunds?", "about": ["refund"]}]
EOF
cat > evidence/agents.subjects.json <<'EOF'
{"subjects": [
  {"id": "reader-1", "role": "swarm", "token": "replace-with-a-secret-1"},
  {"id": "owner",    "role": "owner", "token": "replace-with-a-secret-2"}
]}
EOF
yuce audit-serve --profile solo --docs ./sources --questions evidence/questions.json \
  --run-id demo --wal evidence/team.wal --subjects evidence/agents.subjects.json \
  --listen 127.0.0.1:8787
```

The installed package includes the Python client. This sketch shows how to join:

```python
import yuce

with yuce.Client("127.0.0.1:8787", token="replace-with-a-secret-1") as agent:
    task = agent.acquire(max_wait_ms=10_000)
    if task["status"] == "DIRECTIVE":
        p = task["local_id_prefix"]
        reply = agent.submit(task["task_id"], [
            yuce.observe(p + "o1", "refund-policy.md", "Refunds are paid within 14 days.", terms=["refund"]),
            yuce.claim(p + "c1", "A refund is paid within 14 days.", "refund window", [p + "o1"]),
        ])
        print(reply["status"])
```

An MCP client joins the same server as one agent through `yuce mcp-bridge`
(the token goes in `SBGK_MCP_TOKEN`, never in the prompt). The owner holds the
withdrawal and closing tools. The server is plain TCP with no TLS: keep it on
`127.0.0.1` or inside a network you trust.

## Project layout

| Path | Purpose |
|---|---|
| `manuscript/` | Two sentences for an author to review |
| `sources/` | Immutable versions of the policy and a separate withdrawal notice |
| `evidence/` | Sentence bindings, pinned receipts, and the expected report |
| `scripts/` | Command to run and verify all scenarios |
| `src/` | Journal adapter, evidence mapping, and report rendering |
| `tests/` | Real kernel checks and negative controls |
| `output/` | Generated journals, batches, traces, and reports, ignored by Git |

## Custody notes

- **The journal keeps the full text of every source it takes.** Do not add
  confidential sources to a journal you plan to publish; whoever checks it gets
  that text.
- **Sources are UTF-8 text.** Convert PDF, Word, or HTML to text first, and say
  so in your report: quotes are checked against the converted text.
- **Keep source copies immutable.** Copy each source under `sources/` and do not
  edit it; add a new version under a new file name and `put` it under the same
  `--doc-id` (every quote from the old version then stops counting). Withdrawing
  a whole file needs the exact file you added.
- **A withdrawal cannot be undone.** Try it on a copy first
  (`cp evidence/run.wal evidence/try.wal`, run the same command with
  `--wal evidence/try.wal`, and compare the reports) before running it on the
  real journal.
- **Keep these out of git:** `.yuce-env/` (the local environment),
  `.yuce/` (the default MCP journal and tokens), `*.subjects.json` (agent
  tokens), and private scratch journals (for example `evidence/try.wal` or a
  `*.try.wal` file). The root `.gitignore` covers all of these. The hidden
  `.yuce/` folder is skipped when a docs folder is scanned.
- **Anchor the journal outside its writer's reach.** A hash chain alone does not
  authenticate history; keep receipts or signed checkpoints (`yuce keygen`,
  `audit-serve --signing-key`) where the writer cannot rewrite them.

## Limits to carry into your project

- **Bytes and structure, not meaning.** The kernel checks that a quote occurs in
  the source and that a claim names live grounds. It does not check that the
  claim says what its quote says.
- **A hash chain alone does not authenticate history.** Without `--checkpoint`
  or `--expect receipt.json`, a journal cut back to an earlier frame boundary
  verifies too. `audit-verify` names this in `not_checked`.
- **No transport security.** The audit server has no TLS: tokens travel
  unencrypted, so keep it on loopback or a trusted network. The MCP bridge
  restricts only the tools listed in `--allow-tools`.
- **Scale.** Up to 8 agents at once (recommended, as measured on 0.1) and runs
  of a few thousand records are what the authors measured; the cost of a commit
  and of reopening the journal grows with it.
- **Verification costs model calls.** Link checks and re-reads after a
  withdrawal are extra agent work in team runs.
- **No answer-quality claim.** The kernel's authors claim no gain in answer
  quality; the contribution is the record. See `LIMITATIONS.md` and
  `BENCHMARKS.md` in the YuCe repository.

## Learn more

- YuCe repository: <https://github.com/OrganeticSphere/yuce>
- Product site and docs: <https://organetic.ai>, <https://organetic.ai/docs>
- Package: <https://pypi.org/project/organetic-yuce/>
- Coding-agent skill in the YuCe repo: `skills/exact-quote-evidence-journal/`
- Deeper reading: `LIMITATIONS.md`, `BENCHMARKS.md`, and
  `crates/sbgk-core/src/audit/README.md` in the YuCe repository

## Provenance

YuCe (玉策 → 玉冊) is an open-source project by Aset Uisin, Organetic Sphere
(<https://organetic.ai>), licensed Apache-2.0. This template repository lives in
the [docxology](https://github.com/docxology) organization and is licensed
under the MIT License (see `LICENSE`). The MIT license covers this template
only; YuCe itself remains Apache-2.0.

## Citation, license, and verification

- Citation metadata: [CITATION.cff](CITATION.cff) (version `2026.12.29`, license
  MIT, repository-code `https://github.com/docxology/template_organetic_yuce`).
- License: [MIT License](LICENSE) covers this template; YuCe remains
  Apache-2.0.
- Documentation: [docs/README.md](docs/README.md) maps the guide, API
  reference, and manuscript sources under [docs/manuscript/](docs/manuscript/).
- Verification: [docs/verification.md](docs/verification.md) lists the exact
  offline test, coverage, reproduction, and manuscript commands.
