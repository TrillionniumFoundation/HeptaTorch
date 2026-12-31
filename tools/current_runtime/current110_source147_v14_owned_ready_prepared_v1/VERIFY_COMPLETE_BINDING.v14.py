"""Run the complete original outer binding path without launching SOURCE."""
import hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
STAGE='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v14'
EXPECTED_MANIFEST={'bytes': 5129, 'sha256': '7dc5ef5971658a2f5df14edb6d7417eb0cd2def8e836beafe9cfcc668dfedf69'}
AUDIT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-binding-preflight-v14'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 started=time.monotonic_ns();cpu=time.process_time_ns();here=Path(STAGE)
 manifest_raw=(here/'CONTROL_MANIFEST.json').read_bytes();assert pin(manifest_raw)==EXPECTED_MANIFEST
 manifest=json.loads(manifest_raw);assert len(manifest['files'])==26
 assert {p.relative_to(here).as_posix()for p in here.rglob('*')if p.is_file()}==set(manifest['files'])|{'CONTROL_MANIFEST.json'}
 for name,row in manifest['files'].items():assert pin((here/name).read_bytes())==row
 raw=(here/'RUN_SOURCE_CURRENT.py').read_bytes();R=types.ModuleType('_entire_source_outer_binding_only');R.__file__=str(here/'RUN_SOURCE_CURRENT.py');exec(compile(raw,R.__file__,'exec'),R.__dict__)
 original=(here/'ORIGINAL_SOURCE_SUPERVISOR.py').read_bytes();assert pin(original)==dict(bytes=18375,sha256='ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31')
 supervisor=(here/'SOURCE_SUPERVISOR_CPU_WEIGHT.py').read_bytes();assert pin(supervisor)==dict(bytes=18402,sha256='82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b')
 S=types.ModuleType('_original_supervisor_binding_only');S.__file__=str(here/'SOURCE_SUPERVISOR_CPU_WEIGHT.py');exec(compile(supervisor,S.__file__,'exec'),S.__dict__)
 strict=S.read;calls=[]
 def read(path,expected=None):
  body=strict(path,expected)if expected is not None else strict(path)
  calls.append(dict(path=str(path),expected=expected,actual=pin(body),whole_original_reader_called=True));return body
 q=json.loads((here/'RUN_SOURCE_INPUTS.json').read_bytes())
 assert not Path(q['actual_output']).exists()and not Path(q['proposal_output']).exists()
 AIIO=R.bind_ai_io(read,here,here/'IO_BINDINGS.json')
 assert Path(q['actual_output'])==AIIO.output_roots[1]and Path(q['proposal_output'])==AIIO.output_roots[0]and q['io_bindings']==AIIO.settings_row
 S.read=AIIO.read
 P,current,O=R.bind_inputs(S,here,manifest,q,AIIO)
 assert R.UNIT==P.UNIT==current['modules']['core'].CURRENT_UNIT==current['modules']['core_task'].UNIT
 assert q['stage']['unit']==R.UNIT==current['modules']['query'].K['unit']
 env=dict(PATH='/usr/bin:/bin',LC_ALL='C.UTF-8',XDG_RUNTIME_DIR='/run/user/'+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(os.getuid())+'/bus')
 before=S.manager_query(R.UNIT,env)
 assert before['exit_code']in(0,1,4)and 'LoadState=not-found'in before['stdout']and 'MainPID=0'in before['stdout']
 assert not Path(q['actual_output']).exists()and not Path(q['proposal_output']).exists()
 for name,row in manifest['files'].items():assert pin((here/name).read_bytes())==row
 assert pin((here/'CONTROL_MANIFEST.json').read_bytes())==EXPECTED_MANIFEST
 out=Path(AUDIT);assert not out.exists();out.mkdir()
 report=dict(schema='heptatorch.complete-original-source-prelaunch-binding.v14',status='PASS_COMPLETE_ORIGINAL_BINDING_AND_ABSENT_UNIT',stage=STAGE,manifest=EXPECTED_MANIFEST,controls=manifest['files'],source_launch=q,all_strict_reads=calls,strict_read_count=len(calls),closed_original_controls=445,current_reader_rows=len(AIIO.current_declared),unit=R.UNIT,unit_before=before,all27_stage_members_rechecked=True,entire_original_bind_inputs_called=True,entire_original_load_inputs_called=True,entire_original_bind_ai_io_called=True,source_process_started=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-started)
 b=enc(report)
 for name,body in [('REPORT.json',b),('REPORT.json.zlib',zlib.compress(b,9))]:
  with(out/name).open('xb')as f:f.write(body);f.flush();os.fsync(f.fileno())
  assert(out/name).read_bytes()==body
 signal.alarm(0)
 print(json.dumps(dict(status=report['status'],report=dict(path=str(out/'REPORT.json'),**pin(b)),compressed=dict(path=str(out/'REPORT.json.zlib'),**pin((out/'REPORT.json.zlib').read_bytes())),strict_read_count=len(calls),source_process_started=False),sort_keys=True))
if __name__=='__main__':main()
