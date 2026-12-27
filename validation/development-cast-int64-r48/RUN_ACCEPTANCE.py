"""Execute fresh R48 development acceptance after source recovery."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]

def pin(path):
 raw=path.read_bytes()
 return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--assembly',type=Path,required=True)
 parser.add_argument('--build',type=Path,required=True)
 parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args()
 args.assembly=args.assembly.resolve(strict=True)
 args.build=args.build.absolute()
 args.output=args.output.absolute()
 assert not args.build.exists() and not args.output.exists()
 spec=importlib.util.spec_from_file_location('development',ROOT/'tools/current_runtime/development.py')
 development=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(development)
 profile=development.load_profile()
 assert profile['profile']==development.CAST_INT64_PROFILE
 files=['tools/current_runtime/development.py','tools/current_runtime/development_profiles/cast_int64_r48.json','tools/current_runtime/native_build_binding_r48.py','tests/test_current96_development.py','examples/development_tensor.py','tests/current96_int64_rankn_r48_v1/boundaries.py','Makefile']
 identities={name:pin(ROOT/name) for name in files}
 args.output.mkdir(parents=True)
 report={'schema':'heptatorch.development-recovery-acceptance.r48.v1','status':'RUNNING','source_assembly':str(args.assembly),'build':str(args.build),'profile':profile['profile'],'implementation_files':identities,'stages':[],'lost_execution_records_recreated':False}
 runner=development.StageRunner(args.output,report)
 runner.save()
 python=[sys.executable,'-I','-S','-B']
 try:
  runner.run('coordinator-tests',python+[ROOT/'tests/test_current96_development.py'],30,1<<30)
  stderr=(args.output/'logs/coordinator-tests.stderr').read_text()
  assert 'Ran 28 tests' in stderr and stderr.endswith('\nOK\n')
  runner.run('development-native',['make','development-native','HT_DEVELOPMENT_SOURCE='+str(args.assembly),'HT_DEVELOPMENT_OUTPUT='+str(args.build)],900,4<<30)
  native=development.validate_build(args.build)
  assert native['profile']==development.CAST_INT64_PROFILE
  runner.run('development-example',['make','development-example','HT_DEVELOPMENT_OUTPUT='+str(args.build),'HT_DEVELOPMENT_TRACE='+str(args.output/'example-wire')],120,4<<30)
  output=(args.output/'logs/development-example.stdout').read_text()
  example=json.loads(output[output.index('{\n'):])
  assert example['status']=='PASS' and example['profile']==development.CAST_INT64_PROFILE
  assert example['retained_rank5']['audit_after_release'] is True
  assert example['cast_adjoint']['grad_node']=='ToCopyBackward0'
  assert example['int64_rank_arithmetic']['values']==[12,5,16]
  development.write_json(args.output/'EXAMPLE.json',example)
  for name,directory in [('matching','client14'),('canonical','canonical-client14')]:
   target=args.output/('boundaries-'+name)
   runner.run('int64-boundaries-'+name,python+[ROOT/'tests/current96_int64_rankn_r48_v1/boundaries.py','--client',args.build/'assembly'/directory,'--native',args.build/native['native']['path'],'--native-sha256',native['native']['sha256'],'--output',target],120,4<<30)
   result=development.read_json(target/'RESULT.json')
   assert result['status']=='PASS' and result['passed']==31 and result['failed']==0
  assert development.validate_build(args.build)==native
  assert {name:pin(ROOT/name) for name in files}==identities
  development.verify_stage_receipts(args.output,report['stages'])
  report.update(status='PASS',coordinator_tests_passed=28,native=native['native'],native_build_record=pin(args.build/'BUILD.json'),cold_build_record=pin(args.build/'cold/build.json'),example_record=pin(args.output/'EXAMPLE.json'),source_entries_reexecuted_by_development=False,compiler_processes=64,linker_processes=1,objects_reused=False,int64_boundaries={'matching':31,'canonical':31})
 except BaseException as error:
  report.update(status='FAIL',error_type=type(error).__name__,error=str(error))
  raise
 finally:
  runner.save()
 print(json.dumps({'status':report['status'],'native':report.get('native'),'tests':report.get('coordinator_tests_passed'),'output':str(args.output)},sort_keys=True),flush=True)

if __name__=='__main__':
 main()
