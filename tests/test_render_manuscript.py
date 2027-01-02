"""Verify that a real render becomes stale when its inputs change."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from scripts.render_manuscript import main


class ManuscriptInputChecks(unittest.TestCase):
    def test_check_rejects_config_or_bibliography_drift(self):
        config = 'paper: {title: Initial title, version: "1.0.0"}\nauthors: [{name: Example Author}]\nfiles: [section.md]\n'
        bibliography = '@misc{example, title = {Initial Title}}\n'
        cases = (
            ("config.yaml", config.replace("Initial title", "Revised title"), "config"),
            ("references.bib", bibliography.replace("Initial Title", "Revised Title"), "bibliography"),
        )

        for filename, replacement, check in cases:
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                sources = root / "docs/manuscript"
                sources.mkdir(parents=True)
                (sources / "config.yaml").write_text(config, encoding="utf-8")
                (sources / "references.bib").write_text(bibliography, encoding="utf-8")
                (sources / "README.md").write_text("Render guide\n", encoding="utf-8")
                (sources / "section.md").write_text("# Example\n\nExample body.\n", encoding="utf-8")

                args = ["--root", str(root)]
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main([*args, "--formats", "md"]), 0)
                    self.assertEqual(main([*args, "--check"]), 0)

                (sources / filename).write_text(replacement, encoding="utf-8")
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    self.assertEqual(main([*args, "--check"]), 1)
                self.assertIn(f"[FAIL] manuscript.render.{check}: {filename}", output.getvalue())
