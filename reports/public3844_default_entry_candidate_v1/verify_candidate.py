#!/usr/bin/env python3
import argparse,hashlib,json,os,shlex,stat,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def encode(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
def read(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,'regular candidate input')
 b=path.read_bytes();t=path.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'whole stable candidate input');return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 lock=json.loads(read(HERE/'source-lock.json'));files={}
 for row in lock['files']:
  raw=read(HERE/row['path']);need(pin(raw)=={k:row[k]for k in ('bytes','sha256')},'whole candidate source pin');files[row['path']]=raw
 inverse=json.loads(files['whole-inverse.json']);proved={}
 for name in ('Makefile','README.md'):
  before=files['before/'+name];after=files['after/'+name];v=before
  for e in inverse[name]['edits']:
   old=e['before'].encode();new=e['after'].encode();need(v.count(old)==1,'unique forward anchor');v=v.replace(old,new)
  need(v==after,'whole forward '+name)
  for e in reversed(inverse[name]['edits']):
   old=e['before'].encode();new=e['after'].encode();need(v.count(new)==1,'unique reverse anchor');v=v.replace(new,old)
  need(v==before,'whole reverse '+name);proved[name]=dict(before=pin(before),after=pin(after),edits=len(inverse[name]['edits']))
 a.output.mkdir(parents=True,exist_ok=False);checkout=a.output/'checkout with spaces';checkout.mkdir()
 for name,raw in files.items():
  if name=='after/Makefile':rel='Makefile'
  elif name.startswith('includes/'):rel=name[len('includes/'):]
  else:continue
  target=checkout/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(0o644);need(read(target)==raw,'stage whole readback')
 commands=[]
 target_output=a.output/'native output with spaces'
 expected=['/usr/bin/python3','-I','-S','-B','tools/current_runtime/float_cumprod3844_v1/portable-retain800/build.py','--repository',str(checkout.resolve()),'--output',str(target_output.resolve())]
 for target in ('native3844-retain800-build','native-current-build'):
  argv=['make','--no-print-directory','-n',target,'HT3844_RETAIN800_PYTHON=/usr/bin/python3','HT3844_RETAIN800_OUTPUT='+str(target_output.resolve())]
  done=subprocess.run(argv,cwd=checkout,env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'LC_ALL':'C'},capture_output=True,timeout=30,check=False)
  (a.output/(target+'.stdout')).write_bytes(done.stdout);(a.output/(target+'.stderr')).write_bytes(done.stderr)
  need(done.returncode==0 and not done.stderr,'actual Make dry-run clean')
  words=shlex.split(done.stdout.decode().replace(chr(92)+chr(10),' '))
  need(words==expected,'exact quoted public3844 argv')
  commands.append(dict(argv=argv,cwd=str(checkout.resolve()),exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr),expanded_argv=words))
 for row in lock['files']:need(pin(read(HERE/row['path']))=={k:row[k]for k in ('bytes','sha256')},'all input bytes reread')
 report=dict(schema='public3844-readme-make-candidate-check.v1',status='PASS_SOURCE_AND_MAKE_DRY_RUN',whole_inverses=proved,commands=commands,original_build_reexecuted=False,native_reexecuted=False,Torch_executed=False)
 raw=encode(report);(a.output/'report.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
