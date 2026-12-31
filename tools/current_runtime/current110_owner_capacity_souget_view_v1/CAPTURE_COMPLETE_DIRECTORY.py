"""Capture a complete declared directory in a deterministic lossless capsule.
All regular files are read in full with nine physical fields before and after;
the complete archive is independently decoded and each original is read again.
"""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,os,stat,tarfile,time,zlib
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return {k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
 need(not p.is_symlink(),'no symlinks')
 with p.open('rb')as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode),'ordinary file');b=f.read();after=os.fstat(f.fileno())
 need(version(before)==version(after)and len(b)==before.st_size,'complete stable physical file')
 return b,version(before)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'entire output equal')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 need(a.input.is_dir()and not a.input.is_symlink()and not a.out.exists(),'ordinary existing source and fresh distinct output')
 need(not a.out.is_relative_to(a.input),'capture output outside source')
 a.out.mkdir(parents=True);start=time.monotonic()
 paths=sorted(p for p in a.input.rglob('*')if p.is_file()or p.is_symlink());rows=[];unique={}
 for p in paths:
  b,v=read(p);r={'logical':p.relative_to(a.input).as_posix(),'original_path':str(p),**pin(b),'git_blob_sha':gitsha(b),'version_before':v,'version_after':v,'member':'content/'+pin(b)['sha256']}
  rows.append(r);unique.setdefault(r['member'],p)
 manifest={'schema':'heptatorch.complete-directory-lossless-capsule.v1','source_root':str(a.input),'files_count':len(rows),'files':rows,'all_original_bytes':sum(x['bytes']for x in rows),'all_nine_physical_fields_unchanged':True}
 raw=enc(manifest);put(a.out/'CAPSULE.MANIFEST.json',raw)
 archive=a.out/'COMPLETE.tar.gz'
 with archive.open('xb')as out,gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=6,mtime=0)as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.USTAR_FORMAT)as t:
  for name,p in [('MANIFEST.json',None)]+sorted(unique.items()):
   b=raw if p is None else read(p)[0];info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o444;info.mtime=0;info.uid=0;info.gid=0;t.addfile(info,io.BytesIO(b))
 compressed=archive.read_bytes();d=zlib.decompressobj(31);h=hashlib.sha256();n=0
 for at in range(0,len(compressed),65536):
  b=d.decompress(compressed[at:at+65536]);h.update(b);n+=len(b)
 b=d.flush();h.update(b);n+=len(b);need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single gzip CRC and EOF')
 seen=set()
 with tarfile.open(fileobj=io.BytesIO(compressed),mode='r|gz')as t:
  for member in t:
   need(member.isfile()and not member.sparse and member.name not in seen,'ordinary unique payload');seen.add(member.name);b=t.extractfile(member).read();need(len(b)==member.size,'whole tar member')
   if member.name=='MANIFEST.json':need(b==raw,'whole embedded manifest')
   else:need(member.name in unique and pin(b)['sha256']==member.name[8:]and b==read(unique[member.name])[0],'entire original payload roundtrip')
 need(seen=={'MANIFEST.json',*unique},'closed complete tar population')
 for row,p in zip(rows,paths):
  b,v=read(p);need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha']and v==row['version_before'],'entire original and all9 physical fields unchanged')
 parts=[]
 for i,at in enumerate(range(0,len(compressed),480000)):
  b=compressed[at:at+480000];piece=enc({'schema':'heptatorch.complete-capsule-part.v1','index':i,'offset':at,'raw':pin(b),'data_base64':base64.b64encode(b).decode()});name=f'parts/part-{i:03d}.json';put(a.out/name,piece);parts.append({'name':name,**pin(piece),'git_blob_sha':gitsha(piece)})
 envelope={'schema':'heptatorch.complete-directory-lossless-capsule-envelope.v1','complete_manifest':pin(raw),'compressed':pin(compressed),'decoded_tar':{'bytes':n,'sha256':h.hexdigest()},'logical_files':len(rows),'unique_payloads':len(unique),'parts':parts,'complete_roundtrip_equal':True}
 put(a.out/'CAPSULE.envelope.json',enc(envelope))
 result={'schema':'heptatorch.complete-directory-capture-observation.v1','status':'PASS_COMPLETE_PHYSICAL_CAPTURE_AND_ROUNDTRIP','logical_files':len(rows),'unique_payloads':len(unique),'compressed':pin(compressed),'decoded_tar':envelope['decoded_tar'],'elapsed_seconds':time.monotonic()-start,'native_executed':False}
 put(a.out/'CAPTURE_REPORT.json',enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
