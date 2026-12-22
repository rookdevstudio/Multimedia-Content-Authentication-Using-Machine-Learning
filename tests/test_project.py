import unittest
import csv
import io
import tempfile
import numpy as np
from PIL import Image
from pathlib import Path
from app import app, ROOT, info, model
from learning import scores, evaluate, fit_forest, fit_svm
from forensics import FEATURES, decode,features
from train import sources

class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
    def test_pages(self):
        for path in ('/','/api/health','/api/study','/web/app.js','/web/style.css','/web/mark.svg'):
            with self.client.get(path) as r:
                self.assertEqual(r.status_code,200)
        self.assertEqual(self.client.get('/model/classifier.json').status_code,404)
    def test_samples(self):
        for name in ('original','copy-move','splice'):
            with self.client.get('/samples/'+name+'.jpg') as sample:
                raw=sample.get_data()
            d=self.client.post('/api/analyze',data=raw,content_type='image/jpeg').get_json()
            self.assertEqual(d['flagged'],d['score']>=d['threshold'])
            self.assertTrue(d['image'].startswith('data:image/png;base64,'))
            self.assertEqual(len(d['values']),len(FEATURES))
            if info['dataset']=='BSDS300 controlled edits':
                self.assertEqual(d['flagged'],True)  # Includes the known coffee false alarm.
    def test_bad_types(self):
        for data,kind,status in [(b'bad','text/html',415),(b'','image/jpeg',400),(b'damaged','image/png',400)]:
            response=self.client.post('/api/analyze',data=data,content_type=kind)
            self.assertEqual(response.status_code,status)
            self.assertIn('error',response.get_json())
    def test_file_limit(self):
        self.assertEqual(self.client.post('/api/analyze',data=b'a'*(12*1024**2+1),content_type='image/jpeg').status_code,413)
    def test_rgba_png_and_tiny(self):
        for size,code in [((160,240),200),((40,20),400)]:
            f=io.BytesIO()
            Image.new('RGBA',size,(128,100,53,90)).save(f,'PNG')
            r=self.client.post('/api/analyze',data=f.getvalue(),content_type='image/png')
            self.assertEqual(r.status_code,code)
            if code==200: self.assertTrue(np.isfinite(r.get_json()['score']))
    def test_source_groups(self):
        with (ROOT/'data/features.csv').open(encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        hits={}
        for row in rows:
            for path in (row['source'],row['donor']):
                if path: self.assertEqual(hits.setdefault(path,row['split']),row['split'])
        self.assertEqual(len(hits),sum(info['source_counts']))
        self.assertEqual(len(rows),sum(info['counts']))
        self.assertEqual([sum(r['split']==s for r in rows) for s in ('train','validation','test')],info['counts'])
    def test_metrics_reproduce(self):
        with (ROOT/'data/features.csv').open(encoding='utf8') as f:
            rows=[r for r in csv.DictReader(f) if r['split']=='test']
        x=np.array([[float(r[k]) for k in FEATURES] for r in rows])
        types=[r['label'] for r in rows]
        y=np.array([int(k!='original') for k in types])
        metrics=evaluate(y,scores(model,x),model['threshold'],types)
        self.assertEqual(metrics,info['experiments'][info['winner']]['test'])
        self.assertEqual(info['winner'],int(np.argmax([r['validation']['f1'] for r in info['experiments']])))
    def test_classifier_training(self):
        x=np.arange(80).reshape(-1,1)
        y=(x[:,0]>=40).astype(int)
        for fit in [fit_svm,fit_forest]:
            m=fit(x,y)
            m['dimensions']=1
            self.assertGreater(((scores(m,x)>.5)==y).mean(),.94)
    def test_duplicates_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n in range(10): Image.new('RGB',(256,256),'white').save(Path(tmp)/f'{n}.png')
            with self.assertRaisesRegex(ValueError,'Duplicate'):sources(tmp)
    def test_shared_extractor(self):
        with (ROOT/'data/features.csv').open(encoding='utf8') as f: r=next(csv.DictReader(f))
        path=ROOT/'data/images'/r['sample']
        if not path.exists():
            raw=(ROOT/'samples/copy-move.jpg').read_bytes()
            exact=features(decode(raw)[0])
            result=self.client.post('/api/analyze',data=raw,content_type='image/jpeg').get_json()
            np.testing.assert_allclose(exact,[result['values'][k] for k in FEATURES])
            return
        x=features(decode(path.read_bytes())[0])
        np.testing.assert_allclose(x,[float(r[k]) for k in FEATURES],rtol=.0001,atol=.00001)

if __name__=='__main__':unittest.main()
