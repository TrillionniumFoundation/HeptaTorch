"""Independently verify the complete immutable joint3471 native aggregate transport."""
import argparse,hashlib,json,pathlib,zlib
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
    if not v: raise ValueError(m)
p=argparse.ArgumentParser();p.add_argument('--gzip',required=True);p.add_argument('--report',required=True);p.add_argument('--inputs',required=True);p.add_argument('--output',required=True);a=p.parse_args()
g=pathlib.Path(a.gzip).read_bytes(); raw=pathlib.Path(a.report).read_bytes(); inputs=pathlib.Path(a.inputs).read_bytes(); I=json.loads(inputs)
need(pin(g)==dict(bytes=1570680,sha256='79c593b24dfbe24c0455b9b427a479e4d40b2eea41e249c3c82e9569a32e4064'),'complete compressed original')
d=zlib.decompressobj(31); decoded=d.decompress(g)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==raw,'entire single gzip CRC/EOF and all raw bytes')
need(pin(raw)==dict(bytes=83197388,sha256='9c21329f69b5479cc3288f01f7161abca2dc11751586e87c2a87e45cf21cc98e'),'entire original aggregate identity')
del decoded
o=json.loads(raw); rows=o['rows']; rejected=o['rejections']
need(o['schema']=='heptatorch.class-index-ce.complete-native-observation.v1' and o['status']=='PASS_COMPLETE_NATIVE_OBSERVATION_ONLY','original observation scope')
need(o['cases']==len(rows)==203 and o['rejection_cases']==len(rejected)==12,'all original cases and rollback population')
need([r['spec'] for r in rows]==I['cases']['cases'] and [r['spec'] for r in rejected]==I['cases']['native_rejections'],'all complete frozen case specifications in original order')
for r in rows:
    need(r['status']=='PASS_COMPLETE_OBSERVATION_ONLY' and r['error'] is None and r['contract_failures']==[] and r['native_exit_code']==0 and r['native_executed'] is True and r['Torch_executed'] is False,'every original normal observation')
for r in rejected:
    need(r['status']=='PASS_COMPLETE_REJECTION_AND_OWNER_ROLLBACK' and r['error'] is None and r['native_exit_code']==0 and r['native_executed'] is True and r['Torch_executed'] is False,'every complete original rollback')
need(o['failed_cases']==[] and o['failed_rejections']==[],'all failed lists empty')
need(o['frames']==sum(r['frames'] for r in rows+rejected)==12382 and o['complete_Owner_endpoints']==sum(r['complete_Owner_endpoints'] for r in rows+rejected)==24764,'every original frame and Owner endpoint counted')
need(o['snapshots']==sum(r['snapshot_count'] for r in rows)==2667 and o['backward_cycles']==sum(len(r['cycles']) for r in rows)==387,'all snapshot and cycle counts')
for name in ('source','native','pair'):need(o[name]==I[name],'actual current '+name)
root='/tmp/HeptaTorch-class-index-ce-joint3471-native-H-v1/source/'
expected={root+n:row for n,row in I['native_source_pins'].items()}
need(len(expected)==66 and o['complete_source_inputs']==expected,'all and only complete66 frozen source pins')
need(o['complete_paired_before']==o['complete_paired_after']==dict(bytes=1679622,sha256='2dd56b9673bfc0acca062bdff21ade22e83e3aa8e4fed4992768983683f036fc'),'whole before and after complete paired proof identity')
need(o['whole_original_physical_Owner_frame_and_lifetime_checks'] is True and o['native_executed'] is True and o['Torch_executed'] is False and o['parent_numerical_qualification_transferred'] is False and o['host_expected_numeric_values_computed'] is False,'original whole native scope')
need(o['independent_fixed_Torch_fourteen_field_join'] is False and o['independent_pure_replay_completed'] is False and o['full_pytorch_rewrite_complete'] is False,'native aggregate grants no independent comparison or rewrite completion')
result=dict(schema='heptatorch.class-index-ce.complete-native-aggregate-readback.v1',status='PASS_COMPLETE_ORIGINAL_NATIVE_AGGREGATE_READBACK',gzip=pin(g),report=pin(raw),inputs=pin(inputs),complete_gzip_CRC_EOF_and_all_bytes=True,source=o['source'],native=o['native'],pair=o['pair'],cases=203,rejection_cases=12,snapshots=2667,backward_cycles=387,frames=12382,complete_Owner_endpoints=24764,complete_frozen_sources=66,whole_case_specifications_in_original_order=True,whole_original_native_status_and_all_contract_failures_checked=True,all_complete_native_directory_artifacts_transferred=False,independent_pure_qualification_granted_by_this_readback=False,reference_recollected=False)
pathlib.Path(a.output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True))
