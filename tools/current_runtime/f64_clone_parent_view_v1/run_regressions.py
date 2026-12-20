"""Run the six unchanged published matrices against one new clone-view image."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
N=W/'f64-clone-parent-view-v1';I=W/'scan-view-integration-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:f.write(json.dumps(x,indent=2,sort_keys=True)+'\n')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('binary','runtime-source','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--sha256',required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 native=pin(a.binary.read_bytes());assert native['sha256']==a.sha256
 profile=json.loads((W/'f64-matmul-public-v1/profile.json').read_bytes())
 frozen={r['path']:{k:r[k]for k in('bytes','sha256')}for r in profile['files']}
 prefix='tools/current_runtime/f64_strided_ad_v1/'
 matrices=[('strided16',I/'f64-strided-ad-v1/check_native.py',prefix+'check_native.py',16,True),
 ('permutation8',I/'f64-permute-v1/check_native.py',prefix+'check_permutation.py',8,True),
 ('binary9',I/'f64-binary-permute-v1/check_native.py',prefix+'check_binary.py',9,True),
 ('regressions260',I/'run-integrated-regressions.py',prefix+'run-integrated-regressions.py',260,False),
 ('lifecycle52',I/'run-f64-lifecycle-regressions.py',prefix+'run-f64-lifecycle-regressions.py',52,True),
 ('matmul18',W/'f64-matmul-view-ad-v1/check_native.py','tools/current_runtime/f64_matmul_view_ad_v1/check_native.py',18,True)]
 bound=[]
 for name,path,key,count,source in matrices:
  assert pin(path.read_bytes())==frozen[key];bound.append(dict(path=str(path),published_path=key,**frozen[key]))
 assert pin((I/'original-supervisor.py').read_bytes())==frozen[prefix+'original-supervisor.py']
 for row in json.loads((N/'frozen-binding-pins.json').read_bytes()):
  assert pin((W/'repository'/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')}
 save(a.output/'frozen-runners.json',bound);rows=[];begin=time.monotonic()
 for name,path,key,count,with_source in matrices:
  directory=a.output/name;actual=directory/'actual'
  arguments=[sys.executable,'-I','-S','-B',str(path),'--repository',str(W/'repository'),'--binary',str(a.binary),'--sha256',a.sha256,'--output',str(actual)]
  if with_source:arguments+=['--runtime-source',str(a.runtime_source)]
  command=[sys.executable,'-I','-S','-B',str(N/'run_stage.py'),'--control',str(directory/'control'),'--archive',str(directory/'archive'),'--artifact',str(actual),'--timeout','1200','--']+arguments
  r=subprocess.run(command,check=False)
  rp=actual/'report.json';report=json.loads(rp.read_bytes())if rp.exists()else{}
  ok=r.returncode==0 and report.get('status')=='PASS'
  if count in(16,8,9,18):ok=ok and report.get('passed')==report.get('total')==count and report.get('native')==native
  else:ok=ok and report.get('expected_cases')==count
  rows.append(dict(name=name,status='PASS'if ok else'FAIL',expected_cases=count,exit_code=r.returncode,report=pin(rp.read_bytes())if rp.exists()else None))
  save(directory/'result.json',rows[-1]);print(json.dumps(rows[-1],sort_keys=True),flush=True)
 assert native==pin(a.binary.read_bytes())
 result=dict(schema='heptatorch.f64-clone-parent-view.unchanged-363.v1',status='PASS'if all(r['status']=='PASS'for r in rows)else'FAIL',matrices=rows,expected_cases=363,native=native,elapsed_seconds=time.monotonic()-begin,original_runners_unchanged=True,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if result['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
