"""Local-only Flask application. Uploaded images are processed in memory."""
import base64
from pathlib import Path
import json
import sys
import time
from io import BytesIO
import argparse
import webbrowser
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
if sys.prefix == sys.base_prefix:
    sys.path.insert(0,str(ROOT/'.packages'))
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.serving import make_server
import cv2 as cv
from PIL import Image
from forensics import decode, features, residual, FEATURES, MAX_BYTES
from learning import scores

app=Flask(__name__,static_folder=str(ROOT/'web'),static_url_path='/web')
app.config.update(MAX_CONTENT_LENGTH=MAX_BYTES,TRUSTED_HOSTS=['127.0.0.1','localhost'])
bundle=json.loads((ROOT/'model/classifier.json').read_text(encoding='utf8'))
model=bundle['model']
info=bundle['info']
if info['features']!=FEATURES:
    raise RuntimeError('Feature schema mismatch. Please retrain the model.')
SAMPLES=('original','copy-move','splice')

def preview(array):
    f=BytesIO()
    Image.fromarray(array).save(f,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()

@app.after_request
def privacy(response):
    response.headers['Cache-Control']='no-store'
    response.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    response.headers['X-Content-Type-Options']='nosniff'
    return response

@app.get('/')
def home():
    return app.send_static_file('index.html')

@app.get('/api/study')
def study():
    return jsonify(info)

@app.get('/api/health')
def health():
    return jsonify(service='traceframe-v2',ready=True)

@app.get('/samples/<name>.jpg')
def sample(name):
    if name not in SAMPLES: return '',404
    return send_from_directory(ROOT/'samples',name+'.jpg')

@app.errorhandler(413)
def too_big(_):
    return jsonify(error='The image exceeds the 12 MB size limit.'),413

@app.post('/api/analyze')
def analyze():
    if request.mimetype not in ('image/jpeg','image/png','application/octet-stream'):
        return jsonify(error='Choose a JPEG or PNG image.'),415
    start=time.monotonic()
    try:
        rgb,size,kind=decode(request.get_data(cache=False))
    except ValueError as e:
        return jsonify(error=str(e)),400
    if request.args.get('reference')=='1':
        return jsonify(image=preview(rgb),width=size[0],height=size[1],format=kind)
    values=features(rgb)
    value=float(scores(model,values)[0])
    if request.args.get('compact')=='1':
        return jsonify(score=value,flagged=value>=model['threshold'])
    gray=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
    noise=cv.convertScaleAbs(residual(gray),alpha=10)
    return jsonify(flagged=value>=model['threshold'],score=value,threshold=model['threshold'],
        algorithm=model['algorithm'], dimensions=model['dimensions'],format=kind,width=size[0],height=size[1],
        values=dict(zip(FEATURES,values.tolist())),image=preview(rgb),noise=preview(noise),
        elapsed=round(1000*(time.monotonic()-start)))

def serve(open_browser=False,port=5093):
    for number in range(port,port+12):
        address=f'http://127.0.0.1:{number}/'
        try:
            with urlopen(address+'api/health',timeout=.35) as r:
                if json.loads(r.read(2048)).get('service')=='traceframe-v2':
                    print('Already running at',address)
                    if open_browser: webbrowser.open(address)
                    return
        except (OSError,ValueError,AttributeError): pass
        try: server=make_server('127.0.0.1',number,app,threaded=True)
        except (OSError,SystemExit): continue
        print('Image lab ready at',address,'\nPress Ctrl+C to stop.',flush=True)
        if open_browser: webbrowser.open(address)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: server.server_close()
        return
    raise RuntimeError('No local port available. Try python app.py --port 6050')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--open',action='store_true')
    parser.add_argument('--port',type=int,default=5093)
    args=parser.parse_args()
    serve(args.open,args.port)
