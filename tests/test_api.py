"""Compare the authored API tables with the refund example sources."""

import ast
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ApiReferenceTests(unittest.TestCase):
    def test_signatures(self):
        index = (ROOT / "docs/api/index.md").read_text()
        for path in ("src/journal.py", "src/refunds.py", "src/report.py", "scripts/refund.py"):
            section = index.split(f"## `{path}`", 1)[1].split("## ", 1)[0]
            rows = re.findall(r"^\| `([^ `]+)` \| `([^`]+)` \|", section, re.M)
            source = ast.parse((ROOT / path).read_text())
            expected = {}
            for node in source.body:
                if isinstance(node, ast.FunctionDef):
                    expected[node.name] = f"{node.name}({ast.unparse(node.args)})"
                if isinstance(node, ast.ClassDef):
                    for method in node.body:
                        if not isinstance(method, ast.FunctionDef):
                            continue
                        init = method.name == "__init__"
                        key = node.name if init else f"{node.name}.{method.name}"
                        args = ast.unparse(method.args).removeprefix("self, ")
                        expected[key] = f"{node.name if init else method.name}({args})"
            self.assertEqual({k: v.replace('"', "'") for k, v in rows}, expected, path)
