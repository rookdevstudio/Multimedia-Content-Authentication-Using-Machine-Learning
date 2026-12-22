"""Build controlled edits, extract features, compare classifiers and save a model."""
from pathlib import Path
import argparse, csv, json, random, io
import numpy as np
import cv2 as cv
from PIL import Image,ImageOps
from forensics import decode,features,FEATURES
from learning import experiment

ROOT=Path(__file__).resolve().parent
PARTS=['train','validation','test']
SEED=2026

def sources(folder):
    if folder:
        paths=sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in ('.jpg','.png','.jpeg'))
        if len(paths)<10: raise ValueError('Provide at least 10 independent source photographs.')
        seen=[]
        for p in paths:
            with Image.open(p) as im:
                if (min(im.size)<256 or im.width*im.height>24000000 or max(im.size)>6*min(im.size) or getattr(im,'n_frames',1)!=1): raise ValueError('Check dimensions of '+p.name)
                small=np.asarray(im.convert('L').resize((32,32)),dtype=float)
                if any(np.abs(small-s).mean()<1.5 for s in seen):
                    raise ValueError('Duplicate or very similar source detected: '+p.name)
                seen.append(small)
        random.Random(SEED).shuffle(paths)
        k=round(.2*len(paths))
        return [paths[2*k:],paths[k:2*k],paths[:k]]
    raise ValueError('Pass a photo directory or use replay()')
def load(path):
    with Image.open(path) as im:
        img=ImageOps.exif_transpose(im).convert('RGB')
        img.thumbnail((1600,1200))
        return np.array(img)

def crop(img,rng):
    h,w=img.shape[:2]
    width=int(min(w,h*1.5)*rng.uniform(.35,.96))
    height=int(width/1.5)
    x=rng.randint(0,w-width)
    y=rng.randint(0,h-height)
    return cv.resize(img[y:y+height,x:x+width],(512,342),interpolation=cv.INTER_AREA)

def edit(a,donor,mode,rng):
    h,w=a.shape[:2]
    ph,pw=rng.randint(54,148),rng.randint(65,162)
    x,y=rng.randint(8,w-pw-8),rng.randint(8,h-ph-8)
    sx,sy=rng.randint(0,w-pw),rng.randint(0,h-ph)
    if mode=='copy-move':
        donor=a
        # Draw the source patch from the opposite side to avoid overlap.
        sx=rng.randint(w-pw-18,w-pw) if x+pw/2<w/2 else rng.randint(0,18)
    dst=a.copy()
    mask=np.zeros((ph,pw),np.float32)
    mask[4:-4,4:-4]=1
    if rng.random()<.35: mask=cv.GaussianBlur(mask,(7,7),rng.uniform(.6,1.7))
    mask=mask[:,:,None]
    roi=dst[y:y+ph,x:x+pw]
    roi[:]=mask*donor[sy:sy+ph,sx:sx+pw]+(1-mask)*roi
    return dst

def encode(img,quality):
    stream=io.BytesIO()
    Image.fromarray(img).save(stream,'PNG' if quality==0 else 'JPEG',quality=quality)
    return stream.getvalue()

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def build(folder=None,save=False,dataset=None):
    rng=random.Random(SEED)
    groups=sources(folder)
    parts,rows={},[]
    if save: (ROOT/'data'/'images').mkdir(exist_ok=True,parents=True)
    for split,group in zip(PARTS,groups):
        # One pair per supplied photo.
        count=len(group)
        x,y,t=[],[],[]
        from functools import lru_cache
        read=lru_cache(maxsize=6)(load)
        print(f'{split}: {len(group)} sources, {count} pairs',flush=True)
        for i in range(count):
            src=group[i%len(group)]
            other=rng.choice([p for p in group if p!=src])
            original=crop(read(src),rng)
            mode='copy-move' if (i+i//len(group))%2==0 else 'splice'
            donor=crop(read(other),rng) if mode=='splice' else original
            altered=edit(original,donor,mode,rng)
            q=rng.choice([0,80,85,90,95,98])
            for label,img in enumerate([original,altered]):
                kind=mode if label else 'original'
                name=f'photo_{split}_{i:04}_{kind}.'+('jpg' if q else 'png')
                b=encode(img,q)
                if save: (ROOT/'data'/'images'/name).write_bytes(b)
                f=features(decode(b)[0])
                x.append(f)
                y.append(label)
                t.append(kind)
                rows.append(dict(sample=name,split=split,source=src.name,
                    donor=other.name if kind=='splice' else '',label=kind,quality=q or 'PNG',
                    **dict(zip(FEATURES,f))))
        read.cache_clear()
        parts[split]=(np.array(x),np.array(y),t)
    best,experiments,winner=experiment(parts)
    info=dict(seed=SEED,dataset=dataset or 'User-supplied images',
              source_counts=[len(g) for g in groups],counts=[len(parts[s][1]) for s in PARTS],
              features=FEATURES,experiments=experiments,winner=winner)
    for i,r in enumerate(experiments):
        print('*' if i==winner else '-',r['algorithm'],r['dimensions'],'validation F1',round(r['validation']['f1'],3),
              'test',r['test'])
    for sub in ['model','data','samples']: (ROOT/sub).mkdir(exist_ok=True)
    write_csv(ROOT/'data'/'features.tmp',rows)
    (ROOT/'data'/'features.tmp').replace(ROOT/'data'/'features.csv')
    target=ROOT/'model'/'classifier.json'
    temp=target.with_suffix('.tmp')
    temp.write_text(json.dumps(dict(info=info,model=best),allow_nan=False),encoding='utf-8')
    temp.replace(target)
    return info

def replay(path=None):
    """Rebuild from numeric records without depending on an image directory."""
    path=path or ROOT/'data/features.csv'
    with path.open(encoding='utf8') as file:
        rows=list(csv.DictReader(file))
    assigned={}
    parts={}
    for r in rows:
        if r['split'] not in PARTS or r['label'] not in ('original','copy-move','splice'):
            raise ValueError('Unknown partition or label')
        for source in (r['source'],r['donor']):
            if source and assigned.setdefault(source,r['split'])!=r['split']:
                raise ValueError('Source crosses partitions')
    for split in PARTS:
        selected=[r for r in rows if r['split']==split]
        x=np.array([[float(r[k]) for k in FEATURES] for r in selected])
        types=[r['label'] for r in selected]
        y=np.array([int(k!='original') for k in types])
        if len(set(y))!=2 or not np.isfinite(x).all():
            raise ValueError('Each partition needs finite measurements and both classes')
        parts[split]=(x,y,types)
    best,experiments,winner=experiment(parts)
    info=dict(seed=SEED,dataset='Replayed feature table',
              source_counts=[list(assigned.values()).count(k) for k in PARTS],
              counts=[len(parts[k][1]) for k in PARTS],features=FEATURES,
              experiments=experiments,winner=winner)
    out=ROOT/'model'
    out.mkdir(exist_ok=True)
    temp=out/'replay.tmp'
    temp.write_text(json.dumps(dict(info=info,model=best),allow_nan=False),encoding='utf8')
    temp.replace(out/'classifier.json')
    print(best['algorithm'],experiments[winner]['test'])
    return info

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--photos',type=Path,help='Folder of independent, unedited photographs.')
    parser.add_argument('--save-images',action='store_true',help='Also retain all generated image pairs locally.')
    args=parser.parse_args()
    if args.photos:
        build(args.photos,args.save_images)
    else:
        if args.save_images: parser.error('--save-images requires --photos')
        replay()
