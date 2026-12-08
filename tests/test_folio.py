import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from folio_local.__main__ import scan, write_report


class FolioTest(unittest.TestCase):
    def test_dates_are_sorted_and_keep_sources(self):
        root = Path(__file__).resolve().parents[1] / "examples" / "expediente"
        mentions, invalid, files = scan(root)
        self.assertEqual(files, 2)
        self.assertEqual(
            [(m.date.isoformat(), m.source, m.line) for m in mentions],
            [
                ("2025-02-14", "01_registro.md", 3),
                ("2025-02-14", "02_entrega.txt", 2),
                ("2025-03-03", "01_registro.md", 4),
                ("2025-03-05", "02_entrega.txt", 1),
            ],
        )
        self.assertEqual(invalid, [("01_registro.md", 5, "30/02/2025")])

    def test_exports_escape_spreadsheet_formulas_and_markdown(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "acta.txt").write_text("= 2024-02-29 | <nota>\n", encoding="utf-8")
            mentions, _, _ = scan(root)
        output = StringIO()
        write_report(mentions, output, "csv")
        self.assertEqual(list(csv.DictReader(StringIO(output.getvalue())))[0]["fragmento"], "'= 2024-02-29 | <nota>")
        output = StringIO()
        write_report(mentions, output, "md")
        self.assertIn(r"\| \<nota\>", output.getvalue())


if __name__ == "__main__":
    unittest.main()
