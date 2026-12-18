import argparse,gzip,hashlib,json,os,resource,sys,time,types
from pathlib import Path
P=Path(__file__).resolve().parent/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
def load(name):
 p=P/name;m=types.ModuleType(name.replace('.','_'));m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def save(out,name,value):
 h=hashlib.sha256();n=0
 with (out/name).open('xb') as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as g:
   for s in json.JSONEncoder(indent=2,sort_keys=True,allow_nan=False).iterencode(value):
    b=s.encode();h.update(b);n+=len(b);g.write(b)
   g.write(b'\n');h.update(b'\n');n+=1
 return dict(uncompressed_bytes=n,uncompressed_sha256=h.hexdigest(),bytes=(out/name).stat().st_size,sha256=hashlib.sha256((out/name).read_bytes()).hexdigest())
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',required=True);a.add_argument('--part',choices=['generation','policy','FE'],required=True);args=a.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(300,300))
 if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
 os.nice(10)
 out=Path(args.output);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 D=load('derive.py');C=D.C
 before={str(p):C.pin(C.read(p)) for p in D.source_paths()}
 source_path=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta')
 source=C.read(source_path,C.SOURCE['sha256'])
 canonical=C.read(C.RESOURCE.parent/'basis/actual-canonical/repository/tools/current_runtime/source/runtime.hepta',C.CANONICAL['sha256'])
 reports={}
 if args.part=='generation':
  command,proof=D.derive_command_routes(C.read(C.OLD/'basis/command_routes.py'),source,canonical,C.read)
  (out/'command_routes.py').write_bytes(command);reports['command']=proof
  rw=C.old('derive.py').rewrite_module()
  policy,proof=load('policy_bridge.py').derive(C.read(P/'basis/original-gates/source_policy_old.py'),rw)
  (out/'source_policy.py').write_bytes(policy);reports['policy_generated']=proof
  old=C.read(C.OLD/'basis/fe_routes.py')
  fe,proof=load('fe_bridge.py').derive(old,rw)
  (out/'fe_routes.py').write_bytes(fe);reports['FE_generated']=proof
  reports['generator_reader_contract']=load('generator_bridge.py').reader_contract(C.read)
  reports['resource_reader_contract']=load('resource_bridge.py').reader_contract(C.read)
 elif args.part=='policy':reports['actual_policy']=load('policy_bridge.py').prove(source,canonical,C.read)
 else:
  contract=json.loads(C.read(P/'basis/original-gates/half_addsub_fe_owner_contract.json'))
  tombstone=json.loads(C.read(P/'basis/original-gates/half_addsub_fe_tombstone_contract.json'))
  support=C.read(C.RESOURCE.parent/'basis/bf/repository/tools/current_runtime/f64_factory3485_entry_resource37_v1/basis/c755/repository/tools/current_runtime/f64_factory3485_original35_materializer_v1/resource-basis/repository/tools/current_runtime/f64_factory3485_resource37_v1/basis/repository/native/rng03.hepta')
  old=C.old('basis/fe_routes.py')
  reports['actual_FE']=load('fe_bridge.py').prove_bodies(source,canonical,support,contract,tombstone,old.selected_names(contract,tombstone))
 after={str(p):C.pin(C.read(p)) for p in D.source_paths()};assert before==after
 report=dict(status='PASS_ACTUAL_E48_MATERIALIZER_SOURCE_PART_ONLY',part=args.part,reports=reports,
  inputs_before=before,inputs_after=after,all_inputs_unchanged=True,elapsed_seconds=time.monotonic()-start,
  native_executed=False,Torch_executed=False,compiler_executed=False,original206_materialized=False,
  original221_materialized=False,original33_source_gates_passed=False,full_original35_qualified=False)
 pin=save(out,'report.json.gz',report);(out/'index.json').write_bytes(C.encoded(pin));print(json.dumps(dict(status=report['status'],part=args.part,report=pin)))
if __name__=='__main__':main()
