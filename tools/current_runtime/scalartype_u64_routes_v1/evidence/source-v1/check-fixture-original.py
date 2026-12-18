#!/usr/bin/env python3
"""Run the actual frozen checker on a complete historical-source fixture."""
import hashlib,importlib.util,json,re,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
HERE=BASE/'repository/tools/current_runtime/scalartype_u64_routes_v1'
SOURCE=Path('/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1/half-gradient-version-source-v1/aggregate.hepta')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def main():
 started=time.monotonic();raw=SOURCE.read_bytes()
 assert pin(raw)==dict(bytes=9757295,sha256='48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462')
 bodies={m[1].decode():m[0] for m in re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw)}
 assert len(bodies)==2990
 routes=load(HERE/'routes.py','new_strict_scalartype_routes')
 basis=load(HERE/'basis-routes-original.py','complete_unchanged_original_routes')
 original=basis.partition(bodies)
 contract=json.loads((HERE/'contract.json').read_bytes())
 fixture=dict(bodies);fixture.update({n:r['body'].encode() for n,r in contract['complete_scalar_closure'].items()})
 fixture['command']=contract['public_wrapper']['body'].encode()
 fixture[routes.PREVIOUS]=contract['previous_alias']['body'].encode()
 result=routes.partition(fixture)
 assert result['complete_original_600xx_partition']==original
 assert set(result['exact_routes'])==set(original['exact_routes'])|{'61100','61101'}
 assert result['other_opcode_count']+len(result['exact_routes'])==1<<64
 assert len(result['complete_scalar_handler_closure'])==20
 assert len(result['real_corruption_controls'])==12 and all(x['rejected'] for x in result['real_corruption_controls'])
 assert SOURCE.read_bytes()==raw
 files={p.name:pin(p.read_bytes()) for p in (HERE/'routes.py',HERE/'basis-routes-original.py',HERE/'contract.json')}
 # Preserve the complete original numeric models and their actual leaf bodies
 # as a small explicit checker fixture, without serializing the 9.7 MB source.
 names=set(original['complete_models'])
 for row in original['complete_models'].values():names.update((row['selected'],row['previous']))
 names.update(contract['complete_scalar_closure']);names.update(('command',routes.PREVIOUS))
 fixture_raw=b'\n'.join(fixture[n] for n in sorted(names))
 (HERE/'fixture-route-source.hepta').write_bytes(fixture_raw)
 evidence=HERE/'evidence/source-v1';evidence.mkdir(parents=True,exist_ok=True)
 report=dict(status='PASS_STRICT_SCALARTYPE_U64_ADAPTER_FIXTURE_AND_TWELVE_CORRUPTIONS',
  scope='complete actual historical2990 route map plus exact independently read high3324 ScalarType wrapper/20 bodies; this is not whole3368 source or native admission',
  historical_whole_source=pin(raw),source_files=files,fixture=pin(fixture_raw),
  original_checker_executed_unchanged=True,original_partition_fully_equal=True,complete_partition=result,
  full_original_fixture_functions=len(bodies),projected_checker_fixture_functions=len(names),
  native_executed=False,Torch_executed=False,current3368_whole_source_admission=False,
  elapsed_seconds=time.monotonic()-started)
 (evidence/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','scope','original_checker_executed_unchanged','original_partition_fully_equal','elapsed_seconds')}),flush=True)
if __name__=='__main__':main()
