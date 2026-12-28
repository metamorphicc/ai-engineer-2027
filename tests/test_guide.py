from pathlib import Path
import re
import subprocess
import sys
import unittest

import study

ROOT = Path(__file__).resolve().parents[1]


class Guide(unittest.TestCase):
    def test_links_and_week_numbers(self):
        for folder in (ROOT, ROOT / "docs", ROOT / "example"):
            for path in folder.glob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    if link.startswith(("http:", "https:")):
                        continue
                    relative, _, anchor = link.partition("#")
                    target = (path.parent / relative).resolve() if relative else path
                    self.assertTrue(target.is_file(), link)
                    if anchor:
                        sections = re.findall("^## (.+)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(anchor, [s.lower().replace(" ", "-") for s in sections])
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        for i, (name, _) in enumerate(study.LABS, 1):
            self.assertIn(f"## {i:02} {name}", guide)

    def test_learning_lab(self):
        text = (ROOT / "docs" / "learning.md").read_text(encoding="utf-8")
        code = text.split("```python\n")[1].split("```")[0]
        output = subprocess.check_output([sys.executable, "-c", code], text=True)
        lines = output.splitlines()
        self.assertLess(float(lines[4].split()[1]), float(lines[0].split()[1]))
