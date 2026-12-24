"""A small adapter for the published YuCe commands. No server or model."""

import json
import os
import subprocess
from pathlib import Path

import yuce


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


class Journal:
    def __init__(self, folder: Path):
        self.folder = folder
        self.binary = yuce.binary_path()
        if os.environ.get("YUCE_BIN") or self.binary is None or yuce.__version__ != "0.3.3":
            raise RuntimeError("Use the 0.3.3 wheel with its bundled binary and unset YUCE_BIN")

    def call(self, *args):
        result = subprocess.run(
            [self.binary, *args, "--wal", "run.wal"],
            cwd=self.folder, capture_output=True, timeout=30,
        )
        if result.returncode:
            detail = (result.stdout or result.stderr).decode("utf-8", errors="replace")
            raise RuntimeError(f"{args[0]} failed ({result.returncode}): {detail[:300]}")
        return json.loads(result.stdout)

    def stream(self, step, *args):
        return self.call("audit-stream", step, "--actor", "agent", *args)

    def put(self, path, doc_id="refund-policy.md"):
        if b"\r" in path.read_bytes():
            raise ValueError(f"Restore original LF line endings in {path.name} before recording")
        self.stream("put", "--doc-id", doc_id, "--file", str(path.resolve()))

    def submit(self, name, records):
        filename = f"lines-{name}.json"
        save(self.folder / filename, records)
        result = self.stream("submit", "--task", "main", "--lines", filename)
        if result["status"] != "COMMITTED" or len(result["accepted"]) != len(records):
            raise ValueError(f"Incomplete submission: {result['status']}")
        return dict(zip((r["local_id"] for r in records), result["accepted"], strict=True))

    def read(self, query, *options):
        data = self.call("audit-read", query, *options)
        if data.get("truncated"):
            raise ValueError(f"Incomplete {query} result")
        return data

    def verify(self, expected):
        save(self.folder / "expected.json", expected)
        result = self.call("audit-verify", "--expect", "expected.json", "--at-end")
        if result["status"] != "VERIFIED" or not result["expected"]["at_end"]:
            raise ValueError("Journal does not end at the expected receipt")
        save(self.folder / "verification.json", result)
        return result
