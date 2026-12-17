import hashlib,importlib.util,json,sys
from pathlib import Path
base=Path('/home/agent/heptatorch-root-r25-recovery')
package=base/'portable2732-local-package-v1'
out=base/'portable2732-local-cold-after-CI-v1'
out.mkdir(exist_ok=False)
supervisor=base/'normal4-ci-selected-build-inputs/home/agent/heptatorch_native_gap_r3_restored/cloud-candidate2732-v1/source/tests/current_runtime_process.py'
raw=supervisor.read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('original_process',supervisor);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
expected=json.loads((base/'portable2732-local-package-inputs-v1.json').read_bytes())
def snapshot():
 got={}
 for name,row in expected.items():
  p=package/name;assert p.is_file() and not p.is_symlink()
  got[name]=dict(**pin(p.read_bytes()),mode=p.stat().st_mode&0o777)
 assert got==expected
 return got
before=snapshot();processes=[]
for label,args in [('restore',['restore.py','--output',str(out/'restored')]),('rebuild',['rebuild.py','--capsule',str(out/'restored'),'--output',str(out/'rebuilt')])]:
 run=out/(label+'-process');run.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(package/args[0]),*args[1:]]
 write(run/'request.json',dict(argv=argv,cwd=str(package),timeout_seconds=900))
 r=mod.execute(argv,run,900,cwd=package);processes.append(dict(stage=label,receipt=r))
 write(out/'progress.json',processes)
 assert r['started'] and r['exit_code']==0,r
 assert r['stdout_EOF'] and r['stderr_EOF'] and r['stderr_bytes']==0
 assert not r['forced_cleanup'] and not r.get('timed_out') and not r['cleanup_errors'] and not r['running_descendants_after_cleanup']
 for stream in ('stdout','stderr'):
  assert pin((run/('runner.'+stream)).read_bytes())==dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256'])
 assert json.loads((run/'runner.json').read_bytes())==r
restore=json.loads((out/'restored/restore-report.json').read_bytes());build=json.loads((out/'rebuilt/report.json').read_bytes())
assert restore['status']=='PASS_COMPLETE_PINNED_CAPSULE_RESTORE' and restore['files']==244 and restore['logical_file_bytes']==67085975
assert build['status']=='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_166_PRODUCTS' and build['functions']==2732 and build['units']==53 and build['native_processes']==54
assert build['source_sha256']=='42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea'
assert build['native_sha256']=='db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df'
assert snapshot()==before and not (package/'payload.tar.xz').exists()
result=dict(schema='heptatorch.root.typed-clone2732.cloud-portable-cold.v1',status='PASS_NEW_PORTABLE2732_COMPLETE_RESTORE_AND_COLD_BUILD',complete_capsule_files=244,complete_capsule_bytes=67085975,source_sha256=build['source_sha256'],native_sha256=build['native_sha256'],functions=2732,units=53,complete_native_products=166,native_compile_link_processes=54,processes=processes,all_packet_inputs_unchanged=True,all_project_inputs_inside_capsule_or_fresh_partition=build['all_project_inputs_inside_capsule_or_fresh_partition'],split_payload_only=True,restore_report=pin((out/'restored/restore-report.json').read_bytes()),cold_report=pin((out/'rebuilt/report.json').read_bytes()),runtime_numerical_qualification=False,Torch_executed=False,independent_GitHub_CI_executed=False,prior_numerical_results_transferred=False,full_pytorch_rewrite_complete=False)
write(out/'root-report.json',result);print(json.dumps({k:v for k,v in result.items() if k!='processes'}))
