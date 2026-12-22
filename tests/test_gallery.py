import unittest
import json
import numpy as np
from app import app, ROOT, info
from forensics import decode


class GalleryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        with cls.client.get('/web/gallery/catalog.json') as response:
            cls.catalog = json.loads(response.data)

    def test_catalog_and_files(self):
        self.assertEqual(len(self.catalog), 10)
        self.assertEqual(len({p['id'] for p in self.catalog}), 10)
        self.assertEqual(len({p[s] for p in self.catalog for s in ('before','after')}), 20)
        for kind in ('copy-move','splice'):
            self.assertEqual(sum(p['kind'] == kind for p in self.catalog), 5)
        for url in ('/web/gallery.css','/web/gallery.js'):
            with self.client.get(url) as response:
                self.assertEqual(response.status_code, 200)

    def test_pair_alignment_and_differences(self):
        for pair in self.catalog:
            with self.subTest(pair=pair['id']):
                a,b = [decode((ROOT/pair[k].lstrip('/')).read_bytes())[0] for k in ('before','after')]
                self.assertEqual(a.shape,b.shape)
                changed = np.abs(a.astype(int)-b.astype(int)).max(axis=2) > 24
                self.assertTrue(0 < changed.mean() < .45, changed.mean())

    def test_every_example_reaches_model(self):
        missed, alarms = set(), set()
        for pair in self.catalog:
            for side in ('before','after'):
                with self.client.get(pair[side]) as image:
                    self.assertEqual(image.status_code,200)
                    result = self.client.post('/api/analyze', data=image.data, content_type=image.mimetype)
                self.assertEqual(result.status_code,200)
                d = result.get_json()
                self.assertEqual(d['flagged'], d['score'] >= d['threshold'])
                if d['flagged'] and side=='before': alarms.add(pair['id'])
                if not d['flagged'] and side=='after': missed.add(pair['id'])
        if info['dataset']=='BSDS300 controlled edits':
            self.assertEqual(alarms, {'coffee','rocket'})
            self.assertEqual(missed, {'hubble_deep_field','coins','brick','gravel'})
