"""Semantic regression controls for the release source and interval rules."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import address_word_derivation as E
import allocator_loop_derivation as L
import release_source as R
import release_integer_bounds as I

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()

def check(bodies,out):
    out.mkdir(parents=True,exist_ok=False)
    specs=[
        ('zero-length-status','  v11:u64 = const() {"value":0}','  v11:u64 = const() {"value":9}'),
        ('alignment-only-eight','  v18:u64 = const() {"value":15}','  v18:u64 = const() {"value":7}'),
        ('overlap-treats-touching-as-overlap','  v74:bool = compare.lt(v53,v73)','  v74:bool = compare.le(v53,v73)'),
        ('overlap-loop-skips-row','  v97:u64 = const() {"value":1}','  v97:u64 = const() {"value":2}'),
        ('wrong-free-table-stride','  v66:u64 = const() {"value":16}','  v66:u64 = const() {"value":8}'),
        ('left-merge-subtracts-length','  v149:u64 = int.add.wrap(v139,v133)','  v149:u64 = int.sub.wrap(v139,v133)'),
        ('two-sided-removes-current-row','  v208:u64 = call(v181,v200)','  v208:u64 = call(v181,v187)'),
        ('capacity-allows-extra-row','  v260:bool = compare.ge(v120,v259)','  v260:bool = compare.gt(v120,v259)'),
        ('insertion-reverses-order','  v312:bool = compare.lt(v311,v291)','  v312:bool = compare.gt(v311,v291)'),
        ('insertion-copies-offset-as-length','  v344:u64 = call(v322,v337,v343)','  v344:u64 = call(v322,v337,v330)'),
        ('count-increases-by-two','  v362:u64 = const() {"value":1}','  v362:u64 = const() {"value":2}'),
        ('coalescing-keeps-wrong-index','  v444:u64 = call(v409,v437)','  v444:u64 = call(v409,v415)'),
        ('coalescing-advance-skips-pair','  v445:u64 = const() {"value":1}','  v445:u64 = const() {"value":2}'),
        ('invalid-narrow-arithmetic','  v66:u64 = const() {"value":16}','  v66:u8 = const() {"value":16}'),
        ('invalid-nan-integer','  v3:u64 = const() {"value":0}','  v3:u64 = const() {"value":NaN}'),
    ]
    source=bodies['so_extent_release'];rows=[]
    for i,(name,old,new)in enumerate(specs):
        needle=old.encode();replacement=new.encode();assert source.count(needle)==1
        changed=source.replace(needle,replacement);case=out/('%02d-%s'%(i,name));case.mkdir()
        (case/'original.hepta').write_bytes(source);(case/'mutated.hepta').write_bytes(changed)
        modified=dict(bodies);modified['so_extent_release']=changed
        error=None
        try:R.prove(modified)
        except ValueError as e:error=str(e)
        assert error is not None,'semantic control admitted: '+name
        row=dict(name=name,original=pin(source),mutated=pin(changed),old_fragment=old,
                 new_fragment=new,status='REJECTED_BY_SOURCE_SEMANTICS',rejection=error,
                 source_identity_lock_intentionally_bypassed=True)
        (case/'report.json').write_bytes(encoded(row));rows.append(row)

    def bound(lo,hi,tp='u64'):return E.V(tp,('var','interval'),lo,hi)
    interval_specs=[
        ('header-before-all-free-rows',bound(E.H+16,E.H+16),bound(E.H+2176,34742408),E.constant(8),True),
        ('same-word',E.constant(100),E.constant(100),E.constant(8),False),
        ('partial-byte-overlap',E.constant(100),E.constant(107),E.constant(8),False),
        ('next-word-touching-boundary',E.constant(100),E.constant(108),E.constant(8),True),
        ('previous-word-touching-boundary',E.constant(100),E.constant(92),E.constant(8),True),
        ('unknown-start',E.constant(100),bound(0,E.MAX),E.constant(8),False),
        ('unknown-length',E.constant(100),E.constant(0),bound(0,E.MAX),False),
        ('write-may-wrap',E.constant(100),E.constant(E.MAX-3),E.constant(8),False),
        ('read-may-wrap',E.constant(E.MAX-3),E.constant(0),E.constant(8),False),
        ('negative-lower-bound',E.constant(100),bound(-1,20),E.constant(8),False),
        ('narrow-address-type',E.constant(100),bound(0,20,'u8'),E.constant(8),False),
        ('nonintegral-bound',E.constant(100),bound(0.0,20),E.constant(8),False),
    ]
    interval_rows=[]
    for name,read,write,length,expected in interval_specs:
        actual=L.unsigned_interval_separation(read,write,length);assert actual is expected
        interval_rows.append(dict(name=name,read=L.payload(read),write=L.payload(write),
            length=L.payload(length),expected_disjoint=expected,actual_disjoint=actual))
    owner=E.variable('owner','mutbuf');other=E.variable('other-owner','mutbuf')
    address=E.constant(E.H+16);value=E.constant(4)
    same=L.Memory([(owner,address,value)]);same.write(owner,bound(E.H+2176,34742408),E.constant(8),('word',('const',7)),'test')
    assert same.read(owner,address)==value and same.alias_checks[-1]['basis']=='nonwrapping unsigned interval enclosure'
    uncertain=L.Memory([(owner,address,value)]);uncertain.write(other,bound(E.H+2176,34742408),E.constant(8),('word',('const',7)),'test')
    assert uncertain.read(owner,address).term[0]=='word64' and not uncertain.alias_checks

    # Deliberately perturb a nonnegative conclusion by one, while retaining
    # the same premises and weights. Exact algebra must reject it.
    derived=I.prove()['derivations'];rejected=0
    for row in derived:
        bad=I.add(row['target_nonnegative'],I.c(1))
        try:I.Derivations().claim(row['name'],bad,row['hypotheses_nonnegative'],
                row['nonnegative_integer_weights'],row['hypotheses_zero'],row['signed_integer_equality_weights'])
        except AssertionError:rejected+=1
    assert rejected==25
    # The scanning domain includes an exhausted j=S+1. It is not an
    # additional valid free-row address: neither exhaustion path reads it.
    slots=65536;count=slots+1;pool=64*slots+16;q=32;n=16
    previous_end=None
    for i in range(count):
        begin,length=64*i,16;end=begin+length
        assert begin%16==length%16==0 and 0<=begin<end<=pool
        assert previous_end is None or previous_end<begin
        assert end<=q or q+n<=begin
        assert end!=q and begin!=q+n
        previous_end=end
    assert 16<=q<q+n<=64 and count==65537 and pool<=1<<30
    owner=E.variable('owner','mutbuf');s=E.constant(slots);f=E.constant(count)
    freebase=R.base(s)
    initial=[(owner,R.physical(E.constant(16)),s),
             (owner,R.physical(E.constant(24)),E.constant(pool)),
             (owner,R.physical(E.constant(32)),f)]
    traces={}
    for label,cuts in [('b5',['b5','b10']),('b10',['b10','b24'])]:
        trace=L.segment(source,[owner,E.constant(q),E.constant(n),freebase,f,f],
            L.callsignatures(bodies),R.SUMMARY,start=label,cuts=cuts,initial=initial)
        assert len(trace['paths'])==1 and not trace['paths'][0]['writes']
        path=trace['paths'][0]
        if label=='b5':
            assert path['kind']=='cut'and path['target']=='b10'and not path['events']
            assert all(L.same(a,b)for a,b in zip(path['arguments'],[owner,E.constant(q),E.constant(n),freebase,f,E.constant(0)]))
        else:
            assert path['kind']=='return'and L.same(path['value'],E.constant(9))
            assert len(path['events'])==1 and path['events'][0]['callee']=='so_uget'
            assert L.same(path['events'][0]['arguments'][1],E.constant(16))
        raw=encoded(L.payload(trace));(out/('exhausted-'+label+'.json')).write_bytes(raw);traces[label]=pin(raw)
    original_bound=R.bounded
    def narrowed(name,lo,hi):
        return original_bound(name,lo,65536 if name=='index'else hi)
    R.bounded=narrowed;domain_rejection=None
    try:R.prove(bodies)
    except ValueError as error:domain_rejection=str(error)
    finally:R.bounded=original_bound
    assert domain_rejection=='scan-index domain includes the maximum exhausted counter'
    exhausted=dict(S=slots,F=count,P=pool,q=q,n=n,all_65537_free_rows_checked=True,
        all_rows_sorted_aligned_in_bounds_disjoint_from_released_interval=True,
        release_inside_first_allocated_gap=True,complete_actual_source_cut_segments=traces,
        no_exhausted_row_memory_access=True,native_executed=False)
    report=dict(schema='heptatorch.extent-release.controls.v2',status='PASS_ALL_RELEASE_CONTROLS',
        semantic_source_mutations=rows,semantic_source_mutation_count=len(rows),
        interval_rules=interval_rows,interval_rule_case_count=len(interval_rows),
        same_owner_header_frame_preserved=True,distinct_symbolic_owner_not_assumed_disjoint=True,
        perturbed_universal_integer_conclusions_rejected=rejected,
        maximum_exhausted_scan=exhausted,
        narrowed_model_domain_rejected=dict(old_index_range=[0,65536],
            required_index_range=[0,65537],rejection=domain_rejection),
        native_executed=False,source33_admitted=False,whole_original35_qualified=False)
    (out/'report.json').write_bytes(encoded(report));return report

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--basis',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    bodies={n:(a.basis/(n+'-runtime.hepta')).read_bytes()for n in ('so_extent_release','so_extent_remove','so_uget','so_uput')}
    r=check(bodies,a.output);print(json.dumps(dict(status=r['status'],source_controls=r['semantic_source_mutation_count'],interval_cases=r['interval_rule_case_count'],affine_controls=r['perturbed_universal_integer_conclusions_rejected'],report=pin((a.output/'report.json').read_bytes())),sort_keys=True))
