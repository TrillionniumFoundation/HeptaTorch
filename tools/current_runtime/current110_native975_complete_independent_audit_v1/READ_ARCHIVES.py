#!/usr/bin/env python3
"""Read all exact native975/reference artifact bytes and recover an isolated tree."""
import argparse,binascii,gzip,hashlib,json,stat,zipfile
from pathlib import Path,PurePosixPath
FIXED={
 'native':{'artifact_id':18297250976,'zip_bytes':45729274,'zip_sha256':'c296c47b15c6d3d43fee7b2a57f189ba2faeb65bf26816256c99183e7378175a','members':10614,'decoded_bytes':216912693},
 'reference':{'artifact_id':18295704794,'zip_bytes':41258411,'zip_sha256':'bd1e31649546ba978e2fe7c2707329d5c6220472284f6c6a3e5734a719b2106e','members':357,'decoded_bytes':56355995}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read_archive(kind,path,output):
 fixed=FIXED[kind];need(path.is_file()and not path.is_symlink(),'ordinary input ZIP');before=version(path.stat())
 h=hashlib.sha256();n=0
 with path.open('rb')as f:
  for b in iter(lambda:f.read(262144),b''):h.update(b);n+=len(b)
 need(n==fixed['zip_bytes']and h.hexdigest()==fixed['zip_sha256'],'complete fixed ZIP identity')
 need(not output.exists(),'fresh isolated extraction root');output.mkdir(mode=0o700,parents=True)
 rows=[]
 with zipfile.ZipFile(path)as z:
  infos=z.infolist();need(len(infos)==fixed['members']and sum(i.file_size for i in infos)==fixed['decoded_bytes'],'complete bounded member count and decoded extent')
  names=set()
  for i in infos:
   name=i.filename;p=PurePosixPath(name);mode=(i.external_attr>>16)&65535
   need(name and '\\'not in name and '\x00'not in name and not p.is_absolute()and str(p)==name and all(x not in ('','.','..')for x in name.split('/')),'canonical relative ZIP member')
   need(name not in names and not i.is_dir()and not i.flag_bits&1 and stat.S_IFMT(mode)in(0,stat.S_IFREG),'unique unencrypted ordinary member');names.add(name)
  for name in names:
   for parent in PurePosixPath(name).parents:
    if str(parent)!='.':need(str(parent)not in names,'no file ancestor collision')
  for i in infos:
   p=output.joinpath(*PurePosixPath(i.filename).parts);p.parent.mkdir(parents=True,exist_ok=True)
   digest=hashlib.sha256();crc=n=0
   with z.open(i)as src,p.open('xb')as dst:
    for b in iter(lambda:src.read(262144),b''):
     n+=len(b);need(n<=i.file_size,'bounded exact decoded member');digest.update(b);crc=binascii.crc32(b,crc);dst.write(b)
   need(n==i.file_size and crc&0xffffffff==i.CRC,'entire member size/CRC32')
   row={'path':i.filename,'bytes':n,'sha256':digest.hexdigest(),'crc32':f'{i.CRC:08x}','compressed_bytes':i.compress_size,'compression':i.compress_type}
   need(pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')},'entire extraction readback');rows.append(row)
 need(version(path.stat())==before,'original ZIP unchanged over all member reads')
 raw=b''.join(json.dumps(r,sort_keys=True,separators=(',',':')).encode()+b'\n'for r in rows)
 (output.parent/(kind+'-COMPLETE_MEMBERS.jsonl')).write_bytes(raw)
 (output.parent/(kind+'-COMPLETE_MEMBERS.jsonl.gz')).write_bytes(gzip.compress(raw,mtime=0))
 report={'kind':kind,'status':'PASS_COMPLETE_ZIP_AND_ALL_MEMBERS','fixed':fixed,'complete_unique_safe_names':True,'all_member_CRC32_SHA256':True,'inventory':pin(raw),'archive_version':before,'native_execution':False,'numerical_qualification':None}
 (output.parent/(kind+'-ARCHIVE_REPORT.json')).write_bytes(enc(report));return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 result=[read_archive(k,a.inputs/(k+'.zip'),a.output/k)for k in('native','reference')]
 (a.output/'ARCHIVE_REPORT.json').write_bytes(enc({'run_id':52883855869,'head':'782ac5c3f5d5b5f9b42c038feceb9129a165d19e','results':result,'native_execution':False}));print(json.dumps(result,sort_keys=True))
