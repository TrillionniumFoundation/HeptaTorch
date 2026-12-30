"""Execute exact install_main on real files with all352 immutable inputs.
Only the module Path constructor maps /home/qq into a private local directory.
Original resource calls, Reader, writes, fsync and renameat2 remain actual.
"""
import argparse,hashlib,io,json,os,resource,signal,sys,time,types
from pathlib import Path
HERE=Path(__file__).parent;OUT=HERE/'install-locks-v3'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def main():
 a=argparse.ArgumentParser();a.add_argument('--scenario',required=True,choices=['positive','existing_target','prepublish_failure','postpublish_failure','original_closed_failure','unlisted_extra_lock']);scenario=a.parse_args().scenario
 started=time.monotonic();packet_raw=(OUT/'SOURCE_INSTALL_PACKET.json').read_bytes();packet=json.loads(packet_raw);q=packet['request'];code=(OUT/'MATERIALIZE_SOURCE27_RETRY.v3.py').read_bytes();M=mod('_SOURCE27_real_filesystem_'+scenario,code)
 if scenario=='original_closed_failure':
  packet_raw=(HERE/'install/SOURCE_INSTALL_PACKET.json').read_bytes();code=(HERE/'install/MATERIALIZE_SOURCE27_RETRY.v2.py').read_bytes();M=mod('_SOURCE27_original_real_closure_failure',code)
 need(pin(packet_raw)==M.INSTALL_PACKET_PIN,'exact frozen packet')
 F=mod('_SOURCE27_whole_fixture',(HERE/'SOURCE27_LOCKS_LOCAL_INPUT_FIXTURE.py').read_bytes());F.HERE=HERE;table=F.build(q)
 root=OUT/'fs-fixtures'/scenario;root.parent.mkdir(exist_ok=True);root.mkdir(exist_ok=False)
 def mapped(value):
  p=Path(value)
  if str(p).startswith('/home/qq/'):return root/str(p).removeprefix('/')
  return p
 initial={}
 for e in q['fixed_inputs']:
  b=table[e['path']];need(pin(b)=={k:e[k]for k in('bytes','sha256')},'complete original fixture input');p=mapped(e['path']);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
  need(p.read_bytes()==b and p.stat().st_nlink==1,'actual regular single-link fixture input');initial[e['path']]=pin(b)
 need(len(initial)==362 and sum(x['bytes']for x in initial.values())==77278922,'all362 exact filesystem inputs')
 if scenario=='unlisted_extra_lock':
  extra=mapped(q['bundle_parts'][0]['path']).parent/'.hepta-lock-unlisted-regression-fixture'
  with extra.open('xb')as f:f.write(b'');f.flush();os.fsync(f.fileno())
 M.Path=mapped;stage=mapped(q['stage']);audit=mapped(q['audit']);staging=mapped(q['staging'])
 if scenario=='existing_target':stage.mkdir();(stage/'SENTINEL.txt').write_bytes(b'unchanged existing target\n')
 real_publish=M.publish;publish_calls=[];real_closed_tree=M.closed_tree
 def counted_publish(s,t):
  publish_calls.append(dict(staging=str(s),target=str(t),stage_present_before=t.exists()))
  if scenario=='prepublish_failure':raise RuntimeError('injected failure immediately before original atomic publish')
  return real_publish(s,t)
 def observed_closed_tree(p,names):
  if scenario=='postpublish_failure'and p==stage and stage.is_dir():raise OSError('injected postpublication inventory failure')
  return real_closed_tree(p,names)
 M.publish=counted_publish;M.closed_tree=observed_closed_tree
 original_stdin,original_stdout=sys.stdin,sys.stdout;captured=io.StringIO();error=None
 try:
  sys.stdin=types.SimpleNamespace(buffer=io.BytesIO(packet_raw));sys.stdout=captured;M.install_main()
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
 finally:signal.alarm(0);sys.stdin=original_stdin;sys.stdout=original_stdout
 need(all(pin(mapped(e['path']).read_bytes())==initial[e['path']]for e in q['fixed_inputs']),'all complete original inputs unchanged after real main')
 bundle=json.loads((HERE/'SOURCE_INSTALL_BUNDLE.decoded.json').read_bytes());files={n:s.encode()for n,s in bundle['stage'].items()}
 result=dict(schema='r54.matching-inspection.source27-install-main-real-filesystem-fixture.v2',scenario=scenario,candidate=pin(code),packet=pin(packet_raw),complete_input_count=362,complete_input_bytes=77278922,complete_original_inputs_unchanged=True,filesystem_mapping_only=True,fixture_root=str(root),actual_install_main_called=True,all_original_resource_calls_executed=True,original_install_limits=q['resource'],publish_calls=publish_calls,error=error,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 if scenario=='positive':
  need(error is None and len(publish_calls)==1 and publish_calls[0]['stage_present_before']is False and not staging.exists(),'actual atomic27 publication '+repr(error))
  need(sorted(p.relative_to(stage).as_posix()for p in stage.rglob('*')if p.is_file())==sorted(files)and all((stage/n).read_bytes()==b for n,b in files.items()),'all27 exact production controls physically published')
  need(sorted(p.name for p in audit.iterdir())==['HANDOFF.json','REPORT.json','REQUEST.original.json','SOURCE_EXECUTION_ARGS.json'],'all four complete audit outputs')
  rr=(audit/'REPORT.json').read_bytes();r=json.loads(rr);h=json.loads((audit/'HANDOFF.json').read_bytes())
  need(r['status']=='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY'and r['stage_atomic_publish_completed']is True and r['all_outputs_whole_readback']is True,'actual materialization-only PASS')
  need(len(r['runtime_input_readback'])==732 and all(x['result']=={k:x['input'][k]for k in('bytes','sha256')}for x in r['runtime_input_readback']),'eight predecode reads plus362 before and362 final full rereads')
  need([x['input']for x in r['runtime_input_readback']]==q['bundle_parts']+q['fixed_inputs']+q['fixed_inputs'],'exact complete original Reader call order')
  need(r['prior_failure']['previous_failure_preserved']is True and len(r['whole_inverse_checks'])==21 and len(r['AST'])==16,'all original failure gates and complete source inverses actually executed')
  need((audit/'REQUEST.original.json').read_bytes()==packet_raw and (audit/'SOURCE_EXECUTION_ARGS.json').read_bytes()==(OUT/'SOURCE_EXECUTION_ARGS.json').read_bytes(),'exact request and original-resource outer launch physically retained')
  need(h['report']==dict(path=str(audit/'REPORT.json'),**pin(rr))and h['stage']==str(stage),'actual whole filesystem handoff/report')
  result.update(status='PASS_ACTUAL_INSTALL_MAIN_ATOMIC27_AND_FOUR_AUDIT_FILES',complete_output_files=27,runtime_whole_reads=732,actual_report=dict(path=str(audit/'REPORT.json'),**pin(rr)),actual_handoff=dict(path=str(audit/'HANDOFF.json'),**pin((audit/'HANDOFF.json').read_bytes())),original_renameat2_RENAME_NOREPLACE_executed=True)
 elif scenario in('original_closed_failure','unlisted_extra_lock'):
  need(error==dict(type='ValueError',message='closed entire110 source membership'),'actual complete directory closure refusal '+repr(error))
  need(not stage.exists()and not staging.exists()and not audit.exists()and not publish_calls,'no output creation after exact closed inventory refusal')
  if scenario=='original_closed_failure':
   result.update(status='PASS_ORIGINAL_ACTUAL_TEN_LOCK_FAILURE_REPRODUCED_BEFORE_CREATION',actual_ten_empty_lock_files_present=True,old_declared11_actual21=True)
  else:
   need(extra.exists()and extra.read_bytes()==b'','unlisted empty lock retained without ignored pattern')
   result.update(status='PASS_UNLISTED_ELEVENTH_LOCK_REFUSAL_WITHOUT_CREATION',undeclared_file_not_ignored=True)
 elif scenario=='existing_target':
  need(error==dict(type='ValueError',message='all new installation and execution outputs absent'),'actual existing-target refusal')
  need(not audit.exists()and not staging.exists()and not publish_calls and (stage/'SENTINEL.txt').read_bytes()==b'unchanged existing target\n','existing target retained without audit/staging creation')
  result.update(status='PASS_ACTUAL_EXISTING_TARGET_REFUSAL_WITHOUT_OUTPUT_CREATION',existing_target_unchanged=True)
 elif scenario=='prepublish_failure':
  need(error==dict(type='RuntimeError',message='injected failure immediately before original atomic publish')and not stage.exists()and staging.is_dir()and audit.is_dir()and len(publish_calls)==1,'actual prepublication failure boundary')
  need(sorted(p.name for p in staging.iterdir())==sorted(files)and all((staging/n).read_bytes()==b for n,b in files.items())and not(audit/'REPORT.json').exists()and not(audit/'HANDOFF.json').exists(),'full27 staging retained without any success report')
  failure=json.loads((audit/'FAILURE.json').read_bytes());need(failure['stage_publish_completed']is False and failure['stage_exists']is False and failure['staging_exists']is True,'durable original prepublication failure state')
  result.update(status='PASS_ACTUAL_PREPUBLICATION_FAILURE_PRESERVES_STAGING_AND_INPUTS',complete_staging_files=27,failure_report=dict(path=str(audit/'FAILURE.json'),**pin((audit/'FAILURE.json').read_bytes())))
 else:
  need(error==dict(type='OSError',message='injected postpublication inventory failure')and stage.is_dir()and not staging.exists()and audit.is_dir()and len(publish_calls)==1,'actual postpublication failure boundary')
  need(sorted(p.name for p in stage.iterdir())==sorted(files)and all((stage/n).read_bytes()==b for n,b in files.items())and not(audit/'REPORT.json').exists()and not(audit/'HANDOFF.json').exists(),'entire atomic27 target retained without success reports')
  failure=json.loads((audit/'FAILURE.json').read_bytes());need(failure['stage_publish_completed']is True and failure['stage_exists']is True and failure['staging_exists']is False,'durable original postpublication failure state')
  result.update(status='PASS_ACTUAL_POSTPUBLICATION_FAILURE_PRESERVES_COMPLETE_TARGET_AND_INPUTS',complete_target_files=27,failure_report=dict(path=str(audit/'FAILURE.json'),**pin((audit/'FAILURE.json').read_bytes())),original_renameat2_RENAME_NOREPLACE_executed=True)
 result['captured_stdout']=pin(captured.getvalue().encode());result['elapsed_seconds']=time.monotonic()-started;result['maxrss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
 raw=enc(result);p=OUT/('FILESYSTEM_'+scenario+'.json')
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole real filesystem result');print(json.dumps(dict(status=result['status'],report=dict(path=str(p),**pin(raw)),error=error,elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
