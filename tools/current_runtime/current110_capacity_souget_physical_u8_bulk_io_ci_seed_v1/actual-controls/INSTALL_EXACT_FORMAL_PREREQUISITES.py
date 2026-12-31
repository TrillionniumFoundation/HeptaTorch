"""Verify all original R54 transports and copy the complete frozen23 bridge inputs."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
PACKAGE=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1/formal-combined/package')
FROZEN=Path('/workspace/heptatorch-owner-bulk-formal-v3/frozen-repository')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 rows=[]
 for r in json.loads((ROOT/'R54_FIXED_INPUTS.json').read_bytes()):
  p=Path(r['path']);raw=p.read_bytes();before=pin(raw)
  if len(raw)==r['bytes']+1 and raw.endswith(b'\n'):
   candidate=raw[:-1];assert pin(candidate)=={k:r[k]for k in('bytes','sha256')}and gitsha(candidate)==r['git_blob_sha'];p.write_bytes(candidate)
  b=p.read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}and gitsha(b)==r['git_blob_sha'];rows.append(dict(role='exact original R54 archive input',path=str(p.relative_to(PACKAGE)),**pin(b),git_blob_sha=gitsha(b),text_writer_extra_final_LF_removed=before!=pin(b)))
 fixed=json.loads((PACKAGE/'tests/current110_capacity_souget_physical_u8_bulk_io/FROZEN_INPUTS.json').read_bytes());assert len(fixed['original'])==23
 for label,r in sorted(fixed['original'].items()):
  b=(FROZEN/r['path']).read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')};p=PACKAGE/r['path'];p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  assert p.read_bytes()==b;rows.append(dict(role='exact original3043 prerequisite',label=label,path=r['path'],**pin(b),git_blob_sha=gitsha(b)))
 result=dict(schema='heptatorch.physical-u8-bulk-io-formal.complete-prerequisite-copies.v1',status='PASS_ALL28_FIXED_PREREQUISITES',files=rows,source_archive_executed=False,original_case_population_changed=False)
 with (ROOT/'EXACT_FORMAL_INPUT_COPIES.json').open('xb')as f:f.write(enc(result))
 print(json.dumps(dict(status=result['status'],files=len(rows),report=pin(enc(result))),sort_keys=True))
if __name__=='__main__':main()
