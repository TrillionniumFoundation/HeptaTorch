#!/usr/bin/env python3
"""Independent integer model of the proposed four-active-axis selector and decoder."""
import hashlib,itertools,json,math
from pathlib import Path
OUT=Path('/dev/shm/heptatorch-fouraxis-prior-model-c10d-v1')
CAP=262144
LIMIT=1<<29
def need(x,m):
    if not x:raise AssertionError(m)
def plan(shape,strides):
    need(len(shape)==len(strides)==4 and all(x>=2 for x in shape) and all(x>0 for x in strides),'four positive active axes')
    count=math.prod(shape);span=sum((n-1)*s for n,s in zip(shape,strides))
    need(count<=CAP and span<LIMIT,'admitted count and physical span bounds')
    weights=[math.prod(shape[i+1:])for i in range(4)]
    small0,small1,pair0,pair1=sorted(range(4),key=lambda i:(shape[i],i))
    k,l,m,n=(shape[i]for i in (small0,small1,pair0,pair1))
    c,d,a,b=(strides[i]for i in (small0,small1,pair0,pair1))
    cw,dw,u,v=(weights[i]for i in (small0,small1,pair0,pair1))
    g=math.gcd(a,b)
    if m>b//g:
        if n>a//g:return None
        a,b=b,a;m,n=n,m;u,v=v,u
    B=b//g
    need(2<=m<=B and math.gcd(a//g,B)==1,'oriented injective pair and nonzero inverse modulus')
    inverse=pow(a//g,-1,B)
    need(k*l<=512 and (k*l)**2<=count,'at most512 decoder planes')
    M,N=m-1,n-1
    collision_probes=0
    for ed in range(l):
        dc_range=range(1,k)if ed==0 else range(-(k-1),k)
        for ec in dc_range:
            collision_probes+=1
            R=abs(c*ec+d*ed)
            T=a*M+b*N+R
            need(T<=span<LIMIT and 2*N*b<2*LIMIT,'complete admitted arithmetic bounds')
            if T%g:continue
            q=T//g
            need(q*inverse<1<<58,'entire unreduced modular multiplication bound')
            residue=(q*inverse)%B
            lower=max(0,(T-2*N*b+a-1)//a)
            upper=min(2*M,T//a)
            first=residue+max(0,(lower-residue+B-1)//B)*B
            if first<=upper:return None
    need(collision_probes==2*k*l-k-l,'whole sign-symmetry difference population')
    return (a,m,u,b,n,v,c,k,cw,d,l,dw,g,B,inverse,count,span)
def decode(plan,offset):
    a,m,u,b,n,v,c,k,cw,d,l,dw,g,B,inverse,count,span=plan
    if not 0<=offset<=span:return 0
    values=[]
    for ed in range(l):
        for ec in range(k):
            plane=c*ec+d*ed
            if offset<plane:continue
            t=offset-plane
            if t%g:continue
            x=((t//g)*inverse)%B
            if x>=m or a*x>t:continue
            remainder=t-a*x
            if remainder%b:continue
            y=remainder//b
            if y>=n:continue
            result=x*u+y*v+ec*cw+ed*dw+1
            need(1<=result<=count,'synchronous original canonical weights')
            values.append(result)
    need(len(values)<=1,'no ambiguous accepted decoder result')
    return values[0]if values else 0
def brute(shape,strides):
    rows={}
    duplicate=False
    for index,coord in enumerate(itertools.product(*(range(n)for n in shape))):
        address=sum(x*s for x,s in zip(coord,strides))
        if address in rows:duplicate=True
        rows[address]=index+1
    return duplicate,rows
def main():
    need(not OUT.exists(),'fresh independent source model output');OUT.mkdir()
    geometries=accepted=rejected=addresses=holes=0
    for shape in itertools.product(range(2,4),repeat=4):
        for strides in itertools.product(range(1,9),repeat=4):
            geometries+=1;p=plan(shape,strides);duplicate,expected=brute(shape,strides)
            need((p is not None)==(not duplicate),'exact injectivity iff independent complete addresses')
            if p is None:rejected+=1;continue
            accepted+=1
            for offset in range(p[-1]+1):
                value=decode(p,offset);need(value==expected.get(offset,0),'entire admitted physical span and all holes')
                addresses+=1;holes+=value==0
            need(decode(p,-1)==decode(p,p[-1]+1)==0,'outside span')
    selected=[]
    examples=[((2,2,2,2),(2,3,4,8)),((2,2,2,2),(2,2,4,8)),((2,2,2,2),(1,3,268435447,268435449)),((16,16,16,64),(16384,1024,64,1))]
    for shape,strides in examples:
        p=plan(shape,strides)
        row={'shape':shape,'strides':strides,'count':math.prod(shape),'span':sum((n-1)*s for n,s in zip(shape,strides)),'accepted':p is not None}
        if math.prod(shape)<=16:
            duplicate,expected=brute(shape,strides);need((p is not None)==(not duplicate),'selected complete address oracle')
            if p:
                for offset,wanted in expected.items():need(decode(p,offset)==wanted,'selected complete logical address map')
            row['complete_logical_addresses_enumerated']=len(expected)
        elif p:
            offsets=[0,1,63,64,255,256,4095,4096,65535,65536,262142,262143]
            for offset in offsets:need(decode(p,offset)==offset+1,'selected canonical capacity boundary')
            row['canonical_capacity_sampled_offsets']=offsets
        selected.append(row)
    need(geometries==65536 and accepted+rejected==geometries,'complete stated finite domain')
    report={'schema':'heptatorch.prior.four-active-axis-independent-integer-model.v1','status':'PASS_STATED_FINITE_INTEGER_MODEL_AND_DESIGN_BOUND_REVIEW_ONLY','complete_domain':{'shape_each_axis':[2,3],'stride_each_axis':list(range(1,9)),'geometries':geometries,'injective_accepted':accepted,'colliding_rejected':rejected,'complete_accepted_physical_offsets_checked':addresses,'holes_checked':holes},'selected_additional_cases':selected,'design_proof_notes':['k<=l<=m<=n implies (k*l)^2<=k*l*m*n<=262144, hence k*l<=512.','Positive dw with both signs of dz, plus dw=0 and positive dz, represents every nonzero small-axis difference up to sign.','The pair difference box is centrally symmetric; use R=abs(c*dz+d*dw), including R=0.','Translate pair differences by M,N to obtain aX+bY=aM+bN+R with 0<=X<=2M and 0<=Y<=2N.','T<=fullspan<available<=2^29 after complete geometry admission; do not assert T<fullspan.','Pair orientation carries both canonical weights and guarantees 2<=m<=B and invertibility.'],'HIA_implementation_verified':False,'Torch_executed':False,'native_executed':False,'candidate_numerical_qualification':False,'full_pytorch_rewrite_complete':False}
    (OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ('status','complete_domain','native_executed','Torch_executed')},sort_keys=True))
if __name__=='__main__':main()
