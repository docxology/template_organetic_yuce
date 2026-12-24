"""Integration checks use the actual binary supplied by the pinned wheel."""

import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

from scripts.refund import main
from src.journal import Journal
from src.refunds import CASES, MANUSCRIPT, ROOT, SOURCES, bindings, locate, record, snapshot


def load(path):
    return json.loads(path.read_bytes())


class RefundReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.work = Path(temp.name)
        with contextlib.redirect_stdout(io.StringIO()):
            cls.run_dir = main(cls.work)
        cls.traces = {name: load(cls.run_dir / name / "trace.json") for name in CASES}

    def test_report_matches_reviewed_copy_and_locations(self):
        report = self.run_dir / "report.md"
        self.assertEqual(report.read_bytes(), (ROOT / "evidence/refunds/report.md").read_bytes())
        lines = (ROOT / MANUSCRIPT).read_text(encoding="utf-8").splitlines()
        text = report.read_text(encoding="utf-8")
        for key, item in bindings().items():
            self.assertIn(f"### {key}", text)
            self.assertIn(f"#L{item['line']})", text)
            self.assertIn("> " + lines[item["line"] - 1], text)
            self.assertIn(item["quote"], text)

    def test_exact_states_including_both_rechecks(self):
        supported = {"refund-window", "order-number"}
        order_only = {"order-number"}
        expected = {
            "withdrawal": [supported, order_only],
            "hours": [supported, set(), supported],
            "shortened": [supported, set(), order_only],
        }
        for case, steps in self.traces.items():
            states = [{k for k, r in s["rows"].items() if r["grounded"]} for s in steps]
            self.assertEqual(states, expected[case])
            cause = "withdrawn" if case == "withdrawal" else "version_replaced"
            self.assertEqual(steps[1]["rows"]["refund-window"]["cause"], cause)

    def test_new_ids_same_task_and_historical_losses(self):
        for case in ("hours", "shortened"):
            first, before, after = self.traces[case]
            journal = Journal(self.run_dir / case)
            old = {row["claim_id"] for row in first["rows"].values()}
            self.assertEqual(old, {row["id"] for row in journal.read("fallen")["rows"]})
            for key, row in after["rows"].items():
                previous = before["rows"][key]
                if row["grounded"]:
                    for field in ("claim_id", "local_id", "quote_id", "quote_local_id"):
                        self.assertNotEqual(row[field], previous[field])
                    rec = journal.call("audit-read", "record", "--record", row["claim_id"])
                    self.assertEqual(rec["directive"], "main")
                else:
                    self.assertEqual(row, previous)

    def test_active_claims_and_pinned_receipts(self):
        pins = load(ROOT / "evidence/receipts.json")
        for case, steps in self.traces.items():
            folder = self.run_dir / case
            report = load(folder / "verification.json")
            self.assertTrue(report["expected"]["at_end"])
            self.assertEqual(report["status"], "VERIFIED")
            self.assertEqual(load(folder / "receipt.json"), pins[case])
            active = Journal(folder).read("active-claims")
            actual = {cid for group in active["groups"] for cid in group["ids"]}
            expected = {r["claim_id"] for r in steps[-1]["rows"].values() if r["grounded"]}
            self.assertEqual(actual, expected)

    def test_valid_but_truncated_prefix_fails_pinned_verification(self):
        folder = self.work / "prefix"
        folder.mkdir()
        wal = (self.run_dir / "hours/run.wal").read_bytes()
        (folder / "run.wal").write_bytes(b"".join(wal.splitlines(keepends=True)[:-1]))
        journal = Journal(folder)
        self.assertEqual(journal.call("audit-verify")["status"], "VERIFIED")
        with self.assertRaisesRegex(RuntimeError, "audit-verify failed"):
            journal.verify(load(ROOT / "evidence/receipts.json")["hours"])

    def test_false_quote_rejected_by_real_kernel(self):
        folder = self.work / "invalid"
        folder.mkdir()
        journal = Journal(folder)
        journal.stream("start", "--run-id", "invalid")
        journal.put(SOURCES / "original.md")
        bad = dict(kind="observe", local_id="imagined", doc_id="refund-policy.md",
                   exact_quote="Refunds are paid within 90 days.")
        with self.assertRaisesRegex(RuntimeError, "QUOTE_NOT_FOUND_IN_BYTES"):
            journal.submit("bad", [bad])
        self.assertEqual(journal.read("active-claims")["claims"], 0)

    def test_ambiguous_or_missing_manuscript_line_is_an_error(self):
        raw = (ROOT / MANUSCRIPT).read_text(encoding="utf-8")
        for text in ("", raw + raw):
            with self.assertRaisesRegex(ValueError, "exactly one"):
                locate(bindings(), text)
        shifted = locate(bindings(), "\n" + raw)
        self.assertEqual(shifted["refund-window"]["line"], 6)

    def test_non_unique_or_missing_passages(self):
        path = self.work / "ambiguous.md"
        path.write_bytes((SOURCES / "original.md").read_bytes() * 2)
        journal = Journal(self.run_dir / "hours")
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            record(journal, bindings(), "ambiguous", path)
        self.assertEqual(record(journal, bindings(), "none", SOURCES / "notice.md"), {})

    def test_mislinked_claim_or_omitted_active_sentence_fails(self):
        journal = Journal(self.run_dir / "withdrawal")
        rows = self.traces["withdrawal"][-1]["rows"]
        bad = dict(rows["refund-window"], quote_id=rows["order-number"]["quote_id"])
        with self.assertRaisesRegex(ValueError, "Incorrect evidence"):
            snapshot(journal, {"refund-window": bad}, "check")
        with self.assertRaisesRegex(ValueError, "Unexpected active"):
            snapshot(journal, {"refund-window": rows["refund-window"]}, "check")

    def test_incomplete_query_cannot_drive_a_report(self):
        journal = Journal(self.run_dir / "hours")
        with self.assertRaisesRegex(ValueError, "Incomplete active-claims"):
            journal.read("active-claims", "--limit", "1")

    def test_wrong_offset_for_lost_passage_is_rejected(self):
        journal = Journal(self.run_dir / "shortened")
        rows = self.traces["shortened"][-1]["rows"]
        bad = dict(rows["refund-window"], offset=1)
        with self.assertRaisesRegex(ValueError, "Incorrect lost passage"):
            snapshot(journal, {"refund-window": bad}, "check")

    def test_external_binary_override_rejected(self):
        previous = os.environ.get("YUCE_BIN")
        try:
            os.environ["YUCE_BIN"] = str(ROOT / "README.md")
            with self.assertRaisesRegex(RuntimeError, "unset YUCE_BIN"):
                Journal(self.work)
        finally:
            if previous is None:
                del os.environ["YUCE_BIN"]
            else:
                os.environ["YUCE_BIN"] = previous

    def test_changed_line_endings_fail_before_recording(self):
        changed = self.work / "changed.md"
        changed.write_bytes(b"Policy\r\n")
        with self.assertRaisesRegex(ValueError, "LF line endings"):
            Journal(self.work).put(changed)
