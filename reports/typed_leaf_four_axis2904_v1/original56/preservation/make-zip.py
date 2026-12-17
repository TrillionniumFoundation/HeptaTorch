#!/usr/bin/env python3
import hashlib,json,pathlib,zipfile
ROOT=pathlib.Path('/dev/shm/heptatorch-four-axis2904-original56-preservation-c10d-v1')
stem='HeptaTorch_FourAxis2904_Original32And24_CompleteOriginals_v1'
tar=ROOT/(stem+'.tar.gz');manifest=ROOT/(stem+'.tar.gz.manifest.jsonl.gz');verification=ROOT/(stem+'.tar.gz.verification.json')
proof=json.loads(verification.read_bytes())
assert proof['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and proof['files']==2511 and proof['entries']==2654 and proof['original_bytes']==11206976 and proof['exclusions']==[]
def pin(p):
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
assert pin(tar)=={k:proof['archive'][k]for k in ['bytes','sha256']}
assert pin(manifest)=={k:proof['manifest'][k]for k in ['bytes','sha256']}
members={p.name:pin(p)for p in (tar,manifest,verification)}
out=ROOT/(stem+'.zip')
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as z:
 for p in (tar,manifest,verification):z.write(p,p.name)
with zipfile.ZipFile(out)as z:
 assert len(z.infolist())==3 and set(z.namelist())==set(members)
 for i in z.infolist():
  with z.open(i)as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  assert {'bytes':i.file_size,'sha256':d}==members[i.filename]
result={'status':'PASS_COMPLETE_2904_ORIGINAL56_ZIP_READBACK','zip':str(out),**pin(out),'members':members,'complete_tar_proof':proof,'all_ZIP_member_SHA_length_CRC_EOF':True}
(ROOT/'zip-readback.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:result[k]for k in ['status','zip','bytes','sha256']}),flush=True)
