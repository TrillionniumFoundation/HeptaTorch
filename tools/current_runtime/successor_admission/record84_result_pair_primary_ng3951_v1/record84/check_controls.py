#!/usr/bin/env python3
"""Source-only regression controls for the record84 functional frame checker."""
import sys,json,argparse,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'source'))
from ssa_paths import linked,unit_parse,Trace,need,pin
import descriptor_copy_ng as C
import capture_layout as CAP
import record84_frames as F
import record84_entry as ENTRY
import record84_liveness as LIVE
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
CASES=[
 ('record-parent-to-handle','record_body','v37:u64 = const() {"value":48}','v37:u64 = const() {"value":192}','body'),
 ('record-second-parent-to-version','record_body','v40:u64 = const() {"value":56}','v40:u64 = const() {"value":224}','body'),
 ('record-kind-to-storage','record_body','v34:u64 = const() {"value":40}','v34:u64 = const() {"value":216}','body'),
 ('record-late-write-to-handle','record','v98:u64 = const() {"value":656}','v98:u64 = const() {"value":192}','wrappers'),
 ('record-refreshes-new-result-instead-of-origin','record','call(v27,v30) {"function":"to_view_refresh"}','call(v27,v28) {"function":"to_view_refresh"}','wrappers'),
 ('history-edge-flag-to-handle','history_original_record','v292:u64 = const() {"value":72}','v292:u64 = const() {"value":192}','history'),
 ('route-parent-address-uses-parent-as-owner','history_route_new_edges','call(v42,v43,v44) {"function":"history_edge_address"}','call(v42,v45,v44) {"function":"history_edge_address"}','route'),
 ('previous-route-skips-an-edge','softmin_output_previous_route_new_edges','v225:u64 = const() {"value":1}','v225:u64 = const() {"value":2}','route-previous'),
 ('gc-inverts-public-zero-guard','graph_collect_since','compare.eq(v37,v38)','compare.ne(v37,v38)','gc'),
 ('gc-tests-storage-instead-of-public-word','graph_collect_since','v35:u64 = const() {"value":200}','v35:u64 = const() {"value":216}','gc'),
 ('gc-queue-link-to-handle','graph_collect_since','v199:u64 = const() {"value":432}','v199:u64 = const() {"value":192}','gc'),
 ('gc-expands-original-queue-budget','graph_collect_since','{"value":131070}','{"value":131071}','gc'),
 ('snapshot-short-complete-initialization','history_snapshot','{"value":672}','{"value":664}','snapshot'),
 ('capture-moves-handle-as-role','history_capture','v347:u64 = const() {"value":592}','v347:u64 = const() {"value":192}','capture'),
 ('version-retain-increments-two','so_version_retain','v28:u64 = const() {"value":1}','v28:u64 = const() {"value":2}','version-retain'),
 ('version-retain-limit-changed','so_version_retain','{"value":4294967295}','{"value":4294967294}','version-retain'),
 ('version-release-inverts-sole-reference','so_version_release','compare.eq(v14,v15)','compare.ne(v14,v15)','version-release'),
 ('version-release-reads-version-value-as-count','so_version_release','v12:u64 = const() {"value":24}','v12:u64 = const() {"value":16}','version-release'),
 ('version-live-looks-up-family1','so_version_live','v2:u64 = const() {"value":3}','v2:u64 = const() {"value":1}','live'),
 ('storage-live-looks-up-family3','so_storage_live','v2:u64 = const() {"value":2}','v2:u64 = const() {"value":3}','live'),
 ('storage-retain-increments-two','so_storage_retain','v28:u64 = const() {"value":1}','v28:u64 = const() {"value":2}','storage-retain'),
 ('constructor-zero-public-word','scalar_previous_typed_descriptor','v479:u64 = const() {"value":2}','v479:u64 = const() {"value":0}','constructor'),
 ('constructor-zero-live-word','scalar_previous_typed_descriptor','v483:u64 = const() {"value":1}','v483:u64 = const() {"value":0}','constructor'),
 ('constructor-short-complete-initialization','scalar_previous_typed_descriptor','v459:u64 = const() {"value":672}','v459:u64 = const() {"value":664}','constructor'),
 ('softmin-constructs-without-requires','native_softmin_saved_result_unpack','softmin_requires_one:u64 = const() {"value":1}','softmin_requires_one:u64 = const() {"value":0}','entry'),
 ('softmin-storage-store-overwrites-public-word','native_softmin_saved_result_unpack','v118:u64 = const() {"value":216}','v118:u64 = const() {"value":200}','entry'),
 ('softmin-stride-store-overwrites-handle','native_softmin_saved_result_unpack','v173:u64 = const() {"value":128}','v173:u64 = const() {"value":192}','entry'),
 ('softmin-copy-exhaustion-includes-rank','native_softmin_saved_result_unpack','compare.lt(v148,v149)','compare.le(v148,v149)','entry'),
 ('softmin-record-kind-changed','native_softmin_saved_result_unpack','softmin_alias_graph:u64 = const() {"value":84}','softmin_alias_graph:u64 = const() {"value":83}','entry'),
 ('refresh-late-store-overwrites-handle','to_view_refresh','v249:u64 = const() {"value":656}','v249:u64 = const() {"value":192}','refresh'),
 ('slot-row-stride-halved','so_slot_at','{"value":64}','{"value":32}','slot-geometry'),
 ('owner-word-prefix-shifted','so_uput','{"value":139264}','{"value":139256}','slot-geometry'),
 ('node-retain-overwrites-public-word','node_retain','v25:u64 = const() {"value":208}','v25:u64 = const() {"value":200}','capture')]
def check(kind,D,Q,E):
 vm=Trace(D,Q)
 if kind=='body':F.pure_selector(vm,E);return F.record_body(vm,E,84)
 if kind=='wrappers':return F.wrappers(vm,E,84)
 if kind=='history':return F.history_original(vm,E,84)
 if kind=='route':return F.route(vm,E,'history_route_new_edges',84)
 if kind=='route-previous':return F.route(vm,E,'softmin_output_previous_route_new_edges',84)
 if kind=='gc':return F.collect(vm,E)
 if kind=='snapshot':return CAP.snapshot(vm,E)
 if kind=='capture':return F.history_capture_frame(vm,E,D,Q)
 if kind=='version-retain':return ENTRY.reference_guards(vm,E,'so_version_retain')
 if kind=='version-release':return ENTRY.reference_guards(vm,E,'so_version_release')
 if kind=='storage-retain':return ENTRY.reference_guards(vm,E,'so_storage_retain')
 if kind=='live':return LIVE.live_readers(vm,E)
 if kind=='constructor':return ENTRY.constructors(vm,E)
 if kind=='entry':return ENTRY.actual_softmin_entry(vm,E)
 if kind=='refresh':return F.refresh(vm,E)
 if kind=='slot-geometry':return LIVE.slot_pair_geometry(vm,E)
 raise ValueError(kind)
def main():
 p=argparse.ArgumentParser();p.add_argument('--basis',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 b=Path(a.basis);out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
 D,Q,E,units,calls=linked({q.name:q.read_bytes()for q in(b/'units').glob('*.hepta')},(b/'manifest.json').read_bytes())
 rows=[]
 for label,name,before,after,kind in CASES:
  key=E[name];raw=D[key];old=before.encode();new=after.encode()
  need(raw.count(old)==1,'unique complete source change '+label)
  changed=raw.replace(old,new);case=out/'cases'/label;case.mkdir(parents=True)
  (case/'original.hepta').write_bytes(raw);(case/'changed.hepta').write_bytes(changed)
  modified=dict(D);modified[key]=changed
  try:check(kind,modified,Q,E)
  except ValueError as e:
   result=dict(status='EXPECTED_SOURCE_FRAME_REJECTION',reason=str(e),traceback=traceback.format_exc())
  else:
   result=dict(status='FAILED_TO_REJECT');(case/'result.json').write_bytes(enc(result));raise ValueError('source control accepted '+label)
  (case/'result.json').write_bytes(enc(result))
  rows.append(dict(name=label,function=list(key),checker=kind,original=pin(raw),changed=pin(changed),result=result['status'],reason=result['reason']))
  print(json.dumps(dict(control=label,status=result['status']),sort_keys=True),flush=True)
 r=dict(schema='heptatorch.ng3951.record84-source-functional-controls.v1',status='PASS_ALL_COMPLETE_SOURCE_FRAME_CONTROLS',
   count=len(rows),controls=rows,native_executed=False,Torch_executed=False,changed_native_source_installed=False,source33_admitted=False)
 (out/'report.json').write_bytes(enc(r));print(json.dumps(dict(status=r['status'],count=len(rows),report=pin(enc(r))),sort_keys=True),flush=True)
if __name__=='__main__':main()
