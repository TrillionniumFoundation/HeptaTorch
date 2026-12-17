#!/usr/bin/env python3
"""Independent address enumeration checks of the two-axis integer theorem; source-only."""
import hashlib,itertools,json,math,time
from pathlib import Path
MASK=(1<<64)-1
MAXIMUM=1<<29
def inverse(a,mod):
    assert 0<a<=MAXIMUM and 1<mod<=MAXIMUM
    r0,r1,t0,t1=mod,a%mod,0,1
    while r1:
        assert 0<r1<=r0<=mod and 0<=t0<mod and 0<=t1<mod
        q,r2=divmod(r0,r1);product=q*t1
        assert product<1<<58
        value=product%mod
        difference=(t0-value)&MASK
        adjustment=(mod-((value-t0)&MASK))&MASK
        t2=difference if t0>=value else adjustment
        assert 0<=t2<mod and t2==(t0-q*t1)%mod
        r0,r1,t0,t1=r1,r2,t1,t2
    return t0 if r0==1 and 0<t0<mod else 0
def plan(m,n,a,b,available):
    if not(2<=m and 2<=n and m*n<=262144 and a>0 and b>0 and 0<available<=MAXIMUM):return None
    if (m-1)*a+(n-1)*b>=available:return None
    g=math.gcd(a,b)
    if not(m<=b//g or n<=a//g):return None
    u,v=n,1
    if m>b//g:m,n,a,b,u,v=n,m,b,a,v,u
    mod=b//g;inv=inverse(a//g,mod)
    assert 1<mod and m<=mod and inv==pow(a//g,-1,mod)
    return m,n,a,b,u,v,g,mod,inv,available,m*n
def decode(p,offset):
    m,n,a,b,u,v,g,mod,inv,available,count=p
    if not 0<=offset<available or offset%g:return None
    product=(offset//g)*inv;assert product<1<<58
    x=product%mod
    if x>=m:return None
    at=x*a;assert at<1<<47
    if at>offset:return None
    y,rem=divmod(offset-at,b)
    if rem or y>=n:return None
    first,second=x*u,y*v
    assert first<1<<36 and second<1<<36
    result=first+second
    return result if result<count else None
def main():
    start=time.monotonic();geometries=0;accepted=0;rejected=0;checks=0;holes=0;maximum_product=0
    for m,n,a,b in itertools.product(range(2,9),range(2,9),range(1,25),range(1,25)):
        addresses=[i*a+j*b for i in range(m)for j in range(n)];available=max(addresses)+4
        expected={at:index for index,at in enumerate(addresses)};injective=len(expected)==m*n
        p=plan(m,n,a,b,available)
        assert (p is not None)==injective,(m,n,a,b,'exact collision theorem')
        geometries+=1
        if p is None:rejected+=1;continue
        accepted+=1
        for offset in range(available+2):
            actual=decode(p,offset);assert actual==expected.get(offset),(m,n,a,b,offset,actual,expected.get(offset))
            checks+=1;holes+=actual is None
    boundaries=[(2,2,3,MAXIMUM-4,MAXIMUM),(2,2,MAXIMUM//2-3,MAXIMUM//2-1,MAXIMUM),
                (512,512,2,1023,2*511+1023*511+1),(131072,2,2,262145,2*131071+262145+1),
                (2,131072,262145,2,2*131071+262145+1),(3,2,6,10,23)]
    boundary_rows=[]
    for m,n,a,b,available in boundaries:
        addresses=[i*a+j*b for i in range(m)for j in range(n)]
        expected={at:index for index,at in enumerate(addresses)};assert len(expected)==m*n
        p=plan(m,n,a,b,available);assert p is not None
        for offset,wanted in expected.items():assert decode(p,offset)==wanted;checks+=1
        for offset in [-1,available,available+1]:assert decode(p,offset)is None
        tested_holes=0
        for offset in range(min(available,1024)):
            assert decode(p,offset)==expected.get(offset);checks+=1;tested_holes+=offset not in expected
        largest=max((offset//p[6])*p[8]for offset in expected);maximum_product=max(maximum_product,largest)
        boundary_rows.append(dict(shape=[m,n],strides=[a,b],available=available,visible_addresses=len(expected),
            sampled_holes=tested_holes,maximum_actual_modular_product=largest,orientation=[p[0],p[1],p[2],p[3]]))
    assert plan(513,512,2,1027,MAXIMUM)is None
    assert plan(3,2,2,4,20)is None
    assert plan(3,2,2,3,7)is None
    assert plan(3,2,0,3,20)is None
    assert plan(3,2,2,3,MAXIMUM+1)is None
    report=dict(status='PASS_ENUMERATED_TWO_AXIS_INTEGER_GEOMETRY_AND_DECODE_MODEL_ONLY',
        exhaustive_geometries=geometries,accepted_injective=accepted,rejected_overlapping=rejected,
        complete_or_sampled_address_checks=checks,exhaustive_hole_rejections=holes,boundaries=boundary_rows,
        maximum_observed_modular_product=maximum_product,proved_modular_product_strict_bound=1<<58,
        negative_controls=['overlapping input','zero active stride','insufficient storage','logical count262656','storage beyond1GiB'],
        source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),elapsed_seconds=time.monotonic()-start,
        actual_HIA_executed=False,actual_native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    path=Path(__file__).with_name('math-model-report.json');path.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
