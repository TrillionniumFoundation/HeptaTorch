#!/usr/bin/env python3
"""Restore all archive members after whole ZIP, original manifest and every byte/mode/link verification."""
import argparse,gzip,hashlib,io,json,os,stat,tarfile,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--zip',type=Path,required=True);p.add_argument('--bytes',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(pin(a.zip)=={'bytes':a.bytes,'sha256':a.sha256},'entire original ZIP')
 a.output.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(a.zip)as z:
  need(len(z.infolist())==len(set(z.namelist()))==3,'exact three archive members')
  identities={}
  for i in z.infolist():
   need(not i.is_dir(),'regular archive member')
   with z.open(i)as f:d=hashlib.file_digest(f,'sha256').hexdigest()
   identities[i.filename]={'bytes':i.file_size,'sha256':d}
  tn=next(n for n in z.namelist()if n.endswith('.tar.gz'));mn=tn+'.manifest.jsonl.gz';vn=tn+'.verification.json'
  verification=json.loads(z.read(vn));need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK','original complete archive proof')
  need(identities[tn]=={k:verification['archive'][k]for k in ['bytes','sha256']}and identities[mn]=={k:verification['manifest'][k]for k in ['bytes','sha256']},'complete tar and manifest identity')
  with gzip.GzipFile(fileobj=io.BytesIO(z.read(mn)))as f:rows=[json.loads(x)for x in f.read().splitlines()]
  expected={x['path']:x for x in rows};need(len(expected)==len(rows)==verification['entries'],'complete unique manifest')
  seen={};files=total=0;directories=[]
  with z.open(tn)as raw,gzip.GzipFile(fileobj=raw)as gz:
   with tarfile.open(fileobj=gz,mode='r|')as tar:
    for item in tar:
     q=PurePosixPath(item.name);need(str(q)==item.name and not q.is_absolute()and '..'not in q.parts and item.name not in seen,'canonical unique original path')
     row={'path':item.name,'mode':item.mode};dest=a.output.joinpath(*q.parts);dest.parent.mkdir(parents=True,exist_ok=True)
     if item.isdir():row['type']='directory';dest.mkdir(exist_ok=True);directories.append((dest,item.mode))
     elif item.isfile():
      row['type']='file';h=hashlib.sha256();n=0
      with tar.extractfile(item)as f,dest.open('xb')as o:
       while b:=f.read(1<<20):o.write(b);h.update(b);n+=len(b)
      need(n==item.size,'entire member EOF');row.update(bytes=n,sha256=h.hexdigest());files+=1;total+=n;dest.chmod(item.mode)
     elif item.issym():
      target=PurePosixPath(item.linkname);need(not target.is_absolute()and '..'not in target.parts,'contained original symbolic link')
      row.update(type='symlink',target=item.linkname);os.symlink(item.linkname,dest)
     else:raise AssertionError('unexpected archived inode')
     need(row==expected.get(item.name),'full original member '+item.name);seen[item.name]=row
   while gz.read(1<<20):pass
   while raw.read(1<<20):pass
  need(set(seen)==set(expected)and files==verification['files']and total==verification['original_bytes'],'all originals accounted')
  for d,mode in reversed(directories):d.chmod(mode)
  for row in rows:
   target=a.output/row['path'];need(stat.S_IMODE(target.lstat().st_mode)==row['mode'],'physical original mode')
   if row['type']=='file':need(pin(target)=={k:row[k]for k in ['bytes','sha256']},'whole physical bytes')
   elif row['type']=='symlink':need(os.readlink(target)==row['target'],'physical link')
  result={'status':'PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_PHYSICAL_RESTORATION','zip':str(a.zip),**pin(a.zip),'members':identities,'entries':len(rows),'files':files,'original_bytes':total,'whole_original_byte_mode_link_readback':True,'full_ZIP_gzip_CRC_EOF':True,'original_manifest':rows,'new_native_executed':False,'prior_numeric_qualification_transferred':False}
  (a.output.parent/(a.output.name+'-readback.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:result[k]for k in ['status','files','entries','original_bytes']}),flush=True)
if __name__=='__main__':main()
