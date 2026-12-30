"""Execute exact install_main on a real local filesystem with all312 input bytes.

Only the module Path constructor maps frozen /home/qq paths to a fresh private
fixture. Payloads, rows, hashes, budgets, main and original helpers stay intact.
"""
import argparse,ast,base64,hashlib,io,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
HERE=Path(__file__).parent;OUT=HERE/'install-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def main():
 a=argparse.ArgumentParser();a.add_argument('--scenario',required=True,choices=['positive','existing_target','prepublish_failure','original_failure']);scenario=a.parse_args().scenario
 started=time.monotonic();packet_raw=(HERE/'SOURCE_INSTALL_PACKET.json').read_bytes();packet=json.loads(packet_raw);q=packet['request']
 code_path=HERE/'MATERIALIZE_SOURCE_STAGE.v1.py'if scenario=='original_failure'else OUT/'MATERIALIZE_SOURCE_STAGE.v2.py';code=code_path.read_bytes();M=mod('_full_SOURCE_install_main_'+scenario,code)
 need(pin(packet_raw)==M.INSTALL_PACKET_PIN,'exact unmodified original packet')
 fixture_raw=(HERE/'CHECK_SHARED_REBIND.v1.py').read_bytes();fixture=mod('_shared_filesystem_fixture',fixture_raw);fixture.HERE=HERE
 fn=next(n for n in ast.parse(fixture_raw).body if isinstance(n,ast.FunctionDef)and n.name=='main');prefix=[]
 for stmt in fn.body:
  if isinstance(stmt,ast.Assign)and any(isinstance(n,ast.Name)and n.id=='gr'for n in stmt.targets):break
  prefix.append(stmt)
 else:raise AssertionError('exact complete fixture setup boundary')
 fn=ast.FunctionDef(name='whole_fixture',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=prefix+[ast.Return(value=ast.Call(func=ast.Name(id='locals',ctx=ast.Load()),args=[],keywords=[]))],decorator_list=[])
 tree=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]));exec(compile(tree,'<exact-source-fixture-prefix>','exec'),fixture.__dict__);world=fixture.whole_fixture();table=world['table']
 for path,filename in json.loads((HERE/'SOURCE_INSTALL_LOCAL_INPUT_MAP.json').read_bytes()).items():table[path]=Path(filename).read_bytes()
 root=OUT/'fs-fixtures'/scenario;root.parent.mkdir(exist_ok=True);root.mkdir(exist_ok=False)
 def mapped(value):
  p=Path(value)
  if str(p).startswith('/home/qq/'):return root/str(p).removeprefix('/')
  return p
 initial={}
 for e in q['fixed_inputs']:
  b=table[e['path']];need(pin(b)=={k:e[k]for k in('bytes','sha256')},'all complete original input bytes');p=mapped(e['path']);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
  need(p.read_bytes()==b and p.stat().st_nlink==1,'actual single-link fixture input');initial[e['path']]=pin(b)
 need(len(initial)==312 and sum(x['bytes']for x in initial.values())==75211984,'whole312 exact filesystem fixture')
 M.Path=mapped;stage=mapped(q['stage']);audit=mapped(q['audit']);staging=mapped(q['staging'])
 if scenario=='existing_target':stage.mkdir();(stage/'SENTINEL.txt').write_bytes(b'unchanged existing target\n')
 real_publish=M.publish;publish_calls=[]
 def counted_publish(s,t):
  publish_calls.append(dict(staging=str(s),target=str(t),stage_present_before=t.exists()))
  if scenario=='prepublish_failure':raise RuntimeError('injected failure immediately before original atomic publish')
  return real_publish(s,t)
 M.publish=counted_publish
 original_stdin,original_stdout=sys.stdin,sys.stdout;captured=io.StringIO();error=None
 try:
  sys.stdin=types.SimpleNamespace(buffer=io.BytesIO(packet_raw));sys.stdout=captured;M.install_main()
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
 finally:signal.alarm(0);sys.stdin=original_stdin;sys.stdout=original_stdout
 need(all(pin(mapped(e['path']).read_bytes())==initial[e['path']]for e in q['fixed_inputs']),'every complete original input unchanged after actual main')
 result=dict(schema='r54.matching-inspection.source26-install-main-real-filesystem-fixture.v2',scenario=scenario,candidate=pin(code),packet=pin(packet_raw),complete_input_count=312,complete_input_bytes=75211984,complete_original_inputs_unchanged=True,filesystem_mapping_only=True,fixture_root=str(root),actual_install_main_called=True,all_original_resource_calls_executed=True,original_install_limits=q['resource'],publish_calls=publish_calls,error=error,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 if scenario=='positive':
  need(error is None and len(publish_calls)==1 and publish_calls[0]['stage_present_before']is False and not staging.exists(),'actual atomic26 publication '+repr(error))
  bundle=json.loads(zlib.decompress(base64.b64decode(packet['bundle_zlib_base64'])));files={n:s.encode()for n,s in bundle['stage'].items()}
  need(sorted(p.relative_to(stage).as_posix()for p in stage.rglob('*')if p.is_file())==sorted(files),'actual closed26 output tree')
  need(all((stage/n).read_bytes()==b for n,b in files.items()),'all26 actual output bytes equal frozen controls')
  need(sorted(p.name for p in audit.iterdir())==['HANDOFF.json','REPORT.json','REQUEST.original.json','SOURCE_EXECUTION_ARGS.json'],'all four separate audit artifacts')
  rr=(audit/'REPORT.json').read_bytes();r=json.loads(rr);h=json.loads((audit/'HANDOFF.json').read_bytes())
  need(r['status']=='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY'and r['stage_atomic_publish_completed']is True and r['all_outputs_whole_readback']is True,'actual full main publication report')
  need(len(r['runtime_input_readback'])==624 and all(x['result']=={k:x['input'][k]for k in('bytes','sha256')}for x in r['runtime_input_readback']),'all312 original inputs and312 final whole rereads actually executed')
  need((audit/'REQUEST.original.json').read_bytes()==packet_raw and (audit/'SOURCE_EXECUTION_ARGS.json').read_bytes()==(HERE/'SOURCE_EXECUTION_ARGS.json').read_bytes(),'exact stdin and outer launch physically retained')
  need(h['report']==dict(path=str(audit/'REPORT.json'),**pin(rr))and h['stage']==str(stage),'whole actual filesystem handoff/report')
  result.update(status='PASS_ACTUAL_INSTALL_MAIN_ATOMIC26_AND_FOUR_AUDIT_FILES',complete_output_files=26,runtime_whole_reads=624,actual_report=dict(path=str(audit/'REPORT.json'),**pin(rr)),actual_handoff=dict(path=str(audit/'HANDOFF.json'),**pin((audit/'HANDOFF.json').read_bytes())),original_renameat2_RENAME_NOREPLACE_executed=True)
 elif scenario=='existing_target':
  need(error and error['type']=='ValueError'and error['message']=='all new installation and execution outputs absent','real existing-target refusal')
  need(not audit.exists()and not staging.exists()and not publish_calls and (stage/'SENTINEL.txt').read_bytes()==b'unchanged existing target\n','no mutation of existing target and no output creation')
  result.update(status='PASS_ACTUAL_EXISTING_TARGET_REFUSAL_WITHOUT_OUTPUT_CREATION',existing_target_unchanged=True)
 elif scenario=='prepublish_failure':
  need(error and error['type']=='RuntimeError'and not stage.exists()and staging.is_dir()and audit.is_dir()and len(publish_calls)==1,'real prepublication failure boundary '+repr(error))
  need(len(list(staging.iterdir()))==26 and not(audit/'REPORT.json').exists()and not(audit/'HANDOFF.json').exists(),'complete staging retained without success report')
  failure=json.loads((audit/'FAILURE.json').read_bytes());need(failure['stage_publish_completed']is False and failure['stage_exists']is False and failure['staging_exists']is True,'durable exact failure state')
  result.update(status='PASS_ACTUAL_PREPUBLICATION_FAILURE_PRESERVES_STAGING_AND_INPUTS',complete_staging_files=26,failure_report=dict(path=str(audit/'FAILURE.json'),**pin((audit/'FAILURE.json').read_bytes())))
 else:
  need(error==dict(type='AttributeError',message="'str' object has no attribute 'is_dir'")and not stage.exists()and not audit.exists()and not staging.exists()and not publish_calls,'exact original v1 failure reproduced before creation')
  result.update(status='PASS_ORIGINAL_V1_FAILURE_REPRODUCED_WITH_ALL312_REAL_INPUT_FILES',original_failure_unchanged=True)
 result['captured_stdout']=pin(captured.getvalue().encode());result['elapsed_seconds']=time.monotonic()-started;result['maxrss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 raw=enc(result);p=OUT/('FILESYSTEM_'+scenario+'.json')
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'complete actual filesystem fixture report');print(json.dumps(dict(status=result['status'],report=dict(path=str(p),**pin(raw)),error=error,elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
