"""Shared feature pipeline for training and inference. All colour arrays are RGB."""
from io import BytesIO
import struct
import cv2 as cv
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

cv.setNumThreads(1)
MAX_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 24_000_000
SIDE = 512
FEATURES = ['matched_pairs', 'dominant_shift', 'match_ratio', 'shift_ratio',
            'noise_median', 'noise_spread', 'local_noise_jump', 'texture_spread',
            'horizontal_seam', 'vertical_seam', 'weaker_seam', 'colour_jump']
REPEAT = 4

def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError('Maximum file size is 12 MB.')
    try:
        with Image.open(BytesIO(raw), formats=['JPEG','PNG']) as image:
            w,h = image.size
            if w*h > MAX_PIXELS or max(w,h)>12000 or min(w,h)<96 or max(w,h)>6*min(w,h):
                raise ValueError('Use a photo of 96 px minimum per side, 12,000 px maximum, at most 24 MP and aspect ratio up to 6:1.')
            if getattr(image,'n_frames',1)!=1:
                raise ValueError('Animated images are not supported.')
            kind = image.format
            img = ImageOps.exif_transpose(image)
            size = img.size
            img.thumbnail((SIDE,SIDE), Image.Resampling.LANCZOS)
            if 'A' in img.getbands() or 'transparency' in img.info:
                rgba=img.convert('RGBA')
                bg=Image.new('RGB',img.size,'white')
                bg.paste(rgba,mask=rgba.getchannel('A'))
                img=bg
            return np.asarray(img.convert('RGB')), size, kind
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError, OverflowError, struct.error, IndexError, TypeError) as exc:
        raise ValueError('Cannot read this image. Choose a valid JPEG or PNG file.') from exc

def repeated(gray):
    # Mutual nearest neighbours are sought within one image. Reject self,
    # nearby points and ambiguous descriptors before voting on translation.
    key,desc=cv.ORB_create(nfeatures=750,fastThreshold=9,edgeThreshold=15).detectAndCompute(gray,None)
    if desc is None or len(desc)<4:
        return [0.]*4
    coords=np.float32([k.pt for k in key])
    neighbours=cv.BFMatcher(cv.NORM_HAMMING).knnMatch(desc,desc,k=3)
    good={}
    for i,group in enumerate(neighbours):
        others=[m for m in group if m.trainIdx!=i]
        if len(others)<2: continue
        a,b=others[:2]
        if a.distance<52 and a.distance<.80*b.distance:
            good[i]=a.trainIdx
    shifts=[]
    for i,j in good.items():
        if i>=j or good.get(j)!=i: continue
        dx,dy=coords[i]-coords[j]
        if dx*dx+dy*dy<24**2: continue
        if dx<0: dx,dy=-dx,-dy
        shifts.append((dx,dy))
    count=len(shifts)
    if not count: return [0.]*4
    delta=np.array(shifts)
    best=int((np.abs(delta[:,None]-delta[None,:]).max(axis=2)<=4).sum(axis=1).max())
    return [count,best,2*count/len(key),best/count]

def residual(g):
    return cv.absdiff(g,cv.GaussianBlur(g,(5,5),1.0))

def seam(a):
    # Strong, straight intensity transitions that are locally exceptional.
    diff=cv.absdiff(a[:,1:],a[:,:-1]).astype('float32')
    width=max(16,min(40,a.shape[0]//10))
    adj=cv.blur(diff,(9,1))
    excess=np.clip((diff-adj*2.1-3)/22,0,1)
    line=cv.blur(excess,(1,width),borderType=cv.BORDER_CONSTANT)
    return float(line.max())

def features(rgb):
    g=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
    noise=residual(g).astype('float32')
    # Compare neighbouring blocks, with a separate measure of texture.
    shape=(max(3,g.shape[1]//24),max(3,g.shape[0]//24))
    n=cv.resize(noise,shape,interpolation=cv.INTER_AREA)
    t=cv.resize(g.astype('float32'),shape,interpolation=cv.INTER_AREA)
    sq=cv.resize(g.astype('float32')**2,shape,interpolation=cv.INTER_AREA)
    tex=np.sqrt(np.maximum(sq-t*t,0))
    jumps=np.r_[np.abs(np.diff(n,axis=1)).ravel(),np.abs(np.diff(n,axis=0)).ravel()]
    h,v=seam(g.T),seam(g)
    colour=cv.cvtColor(rgb,cv.COLOR_RGB2YCrCb)[:,:,1:]
    c=cv.resize(colour.astype('float32'),shape,interpolation=cv.INTER_AREA)
    cj=max(float(np.abs(np.diff(c,axis=i)).max()) for i in (0,1))
    vals=repeated(g)+[np.median(n),np.std(n),np.percentile(jumps,98),np.std(tex),h,v,min(h,v),cj]
    return np.array(vals,dtype=float)
