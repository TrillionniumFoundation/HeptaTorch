#!/usr/bin/env python3
"""Reversible HIA source projection for pinned last-axis f32 backward kernels."""
import argparse,hashlib,json,re
from pathlib import Path
PARENT='da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9'
HERE=Path(__file__).resolve().parent
HELPERS=('native_softmax_backward_eligible_f32','native_softmax_backward_map_f32','native_softmax_backward_lane_f32','native_softmax_backward_sum_f32','native_softmax_backward_log_value_f32')
ENTRY_OLD=b'  jump b1(v0,v1,v2,v3,v6,v9,v15,v18,v19,v19)\n'
ENTRY_NEW=b'''  backward_native_eligible:u64 = call(v0,v1) {"function":"native_softmax_backward_eligible_f32"}
  backward_native_use:bool = compare.ne(backward_native_eligible,v19)
  branch backward_native_use backward_native_sum(v0,v1,v2,v3,v6,v9,v15,v18,v19) b1(v0,v1,v2,v3,v6,v9,v15,v18,v19,v19)
block backward_native_sum(bns:mutbuf,bny:u64,bng:u64,bnd:u64,bnp:u64,bna:u64,bnn:u64,bno:u64,bnz:u64)
  backward_native_total:u64 = call(bns,bny,bna,bng,bnn,bno) {"function":"native_softmax_backward_sum_f32"}
  jump b7(bns,bny,bng,bnd,bnp,bna,bnn,bno,bnz,backward_native_total)
'''
LOG_OLD=b'''  v174:u64 = call(v173,v167) {"function":"mulf"}
  v175:u64 = call(v169,v174) {"function":"subf"}
'''
LOG_NEW=b'  v175:u64 = call(v158,v159,v173,v169,v167) {"function":"native_softmax_backward_log_value_f32"}\n'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def bodies(raw):return {m[1].decode():m[0] for m in re.finditer(rb'^fn (\w+)\(.*?^end\n',raw,re.M|re.S)}
def inputs():
    contract=json.loads((HERE/'source-contract.json').read_text())
    result={}
    for name,expected in contract['component_files'].items():
        raw=(HERE/name).read_bytes();assert sha(raw)==expected,(name,sha(raw));result[name]=raw
    return result
def construct(parent):
    assert sha(parent)==PARENT and len(bodies(parent))==1233
    files=inputs();origin=files['origin/back_softmax_group.hepta']
    assert bodies(parent)['back_softmax_group']==origin and parent.count(origin)==1
    assert origin.count(ENTRY_OLD)==origin.count(LOG_OLD)==1
    changed=origin.replace(ENTRY_OLD,ENTRY_NEW).replace(LOG_OLD,LOG_NEW)
    candidate=parent.replace(origin,changed)
    for name in HELPERS:
        assert name not in bodies(parent)
        candidate+=files[name+'.hepta']
    assert len(bodies(candidate))==1233+len(HELPERS)
    assert recover_parent(candidate)==parent
    return candidate
def recover_parent(candidate):
    files=inputs();body=bodies(candidate)['back_softmax_group']
    assert body.count(ENTRY_NEW)==body.count(LOG_NEW)==1
    recovered=body.replace(ENTRY_NEW,ENTRY_OLD).replace(LOG_NEW,LOG_OLD)
    assert recovered==files['origin/back_softmax_group.hepta']
    raw=candidate
    for name in reversed(HELPERS):
        tail=files[name+'.hepta'];assert raw.endswith(tail);raw=raw[:-len(tail)]
    assert raw.count(body)==1;raw=raw.replace(body,recovered)
    assert sha(raw)==PARENT
    return raw
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert not a.output.exists();a.output.mkdir(parents=True)
    parent=a.parent.read_bytes();candidate=construct(parent);(a.output/'aggregate.hepta').write_bytes(candidate)
    before=bodies(parent);after=bodies(candidate)
    report=dict(parent_sha256=sha(parent),candidate_sha256=sha(candidate),functions=len(after),added=list(HELPERS),
        changed=[n for n in before if before[n]!=after[n]],unchanged=sum(before[n]==after[n] for n in before),
        recovered_parent_exact=recover_parent(candidate)==parent,
        source_function_sha256={n:sha(after[n]) for n in ('back_softmax_group',)+HELPERS},
        parent_function_sha256={'back_softmax_group':sha(before['back_softmax_group'])})
    (a.output/'derivation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
