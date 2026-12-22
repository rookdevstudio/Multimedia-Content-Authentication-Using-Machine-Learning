"""Small reproducible ML implementations. Models are plain data saved in JSON."""
import numpy as np

def fit_svm(x,y):
    # Linear soft-margin SVM with squared hinge loss and L2 regularisation.
    mean=x.mean(axis=0)
    scale=x.std(axis=0)
    scale[scale<1e-8]=1
    a=np.column_stack(((x-mean)/scale,np.ones(len(x))))
    targets=2*y-1
    w=np.zeros(a.shape[1])
    reg=.06
    rate=1/(2*np.linalg.norm(a,ord=2)**2/len(x)+reg)
    for _ in range(1500):
        slack=np.maximum(0,1-targets*(a@w))
        grad=-2*(a.T@(slack*targets))/len(x)
        grad[:-1]+=reg*w[:-1]
        w-=rate*grad
        if np.linalg.norm(grad)<1e-7: break
    return dict(algorithm='Linear SVM',mean=mean.tolist(),scale=scale.tolist(),weights=w.tolist())

def fit_forest(x,y,seed=42,trees=75):
    # CART trees with bootstrap samples, random feature subsets and Gini splits.
    rng=np.random.default_rng(seed)
    def node(ids,depth):
        n=len(ids)
        positives=int(y[ids].sum())
        if depth>=9 or n<8 or positives in (0,n):
            return positives/n
        best=None
        parent=2*positives*(n-positives)/n
        for j in rng.choice(x.shape[1],max(1,int(np.sqrt(x.shape[1]))),replace=False):
            order=ids[np.argsort(x[ids,j])]
            z=x[order,j]
            left=np.arange(1,n)
            right=n-left
            lp=np.cumsum(y[order])[:-1]
            rp=positives-lp
            gain=parent-2*lp*(left-lp)/left-2*rp*(right-rp)/right
            gain[(z[:-1]==z[1:])|(left<3)|(right<3)]=-1
            i=int(gain.argmax())
            if gain[i]>0 and (best is None or gain[i]>best[0]):
                best=(gain[i],int(j),float((z[i]+z[i+1])/2),order,i+1)
        if best is None: return positives/n
        _,j,cut,order,k=best
        return [j,cut,node(order[:k],depth+1),node(order[k:],depth+1)]
    return dict(algorithm='Random forest',trees=[node(rng.integers(len(y),size=len(y)),0) for _ in range(trees)])

def scores(model,x):
    x=np.atleast_2d(x)[:,:model['dimensions']]
    if model['algorithm']=='Linear SVM':
        w=np.array(model['weights'])
        margin=((x-model['mean'])/model['scale'])@w[:-1]+w[-1]
        # Bounded display score, not a calibrated probability.
        return 1/(1+np.exp(-np.clip(margin,-35,35)))
    def walk(tree,row):
        while isinstance(tree,list):
            j,cut,l,r=tree
            tree=l if row[j]<=cut else r
        return tree
    return np.array([sum(walk(t,row) for t in model['trees'])/len(model['trees']) for row in x])

def evaluate(y,s,threshold,types):
    pred=s>=threshold
    tn,fp,fn,tp=np.bincount(2*y+pred.astype(int),minlength=4).tolist()
    def recall(kind):
        mask=np.asarray(types)==kind
        return float(pred[mask].mean()) if mask.any() else None
    return dict(tn=tn,fp=fp,fn=fn,tp=tp,precision=tp/max(tp+fp,1),recall=tp/max(tp+fn,1),
                f1=2*tp/max(2*tp+fp+fn,1),accuracy=(tp+tn)/len(y),
                copy_recall=recall('copy-move'),splice_recall=recall('splice'))

def experiment(parts):
    x,y,_=parts['train']
    vx,vy,vt=parts['validation']
    tx,ty,tt=parts['test']
    models=[]
    for k in [4,x.shape[1]]:
        for fit in [fit_svm,fit_forest]:
            model=fit(x[:,:k],y)
            model['dimensions']=k
            val=scores(model,vx)
            thresholds=np.linspace(.05,.95,91)
            best=max(thresholds,key=lambda t:(evaluate(vy,val,t,vt)['f1'],-abs(.5-t)))
            model['threshold']=round(float(best),2)
            model['validation']=evaluate(vy,val,model['threshold'],vt)
            models.append(model)
    winner=max(range(len(models)),key=lambda i:models[i]['validation']['f1'])
    # Selection is complete before looking at test scores.
    comparisons=[]
    for m in models:
        result={k:m[k] for k in ('algorithm','dimensions','threshold','validation')}
        result['test']=evaluate(ty,scores(m,tx),m['threshold'],tt)
        comparisons.append(result)
    return models[winner],comparisons,winner
