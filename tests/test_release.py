import io, tempfile, unittest, csv
from pathlib import Path
from PIL import Image
import numpy as np
import train
from app import app, ROOT, info
from forensics import decode

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
        self.raw=(ROOT/'samples/original.jpg').read_bytes()

    def test_compact_score_matches_full(self):
        def post(query):return self.client.post('/api/analyze'+query,data=self.raw,content_type='image/jpeg').get_json()
        full,short=post(''),post('?compact=1')
        self.assertEqual(short,{k:full[k] for k in ('score','flagged')})

    def test_reference_output_has_no_score(self):
        ref=self.client.post('/api/analyze?reference=1',data=self.raw,content_type='image/jpeg').get_json()
        self.assertEqual(set(ref),{'width','height','format','image'})

    def test_new_client_routes(self):
        for url in ('/web/report.js','/api/study','/web/gallery/catalog.json','/'):
            with self.client.get(url) as response:
                self.assertEqual(response.status_code,200)
                self.assertIn('no-store',response.headers['Cache-Control'])
        self.assertEqual(self.client.get('/api/health').get_json()['service'],'traceframe-v2')

    def test_png_animation_and_excessive_ratio(self):
        f=io.BytesIO()
        Image.new('RGB',(128,128),'white').save(f,format='PNG',save_all=True,append_images=[Image.new('RGB',(128,128),'red')])
        with self.assertRaises(ValueError):decode(f.getvalue())
        f=io.BytesIO()
        Image.new('RGB',(800,96),'blue').save(f,format='PNG')
        with self.assertRaises(ValueError):decode(f.getvalue())

    def test_exif_dimensions(self):
        f=io.BytesIO()
        im=Image.new('RGB',(120,240),'white')
        meta=im.getexif()
        meta[274]=6
        im.save(f,format='JPEG',exif=meta)
        self.assertEqual(decode(f.getvalue())[1],(240,120))

    def test_retrain_without_images(self):
        base=train.ROOT
        with tempfile.TemporaryDirectory() as d:
            try:
                train.ROOT=Path(d)
                replica=train.replay(ROOT/'data/features.csv')
                self.assertEqual(replica['counts'],info['counts'])
                self.assertEqual(replica['experiments'],info['experiments'])
                self.assertEqual(replica['winner'],info['winner'])
            finally:train.ROOT=base

    def test_reject_leakage(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'invalid.csv'
            f.write_text('source,split,label,donor\na,train,original,\nb,test,splice,a\n')
            with self.assertRaisesRegex(ValueError,'crosses'):train.replay(f)
