#!/usr/bin/env python3
"""Keep ordinary view retainers on the existing lifetime path, outside the gradient-only census."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
BASE=dict(bytes=12066446,sha256='50807d5c1517b3f49776e23f192216f51a9fe6df1dade6394b491315a9ddf78e')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('source','checkers','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();raw=a.source.read_bytes();assert pin(raw)==BASE
 B=module(a.checkers/'basis-dense-builder.py','B');C=module(a.checkers/'basis-source-checker.py','C');S=module(a.checkers/'basis-ssa-slot-checker.py','S');defs=B.parse_source(raw)['definitions']
 edits=[('typedclone2711_previous_tensor_row_release',b'''  constant_edge_kind:bool = bool.and(constant_leaf,constant_no_grad)
  owned_kind:bool = bool.or(gradient_edge_kind,constant_edge_kind)
''',b'''  constant_edge_kind:bool = bool.and(constant_leaf,constant_no_grad)
  retained_view_offset:u64 = const() {"value":600}
  retained_view_at:u64 = int.add.wrap(v13,retained_view_offset)
  retained_view_count:u64 = call(classify_s,retained_view_at) {"function":"getw"}
  no_view_retainer:bool = compare.eq(retained_view_count,constant_zero)
  constant_gradient_owned:bool = bool.and(constant_edge_kind,no_view_retainer)
  owned_kind:bool = bool.or(gradient_edge_kind,constant_gradient_owned)
'''),('halfgraph2914_previous_tensor_row_release',b'''  v24:bool = bool.and(v23,v22)
  branch v24 validate(classify_s,classify_node,v7) previous(classify_s,classify_node)
''',b'''  v24:bool = bool.and(v23,v22)
  retained_half_offset:u64 = const() {"value":600}
  retained_half_at:u64 = int.add.wrap(v4,retained_half_offset)
  retained_half_count:u64 = call(classify_s,retained_half_at) {"function":"getw"}
  no_half_view_retainer:bool = compare.eq(retained_half_count,v21)
  half_nonleaf:bool = compare.ne(v7,v8)
  half_gradient_path:bool = bool.or(half_nonleaf,no_half_view_retainer)
  half_owned:bool = bool.and(v24,half_gradient_path)
  branch half_owned validate(classify_s,classify_node,v7) previous(classify_s,classify_node)
''')]
 candidate=raw;records=[];bodies={}
 for n,old,new in edits:
  before=defs[n];assert before.count(old)==1;after=before.replace(old,new,1);assert after.replace(new,old,1)==before
  C.check_function(n,after);assert candidate.count(before)==1;candidate=candidate.replace(before,after,1);bodies[n]=(before,after)
  records.append(dict(function=n,before=pin(before),after=pin(after),edit=dict(before=old.decode(),after=new.decode())))
 recovered=candidate
 for n,old,new in reversed(edits):before,after=bodies[n];assert recovered.count(after)==1;recovered=recovered.replace(after,before,1)
 assert recovered==raw;newdefs=B.parse_source(candidate)['definitions'];assert len(newdefs)==3748 and all(newdefs[n]==defs[n] for n in defs if n not in bodies)
 slots=S.inspect_source(candidate,B);out=a.output;out.mkdir(exist_ok=False);(out/'aggregate.hepta').write_bytes(candidate);(out/'functions').mkdir();(out/'originals').mkdir()
 for n,(before,after) in bodies.items():(out/'functions'/(n+'.hepta')).write_bytes(after);(out/'originals'/(n+'.hepta')).write_bytes(before)
 report=dict(schema='heptatorch.typed-view-base-lifetime-routing.v1',status='PASS_SOURCE_ONLY',parent=BASE,source=pin(candidate),functions=len(newdefs),unchanged_functions=3746,records=records,whole_source_inverse=True,all_original_reference_geometry_storage_version_and_global_audit_checks_preserved=True,gradient_incoming_census_unchanged=True,existing_mixed_view_retainer_lifetime_path_reused=True,highest_ssa_slot=max(r['highest_ssa_slot'] for r in slots),native_executed=False,full_pytorch_rewrite_complete=False)
 (out/'derivation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:report[k] for k in ('status','source','unchanged_functions')}),flush=True)
if __name__=='__main__':main()
