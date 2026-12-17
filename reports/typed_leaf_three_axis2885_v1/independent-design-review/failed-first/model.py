"""Independent integer review of a proposed three-axis layout; no HIA/Torch.

The exhaustive oracle enumerates logical coordinates directly. The candidate
uses the proposed difference-vector congruence test and bounded pair decoder.
No tensor, storage allocation, or native runtime is executed by this program.
"""
import hashlib
import itertools
import json
import math
from pathlib import Path
import time
import traceback

CAP = 262144
AVAILABLE_MAX = 1 << 29
U64_MAX = (1 << 64) - 1
OUT = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def dense_weights(shape):
    result, count = [], 1
    for size in reversed(shape):
        result.insert(0, count)
        count *= size
    return result


def pair_plan(m, n, a, b):
    g = math.gcd(a,b)
    if not (m <= b//g or n <= a//g):
        return None
    flipped = m > b//g
    if flipped:
        m,n,a,b = n,m,b,a
    modulus = b//g
    need(m <= modulus, 'selected exact pair orientation')
    inverse = 0 if modulus == 1 else pow(a//g,-1,modulus)
    return dict(m=m,n=n,a=a,b=b,g=g,modulus=modulus,inverse=inverse,flipped=flipped)


def pair_decode(plan, p, metrics):
    if p % plan['g']:
        return None
    product = (p//plan['g']) * plan['inverse']
    need(product < 1 << 58, 'complete bounded pair modular product')
    metrics['max_pair_modular_product'] = max(metrics['max_pair_modular_product'],product)
    x = 0 if plan['modulus'] == 1 else product % plan['modulus']
    if x >= plan['m']:
        return None
    ax = plan['a']*x
    if ax > p:
        return None
    remain = p-ax
    if remain % plan['b']:
        return None
    y = remain//plan['b']
    if y >= plan['n']:
        return None
    return (y,x) if plan['flipped'] else (x,y)


def candidate(shape, strides, available, metrics):
    need(len(shape)==len(strides)==3 and all(x>=2 for x in shape) and all(x>0 for x in strides),
         'exactly three nonempty active positive-stride axes')
    need(math.prod(shape)<=CAP and 0<available<=AVAILABLE_MAX, 'original checked count and physical element domain')
    span = sum((size-1)*stride for size,stride in zip(shape,strides))
    need(span < available, 'complete original span proof precedes bounded arithmetic claims')
    zaxis = min(range(3),key=lambda x:shape[x])
    axes = [x for x in range(3) if x!=zaxis]
    m,n,k = shape[axes[0]],shape[axes[1]],shape[zaxis]
    a,b,c = strides[axes[0]],strides[axes[1]],strides[zaxis]
    need(2<=k<=64 and 65**3>CAP>=64**3,'minimum extent bound from full count cap')
    M,N,g = m-1,n-1,math.gcd(a,b)
    pair = pair_plan(m,n,a,b)
    if pair is None:
        return dict(accepted=False,reason='plane_collision',d=0,x=b//g,y=-(a//g),axes=axes,zaxis=zaxis)
    B = b//g
    inverse = 0 if B==1 else pow(a//g,-1,B)
    records=[]
    for d in range(1,k):
        metrics['difference_checks']+=1
        T = c*d+a*M+b*N
        need(0<T<=span<AVAILABLE_MAX,'entire shifted difference target bound')
        if T%g:
            metrics['nondivisible_targets']+=1
            records.append(dict(d=d,T=T,divisible=False))
            continue
        twice = 2*N*b
        need(twice<1<<30,'twice complete plane extent bound')
        L = 0 if T<=twice else (T-twice+a-1)//a
        U = min(2*M,T//a)
        if L>U:
            records.append(dict(d=d,T=T,divisible=True,L=L,U=U,empty_interval=True))
            continue
        if B==1:
            metrics['modulus_one_intervals']+=1
        product = (T//g)*inverse
        need(product<1<<58,'entire congruence modular product bound')
        metrics['max_collision_modular_product']=max(metrics['max_collision_modular_product'],product)
        residue = 0 if B==1 else product%B
        # All subtraction operands are explicitly nonnegative. Do not use r-L
        # in unsigned HIA and do not evaluate ceil on a negative numerator.
        delta_numerator = residue+B-(L%B)
        need(0<=delta_numerator<2*B and delta_numerator<1<<30,'unsigned-safe first-residue numerator')
        first = L+delta_numerator%B
        need(first>=L and (first-residue)%B==0 and first<L+B,'first complete residue-class member')
        row=dict(d=d,T=T,divisible=True,L=L,U=U,B=B,residue=residue,first=first,modular_product=product)
        records.append(row)
        if first<=U:
            v=(T-a*first)//b
            need(0<=first<=2*M and 0<=v<=2*N and a*first+b*v==T,'complete actual bounded collision witness')
            return dict(accepted=False,reason='third_axis_collision',d=d,x=first-M,y=v-N,
                        axes=axes,zaxis=zaxis,records=records)
    return dict(accepted=True,shape=list(shape),strides=list(strides),available=available,span=span,
                axes=axes,zaxis=zaxis,k=k,c=c,pair=pair,weights=dense_weights(shape),records=records)


def decode(plan,p,metrics):
    if p<0 or p>=plan['available']:
        return None
    found=None
    for z in range(plan['k']):
        metrics['decode_attempts']+=1
        cz=plan['c']*z
        need(cz<=plan['span']<AVAILABLE_MAX,'third-axis subtraction term bounded by complete span')
        if p<cz:
            continue
        pair=pair_decode(plan['pair'],p-cz,metrics)
        if pair is None:
            continue
        coordinates=[0,0,0]
        coordinates[plan['axes'][0]],coordinates[plan['axes'][1]]=pair
        coordinates[plan['zaxis']]=z
        index=sum(x*w for x,w in zip(coordinates,plan['weights']))
        need(0<=index<math.prod(plan['shape'])<=CAP,'correct whole logical output coordinate')
        need(found is None,'full three-axis injectivity gives at most one decoded triple')
        found=(index,coordinates)
    return found


def witness_points(shape,strides,decision):
    axes,zaxis=decision['axes'],decision['zaxis']
    x,y,d=decision['x'],decision['y'],decision['d']
    first,second=[0,0,0],[0,0,0]
    first[axes[0]],first[axes[1]]=max(x,0),max(y,0)
    second[axes[0]],second[axes[1]]=max(-x,0),max(-y,0)
    second[zaxis]=d
    need(first!=second and all(0<=v<s for v,s in zip(first,shape))
         and all(0<=v<s for v,s in zip(second,shape)),'both actual collision points lie inside the full box')
    need(sum(v*s for v,s in zip(first,strides))==sum(v*s for v,s in zip(second,strides)),
         'both complete original physical coordinates collide')
    return first,second


def oracle(shape,strides):
    result={}
    weights=dense_weights(shape)
    for coordinates in itertools.product(*[range(size) for size in shape]):
        p=sum(x*s for x,s in zip(coordinates,strides))
        index=sum(x*w for x,w in zip(coordinates,weights))
        result.setdefault(p,[]).append((index,list(coordinates)))
    return result


def old_sorted_sufficient(shape,strides):
    span=0
    for stride,size in sorted(zip(strides,shape)):
        if stride<=span:
            return False
        span+=(size-1)*stride
    return True


def run_one(shape,strides,metrics,transcript,all_holes=True,extra_probes=()):
    span=sum((size-1)*stride for size,stride in zip(shape,strides))
    available=min(AVAILABLE_MAX,span+4)
    actual=candidate(shape,strides,available,metrics)
    expected=oracle(shape,strides)
    injective=len(expected)==math.prod(shape)
    need(actual['accepted']==injective,'Diophantine decision equals the full coordinate oracle')
    metrics['geometries']+=1
    metrics['enumerated_logical_addresses']+=math.prod(shape)
    if not injective:
        witness=witness_points(shape,strides,actual)
        metrics['rejected']+=1
        transcript.update(json.dumps([shape,strides,False,actual['reason'],witness],separators=(',',':')).encode()+b'\n')
        return dict(shape=list(shape),strides=list(strides),accepted=False,reason=actual['reason'],witness=witness)
    metrics['accepted']+=1
    metrics['accepted_beyond_old_sorted']+=not old_sorted_sufficient(shape,strides)
    metrics['flipped_pair_decoders']+=actual['pair']['flipped']
    probes=list(range(available)) if all_holes else sorted(expected)
    probes.extend([-1,available,U64_MAX,*extra_probes])
    geometry_digest=hashlib.sha256()
    for p in probes:
        result=decode(actual,p,metrics)
        want=expected.get(p)
        need((result is None)==(want is None),'every physical hole and every actual element decoded exactly')
        if want is not None:
            need(len(want)==1 and result==want[0],'both exact logical index and axis coordinate match direct enumeration')
        metrics['decoded_physical_offsets']+=1
        metrics['decoded_holes']+=result is None
        geometry_digest.update(json.dumps([p,result],separators=(',',':')).encode()+b'\n')
    summary=dict(shape=list(shape),strides=list(strides),accepted=True,available=available,
                 selected_third_axis=actual['zaxis'],pair_flipped=actual['pair']['flipped'],
                 beyond_old_sorted=not old_sorted_sufficient(shape,strides),
                 all_in_domain_physical_offsets_examined=all_holes,
                 decoded_probes=len(probes),complete_decode_transcript_sha256=geometry_digest.hexdigest(),
                 difference_checks=actual['records'])
    transcript.update(json.dumps(summary,sort_keys=True,separators=(',',':')).encode()+b'\n')
    return summary


def main():
    start=time.monotonic()
    source=Path(__file__).read_bytes()
    metrics={name:0 for name in ['geometries','enumerated_logical_addresses','accepted','rejected',
        'accepted_beyond_old_sorted','flipped_pair_decoders','difference_checks','nondivisible_targets',
        'modulus_one_intervals','decode_attempts','decoded_physical_offsets','decoded_holes',
        'max_pair_modular_product','max_collision_modular_product']}
    transcript=hashlib.sha256()
    report=dict(schema='heptatorch.three-active-axis.independent-integer-design-review.v1',
                status='FAIL_INDEPENDENT_INTEGER_DESIGN_REVIEW',native_HIA_executed=False,Torch_executed=False,
                candidate_production_implemented=False,actual_tensor_qualification=False,full_pytorch_rewrite_complete=False)
    try:
        for shape in itertools.product(range(2,6),repeat=3):
            for strides in itertools.product(range(1,13),repeat=3):
                run_one(shape,strides,metrics,transcript)
        need(metrics['geometries']==110592,'complete explicitly bounded Cartesian geometry population')
        base_metrics=dict(metrics)
        examples=[]
        for shape,strides in [((2,2,2),(2,3,4)),((3,3,2),(4,6,9)),((2,2,2),(4,6,3)),
                              ((2,2,2),(3,2,536870905)),((64,64,64),(2000003,3000017,3500021))]:
            for permutation in itertools.permutations(range(3)):
                s=tuple(shape[i] for i in permutation);t=tuple(strides[i] for i in permutation)
                row=run_one(s,t,metrics,transcript,all_holes=max(t)<100,
                            extra_probes=[0,1,sum((a-1)*b for a,b in zip(s,t))])
                row['axis_permutation']=permutation
                examples.append(row)
        # The noncoprime positive witness would be rejected if floor(T/g)
        # silently replaced the required divisibility branch.
        need(candidate((3,3,2),(4,6,9),24,metrics)['accepted'], 'odd/even plane separation is accepted')
        need(candidate((2,2,2),(2,3,4),14,metrics)['accepted'], 'minimal unsorted three-axis injection')
        need(Path(__file__).read_bytes()==source,'whole independent source unchanged')
        report.update(status='PASS_BOUNDED_EXHAUSTIVE_GEOMETRY_AND_EXACT_DECODER_DESIGN_ONLY',
            source=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
            exhaustive_domain=dict(extents=[2,3,4,5],strides=list(range(1,13)),geometries=110592,
                                   all_original_coordinates_and_all_accepted_span_holes=True),
            exhaustive_metrics=base_metrics,complete_metrics=metrics,large_and_permuted_cases=examples,
            complete_ordered_transcript_sha256=transcript.hexdigest(),
            count_cap=CAP,minimum_extent_max=64,available_max=AVAILABLE_MAX,
            max_modular_product_exclusive=1<<58,elapsed_seconds=time.monotonic()-start,
            proof_scope='exact mathematical design plus bounded independent integer enumeration; no HIA/native/Owner claims',
            HIA_unsigned_branch_requirements=['check T modulo gcd before division',
                'clamp T <= 2*N*b before subtraction for L', 'handle modulus one without inverse',
                'reject L > U before first-residue test', 'compute first residue without unsigned r-L',
                'check p >= c*z before subtraction', 'retain actual canonical output-stride weights'])
    except BaseException:
        report.update(error=traceback.format_exc(),metrics_at_failure=metrics,
                      transcript_before_failure_sha256=transcript.hexdigest(),elapsed_seconds=time.monotonic()-start)
        (OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
        raise
    (OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps(dict(status=report['status'],metrics=metrics,elapsed_seconds=report['elapsed_seconds']),sort_keys=True))

if __name__=='__main__':
    main()
