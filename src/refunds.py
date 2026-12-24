"""Track sentence IDs independently of per-submission and journal IDs."""

import json
from pathlib import Path

from .journal import Journal, save

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
MANUSCRIPT = "manuscript/refunds.md"
CASES = ("withdrawal", "hours", "shortened")


def locate(bindings, manuscript):
    lines = manuscript.splitlines()
    for item in bindings.values():
        if lines.count(item["sentence"]) != 1:
            raise ValueError("Expected exactly one matching manuscript line per sentence")
        item["line"] = lines.index(item["sentence"]) + 1
    return bindings


def record(journal, bindings, version, path):
    """This example only rechecks unique, byte-identical passages."""
    raw = path.read_bytes()
    records, refs = [], {}
    for key, item in bindings.items():
        quote = item["quote"].encode("utf-8")
        pos = raw.find(quote)
        if pos < 0:
            continue
        if raw.find(quote, pos + 1) >= 0:
            raise ValueError(f"Ambiguous passage for {key}")
        qid, cid = f"q-{key}-{version}", f"c-{key}-{version}"
        records.extend([
            dict(kind="observe", local_id=qid, doc_id="refund-policy.md",
                 exact_quote=item["quote"], quote_at=pos),
            dict(kind="claim", local_id=cid, text=item["sentence"],
                 subject=item["subject"], object=item["object"],
                 stance="reported", based_on=[qid]),
        ])
        refs[key] = dict(source=path.name, offset=pos, local_id=cid, quote_local_id=qid)
    if records:
        ids = journal.submit(version, records)
        for ref in refs.values():
            ref.update(claim_id=ids[ref["local_id"]], quote_id=ids[ref["quote_local_id"]])
    return refs


def snapshot(journal, refs, stage):
    """Only the latest binding for each sentence determines its current state."""
    active = journal.read("active-claims")
    live = {i: g["text"] for g in active["groups"] for i in g["ids"]}
    fallen = {r["id"]: r for r in journal.read("fallen")["rows"] if r["kind"] == "claim"}
    rows = {}
    for key, ref in refs.items():
        cid = ref["claim_id"]
        claim = journal.call("audit-read", "record", "--record", cid)
        if claim["based_on"] != [ref["quote_id"]] or claim["directive"] != "main":
            raise ValueError(f"Incorrect evidence binding for {key}")
        if claim["grounded"]:
            if live.pop(cid, None) != claim["text"] or cid in fallen:
                raise ValueError(f"Inconsistent active claim for {key}")
            cause = "active"
        else:
            gone, = fallen[cid]["gone"]
            if gone["id"] != ref["quote_id"] or gone["start"] != ref["offset"]:
                raise ValueError(f"Incorrect lost passage for {key}")
            cause = gone["cause"]
        rows[key] = dict(ref, cause=cause, grounded=claim["grounded"])
    if live:
        raise ValueError("Unexpected active claim")
    return dict(stage=stage, rows=rows)


def scenario(folder, case, bindings):
    folder.mkdir()
    journal = Journal(folder)
    journal.stream("start", "--run-id", case)
    original = SOURCES / "original.md"
    journal.put(original)
    refs = record(journal, bindings, "v1", original)
    steps = [snapshot(journal, refs, "Original")]
    if case == "withdrawal":
        journal.put(SOURCES / "notice.md", "notice.md")
        journal.stream("withdraw", "--doc-id", "refund-policy.md",
                       "--exact-quote", bindings["refund-window"]["quote"],
                       "--reason-source-id", "notice.md")
        steps.append(snapshot(journal, refs, "After withdrawal"))
    else:
        revision = SOURCES / f"{case}.md"
        journal.put(revision)
        steps.append(snapshot(journal, refs, "Before recheck"))
        refs.update(record(journal, bindings, "v2", revision))
        steps.append(snapshot(journal, refs, "After recheck"))
    journal.stream("seal")
    closed = journal.stream("close")
    receipt = {k: closed[k] for k in ("wal_head", "audit_root")}
    save(folder / "receipt.json", receipt)
    save(folder / "trace.json", steps)
    return steps, receipt


def bindings():
    data = json.loads((ROOT / "evidence/bindings.json").read_bytes())
    return locate(data, (ROOT / MANUSCRIPT).read_text(encoding="utf-8"))
