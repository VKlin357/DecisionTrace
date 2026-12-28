import csv
import tempfile
import unittest
from pathlib import Path
from audit import review,export


class ReviewForms(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp,'blank.csv')
            export(path)
            self.assertEqual(path.read_bytes(),Path('docs/review.csv').read_bytes())
            with self.assertRaises(ValueError):
                review(path)
            with path.open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.reader(f,delimiter=';'))
            self.assertEqual(len(rows),33)
            for record in rows[1:]:
                self.assertEqual(record[4:],['','',''])
                record[4:6]=['-','-']
            rows[1][4:6]=['пятница','1+2']
            with path.open('w',encoding='utf-8-sig',newline='') as f:
                csv.writer(f,delimiter=';').writerows(rows)
            self.assertEqual(review(path)['free-01'],('пятница',(1,2)))
