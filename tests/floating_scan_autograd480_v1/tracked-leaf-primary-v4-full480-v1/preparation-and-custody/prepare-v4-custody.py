"""Prepare complete record custody with counted whole original source inverses."""
from pathlib import Path
import hashlib,json,os
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-rank5-portable-v1/qualify480-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def derive(name,changes,proofname):
 before=(OLD/name).read_bytes();text=before.decode();rows=[]
 for a,b,count in changes:
  assert text.count(a)==count,(a,text.count(a),count);text=text.replace(a,b,count);rows.append(dict(before=a,after=b,count=count))
 after=text.encode()
 for r in reversed(rows):
  assert text.count(r['after'])==r['count'];text=text.replace(r['after'],r['before'],r['count'])
 assert text.encode()==before;compile(after,name,'exec');save(ROOT/name,after);save(ROOT/proofname,enc(dict(basis=pin(before),derived=pin(after),edits=rows,whole_original_inverse=True,producer_executed=False,Torch_executed=False)))
def main():
 os.umask(0o022)
 save(ROOT/'source-check-template.py',(ROOT/'controller/source_check.py').read_bytes())
 save(ROOT/'phase-runner-inverse.json',(OLD/'phase-runner-inverse.json').read_bytes())
 derive('prepare-archive-v1.py',[
  ('scan3924-rank5-portable-primary480-complete-records-v3','scan3924-tracked-leaf-primary480-complete-records-v4',1),
  ('scan3924-rank5-portable-primary480-transport-v3','scan3924-tracked-leaf-primary480-transport-v4',1),
  ('scan3924-rank5-portable-primary480-record-archive-v3','scan3924-tracked-leaf-primary480-record-archive-v4',1),
  ('PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE','PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',4),
  ('session_id=36004','session_id=50062',2),
  ('scan3924.rank5.complete-record-archive-inverse.v3','scan3924.tracked-leaf.complete-record-archive-inverse.v4',1)],'prepare-archive-inverse.json')
 derive('prepare-recovery-v1.py',[
  ('PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE','PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',1),
  ('scan3924-rank5-portable-primary-independent-complete480-record-recovery-v3','scan3924-tracked-leaf-primary-independent-complete480-record-recovery-v4',1),
  ('scan3924.rank5.portable-full480-recovery-derivation.v3','scan3924.tracked-leaf-full480-recovery-derivation.v4',1)],'prepare-recovery-inverse.json')
 print(json.dumps(dict(status='PASS_COMPLETE_CUSTODY_SOURCE_DERIVATION_ONLY',native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
