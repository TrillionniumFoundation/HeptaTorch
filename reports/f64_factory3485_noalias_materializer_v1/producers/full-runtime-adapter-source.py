"""Source-only integration of the original transition and complete resource join.

This provides no profile or cold receipt and never invokes generated runtime
configuration. The actual configured runtime must still execute after both cold
builds pass. All original transition and resource predicate functions execute.
"""
from pathlib import Path
import copy,gzip,hashlib,json,os,resource,sys,time,types
R=Path(__file__).resolve().parent
P=R/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
def module(path):
 m=types.ModuleType(path.stem);m.__file__=str(path)
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(300,300))
 os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.nice(10)
 start=time.monotonic();bridge=module(P/'resource_bridge.py');C=bridge.C
 before={str(p):C.pin(C.read(p)) for p in module(P/'derive.py').source_paths()}
 source_path=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta')
 source=C.read(source_path,C.SOURCE['sha256'])
 canonical=C.read(C.RESOURCE.parent/'basis/actual-canonical/repository/tools/current_runtime/source/runtime.hepta',C.CANONICAL['sha256'])
 part_path=R/'fixed-E48-source-partition.json'
 partition_raw=C.read(part_path,'1965dd8449b87ebae1c44811bfe5e3e921aa975c40f0b490c7dd6bcbe309745d')
 partition=json.loads(partition_raw)
 assert partition['source']==C.SOURCE and partition['functions']==3485 and partition['units']==30
 assert partition['all_inputs_unchanged'] and partition['all_unit_sources_reconstructed_byte_exact']
 assert partition['actual_cold_build_admitted'] is False and partition['native_execution_performed'] is False
 transition_path=C.RESOURCE.parent/'basis/bf/repository/tools/current_runtime/f64_factory3485_entry_resource37_v1/basis/c755/source-join-inputs/transition.py'
 transition=C.load(transition_path,role='unchanged_original_transition')
 prepare=C.old('prepare_execution.py')
 declaration=dict(functions=3485,units=30,source_partition_proof_sha256=C.sha(partition_raw))
 class SourceOnlyOriginalTransition:
  read=staticmethod(C.read)
  def actual_source(self,bind):
   assert bind is C.read
   return C.read(source_path,C.SOURCE['sha256'])
  def restore_canonical(self,actual,bind):
   assert bind is C.read and actual==source
   contract,delta,proof=prepare.source_transition(canonical,actual,declaration,transition)
   assert contract['source_sha256']==C.SOURCE['sha256'] and proof['whole_round_trip_exact']
   return canonical,proof
 rt=SourceOnlyOriginalTransition()
 adapter=bridge.RuntimeCallbackAdapter(rt,C.read)
 restored,positive=adapter.restore_canonical(source,C.read)
 assert restored==canonical and len(adapter.transitions)==1
 refusals=[]
 fields={'schema':'wrong','source_sha256':C.PARENT['sha256'],'canonical_source_sha256':'0'*64,
  'functions':3484,'canonical_functions':799,'unchanged_functions':699,'changed_functions':[],
  'added_functions':[],'whole_source_inverse_exact':False,'whole_round_trip_exact':False,
  'all_definitions_and_order_accounted_for':False,'source_lineage_only':False,
  'numerical_qualification_transferred':True,'native_execution_performed':True,'full_pytorch_rewrite_complete':True}
 for field,value in fields.items():
  class InvalidTransition(SourceOnlyOriginalTransition):
   def restore_canonical(self,actual,bind):
    original,proof=super().restore_canonical(actual,bind);proof=dict(proof);proof[field]=value
    return original,proof
  try:bridge.RuntimeCallbackAdapter(InvalidTransition(),C.read).restore_canonical(source,C.read)
  except (ValueError,AssertionError,KeyError) as exc:refusals.append(dict(field=field,error=type(exc).__name__,message=str(exc)))
  else:raise AssertionError('invalid original transition accepted: '+field)
 assert len(refusals)==15
 full=bridge.resource_original_domain(rt,C.read)
 assert full['generated_original_runtime_adapter']['full_resource_join_actually_executed'] is True
 after={str(p):C.pin(C.read(p)) for p in module(P/'derive.py').source_paths()};assert before==after
 result=dict(status='PASS_ACTUAL_E48_ORIGINAL_TRANSITION_AND_COMPLETE_RESOURCE_SOURCE_JOIN_ONLY',
  source=C.SOURCE,canonical=C.CANONICAL,source_declaration=declaration,
  positive_actual_transition=adapter.transitions,negative_controls=refusals,
  complete_resource_result=full,inputs_before=before,inputs_after=after,all_inputs_unchanged=True,
  elapsed_before_serialization=time.monotonic()-start,
  real_configured_runtime_executed=False,source_declaration_is_not_cold_profile=True,
  original206_materialized=False,original221_materialized=False,original33_source_gates_passed=False,
  full_original35_qualified=False,native_executed=False,Torch_executed=False,compiler_executed=False)
 h=hashlib.sha256();n=0
 with (out/'report.json.gz').open('xb') as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g:
   for s in json.JSONEncoder(indent=2,sort_keys=True,allow_nan=False).iterencode(result):
    b=s.encode();g.write(b);h.update(b);n+=len(b)
   g.write(b'\n');h.update(b'\n');n+=1
 z=out/'report.json.gz';pin=dict(uncompressed_bytes=n,uncompressed_sha256=h.hexdigest(),bytes=z.stat().st_size,sha256=hashlib.sha256(z.read_bytes()).hexdigest())
 (out/'index.json').write_bytes(C.encoded(pin))
 print(json.dumps(dict(status=result['status'],report=pin,elapsed_seconds=time.monotonic()-start)))
if __name__=='__main__':main()
