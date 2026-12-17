#!/usr/bin/env python3
"""Retire one duplicate only after its complete Library proof is itself saved."""
from pathlib import Path
import argparse,hashlib,json,os,stat
ROOT=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def ident(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return dict(bytes=s.st_size,sha256=sha(p),device=s.st_dev,inode=s.st_ino,mode=s.st_mode,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,xattrs={n:os.getxattr(p,n).hex() for n in os.listxattr(p)})
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--artifact-id',type=int,required=True);a=ap.parse_args();d=ROOT/'controls'/str(a.artifact_id)
 proof=d/'library-read-v1/proof.json';saved=json.loads((d/'Library-proof-save.json').read_bytes())['results'][0]
 assert saved['status']=='succeeded' and saved['local_metadata_applied'] and os.getxattr(proof,'user.library-file-id').decode()==saved['library_file_id']
 v=json.loads(proof.read_bytes());assert v['status']=='PASS_INDEPENDENT_COMPLETE_LIBRARY_ZIP_AND_ALL_FOUR_MEMBERS' and v['artifact_id']==a.artifact_id
 p=ROOT/'library-independent'/('artifact-%d.zip'%a.artifact_id);original=ROOT/'data'/p.name
 before=ident(p);assert {k:before[k] for k in ('bytes','sha256')}==v['independent']==v['provider']
 assert before['xattrs']==v['independent_xattrs'] and sha(original)==v['provider']['sha256']
 refs=[];denied=[]
 for proc in Path('/proc').iterdir():
  if not proc.name.isdigit():continue
  try:
   for fd in (proc/'fd').iterdir():
    try:
     z=fd.stat()
     if (z.st_dev,z.st_ino)==(before['device'],before['inode']):refs.append(str(fd))
    except FileNotFoundError:pass
  except FileNotFoundError:pass
  except PermissionError:denied.append(proc.name)
 assert not refs and not denied,(refs,denied)
 assert ident(p)==before
 proof_identity=ident(proof);p.unlink();assert not p.exists()
 result=dict(status='RETIRED_ONLY_VERIFIED_INDEPENDENT_DUPLICATE',artifact_id=a.artifact_id,path=str(p),identity=before,original_retained=str(original),original_sha256=sha(original),Library_original_file_id=v['file_id'],Library_original_library_id=v['library_file_id'],Library_proof=saved,proof_identity=proof_identity,open_descriptors=[],unreadable_processes=[],removed_bytes=before['bytes'])
 (d/'duplicate-retirement.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('status','artifact_id','removed_bytes')}))
if __name__=='__main__':main()
