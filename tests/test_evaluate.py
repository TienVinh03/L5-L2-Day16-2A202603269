"""Check denominators and rejection of inconsistent evidence with isolated fixtures."""
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('evaluate',Path(__file__).resolve().parents[1]/'scripts/evaluate.py')
ev = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ev)


class EvaluateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.old = ev.ROOT
        ev.ROOT = self.root
        (self.root/'evidence').mkdir()
        self.put('config.json',{'k':2})
        self.put('submission.json',{'group_id':'test','status':'partial'})
        self.put('evidence/run_metadata.json',{'config_sha256':hashlib.sha256((self.root/'config.json').read_bytes()).hexdigest()})
        self.csv('data_manifest.csv',[dict(sample_id=s,role='pool',rights_status='allowed') for s in ['a','b','c']])
        self.put('evidence/topk_locked.json',[
            dict(method='baseline',rank=1,sample_id='a'),dict(method='baseline',rank=2,sample_id='b'),
            dict(method='proposed',rank=1,sample_id='a'),dict(method='proposed',rank=2,sample_id='c')])
        self.labels=[dict(sample_id=s,verified=v,scene_id='unknown') for s,v in [('a','true'),('b','false'),('c','true')]]
        self.csv('evidence/review.csv',self.labels)

    def tearDown(self):
        ev.ROOT=self.old
        self.temp.cleanup()

    def put(self,name,obj):
        (self.root/name).write_text(json.dumps(obj),encoding='utf-8')

    def csv(self,name,rows):
        with (self.root/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

    def run_eval(self):
        with contextlib.redirect_stdout(io.StringIO()):
            ev.main()
        return json.loads((self.root/'evidence/metrics.json').read_text(encoding='utf-8'))

    def test_complete_counts_shared_label_and_keeps_submission_partial(self):
        result=self.run_eval()
        self.assertEqual([m['precision_at_k'] for m in result['methods']],[0.5,1.0])
        self.assertEqual(result['difference_percentage_points'],50)
        self.assertEqual(json.loads((self.root/'submission.json').read_text())['status'],'partial')

    def test_unreviewed_is_not_false_and_not_partial_precision(self):
        self.labels[2]['verified']=''
        self.csv('evidence/review.csv',self.labels)
        result=self.run_eval()
        self.assertIsNone(result['methods'][1]['precision_at_k'])
        self.assertEqual(result['methods'][1]['checked'],1)
        self.assertEqual(result['status'],'partial')

    def test_config_change_rejected(self):
        self.put('config.json',{'k':3})
        with self.assertRaisesRegex(ValueError,'Config changed'):
            self.run_eval()

    def test_line_endings_do_not_change_configuration(self):
        config = self.root / 'config.json'
        lf_bytes = b'{\n  "k": 2\n}\n'
        self.put('evidence/run_metadata.json', {
            'config_sha256': hashlib.sha256(lf_bytes).hexdigest()
        })
        config.write_bytes(lf_bytes.replace(b'\n', b'\r\n'))
        result = self.run_eval()
        self.assertEqual(result['methods'][0]['precision_at_k'], 0.5)

    def test_console_supports_vietnamese_reviewers_with_ascii_encoding(self):
        self.labels[0]['reviewer'] = 'Lê Văn Khởi'
        self.csv('evidence/review.csv', self.labels)
        console = io.TextIOWrapper(io.BytesIO(), encoding='ascii')
        with contextlib.redirect_stdout(console):
            ev.main()
        result = json.loads((self.root / 'evidence/metrics.json').read_text(encoding='utf-8'))
        self.assertIn('Lê Văn Khởi', result['reviewers'])

    def test_duplicate_reviews_rejected(self):
        self.csv('evidence/review.csv',self.labels+[self.labels[0]])
        with self.assertRaisesRegex(ValueError,'Duplicate review'):
            self.run_eval()


if __name__=='__main__':
    unittest.main()
