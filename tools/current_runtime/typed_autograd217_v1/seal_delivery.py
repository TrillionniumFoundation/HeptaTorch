#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,tarfile,lzma,base64,stat
R=Path(__file__).resolve().parent

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def main():
 names=['parent2019.hepta','candidate217.hepta','generate217.py','whole-derivation.json','validate217_final.py','partition-local-final.json','model217.py','model217_controls.py','diagnose217_v1.py','diagnose217_v1.json','README-wire217.md','seal_delivery.py','local-build-launch.json','local-build-terminal.json','local-build.stdout','local-build.stderr']
 for folder in ['generated','draft-v1-preserved','origin-model','origin-parser','model-v1-half','model-v2-half','model-v3-half','model-v4-half','model-v5-half','model-v5-bfloat','controls-v1','local-build-v1','native-check-v1','native-qualification-v1','native-qualification-process-v1']:
  names.extend(str(p.relative_to(R))for p in (R/folder).rglob('*')if p.is_file()and '__pycache__'not in p.parts)
 names=sorted(set(names));rows=[]
 for name in names:
  p=R/name;assert p.is_file()and not p.is_symlink();b=p.read_bytes();rows.append({'path':name,'mode':stat.S_IMODE(p.stat().st_mode),**pin(b)})
 index={'schema':'heptatorch.typed-autograd217.complete-delivery-index.v1','files':rows,'file_count':len(rows),'bytes':sum(x['bytes']for x in rows)}
 ib=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode();(R/'delivery-index.json').write_bytes(ib)
 target=R/'complete-delivery.tar.xz'
 with target.open('xb')as stream:
  with lzma.LZMAFile(stream,'w',preset=6)as z:
   with tarfile.open(fileobj=z,mode='w|')as tar:
    for row in rows:
     p=R/row['path'];b=p.read_bytes();assert pin(b)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
     info=tarfile.TarInfo(row['path']);info.size=len(b);info.mode=row['mode'];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=''
     with p.open('rb')as f:tar.addfile(info,f)
 checked=[]
 with tarfile.open(target,'r:xz')as tar:
  for member,row in zip(tar,rows):
   assert member.isfile()and member.name==row['path'];b=tar.extractfile(member).read();assert pin(b)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')};checked.append(member.name)
 assert checked==names
 data=target.read_bytes();encoded=base64.b64encode(data);(R/'complete-delivery.tar.xz.b64').write_bytes(encoded)
 summary={'index':pin(ib),'archive':pin(data),'archive_base64':pin(encoded),'files':len(rows),'raw_bytes':index['bytes'],'full_roundtrip':True,'candidate':pin((R/'candidate217.hepta').read_bytes()),'native_report':pin((R/'native-qualification-v1/report.json').read_bytes())}
 (R/'delivery-summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':main()
