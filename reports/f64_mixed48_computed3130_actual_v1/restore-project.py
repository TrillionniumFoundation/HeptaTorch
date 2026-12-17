#!/usr/bin/env python3
"""Restore the exact prior sixteen project files without altering any original scope."""
from pathlib import Path
import hashlib,json,os,shutil,zipfile
HERE=Path(__file__).resolve().parent
WORK=HERE.parent
ARCHIVE=WORK/'heptatorch-native-f64chain3118-r113-v2/library-inputs/HeptaTorch_3112_original12_r105_v1.zip'
PREFIX='/tmp/heptatorch-native-full48-r105-v1/original12/'
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 p=Path(p);s=p.lstat();need(p.is_file() and not p.is_symlink() and s.st_nlink==1,'ordinary whole file')
 return dict(bytes=s.st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
need(pin(ARCHIVE)==dict(bytes=5432407,sha256='6de45b60045ed0409231a7384ec2fe9d6dc9aa636ca27a1cb6ec9c1305874f9a'),'entire original1477 archive')
PROJECT=HERE/'project';OBSERVER=HERE/'observer'
need(not PROJECT.exists() and not OBSERVER.exists(),'fresh restoration roots')
rows=[];checked=0;logical=0
with zipfile.ZipFile(ARCHIVE) as z:
 manifest=json.loads(z.read('manifest.json'));need(manifest['files']==1477 and len(manifest['rows'])==1477,'complete original1477 manifest')
 for row in manifest['rows']:
  b=z.read(row['member']);need(len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],'every original CRC/SHA member')
  need((z.getinfo(row['member']).external_attr>>16)&0o7777==row['mode'],'every original mode')
  checked+=1;logical+=len(b)
  if not row['original_path'].startswith(PREFIX):continue
  relative=Path(row['original_path'][len(PREFIX):]);need(not relative.is_absolute() and '..' not in relative.parts,'safe relative original path')
  if relative.parts[0] not in ('tests','tools','reference'):continue
  p=PROJECT/relative;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(b)
  p.chmod(row['mode']);need(pin(p)==dict(bytes=row['bytes'],sha256=row['sha256']),'entire physical original project file')
  rows.append(dict(original=row,restored=str(p)))
need(checked==1477 and logical==24977361 and len(rows)==16,'complete archive and exact original project16')
old=WORK/'heptatorch-native-f64chain3118-r113-v2/observer'
original=list(sorted(p for p in old.iterdir() if p.is_file()));need(len(original)==15,'original observer15')
OBSERVER.mkdir();observer=[]
for src in original:
 dst=OBSERVER/src.name;shutil.copyfile(src,dst);dst.chmod(src.stat().st_mode&0o7777);need(pin(src)==pin(dst),'unchanged complete observer')
 observer.append(dict(name=src.name,original=str(src),**pin(dst),mode=dst.stat().st_mode&0o7777))
SOURCE=HERE/'source';OLD=WORK/'heptatorch-f64-mixed48-native-r115-v1'
for old,new in [('native.py','native.py'),('cases.json','cases.json'),('pure.py','basis-pure-v1.py')]:
 p=SOURCE/new;need(not p.exists(),'new exact source path');shutil.copyfile(OLD/old,p);p.chmod((OLD/old).stat().st_mode&0o7777)
source_map=json.loads((HERE/'pure-v2-source-map.json').read_bytes())
for row in source_map['rows']:
 p=SOURCE/Path(row['path']).name;need(pin(p)==dict(bytes=row['bytes'],sha256=row['sha256']),'whole exact frozen pure-v2 source '+row['path'])
shutil.copyfile(WORK/'heptatorch-mixed48-selected-reference-r115-v1/reference-pins.json',HERE/'reference-pins.json')
proof=dict(schema='heptatorch.mixed3130.project16-restoration.v1',archive=pin(ARCHIVE),original_members_verified=checked,original_logical_bytes=logical,project=rows,observer=observer,source=source_map['rows'],original_paths_opened=0,Torch_executed=False,native_executed=False,numerical_qualification_transferred=False)
with (HERE/'restore-project-report.json').open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS_EXACT_PROJECT16_OBSERVER15_AND_PURE_V2_SOURCE7',archive_members=checked,project=len(rows),observer=len(observer),source=len(source_map['rows'])),sort_keys=True))
