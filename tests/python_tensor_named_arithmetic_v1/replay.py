"""Rebuild the final client and replay final and preserved original wire records."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 out=a.output.resolve();assert not out.is_relative_to(HERE);out.mkdir(parents=True,exist_ok=False);stages=[];began=time.monotonic();history=out/'restored/history-originals'
 tasks=[('source',[sys.executable,'-I','-S','-B',str(HERE/'materialize.py'),'--output',str(out/'source')]),('restore',[sys.executable,'-I','-S','-B',str(HERE/'restore.py'),'--output',str(out/'restored')]),('wire-final',[sys.executable,'-I','-S','-B',str(HERE/'verify.py'),'--records',str(out/'restored/originals/actual-native-v2'),'--bindings',str(out/'source/bindings/python'),'--output',str(out/'verification')]),('wire-history',[sys.executable,'-I','-S','-B',str(history/'test-bundle/verify.py'),'--records',str(history/'actual-native-v1'),'--bindings',str(history/'candidate/bindings/python'),'--output',str(out/'history-verification')])]
 for name,argv in tasks:
  d=out/'processes'/name;d.mkdir(parents=True);save(d/'request.json',enc({'argv':argv,'cwd':str(HERE),'timeout_seconds':120}));at=time.monotonic();p=subprocess.run(argv,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  save(d/'stdout.bin',p.stdout);save(d/'stderr.bin',p.stderr);r={'name':name,'argv':argv,'exit_code':p.returncode,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'elapsed_seconds':time.monotonic()-at};save(d/'terminal.json',enc(r));stages.append(r)
  if p.returncode!=0 or p.stderr:break
 ok=len(stages)==4 and all(x['exit_code']==0 and x['stderr']['bytes']==0 for x in stages);report={'status':'PASS_FINAL_SOURCE_AND_BOTH_COMPLETE_RECORD_REPLAYS' if ok else 'FAIL','stages':stages,'elapsed_seconds':time.monotonic()-began,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
 if ok:
  report['final_verification']=json.loads((out/'verification/report.json').read_bytes());report['history_verification']=json.loads((out/'history-verification/report.json').read_bytes());report['total_recorded_sessions']=report['final_verification']['sessions']+report['history_verification']['sessions'];report['total_recorded_frames']=report['final_verification']['frames']+report['history_verification']['frames']
 save(out/'report.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k!='stages'},sort_keys=True));return int(not ok)
if __name__=='__main__':raise SystemExit(main())
