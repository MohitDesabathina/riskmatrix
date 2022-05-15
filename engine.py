"""One-day loss analytics. All values are fractions unless explicitly labeled."""
import math
import numpy as np
from scipy.stats import norm,genpareto,chi2
from scipy.special import xlogy,stdtrit
from numba import njit

ASSETS=["Equity","Rates","Credit","Gold"]
SHOCKS={"Flight to safety":[-.09,.02,-.05,.03],"Inflation":[-.04,-.06,-.03,.05],
        "Liquidity squeeze":[-.12,-.03,-.1,-.04]}


def sample(seed,n=2000):
    rng=np.random.default_rng(seed)
    load=np.array([[1.,0,0,0],[-.2,.97,0,0],[.65,.15,.74,0],[.04,.2,.05,.97]])
    scale=np.array([.013,.005,.007,.009])
    changes=np.where(np.arange(n)%500>=385,2.5,1.)
    return (rng.normal(size=(n,4))@load.T)*scale*changes[:,None]*np.sqrt(4/rng.chisquare(6,(n,1)))+0.00012


def empirical(loss,c):
    if not 0<c<1 or len(loss)==0 or not np.isfinite(loss).all():
        raise ValueError("Invalid sample")
    ordered=np.sort(loss)[::-1]
    mass=round(len(loss)*(1-c),10)
    count=int(mass)
    q=ordered[min(count,len(loss)-1)]
    return float(q),float(q+np.maximum(loss-q,0).sum()/mass)


def normal(mu,cov,w,c):
    variance=w@cov@w
    if not variance>0:
        raise ValueError("Zero variance")
    sigma=np.sqrt(variance)
    z=norm.ppf(c)
    k=norm.pdf(z)/(1-c)
    margins=np.stack([-mu+factor*(cov@w)/sigma for factor in (z,k)])
    return margins@w,margins,margins*w


def tail(loss,c):
    threshold=np.quantile(loss,.9)
    excess=loss[loss>threshold]-threshold
    if len(excess)<50 or np.ptp(excess)<=0:
        raise ValueError("Insufficient tail variation")
    shape,_,scale=genpareto.fit(excess,floc=0)
    if not np.isfinite([shape,scale]).all() or scale<=0 or shape>=1:
        raise ValueError("Unstable tail fit")
    q=threshold+genpareto.isf((1-c)*len(loss)/len(excess),shape,scale=scale)
    es=q+(scale+shape*(q-threshold))/(1-shape)
    return (float(q),float(es)),float(shape)


def mc(seed,n,avg,sd,c,paired=True):
    rng=np.random.default_rng(seed)
    if paired=="stratified":
        u=(np.arange(n)+rng.uniform(1e-8,1-1e-8,n))/n
        return empirical(avg+sd*stdtrit(6,u)*math.sqrt(4/6),c)
    x=rng.standard_t(6,size=n//2 if paired else n)*math.sqrt(4/6)
    if paired:
        x=np.concatenate((x,-x))
    return empirical(avg+sd*x,c)


def forecast_numpy(loss,c,window=500):
    windows=np.lib.stride_tricks.sliding_window_view(loss,window)[:-1]
    factor=np.array([norm.ppf(c),norm.pdf(norm.ppf(c))/(1-c)])
    return windows.mean(1)[:,None]+windows.std(1,ddof=1)[:,None]*factor


@njit(cache=True)
def _rolling(loss,window,z,k):
    n=len(loss)-window
    result=np.empty((n,2))
    total=0.
    squares=0.
    for i in range(len(loss)):
        if i>=window:
            mean=total/window
            sd=math.sqrt(max(0.,(squares-total*mean)/(window-1)))
            result[i-window,0]=mean+sd*z
            result[i-window,1]=mean+sd*k
            total-=loss[i-window]
            squares-=loss[i-window]**2
        total+=loss[i]
        squares+=loss[i]**2
    return result


def forecast(loss,c,window=500):
    if not 2<=window<len(loss) or not 0<c<1 or not np.isfinite(loss).all():
        raise ValueError("Bad rolling sample")
    z=norm.ppf(c)
    return _rolling(np.ascontiguousarray(loss,dtype=float),window,z,norm.pdf(z)/(1-c))


def coverage(hit,prob):
    n=len(hit)
    if n<2 or not 0<prob<1:
        raise ValueError("Insufficient dates")
    raw=np.asarray(hit)
    if raw.ndim!=1 or not np.all((raw==0)|(raw==1)):
        raise ValueError("Expected binary indicators")
    h=raw.astype(int,copy=False)
    def ll(k,m,p):
        return float(xlogy(k,p)+xlogy(m-k,1-p))
    k=h.sum()
    uc=max(0.,2*(ll(k,n,k/n)-ll(k,n,prob)))
    cells=np.bincount(h[:-1]*2+h[1:],minlength=4).reshape(2,2)
    totals=cells.sum(1)
    ind=cc=None
    if min(totals)>0 and 0<h[1:].sum()<n-1:
        score=sum(ll(a,m,a/m) for a,m in zip(cells[:,1],totals))
        lr=max(0.,2*(score-ll(h[1:].sum(),n-1,h[1:].mean())))
        ind=float(chi2.sf(lr,1))
        cc=float(chi2.sf(lr+uc,2))
    return dict(count=int(k),n=n,expected=n*prob,kupiec=float(chi2.sf(uc,1)),
                independence=ind,conditional=cc,cells=cells.tolist())


def backtest(loss,pred,c):
    loss,pred=np.asarray(loss,float),np.asarray(pred,float)
    if (loss.ndim!=1 or pred.shape!=(len(loss),2) or not 0<c<1
            or not np.isfinite(loss).all() or not np.isfinite(pred).all()):
        raise ValueError("Expected finite aligned loss and forecast vectors")
    q,es=pred.T
    if len(q)!=len(loss) or len(q)<10 or np.any(es<q):
        raise ValueError("Incorrect forecasts")
    r=es-q-np.maximum(loss-q,0)/(1-c)
    hit=loss>q
    out=coverage(hit,1-c)
    indices=np.flatnonzero(hit)
    # Store only exceptions. Time indices are relative to the evaluation sample.
    starts=np.r_[True,np.diff(indices)!=1][:len(indices)]
    groups=starts.cumsum()
    lengths=np.bincount(groups)
    out["episodes"]=int(starts.sum())
    out["longest"]=int(lengths.max(initial=0))
    out["exceptions"]=[
        dict(day=int(i)+1,run=int(lengths[g]),loss=float(loss[i]),var=float(q[i]),
             es=float(es[i]),excess=float(loss[i]-q[i]))
        for i,g in zip(indices,groups,strict=True)
    ]
    n=len(r)
    centered=r-r.mean()
    lrv=(centered@centered+2*sum((1-j/6)*(centered[:-j]@centered[j:]) for j in range(1,6)))/n
    z=float(r.mean()/np.sqrt(lrv/n)) if lrv>1e-24 else None
    out.update(residual=float(r.mean()),z=z,esP=float(2*norm.sf(abs(z))) if z is not None else None)
    return out


def analyze(seed=21,equity=50,confidence=975,paths=20000):
    if not (1<=equity<=99 and 950<=confidence<=990 and 2000<=paths<=100000 and paths%2==0):
        raise ValueError("Invalid model settings")
    c=confidence/1000
    w=np.array([equity/100,*((1-equity/100)*np.array([.45,.35,.2]))])
    x=sample(seed)
    loss=-x@w
    measures,margins,components=normal(x.mean(0),np.cov(x,rowvar=False),w,c)
    evt,shape=tail(loss,c)
    trials=np.array([[mc(seed+1000+i,paths,loss.mean(),loss.std(ddof=1),c,pair)
                      for pair in (False,True,"stratified")] for i in range(24)])
    ratios=trials[:,0,:].var(0)/trials[:,1,:].var(0)
    stratified=trials[:,0,:].var(0)/trials[:,2,:].var(0)
    pred=forecast(loss,c)
    return dict(methods={"Historical":empirical(loss,c),"Gaussian":measures.tolist(),
            "Student-t MC":mc(seed+500,paths,loss.mean(),loss.std(ddof=1),c,"stratified"),"EVT":evt},
            shape=shape,weights=w.tolist(),margins=margins.tolist(),components=components.tolist(),
            stresses={k:(-w*np.array(v)).tolist() for k,v in SHOCKS.items()},ratio=ratios.tolist(),stratified=stratified.tolist(),
            test=backtest(loss[500:],pred,c),series=np.column_stack((loss[-180:],pred[-180:])).tolist())
