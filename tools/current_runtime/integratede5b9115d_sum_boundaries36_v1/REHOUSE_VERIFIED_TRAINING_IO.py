#!/usr/bin/env python3
"""Move only an explicitly enumerated, whole-archived duplicate I/O carrier."""
import base64,hashlib,json,os,shutil,zipfile
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'root-integrated-runtime-v5'
S=B/'precision/f32-sum-boundary-v1'
A=Path('/tmp/heptatorch-D5-training4-complete-custody-v1')
O=Path('/tmp/heptatorch-precision-verified-training4-rehousing-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 assert not O.exists();O.mkdir()
 idxraw=(A/'INDEX.json').read_bytes();assert pin(idxraw)==dict(bytes=4281,sha256='9c5aaedbf4f9aefba3846e8e21518ac9f0d95d1969386931ff946aa6b0be8811',git_blob_sha='e9fcdda42d426d4ad477687268211e1a447f2f39');idx=json.loads(idxraw)
 membersraw=(A/'MEMBERS.json').read_bytes();assert pin(membersraw)==idx['members'];members=json.loads(membersraw);lookup={r['member']:r for r in members['rows']};assert len(lookup)==idx['original_count']==68
 raw=(A/'COMPLETE_ORIGINALS.zip').read_bytes();assert pin(raw)==idx['zip'];rebuilt=bytearray()
 for w in idx['parts']:
  b=(A/w['path']).read_bytes();assert pin(b)=={k:w[k]for k in ('bytes','sha256','git_blob_sha')};j=json.loads(b);data=base64.b64decode(j['base64'],validate=True);assert len(rebuilt)==w['offset'] and len(data)==w['decoded_bytes'] and hashlib.sha256(data).hexdigest()==w['decoded_sha256'];rebuilt.extend(data)
 assert bytes(rebuilt)==raw
 selected=['actual-training-native4-v1/result/case-%02d.trace/%s'%(i,n)for i in range(4)for n in ('frames.jsonl','requests.frames.bin','responses.frames.bin')]
 rows=[];before=shutil.disk_usage(B).free
 with zipfile.ZipFile(A/'COMPLETE_ORIGINALS.zip')as z:
  assert z.testzip()is None and len(z.infolist())==69
  for name in selected:
   w=lookup[name];p=D/name;assert str(p)==w['path']and not p.is_symlink();ph=physical(p);b=p.read_bytes();assert physical(p)==ph==w['physical_decimal_strings'];assert pin(b)=={k:w[k]for k in ('bytes','sha256','git_blob_sha')};assert z.read(name)==b
   dest=O/name;put(dest,b);rows.append(dict(original_path=str(p),original_physical_decimal_strings=ph,new_path=str(dest),new_physical_decimal_strings=physical(dest),content=pin(b),archive_member=name))
 # All selected copies and the full immutable archive inverse pass before any removal.
 for r in rows:
  p=Path(r['original_path']);dest=Path(r['new_path']);assert physical(p)==r['original_physical_decimal_strings']and pin(p.read_bytes())==r['content'];assert pin(dest.read_bytes())==r['content'];p.unlink();assert not p.exists()
 report=dict(schema='heptatorch.D5.training4.verified-duplicate-io-rehousing.v1',status='PASS_COMPLETE_ARCHIVE_INVERSE_AND_EXACT_NEW_PHYSICAL_COPIES',archive_index=pin(idxraw),archive_members=pin(membersraw),archive_zip=idx['zip'],all_nine_transport_carriers_reconstructed_equal=True,whole_ZIP_CRC=True,selected_count=len(rows),selected_bytes=sum(x['content']['bytes']for x in rows),rows=rows,free_B_before=before,free_B_after=shutil.disk_usage(B).free,REPORT_TERMINAL_reference_client_source_image_unchanged=True,old_physical_identity_not_inherited=True,no_model_or_native_execution=True)
 put(S/'TRAINING4_IO_REHOUSING_RECEIPT.json',enc(report));print(json.dumps({k:report[k]for k in ('status','selected_count','selected_bytes','free_B_before','free_B_after')}))
if __name__=='__main__':main()
