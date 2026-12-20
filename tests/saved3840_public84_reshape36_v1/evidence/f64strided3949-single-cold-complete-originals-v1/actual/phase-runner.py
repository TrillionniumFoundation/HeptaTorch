"""Fresh C single-cold original84/36; each original phase keeps1200 seconds."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys,time
ROOT=Path(__file__).resolve().parent
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);supervisor=ROOT/'supervisor.py';raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523');spec=importlib.util.spec_from_file_location('C_original_phase_supervisor',supervisor);P=importlib.util.module_from_spec(spec);exec(compile(raw,str(supervisor),'exec'),P.__dict__);receipts=[]
 def phase(name,args):
  control=ROOT/(name+'-control');control.mkdir(exist_ok=False);argv=[PY,'-I','-S','-B',*map(str,args)];(control/'request.json').write_bytes(enc(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,supervisor=pin(raw))))
  r=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);(control/'terminal.json').write_bytes(enc(r));receipts.append(dict(name=name,receipt=r));(ROOT/'phases-through-current.json').write_bytes(enc(receipts));print(json.dumps(dict(phase=name,receipt=r),sort_keys=True),flush=True);return r
 def good(r):return r.get('exit_code')==0 and r.get('stdout_EOF')and r.get('stderr_EOF')and not r.get('forced_cleanup')and not r.get('cleanup_errors')and not r.get('running_descendants_after_cleanup')and not r.get('terminated_process_groups')
 if not good(phase('preparation',[ROOT/'source-inputs/prepare.py'])):return 1
 deadline=time.monotonic()+1200
 while not(ROOT/'custody-ready.json').exists():
  if time.monotonic()>=deadline:raise TimeoutError('complete input custody was not durably acknowledged')
  time.sleep(0.05)
 ready=json.loads((ROOT/'custody-ready.json').read_bytes());assert ready['status']=='COMPLETE_INPUT_CUSTODY_DURABLE'and ready['preparation']==pin((ROOT/'preparation.json').read_bytes())
 package=ROOT/'package';lock=pin((package/'source-lock.json').read_bytes());base=[package/'run.py','--source-lock-sha256',lock['sha256']]
 if not good(phase('source',base+['--mode','source','--output',ROOT/'source-actual-v1'])):return 1
 for kind,short in(('ad84','84'),('reshape36','36')):
  actual=ROOT/('native'+short+'-v1');phase('native'+short,base+['--mode','native','--kind',kind,'--output',actual]);phase('compare'+short,base+['--mode','compare','--kind',kind,'--actual',actual,'--output',ROOT/('compare'+short+'-v1')])
 results={short:json.loads((ROOT/('compare'+short+'-v1/report.json')).read_bytes())for short in('84','36')};passed=all(good(r['receipt'])for r in receipts)and all(r['status']=='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'and r['failed']==0 and r['differences']==0 for r in results.values())
 report=dict(status='PASS_C_SINGLE_COLD_ORIGINAL84_AND_RESHAPE36'if passed else'FAIL_C_SINGLE_COLD_ORIGINAL84_AND_RESHAPE36',scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',receipts=receipts,results=results,original_phase_timeout_seconds=1200,additional_outer_timeout_seconds=None,paired_qualification_granted=False,public_entry_qualification_granted=False,old_physical_qualification_transferred=False,original35_qualified=False)
 (ROOT/'actual-phase-receipts.json').write_bytes(enc(report));print(json.dumps({k:v for k,v in report.items()if k not in('receipts','results')},sort_keys=True),flush=True);return int(not passed)
if __name__=='__main__':raise SystemExit(main())
