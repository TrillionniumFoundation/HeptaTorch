"""Verify full published machine evidence and every recorded stack path."""
import base64,hashlib,json,zlib
from pathlib import Path
P=Path(__file__).parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
envelope=(P/'SMALLINT_MACHINE_PROOF.envelope.json').read_bytes()
assert pin(envelope)==dict(bytes=529037,sha256='83886023a4a446cbc97c6b5fab3b3ad98620dd9a50391af2e8a20aabc3a15ded')
e=json.loads(envelope);packed=base64.b64decode(e['base64'],validate=True)
assert base64.b64encode(packed).decode()==e['base64']
assert pin(packed)==e['compressed']==dict(bytes=396368,sha256='ad25b5677a963cfa1dbdd75f31f59009042d0781bdcea95945700af1be2e1350')
d=zlib.decompressobj();raw=d.decompress(packed,3910058)
assert d.eof and not d.unused_data and not d.unconsumed_tail and raw.decode('utf-8').encode('utf-8')==raw
assert pin(raw)==e['decoded']==dict(bytes=3910057,sha256='01c6a74652b0abd0531516b0952c4aac93978eb9b9495d85d262faa6866f89dc')
proof=json.loads(raw); report_raw=(P/'SMALLINT_MACHINE_REPORT.json').read_bytes()
assert pin(report_raw)==dict(bytes=248914,sha256='77ba47106000aea068db6ea3b9f5f583e50a44b5a7df47f16f72e78ec82324be')
r=json.loads(report_raw)
assert r['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and r['units_decoded']==64 and len(proof['units'])==64
for name in ['all110_files_fully_read','all14_limits_unchanged','all64_call_matrices_recomputed','all64_machine_frames_decoded','all65_products_fully_read','all_inputs_unchanged','original65_process_records_fully_verified','original65_child_argv_cwd_env_runtime_observed','whole_stack_longest_path_recomputed']:assert r[name] is True,name
for name in ['compiler_executed','linker_executed','native_executed','torch_executed','original_source_semantic_admission_inherited']:assert r[name] is False,name
for name in ['full_SOURCE_admission','numerical_qualification','cgroup_qualification']:assert r[name] is None,name
assert proof['native']==r['native'] and r['native']['bytes']==16777216 and r['native']['sha256']=='91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a'
assert r['image_headroom_bytes']==0 and proof['source_index']==r['source_index']
assert len(proof['original_processes'])==65 and len(r['watched_inputs'])==457
limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
assert r['original_limits']==proof['original_limits']==limits
assert len({u['name'] for u in proof['units']})==64
counts={k:sum(u['counts'][k] for u in proof['units']) for k in ('functions','blocks','instructions')}
assert counts==r['whole_machine_counts']==dict(functions=4498,blocks=44510,instructions=212052)
stack=proof['complete_stack'];paths=stack['per_function_path_bytes'];assert len(paths)==8360
assert all(type(v)is int and 0<=v<=limits['stack_path_bytes'] for v in paths.values())
assert max(paths.values())==stack['maximum_path_bytes']==r['stack']['maximum_path_bytes']==464224
assert stack['reserved_helper_and_startup_bytes']==limits['stack_reserve_bytes']==4096
assert stack['required_stack_bytes']==stack['maximum_path_bytes']+stack['reserved_helper_and_startup_bytes']==468320<=limits['stack_bytes']
assert {k:v for k,v in stack.items() if k!='per_function_path_bytes'}==r['stack']
assert proof['complete_link_payload']['bytes']<=limits['link_bytes']
assert proof['full_SOURCE_admission'] is None and proof['native_executed'] is False
out=dict(schema='r54.smallint-classify.root-machine-evidence-review.v1',status='PASS_COMPLETE_3910057_BYTES_AND_ALL8360_PATH_BOUNDS',report=pin(report_raw),compressed_proof=pin(packed),decoded_proof=pin(raw),decoded_units=64,original_processes=65,watched_inputs=457,whole_machine_counts=counts,all_stack_paths=8360,stack=r['stack'],native=r['native'],image_remaining_bytes=0,all14_limits_unchanged=True,elapsed_seconds=r['elapsed_seconds'],cpu_seconds=r['cpu_seconds'],full_SOURCE_admission=None,numerical_qualification=None,independent_readonly_replay=None)
target=P/'ROOT_MACHINE_EVIDENCE_REVIEW.json';target.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],report=dict(path=str(target),**pin(target.read_bytes()))),sort_keys=True))
