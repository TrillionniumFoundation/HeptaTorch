"""Execute the complete unchanged seven-stage preflight while reference custody is prepared."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument('--output',type=Path,required=True);ap.add_argument('--expected-source-lock-sha256',required=True);a=ap.parse_args()
 need(__debug__ and sys.implementation.name=='cpython'and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated interpreter contract')
 raw=(HERE/'source-lock.json').read_bytes();need(pin(raw)['sha256']==a.expected_source_lock_sha256,'whole frozen source lock');lock=json.loads(raw)
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'whole closed source package')
 for row in lock['files']:need(pin((HERE/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every complete frozen source file')
 config=json.loads((HERE/'inputs.json').read_bytes());prepared=Path(config['prepared']);repository=Path(config['repository']);entry=repository/'tools/current_runtime/successor_admission/preflight.py'
 original=(HERE/'original-preflight.py').read_bytes();need(entry.read_bytes()==original and pin(original)==config['preflight'],'complete unchanged seven-stage preflight')
 prepraw=(prepared/'preparation.json').read_bytes();need(pin(prepraw)==config['preparation'],'entire actual206 preparation report')
 need(pin((HERE/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original process supervisor')
 spec=importlib.util.spec_from_file_location('original35_light7_original_supervisor',HERE/'basis-process.py');P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/'control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(entry),'--prepared',str(prepared),'--output',str(out/'original-report.json')]
 put(control/'request-intent.json',enc(dict(argv=argv,cwd=str(repository),timeout_seconds=1200)))
 terminal=P.execute(argv,control,1200,cwd=repository);put(control/'terminal.json',enc(terminal))
 complete=terminal['started']and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in BAD)
 row=None
 if (out/'original-report.json').is_file():
  body=(out/'original-report.json').read_bytes();row=json.loads(body)
  need(len(row['rows'])==7 and row['original_groups']==35 and row['original_cases']==16365 and row['additional_f64_cases']==1124 and row['additional_f64_sessions']==1175,'every original source stage and numerical denominator')
  need(row['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'and row['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057','same actual retained800 image')
 need(entry.read_bytes()==original and(prepared/'preparation.json').read_bytes()==prepraw,'complete unchanged entry and preparation')
 passed=complete and terminal['exit_code']==0 and row and row['status']=='PASS_SOURCE_PREFLIGHT_ONLY'and row['blocked_stages']==0
 result=dict(schema='heptatorch.original35.ai395-light7-original-source-preflight.v1',status='PASS_ALL_SEVEN_ORIGINAL_SOURCE_STAGES_ONLY'if passed else'FAIL_ACTUAL_ORIGINAL_SOURCE_PREFLIGHT',terminal=terminal,source_lock=pin(raw),original_preflight=config['preflight'],original_preparation=config['preparation'],source_stages=7 if row else None,blocked_stages=row['blocked_stages']if row else None,original_report=pin((out/'original-report.json').read_bytes())if row else None,reference_custody_preparation_pending=True,original33_complete_source_gate_pending=True,original35_qualified=False,same_image_F64_qualified=False,numerical_qualification_transferred=False)
 put(out/'report.json',enc(result));print(json.dumps(dict(status=result['status'],child_exit=terminal['exit_code'],blocked_stages=result['blocked_stages'],report=pin((out/'report.json').read_bytes())),sort_keys=True));return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
