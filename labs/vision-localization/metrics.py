import numpy as np

def canonical(box,cell):
    x1,y1,x2,y2=map(float,box);cy,cx=divmod(cell,2)
    return (min(x1,x2)*32+cx*32,min(y1,y2)*32+cy*32,max(x1,x2)*32+cx*32,max(y1,y2)*32+cy*32)

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0.

def average_precision(pred,truth,threshold):
    # pred = (confidence,image,class,box), truth = (image,class,box)
    aps=[]
    for c in range(10):
        gt={}
        for image,label,box in truth:
            if label==c:gt.setdefault(image,[]).append(box)
        count=sum(map(len,gt.values()))
        if not count:continue
        matched=set();tp=[]
        for score,image,label,box in sorted((p for p in pred if p[2]==c),key=lambda p:-p[0]):
            candidates=[(iou(box,b),i) for i,b in enumerate(gt.get(image,[])) if (image,i) not in matched]
            best=max(candidates,default=(0,-1))
            ok=best[0]>=threshold
            tp.append(int(ok))
            if ok:matched.add((image,best[1]))
        if not tp:aps.append(0.);continue
        t=np.cumsum(tp);r=t/count;p=t/np.arange(1,len(t)+1)
        r=np.r_[0,r,1];p=np.r_[0,p,0]
        p=np.maximum.accumulate(p[::-1])[::-1]
        aps.append(float(np.sum(np.diff(r)*p[1:])))
    return float(np.mean(aps)) if aps else 0.
