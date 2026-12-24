"""Run from the project root with uv run --offline --frozen python -m scripts.refund."""

import json
import tempfile
from pathlib import Path

from src.journal import Journal
from src.refunds import CASES, ROOT, bindings, scenario
from src.report import render


def main(output=ROOT / "output"):
    output.mkdir(exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="refund-", dir=output))
    expected = json.loads((ROOT / "evidence/receipts.json").read_bytes())
    items = bindings()
    traces = {}
    for case in CASES:
        steps, _ = scenario(run / case, case, items)
        Journal(run / case).verify(expected[case])
        traces[case] = steps
    report = render(items, traces)
    (run / "report.md").write_text(report, encoding="utf-8", newline="\n")
    print(report)
    print(f"Verified {len(traces)} journals against pinned receipts. Files: {output.name}/{run.name}/")
    return run


if __name__ == "__main__":
    main()
