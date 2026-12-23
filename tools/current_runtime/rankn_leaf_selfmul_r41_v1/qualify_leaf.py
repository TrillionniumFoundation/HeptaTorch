#!/usr/bin/env python3
"""Run the complete unchanged upstream sixteen leaf-self-multiply controls."""
import argparse,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
MANIFEST_SHA='f3e32d23d75fd06a7ba8b81a4af0edbb0dace94d0bc5dcfb36309b101ac3092a'
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),'no input symlinks')
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link input')
 b=p.read_bytes();s={k:str(getattr(a,k))for k in F};need(s=={k:str(getattr(p.lstat(),k))for k in F},'stable complete input')
 return b,{**pin(b),'physical':s}
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'use unoptimized -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--client',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--expected-image-sha256',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--diagnostic',action='store_true');a=p.parse_args()
 repo=a.repository.resolve(strict=True);here=Path(__file__).resolve().parent
 need(here==(repo/'tools/current_runtime/rankn_leaf_selfmul_r41_v1').resolve(strict=True),'exact repository package')
 out=a.output.absolute();need(out.is_absolute()and not out.exists(),'fresh output')
 watch={}
 def bound(path,expected=None):
  b,s=read(path);need(expected is None or pin(b)==expected,'fixed complete bytes '+str(path));watch[str(path)]=(b,s);return b
 mr=bound(here/'LEAF16_SOURCE_INPUTS.json');need(pin(mr)['sha256']==MANIFEST_SHA,'frozen qualifier manifest');manifest=json.loads(mr)
 frozen=here/'frozen-leaf16'
 for name,v in manifest['files'].items():bound(frozen/name,v)
 bound(Path(__file__).resolve());image=a.binary.resolve(strict=True);image_raw=bound(image);need(pin(image_raw)['sha256']==a.expected_image_sha256,'exact native image')
 client=a.client.resolve(strict=True);modules=sorted((client/'heptatorch').glob('*.py'))
 need({x.name for x in modules}==set(manifest['client_modules'])and len(modules)==13,'complete paired client population')
 for path in modules:bound(path,manifest['client_modules'][path.name])
 out.mkdir(parents=True,exist_ok=False)
 argv=[sys.executable,'-I','-S','-B',str(frozen/'self_mul_controls.py'),'--client',str(client),'--binary',str(image),'--expected-image-sha256',a.expected_image_sha256,'--output',str(out/'original')]
 result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600)
 for name,b in [('driver.stdout',result.stdout),('driver.stderr',result.stderr)]:
  with(out/name).open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 report_raw=(out/'original/report.json').read_bytes();observed=json.loads(report_raw)
 plan=json.loads((out/'original/plan.json').read_bytes());expected=json.loads((frozen/'frozen-plan.json').read_bytes())
 need(plan==expected and observed['cases']==16 and observed['complete_population']and observed['native_sessions_attempted']==32,'complete original sixteen and replay sessions')
 need(observed['runner']==manifest['files']['self_mul_controls.py']and observed['unchanged_regression_helper']==manifest['files']['run.py'],'original full controller and helper unchanged')
 need(observed['image']==pin(image_raw)and observed['client']==manifest['client_modules'],'same complete image and client')
 need([row['id']for row in observed['results']]==[row['id']for row in expected],'all original cases in order')
 life=sum(row['lifetime']['status']=='PASS'and row['lifetime']['all_public_handles_revoked']and not row['lifetime']['errors']for row in observed['results'])
 wire=sum(row['wire_replay']is True for row in observed['results'])
 complete=result.returncode==0 and observed['status']=='PASS'and observed['passed']==16 and observed['failed']==0 and life==16 and wire==16
 need(result.returncode in (0,2),'original driver terminal kind')
 for name,(b,s)in watch.items():need(read(Path(name))==(b,s),'complete bytes and nine physical fields unchanged '+name)
 report={'schema':'heptatorch.rankn-leaf-selfmul.original16-qualification.r41.v1','status':'PASS'if complete else'FAILURES_PRESERVED','upstream_commit':manifest['upstream_commit'],'upstream_namespace':manifest['upstream_namespace'],'controller_unchanged':True,'oracle_unchanged':True,'current_torch_execution':False,'cases':16,'passed':observed['passed'],'failed':observed['failed'],'lifetime_passed':life,'wire_replay_passed':wire,'image':pin(image_raw),'client':manifest['client_modules'],'driver_report':{'path':'original/report.json',**pin(report_raw)},'driver_exit_code':result.returncode,'driver_stdout':pin(result.stdout),'driver_stderr':pin(result.stderr),'argv':argv,'inputs':{name:s for name,(_,s)in watch.items()},'all_inputs_unchanged':True,'diagnostic':a.diagnostic,'results':observed['results']}
 rp=save(out/'report.json',report);print(json.dumps({'status':report['status'],'cases':16,'passed':report['passed'],'failed':report['failed'],'lifetime_passed':life,'wire_replay_passed':wire,'report':rp},sort_keys=True))
 if not complete:raise SystemExit(2)
if __name__=='__main__':main()
