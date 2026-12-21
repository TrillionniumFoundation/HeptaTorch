"""Exact original coordinate/Jacobian helper bodies, selected without drivers."""
import math,itertools

def need(v,m):
 if not v:raise ValueError(m)

def linear(index,shape):
 need(len(index)==len(shape),"independent index rank")
 out=0
 for i,n in zip(index,shape):need(0<=i<n,"independent index bounds");out=out*n+i
 return out

def infer(a,b):
 need(1<=len(a)<=4 and 1<=len(b)<=4,"literal low-rank matrix input")
 ak=a[-1];bk=b[0] if len(b)==1 else b[-2]
 need(ak==bk,"inner dimension")
 ab=a[:-2] if len(a)>1 else [];bb=b[:-2] if len(b)>1 else []
 size=max(len(ab),len(bb));aa=[1]*(size-len(ab))+ab;bbb=[1]*(size-len(bb))+bb;batch=[]
 for x,y in zip(aa,bbb):
  need(x==y or x==1 or y==1,"independent broadcast");batch.append(y if x==1 else x)
 m=1 if len(a)==1 else a[-2];n=1 if len(b)==1 else b[-1]
 shape=batch+([] if len(a)==1 else [m])+([] if len(b)==1 else [n])
 return shape,batch,m,n,ak

def independent(a,b,av,bv,seed):
 shape,batch,m,n,k=infer(a,b);out=[0]*math.prod(shape);ga=[0]*len(av);gb=[0]*len(bv)
 ob=itertools.product(*(range(s) for s in batch))
 for bi in ob:
  ai=tuple(0 if d==1 else q for d,q in zip(a[:-2],bi[len(batch)-len(a[:-2]):])) if len(a)>1 else ()
  bj=tuple(0 if d==1 else q for d,q in zip(b[:-2],bi[len(batch)-len(b[:-2]):])) if len(b)>1 else ()
  for r in range(m):
   for c in range(n):
    yi=bi+(() if len(a)==1 else (r,))+(() if len(b)==1 else (c,));j=linear(yi,shape)
    for z in range(k):
     ax=linear((z,) if len(a)==1 else ai+(r,z),a);bx=linear((z,) if len(b)==1 else bj+(z,c),b)
     out[j]+=av[ax]*bv[bx];ga[ax]+=seed[j]*bv[bx];gb[bx]+=seed[j]*av[ax]
 return shape,out,ga,gb
