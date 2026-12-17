"""Independent full-source and actual internal-plan call-site review only."""
import ast
import hashlib
import json
from pathlib import Path
import re

PARENT = Path('/dev/shm/heptatorch-hole2894-ci-c10d-v1/new-cold-chain-v1/cold/aggregate.hepta')
CHILD = Path('/dev/shm/heptatorch-holeleaf2895-c10d-v1/source-check-v1/aggregate.hepta')
PRODUCER = Path('/dev/shm/heptatorch-holeleaf2895-c10d-v1/repo/tools/current_runtime/typed_leaf_hole2894_v1')
HERE = Path(__file__).resolve().parent
FN = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(rb'"function"\s*:\s*"([^"]+)"')


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def table(raw, count):
    matches=list(FN.finditer(raw)); result={m[1].decode():m[0] for m in matches}
    assert len(matches)==len(result)==len(re.findall(rb'^fn ',raw,re.M))==count
    return result


def main():
    inputs={str(path):path.read_bytes() for path in (PARENT,CHILD,PRODUCER/'compose.py',PRODUCER/'kernels.hepta')}
    a,b=inputs[str(PARENT)],inputs[str(CHILD)]
    assert pin(a)==dict(bytes=9461791,sha256='757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5')
    assert pin(b)==dict(bytes=9470918,sha256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556')
    original,current=table(a,2894),table(b,2895)
    name,alias='leaflayout2849_scatter','holeleaf2894_previous_scatter'
    assert set(current)==set(original)|{alias}
    changed=[n for n in original if original[n]!=current[n]]
    assert changed==[name]
    assert current[alias].replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)==original[name]
    assert b.endswith(current[alias])
    restored=b[:-len(current[alias])].replace(current[name],original[name],1)
    assert restored==a and FN.sub(b'',a)==FN.sub(b'',b)
    tree=ast.parse(inputs[str(PRODUCER/'compose.py')])
    edits=[ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
           and any(isinstance(t,ast.Name) and t.id=='EDITS' for t in n.targets)]
    assert len(edits)==1 and len(edits[0])==2
    derived=original[name]
    for row in edits[0]:
        old,new=row['before'].encode(),row['after'].encode()
        assert derived.count(old)==1
        derived=derived.replace(old,new,1)
    assert derived==current[name]==inputs[str(PRODUCER/'kernels.hepta')]
    caller=lambda target:{n:len([x for x in CALL.findall(body) if x.decode()==target])
        for n,body in current.items() if target.encode() in CALL.findall(body)}
    assert caller(name)=={'leaflayout2849_tensor':1}
    assert caller('leaflayout2849_plan')=={'leaflayout2849_tensor':1}
    assert caller('leaflayout2849_decode')=={name:2,alias:1}
    assert caller(alias)=={}
    caller_body=current['leaflayout2849_tensor']
    for token in (
        b'v1:u64 = call(s,view,base,seed) {"function":"leaflayout2849_admit"}',
        b'v16:u64 = call(plan_s,plan_base,plan_output) {"function":"leaflayout2849_plan"}',
        b'v18:u64 = call(plan_s,v17) {"function":"getw"}',
        b'v24:u64 = call(stages_s,stages_view,stages_seed) {"function":"multizero2831_stages"}',
        b'v30:u64 = call(scatter_s,scatter_view,scatter_base,scatter_seed,scatter_output,scatter_plan) {"function":"leaflayout2849_scatter"}',
        b'v33:u64 = call(release_s,release_hold) {"function":"hold_release"}',
    ):assert caller_body.count(token)==1
    assert caller_body.index(b'"function":"leaflayout2849_admit"') < caller_body.index(b'"function":"leaflayout2849_plan"') < caller_body.index(b'"function":"multizero2831_stages"') < caller_body.index(b'"function":"leaflayout2849_scatter"') < caller_body.index(b'"function":"hold_release"')
    protected=['leaflayout2849_admit','leaflayout2849_tensor','leaflayout2849_geometry','leaflayout2849_nonoverlap',
        'leaflayout2849_available','leaflayout2849_view_span','leaflayout2849_view_span_nonempty','leaflayout2849_allocate',
        'leaflayout2849_plan','leaflayout2849_decode','trileaf2885_previous_geometry','trileaf2885_geometry',
        'trileaf2885_unique','trileaf2885_plan','trileaf2885_previous_plan','trileaf2885_decode','trileaf2885_pair_decode',
        'trileaf2885_previous_decode','interleaf2876_geometry','interleaf2876_previous_geometry','interleaf2876_plan',
        'interleaf2876_previous_plan','interleaf2876_decode','interleaf2876_previous_decode','multizero2831_stages',
        'rankn_checked_linear_offset','typed_load','typed_store','rankn_as_strided_vjp_overlap_add','hold_release']
    assert all(original[n]==current[n] for n in protected)
    assert set(CALL.findall(current[name]))==set(CALL.findall(original[name]))
    assert all(Path(path).read_bytes()==raw for path,raw in inputs.items())
    report=dict(schema='heptatorch.hole2895.independent-source-review.v1',
        status='PASS_COMPLETE_SOURCE_INVERSE_AND_INTERNAL_PRODUCER_CALLSITE_REVIEW_ONLY',
        parent=pin(a),candidate=pin(b),inputs={p:pin(raw) for p,raw in inputs.items()},
        original_functions=2894,candidate_functions=2895,changed_parent_functions=changed,
        unchanged_parent_functions=2893,added_complete_original_body_alias=alias,
        entire_parent_byte_inverse=True,exact_two_body_edits=edits[0],
        complete_unchanged_internal_chain={n:pin(current[n]) for n in protected},
        complete_callers={n:caller(n) for n in (name,alias,'leaflayout2849_plan','leaflayout2849_decode')},
        independent_review_findings=[
          'The only active scatter caller creates a private plan from the admitted base and output, captures its Hold before multizero stages, and passes the same SSA plan to scatter. The original success path releases that exact Hold.',
          'All full admission, geometry, count/span/injectivity constructors and original allocation routines remain byte-identical. The new patch accepts no public plan pointer and adds no allocator or writer target.',
          'Both full checked_linear_offset calls for view and seed still precede decoding. The new invisible-address edge advances the same loop index without reading the seed value or writing the output. The original visible numerical path is byte-identical.',
          'The origin decode is only an additional witness: legacy <=64 does not independently check count-product/span, marker65 does not independently check complete span, and marker66 does not rerun the three-axis uniqueness proof before returning its first solution. The unchanged internal producer, not that witness, supplies those facts.',
          'This read-only source review does not establish arbitrary plan-memory integrity, host transaction rollback, native arithmetic or the new four-case result. Those remain the separate actual native/Owner gates.'
        ],
        arbitrary_plan_memory_validated=False,host_transaction_proof_added=False,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    (HERE/'source-review.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:report[k] for k in ('status','changed_parent_functions','unchanged_parent_functions','native_executed')},sort_keys=True))


if __name__=='__main__':main()
