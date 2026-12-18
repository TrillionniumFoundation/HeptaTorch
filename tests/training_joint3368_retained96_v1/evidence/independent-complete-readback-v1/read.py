"""Independent whole-byte readback of completed joint3368 retained96 reports."""
import gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
OUT=Path('/tmp/HeptaTorch-training-joint3368-retained96-independent-complete-readback-v1')
FILES={
'native_archive':('/tmp/HeptaTorch-retained96-joint3368-native-complete-transport-v2/complete-native-report.json.gz',902919,'ac4e50d2be072ef63d3099e37cd2ef8c69f252dd690bb76a7548b02e46c14273'),
'pure_archive':('/tmp/HeptaTorch-retained96-joint3368-pure-complete-transport-v1/complete-pure-report.json.gz',902939,'16c18f3c2554b63419cd2dcac60c8a17ae8f3a1ff4d9ed7bd2f7ed7ba1998af8'),
'native_report':('/tmp/HeptaTorch-training-joint3368-retained96-native-v1/execution/report.json',43075129,'d0d2b4a44d405ec255e550c177591a9df37ddaebac64a5f71b5fe61daabe21fa'),
'pure_report':('/tmp/HeptaTorch-training-joint3368-retained96-pure-v1/execution/report.json',43075146,'4019d80a1c636111c33149cc3fb72e098b8e1b8cb0d77818b33e17fe2d4f4ddc'),
'observed_profile':('/tmp/HeptaTorch-training-joint3368-observed-pair-v1/readback/execution-lock.json',1202,'c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35'),
'aggregate':('/tmp/HeptaTorch-training-joint3368-paired-H-v1/build/composed/aggregate.hepta',11037028,'5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'),
'native_ELF':('/tmp/HeptaTorch-training-joint3368-paired-H-v1/build/native-first/heptatorch',12451840,'8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee')}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def signature(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
before={}
def read(label):
 path,size,sha=FILES[label];path=Path(path);a=path.lstat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink()
 with path.open('rb') as stream:
  assert signature(os.fstat(stream.fileno()))==signature(a)
  raw=stream.read()
  assert signature(os.fstat(stream.fileno()))==signature(a)
 assert signature(path.lstat())==signature(a) and pin(raw)==dict(bytes=size,sha256=sha)
 record=dict(path=str(path),identity=pin(raw),signature=signature(a))
 if label in before:assert record==before[label]
 else:before[label]=record
 return raw
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
OUT.mkdir(exist_ok=False);started=time.monotonic();result=dict(status='RUNNING',numeric_or_Torch_reexecuted=False,primary_execution_environment_offline=True,original_numeric_cases_Owner_frames_and_resource_gates_unchanged=True)
try:
 native_raw=gzip.decompress(read('native_archive'));assert pin(native_raw)==dict(bytes=FILES['native_report'][1],sha256=FILES['native_report'][2]);assert read('native_report')==native_raw
 pure_raw=gzip.decompress(read('pure_archive'));assert pin(pure_raw)==dict(bytes=FILES['pure_report'][1],sha256=FILES['pure_report'][2]);assert read('pure_report')==pure_raw
 profile=json.loads(read('observed_profile'));assert profile['source']==dict(bytes=FILES['aggregate'][1],sha256=FILES['aggregate'][2]) and profile['native']==dict(bytes=FILES['native_ELF'][1],sha256=FILES['native_ELF'][2])
 read('aggregate');read('native_ELF')
 native=json.loads(native_raw);pure=json.loads(pure_raw)
 assert native['status']=='PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS'
 assert pure['status']=='PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS_FULL_RAW_REPLAY'
 assert native['mode']=='native' and pure['mode']=='replay'
 assert native['native_executed_here'] is True and pure['native_executed_here'] is False
 assert native['Torch_executed_here'] is pure['Torch_executed_here'] is False
 assert native['schema']=='heptatorch.f64-retained-optimizer.native.v1' and pure['schema']=='heptatorch.f64-retained-optimizer.replay.v1'
 assert native.keys()==pure.keys()
 differences=sorted(k for k in native if native[k]!=pure[k]);assert differences==['mode','native_executed_here','schema','status']
 assert native['results']==pure['results'] and len(native['results'])==96
 assert native['cases']==native['sessions']==96 and native['failed_cases']==0
 assert all(row['result']['status']=='PASS_F64_RETAINED_OPTIMIZER_INTERACTION_CASE' for row in native['results'])
 counts=dict(frames=15320,owner_reads=42208,mapping_reads=2992,prefix_rollbacks=1464,actual_backward_calls=160,actual_forward_calls=112,actual_sgd_calls=80,actual_zero_none_calls=32,actual_zero_inplace_calls=32,actual_optimizer_constructor_rejections=16,genuine_Saved_errors=16)
 for name,expected in counts.items():assert native[name]==pure[name]==expected
 for name in ['all16_consumer_Saved_refusals_observed','all_SGD_gradient_zero_and_Version_interactions_observed','all_Saved_retain_and_lifetime_fields_observed','all_frames_and_Owner_bytes_preserved','original_Model84words8tables_unchanged','source_reference_and_cold_inputs_unchanged']:assert native[name] is pure[name] is True
 assert native['full_pytorch_rewrite_complete'] is pure['full_pytorch_rewrite_complete'] is False
 assert native['native_sha256']==pure['native_sha256']==FILES['native_ELF'][2]
 assert native['source_sha256']==pure['source_sha256']==FILES['aggregate'][2]
 source_files=len(native['source_files']);assert native['source_files']==pure['source_files']
 for label in FILES:read(label)
 result.update(schema='heptatorch.joint3368.retained96.independent-complete-report-readback.v1',status='PASS_INDEPENDENT_COMPLETE_ARCHIVES_ORIGINAL_REPORTS_AND_ALL96_RESULTS',all_seven_complete_inputs_reread_and_unchanged=True,complete_inputs=before,source_evidence_files=source_files,original_counts=counts,cases=96,exact_changed_top_level_fields=differences,all_original96_result_rows_equal=True,all_other_original_source_reference_raw_float_Owner_fields_equal=True,full_PyTorch_rewrite_complete=False,primary_local_decompression_claimed=False,independent_reader_source=pin(Path(__file__).read_bytes()))
except BaseException as exc:
 result.update(status='FAIL_INDEPENDENT_READBACK_RETAINED',error_type=type(exc).__name__,error=str(exc));raise
finally:
 result['elapsed_seconds']=time.monotonic()-started
 with (OUT/'report.json').open('x') as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],cases=result['cases'],source_evidence_files=result['source_evidence_files'],whole_report_proof=pin((OUT/'report.json').read_bytes()),elapsed_seconds=result['elapsed_seconds'])),flush=True)
