#!/usr/bin/env python3
"""Restore the complete native16 record archive; never run native or Torch."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def need(ok,message):
 if not ok:raise AssertionError(message)
def main():
 p=argparse.ArgumentParser();p.add_argument('--carrier',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 cb=a.carrier.read_bytes();mb=a.manifest.read_bytes()
 need(pin(cb)==dict(bytes=379993,sha256='8018e406672489325f4bcf7b9a4ebc6f0571c06e08afe9fa108d2ab02acae19d',git_blob_sha1='87ed40747666ee76bfe6e5c51f71dc77ef4c6f8e'),'whole immutable base64 carrier')
 need(pin(mb)==dict(bytes=198741,sha256='fd95daf209845fa14b23a51c5ab223c8fbd734e74addf3ea936993d9b2d56a1e',git_blob_sha1='3c8283a32a04094776d7700a20d82196c1216936'),'whole lossless original manifest')
 need(cb.endswith(b'\n')and b'\n'not in cb[:-1],'one terminal carrier LF')
 raw=base64.b64decode(cb[:-1],validate=True);m=json.loads(mb)
 need(pin(raw)=={k:m['archive'][k]for k in ('bytes','sha256','git_blob_sha1')},'whole binary archive')
 need(m['files']==441 and m['bytes']==11563566 and len(m['members'])==441 and m['whole_archive_member_reread'] and m['original_files_unchanged'],'complete original census')
 need(not a.output.exists(),'new materialization only');a.output.mkdir(parents=True,mode=0o700)
 count=0;total=0;seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as archive:
  for member in archive:
   rel=PurePosixPath(member.name)
   need(not rel.is_absolute()and '..'not in rel.parts and str(rel)==member.name and member.name not in seen,'unique bounded member')
   need(member.isfile()and not member.issym()and not member.islnk(),'ordinary original file')
   row=m['members'][member.name];need(member.size==row['bytes']and member.mode==row['mode'],'original member size/mode')
   body=archive.extractfile(member).read();need(pin(body)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')},'whole original member')
   target=a.output.joinpath(*rel.parts);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as f:f.write(body)
   os.chmod(target,row['mode']);need(target.read_bytes()==body and stat.S_ISREG(target.lstat().st_mode)and target.lstat().st_nlink==1,'whole new materialization')
   seen.add(member.name);count+=1;total+=len(body)
 need(seen==set(m['members'])and count==441 and total==11563566,'whole exact member population')
 print(json.dumps(dict(status='PASS_FULL_ORIGINAL_NATIVE16_ARCHIVE',files=count,bytes=total,source_metadata_remains_original_manifest=True,current_inode_identity_not_historical=True,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
