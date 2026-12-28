from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import study


class Notebook(unittest.TestCase):
    def test_resume_and_preserve(self):
        with TemporaryDirectory() as folder, patch.object(study, "WORK", Path(folder)), \
                patch("sys.argv", ["study.py", "start"]), patch("builtins.print"):
            study.main()
            first = study.path_for(1)
            template = first.read_text(encoding="utf-8")
            self.assertEqual(study.missing(1), list(study.FIELDS))
            first.write_text(template + "Keep this note.", encoding="utf-8")
            study.main()
            self.assertIn("Keep this note.", first.read_text(encoding="utf-8"))
            self.assertFalse(study.path_for(2).exists())
            first.write_text("".join(f"\n## {f}\nAn observation.\n" for f in study.FIELDS),
                             encoding="utf-8")
            study.main()
            self.assertTrue(study.path_for(2).exists())
