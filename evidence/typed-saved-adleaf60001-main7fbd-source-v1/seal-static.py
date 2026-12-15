#!/usr/bin/env python3
"""Read already completed source checks; do not execute any product or constructor."""
import hashlib
import json
from pathlib import Path
import re

BASE=Path(__file__).resolve().parent
OUT=BASE/'static-handoff-v2'
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def encoded(o):return (json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def funcs(b):return {m[1].decode():m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',b,re.M)}
def full(b):return dict(**ident(b),text=b.decode())
def main():
 OUT.mkdir(exist_ok=False)
 parent=(BASE/'reconstruct-main-v1/weight-decay2275/aggregate.hepta').read_bytes()
 old=(BASE/'inputs/saved60001.hepta').read_bytes()
 candidate=(BASE/'candidate2296-draft-v2/aggregate.hepta').read_bytes()
 p,o,c=funcs(parent),funcs(old),funcs(candidate)
 source_report=json.loads((BASE/'candidate2296-draft-v2/source-report.json').read_bytes())
 names=set(source_report['protected_functions'])
 names.update(['ua2019_private_tensor','ua2077_private_tensor','ua2019_gradient_binding','ua2071_gradient_binding',
  'ua2019_gradient_reference_retain','ua2071_gradient_reference_retain','ua2019_gradient_reference_release',
  'ua2071_gradient_reference_release','ua2019_gradient_shape_matches','ua2077_gradient_shape_matches',
  'ua2019_tensor_row_release','ua2071_tensor_row_release','ua2077_tensor_row_release',
  'ua2019_dtype_original_graph_node_release','ua2071_dtype_original_graph_node_release',
  'so_saved_live','so_tensor_live','private_hold','so_slot_lookup','so_slot_drop','graph_saved_check',
  'so_storage_release','so_version_release','hold_release','ua2019_entry'])
 # Include the exact call target spellings present in this fixed aggregate.
 missing=sorted(names-set(c)); names.intersection_update(c)
 assert missing==[],missing
 names.update(source_report['added']);names.update(source_report['replaced'])
 preserved=[n for n in names if n in p and n not in source_report['replaced']]
 assert all(c[n]==p[n] for n in preserved)
 deps=dict(schema='heptatorch.saved60001.main7fbd.semantic-dependencies.v1',
  parent=ident(parent),candidate=ident(candidate),standalone=ident(old),
  whole_functions={n:full(c[n]) for n in sorted(names)},
  complete_current_main_preserved={n:ident(p[n]) for n in sorted(preserved)},
  previous_standalone_counterparts={n:full(o[n]) for n in sorted(names) if n in o and o[n]!=c[n]},
  field_contract=dict(retained_node='312 private + 208 total',owner_reconstruction='336',public_refs='200',
   live_flag='304',tensor_handle='192',storage='216',version_handle='224',gradient_node='384',
   gradient_incarnation='392',gradient_present='360',family_word='4088 low eight bits'),
  qualification='source compatibility only; same-image lifetime/family/optimizer behavior has not executed')
 (OUT/'semantic-dependencies.json').write_bytes(encoded(deps))
 proof=json.loads((BASE/'candidate2296-draft-v2/whole-inverse.json').read_bytes())
 draft=(BASE/'compose-draft-v1.py').read_bytes(); final=(BASE/'compose.py').read_bytes()
 a=b'''    return once(raw,b'{"function":"saved_adleaf60001_audit_hold"}',
                b'{"function":"private_hold"}')'''
 b=b'''    return once(raw,b'  v389:u64 = call(v369,v387,v388) {"function":"saved_adleaf60001_audit_hold"}\\n',
                b'  v389:u64 = call(v369,v387,v388) {"function":"private_hold"}\\n')'''
 assert draft.count(a)==1 and final.count(b)==1 and draft.replace(a,b)==final and final.replace(b,a)==draft
 cdraft=(BASE/'check-routing-draft-v1.py').read_bytes();cfinal=(BASE/'check-routing.py').read_bytes()
 ca=b"            expected=data['supplement_pins'][name]"
 cb=b"            expected=dict(data['supplement_pins'][name])\n            need(set(expected)<= {'bytes','sha256','git_blob_sha1','mode'}, 'exact source pin schema')\n            if 'mode' in expected:\n                need(expected.pop('mode') == '100644', 'supplement remains a regular source tree member')"
 assert cdraft.count(ca)==1 and cfinal.count(cb)==1 and cdraft.replace(ca,cb)==cfinal and cfinal.replace(cb,ca)==cdraft
 corrections=dict(schema='heptatorch.saved60001.main7fbd.checker-corrections.v1',
  composer=dict(before=full(draft),after=full(final),before_literal=a.decode(),after_literal=b.decode(),product_bodies_changed=False),
  routing_checker=dict(before=full(cdraft),after=full(cfinal),before_literal=ca.decode(),after_literal=cb.decode(),
    checks_preserved='100644 mode checked separately; all complete byte/hash/Git identities remain exact'),
  registry_copy_error=dict(bad=full((BASE/'inputs/registry-invalid-extra-newline.json').read_bytes()),
    exact=full((BASE/'inputs/registry.json').read_bytes()),reason='review copy acquired one extra final newline; input identity rejected it'))
 (OUT/'checker-corrections.json').write_bytes(encoded(corrections))
 process_files={str(x.relative_to(BASE/'reconstruct-main-v1')):full(x.read_bytes())
  for x in sorted((BASE/'reconstruct-main-v1/processes').rglob('*')) if x.is_file()}
 assert len(process_files)==32 and all(v['bytes']==0 for n,v in process_files.items() if n.endswith('stderr.bin'))
 (OUT/'reconstruction-process-files.json').write_bytes(encoded(dict(schema='heptatorch.fixed-main7fbd.original-source-subprocess-streams.v1',
  files=process_files,source_only=True,report=full((BASE/'reconstruct-main-v1/report.json').read_bytes()))))
 plan=dict(schema='heptatorch.saved60001.main7fbd.qualification-plan.v1',status='UNBOUND_NOT_EXECUTED',
  parent_main=ident(parent),source=ident(candidate),namespace='typed_saved_adleaf60001_main7fbd_v1',
  partition=ident((BASE/'partition2296-v1/manifest.json').read_bytes()),objects=42,tool_processes=43,
  prospective_artifact_formula='42 object/source/stderr triples plus runtime/link-request/ELF/link-stderr/compiler/linker = 132; formal reader still to be derived',
  formal_source=None,first_cold=None,second_cold=None,elf=None,native=None,pure=None,reference=None,
  cases=[
   dict(id='original20',requirement='Freeze and rerun every original independent Saved AD-leaf20 recipe, all roles/Owner tables/Version exceptions and both release orders on this new image; retain original reference body and compare full17 and directed four-value relations.'),
   dict(id='family-neutral',requirement='Create/save/unpack/expire/release F32 root before and after each family is selected. Confirm 60001 alone does not set or switch family state.'),
   dict(id='family-refusal',requirement='Both cross-family directions and a mixed-family frame preserve original refusal status and whole Owner transaction rollback; do not normalize family or errors.'),
   dict(id='saved-only',requirement='Drop last public handle with a live Saved token, force the original collector, republish same node/UID, retain prior public gradient, and release in both orders with all eight Owner tables.'),
   dict(id='kind3-coexistence',requirement='Hold the same F32 leaf from typed owned optimizer kind3 and Saved60001; assert additive 312/208/336 counts, stale-Version rejection after actual optimizer update, and both optimizer/Saved release orders.'),
   dict(id='old-holds',requirement='Original Hold128, old Saved46-56, malformed Hold192, wrong magic/incarnation and exhausted public rebuild preserve exact old rejection and rollback conditions.'),
   dict(id='parent-regressions',requirement='Use original fixed-main regression recipes without reducing denominators; each group obtains same-image actual evidence rather than inheriting either parent qualification.')],
  resource_policy=dict(parameter_limit=16,result_limit=3,main_image_upper_bound=16777216,
    old_independent_image_upper_bound_unchanged=8388608,allocation_runtime_capacity_unmeasured=True),
  forbidden_credit=['old standalone 60001 cold/native/reference pass','fixed main historical native passes','predicted object or ELF pins'])
 (OUT/'qualification-plan.json').write_bytes(encoded(plan))
 print(json.dumps(dict(status='PASS_STATIC_REVIEW_SEAL',functions=len(names),old_counterparts=len(deps['previous_standalone_counterparts']),
  output={x.name:ident(x.read_bytes()) for x in OUT.iterdir()}),sort_keys=True))
if __name__=='__main__':main()
