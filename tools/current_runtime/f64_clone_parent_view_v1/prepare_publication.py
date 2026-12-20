"""Prepare exact source, results and archive indexes for the clone-view increment."""
from pathlib import Path
import ast,hashlib,json,shutil
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
N=W/'f64-clone-parent-view-v1';R=Path('/run/heptatorch-root-source-recovery2-v1')
O=N/'publication-v1';PREFIX='tools/current_runtime/f64_clone_parent_view_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def main():
 O.mkdir(exist_ok=False);files={}
 def add(relative,p):
  assert relative not in files and p.is_file();raw=p.read_bytes();raw.decode('utf-8')
  if relative.endswith('.py'):ast.parse(raw)
  files[relative]=(p,raw)
 for p in sorted(N.iterdir()):
  if p.is_file()and p.suffix in('.py','.json','.md'):add(p.name,p)
 for p in sorted((N/'delta-v1').rglob('*')):
  if p.is_file():add(str(p.relative_to(N)),p)
 for label,path in [('source',R/'prepared-clone-v1/source-report.json'),('native',R/'native-clone-v1/report.json'),
 ('baseline-source',R/'prepared-M/source-report.json'),('baseline-native',R/'native-M/report.json'),
 ('baseline-view36',R/'baseline36/report.json'),('view36',R/'clone36-v1/report.json'),
 ('regressions363',R/'regressions363-v1/report.json'),
 ('baseline-matmul36',R/'matmul36-baseline-v1/report.json'),('matmul36',R/'matmul36-clone-v1/report.json')]:
  add('reports/'+label+'.json',path)
 archives=[('baseline-source',N/'matmul-source-recovery-archive-v1'),('baseline-native',N/'baseline-native-archive-v1'),
 ('baseline-view36',N/'baseline36-archive-v1'),('source',R/'clone-source-archive-v1'),('native',R/'clone-native-archive-v1'),
 ('view36',R/'clone36-archive-v1'),('regressions363',R/'regressions363-archive-v1'),
 ('baseline-matmul36',R/'matmul36-baseline-v1-archive'),('matmul36',R/'matmul36-clone-v1-archive')]
 inventory=[]
 for label,path in archives:
  result=json.loads((path/'result.json').read_bytes());archive=path/'complete-originals.tar.gz'
  assert pin(archive.read_bytes())==result['archive']
  inventory.append(dict(name=label,path=str(path),archive=result['archive'],status=result['status'],members=result['members']))
  for name in('index.json','result.json'):add('archive-indexes/'+label+'/'+name,path/name)
 for control in sorted(N.glob('*-control*')):
  if control.is_dir():
   for path in sorted(control.rglob('*')):
    if path.is_file():add('controls/'+str(path.relative_to(N)),path)
 rows=[];target=O/'repository';target.mkdir()
 for relative,(source,raw)in sorted(files.items()):
  p=target/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
  rows.append(dict(path=PREFIX+'/'+relative,source=str(p),mode='100644',**pin(raw),git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
 manifest=dict(schema='heptatorch.f64-clone-parent-view.source-results-publication.v1',namespace=PREFIX,
 files=[{k:v for k,v in row.items()if k!='source'}for row in rows],archives=inventory,
 actual_new_cases=72,actual_unchanged_regressions=363,actual_passing_cases=435,
 baseline_view_passed=2,baseline_matmul_passed=0,baseline_cases_per_matrix=36,
 complete_archive_payload_in_Git=False,archive_transfer_pending=True,full_pytorch_rewrite_complete=False,default_runtime_promoted=False)
 raw=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode();p=target/'publication-manifest.json';p.write_bytes(raw)
 rows.append(dict(path=PREFIX+'/publication-manifest.json',source=str(p),mode='100644',**pin(raw),git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
 dump(O/'prepared-rows.json',rows);dump(O/'archive-inventory.json',inventory)
 print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes']for r in rows),manifest=pin(raw),archive_bytes=sum(r['archive']['bytes']for r in inventory)),sort_keys=True))
if __name__=='__main__':main()
