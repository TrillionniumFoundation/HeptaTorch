"""Derive one new source-owned full-A execution; never execute the reader here."""
import ast,hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/dev/shm/heptatorch-noalias-reader-optimization-c10d-v1/actual-single-bind-v1')
OUT=R/'single-bind-v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,value):
 raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 p=OUT/name;p.open('xb').write(raw);p.chmod(0o644);return pin(raw)
def main():
 OUT.mkdir()
 old=(B/'execute.py').read_bytes()
 assert pin(old)==dict(bytes=8959,sha256='2b0500b85ad0f2e76fb934eec6eb8eac10af6e087309729a9398644083fe6c7f')
 save('basis.py',old)
 source=old;edits=[]
 def change(a,b):
  nonlocal source
  a=a.encode();b=b.encode();assert source.count(a)==1,(a,source.count(a))
  at=source.index(a);edits.append(dict(offset=at,before=a.decode(),after=b.decode()));source=source[:at]+b+source[at+len(a):]
 change('heptatorch-noalias3485-optimized-single-bind-A-c10d-v1','heptatorch-noalias3485-nested-single-bind-A-c10d-v1')
 change('heptatorch-noalias3485-optimized-bind-consumer-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_optimized_bind_v1','heptatorch-noalias3485-nested-bind-consumer-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_nested_bind_v1')
 change('heptatorch.noalias3485.optimized-single-bind-execution-plan.v1','heptatorch.noalias3485.nested-single-bind-execution-plan.v1')
 change("len(plan['files'])==8 and 'inputs.json' in plan['files'],'entire eight-source input set'","len(plan['files'])==48 and 'inputs.json' in plan['files'],'entire forty-eight-source input set'")
 change('34fd09cd007312946df78f3cbebd04b3cffc4e680103efdcab0eec2d17d2dc1c','40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56')
 change("dict(bytes=8803,sha256='a26ce92cfdee2a9a39033abc1aed517745dee594af7c004ce9a3d0b12b3dbf6b')","dict(bytes=50244,sha256='bf1d26f63cac979e12a18ca28732cecaee522f389934a8e240eaeba924281600')")
 change(" need({p.name for p in PACKAGE.iterdir()}==set(plan['files']),'no missing or extra deployed source')", " population=list(PACKAGE.rglob('*'))\n expected_dirs={str(p) for name in plan['files'] for p in Path(name).parents if str(p)!='.'}\n need(all(not p.is_symlink() for p in population) and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_file()}==set(plan['files'])\n  and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_dir()}==expected_dirs,'no missing or extra deployed source or directory')")
 change(' started=time.monotonic()\n try:terminal=runner.process', ' usage_before=resource.getrusage(resource.RUSAGE_CHILDREN)\n started=time.monotonic()\n try:terminal=runner.process')
 change(' elapsed=time.monotonic()-started\n evidence_path=', ' elapsed=time.monotonic()-started\n usage_after=resource.getrusage(resource.RUSAGE_CHILDREN)\n evidence_path=')
 change('PASS_EXPLICIT_OPTIMIZED_COMPLETE_SINGLE_BIND_ONLY','PASS_EXPLICIT_NESTED_OPTIMIZED_COMPLETE_SINGLE_BIND_ONLY')
 change(" return dict(schema='heptatorch.noalias3485.optimized-single-bind-actual.v1',status='PASS_COMPLETE_OPTIMIZED_SINGLE_BIND_AND_ORIGINAL_BYTES',", " return dict(schema='heptatorch.noalias3485.nested-single-bind-actual.v1',status='PASS_COMPLETE_NESTED_SINGLE_BIND_AND_ORIGINAL_BYTES',")
 change('  measured_process_and_observation_seconds=elapsed,limits=', '  measured_process_and_observation_seconds=elapsed,child_resource_usage=dict(user_seconds=usage_after.ru_utime-usage_before.ru_utime,system_seconds=usage_after.ru_stime-usage_before.ru_stime,maxrss_before=usage_before.ru_maxrss,maxrss_after=usage_after.ru_maxrss),limits=')
 change("failed=True;report=dict(schema='heptatorch.noalias3485.optimized-single-bind-actual.v1',status='FAIL_EXPLICIT_OPTIMIZED_SINGLE_BIND_EXECUTION',", "failed=True;report=dict(schema='heptatorch.noalias3485.nested-single-bind-actual.v1',status='FAIL_EXPLICIT_NESTED_SINGLE_BIND_EXECUTION',")
 recovered=source
 for row in reversed(edits):
  at=row['offset'];a=row['before'].encode();b=row['after'].encode();assert recovered[at:at+len(b)]==b
  recovered=recovered[:at]+a+recovered[at+len(b):]
 assert recovered==old
 original_ast=ast.parse(old);candidate_ast=ast.parse(source)
 old_defs={n.name:ast.dump(n,include_attributes=False) for n in original_ast.body if isinstance(n,ast.FunctionDef)}
 new_defs={n.name:ast.dump(n,include_attributes=False) for n in candidate_ast.body if isinstance(n,ast.FunctionDef)}
 assert set(old_defs)==set(new_defs)
 unchanged=sorted(n for n in old_defs if old_defs[n]==new_defs[n]);assert set(old_defs)-set(unchanged)=={'execute','main'}
 calls=lambda tree:[ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.Call) and ast.unparse(n.func)=='runner.process']
 assert calls(original_ast)==calls(candidate_ast) and len(calls(candidate_ast))==1
 plan=json.loads((B/'request-payload.json').read_bytes())
 package=R/'package-v1';lock_raw=(package/'inputs.json').read_bytes();lock=json.loads(lock_raw)
 assert pin(lock_raw)['sha256']=='40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56'
 assert all(row['mode']==0o644 for row in lock['files'].values())
 files={name:{k:row[k] for k in ('bytes','sha256')} for name,row in lock['files'].items()};files['inputs.json']=pin(lock_raw)
 assert len(files)==48 and {p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==set(files)
 for name,want in files.items():
  p=package/name;s=p.lstat();assert not p.is_symlink() and s.st_nlink==1 and s.st_mode&0o777==0o644
  assert pin(p.read_bytes())==want
 deployment_raw=(R/'deployment-v1/report.json').read_bytes();deployment=json.loads(deployment_raw)
 assert pin(deployment_raw)==dict(bytes=50244,sha256='bf1d26f63cac979e12a18ca28732cecaee522f389934a8e240eaeba924281600')
 assert deployment['status']=='PASS_48_FIXED_SOURCE_FILES_DEPLOYED_ONLY' and set(deployment['inputs'])==set(files)
 for name,want in files.items():
  row=deployment['inputs'][name]
  assert {k:row[k] for k in ('bytes','sha256')}==want and row['mode']==0o644 and row['physical_identity']['st_nlink']==1
  assert row['path']==deployment['package']+'/'+name
 assert len(deployment['requests'])==48
 plan['schema']='heptatorch.noalias3485.nested-single-bind-execution-plan.v1';plan['files']=files;plan['deployment']=pin(deployment_raw)
 plan['command'][4]=deployment['package']+'/optimized_bind.py'
 plan['command'][plan['command'].index('--expected-optimization-lock-sha256')+1]=pin(lock_raw)['sha256']
 plan['command'][-1]='/tmp/heptatorch-noalias3485-nested-single-bind-A-c10d-v1/result.json'
 script_pin=save('execute.py',source);payload_pin=save('request-payload.json',plan)
 proof=dict(schema='heptatorch.noalias3485.nested-single-execution-source-inverse.v1',status='PASS_SOURCE_AND_WHOLE_EXECUTION_WRAPPER_INVERSE_ONLY',
  original=pin(old),candidate=script_pin,edits=edits,whole_inverse=True,unchanged_function_asts=unchanged,
  original_supervisor_call_ast_equal=True,original_limits=dict(timeout_seconds=1200,cleanup_seconds=15,address_space_bytes=4294967296,cpus=1),
  actual_deployment=pin(deployment_raw),files=files,payload=payload_pin,full_binding_executed=False,performance_qualified=False,
  pair_executed=False,native_executed=False,Torch_executed=False)
 save('inverse.json',proof)
 print(json.dumps(dict(status=proof['status'],execute=script_pin,payload=payload_pin,edits=len(edits),unchanged=unchanged),sort_keys=True))
if __name__=='__main__':main()
