"""Execute only ten selected numeric cases, API controls, and complete wire replay."""
import argparse,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns');assert all(getattr(s,k)==getattr(t,k) for k in keys)
 return {'physical':[getattr(s,k) for k in keys],**pin(b)}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ['binary','bindings','output']:ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 binary=a.binary.resolve(strict=True);bindings=a.bindings.resolve(strict=True);out=a.output.resolve();assert not out.is_relative_to(HERE);out.mkdir(parents=True,exist_ok=False)
 paths=sorted(p for p in HERE.rglob('*') if p.is_file())+sorted((bindings/'heptatorch').glob('*.py'))+[binary];before={str(p):identity(p) for p in paths};save(out/'inputs-before.json',enc(before))
 profile=json.loads((HERE/'profile.json').read_bytes());assert pin(binary.read_bytes())==profile['image']
 assert set(profile['bindings'])=={p.name for p in (bindings/'heptatorch').glob('*.py')}
 for p in (bindings/'heptatorch').glob('*.py'):assert pin(p.read_bytes())==profile['bindings'][p.name]
 stages=[];began=time.monotonic()
 commands=[('real',[sys.executable,'-I','-S','-B',str(HERE/'run_real.py'),'--binary',str(binary),'--bindings',str(bindings),'--output',str(out/'real')]),('extras',[sys.executable,'-I','-S','-B',str(HERE/'run_extras.py'),'--binary',str(binary),'--bindings',str(bindings),'--output',str(out/'extras')]),('verify',[sys.executable,'-I','-S','-B',str(HERE/'verify.py'),'--records',str(out),'--bindings',str(bindings),'--output',str(out/'verification')])]
 for name,argv in commands:
  d=out/'processes'/name;d.mkdir(parents=True);save(d/'request.json',enc({'argv':argv,'cwd':str(HERE),'timeout_seconds':180}));at=time.monotonic()
  try:
   p=subprocess.run(argv,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180);stdout,stderr=p.stdout,p.stderr;result={'exit_code':p.returncode,'timed_out':False,'stdout_EOF':True,'stderr_EOF':True}
  except subprocess.TimeoutExpired as error:
   stdout,stderr=error.stdout or b'',error.stderr or b'';result={'exit_code':None,'timed_out':True,'stdout_EOF':False,'stderr_EOF':False}
  save(d/'stdout.bin',stdout);save(d/'stderr.bin',stderr);result.update(argv=argv,cwd=str(HERE),elapsed_seconds=time.monotonic()-at,stdout=pin(stdout),stderr=pin(stderr));save(d/'terminal.json',enc(result));stages.append({'name':name,**result})
  if result['exit_code']!=0 or stderr:break
 after={str(p):identity(p) for p in paths};save(out/'inputs-after.json',enc(after));assert before==after
 success=len(stages)==3 and all(x['exit_code']==0 and not x['timed_out'] and x['stderr']['bytes']==0 for x in stages)
 report={'status':'PASS' if success else 'FAIL','stages':stages,'elapsed_seconds':time.monotonic()-began,'image':profile['image'],'source_sha256':profile['source_sha256'],'all_inputs_physically_unchanged':True,'native_executed':any(x['name'] in ('real','extras') for x in stages),'Torch_executed':False,'original_full_population_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
 if success:report['verification']=json.loads((out/'verification/report.json').read_bytes())
 save(out/'report.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k!='stages'},sort_keys=True));return int(not success)
if __name__=='__main__':raise SystemExit(main())
