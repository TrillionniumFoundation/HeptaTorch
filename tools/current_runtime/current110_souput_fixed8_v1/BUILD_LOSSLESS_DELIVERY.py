"""Create and independently reconstruct a bounded lossless source/evidence delivery.

Every declared logical file retains its full bytes. Equal contents share one
archive member; this changes storage only. This tool runs no native program.
"""
from pathlib import Path, PurePosixPath
import argparse, base64, gzip, hashlib, io, json, os, stat, tarfile, zlib

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def version(s):return [getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')]
def read(p):
 p=Path(p);need(p.is_absolute()and p.resolve(strict=True)==p,'ordinary absolute declared source')
 with p.open('rb')as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),'regular source');b=f.read();c=os.fstat(f.fileno())
 need(version(a)==version(c)==version(p.lstat())and len(b)==a.st_size,'whole physical input unchanged');return b,version(a)
def safe(n):
 p=PurePosixPath(n);need(n and not p.is_absolute()and str(p)==n and '..'not in p.parts and '\\'not in n,'normalized relative delivery name');return n
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--spec',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 spec=json.loads(q.spec.read_bytes());out=q.output;need(not out.exists(),'fresh delivery');prefix=safe(spec['install_prefix'])
 names=[safe(x['name'])for x in spec['direct_files']];need(len(names)==len(set(names)),'unique direct installation targets')
 need(not set(names)&{'COMPLETE_CONTENT_MANIFEST.json','COMPLETE_CONTENT_ENVELOPE.json','DELIVERY_SOURCE_SPEC.json'}and not any(n.startswith('content-parts/')for n in names),'reserved generated targets')
 for x in spec['direct_files']:
  if x['name']=='BUILD_LOSSLESS_DELIVERY.py':need(Path(x['path']).read_bytes()==Path(__file__).read_bytes(),'actual complete exporter source')
 out.mkdir(parents=True);rows=[];unique={};watched={}
 for x in spec['logical_files']:
  name=safe(x['name']);need(name not in {r['name']for r in rows},'unique logical file');raw,v=read(x['path']);p=pin(raw)
  if 'expected'in x:need(p==x['expected'],'exact declared input pin')
  watched[x['path']]=(p,v);member='blobs/'+p['sha256'];rows.append({'name':name,**p,'member':member,'source_path':x['path'],'original_version':v})
  if member in unique:need(unique[member]['pin']==p,'unique full content identity')
  else:unique[member]={'path':x['path'],'pin':p}
 manifest=enc({'schema':'heptatorch.complete-logical-content-custody.v1','context':spec['context'],'logical_files':rows,'logical_count':len(rows),'logical_bytes':sum(r['bytes']for r in rows),'unique_members':len(unique),'unique_bytes':sum(x['pin']['bytes']for x in unique.values()),'new_native_execution':False})
 compressed=out/'COMPLETE_CONTENT.tar.gz';tar_hash=hashlib.sha256();tar_bytes=[0]
 class Observe:
  def __init__(self,target):self.target=target
  def write(self,b):tar_hash.update(b);tar_bytes[0]+=len(b);return self.target.write(b)
  def tell(self):return tar_bytes[0]
  def flush(self):return self.target.flush()
 with compressed.open('xb')as target,gzip.GzipFile(fileobj=target,mode='wb',filename='',mtime=0,compresslevel=6)as gz:
  with tarfile.open(fileobj=Observe(gz),mode='w|',format=tarfile.USTAR_FORMAT)as archive:
   def add(name,b):
    info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o600;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';archive.addfile(info,io.BytesIO(b))
   add('MANIFEST.json',manifest)
   for name,item in sorted(unique.items()):
    raw,v=read(item['path']);need(pin(raw)==item['pin']and v==watched[item['path']][1],'unchanged full body before packing');add(name,raw)
 packed=compressed.read_bytes();need(tar_bytes[0]<(1<<30),'bounded complete expanded archive')
 decoder=zlib.decompressobj(31);decoded=decoder.decompress(packed,tar_bytes[0]+1);decoded+=decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(decoded)==tar_bytes[0]and hashlib.sha256(decoded).hexdigest()==tar_hash.hexdigest(),'complete bounded single gzip EOF')
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as archive:
  members=archive.getmembers();need(len(members)==len(unique)+1 and all(m.isfile()for m in members)and {m.name for m in members}==set(unique)|{'MANIFEST.json'},'all and only ordinary unique tar members')
  need(archive.extractfile('MANIFEST.json').read()==manifest,'whole manifest readback')
  for name,item in unique.items():need(pin(archive.extractfile(name).read())==item['pin'],'every complete content body reconstructed')
 for p,(expected,v)in watched.items():
  raw,after=read(p);need(pin(raw)==expected and after==v,'all original full inputs unchanged after reconstruction')
 installs=[]
 def install(name,b):
  safe(name);p=out/'files'/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  need(p.read_bytes()==b,'whole install output readback');r={'path':str(p),'install_target':prefix+'/'+name,**pin(b),'git_blob_sha':gitsha(b)};installs.append(r);return r
 install('COMPLETE_CONTENT_MANIFEST.json',manifest);parts=[]
 for number,offset in enumerate(range(0,len(packed),512000)):
  body=packed[offset:offset+512000];raw=enc({'schema':'heptatorch.lossless-fixed-binary-part.v1','offset':offset,'raw':pin(body),'data_base64':base64.b64encode(body).decode()})
  row=install('content-parts/%04d.json'%number,raw);parts.append({'name':'content-parts/%04d.json'%number,**{k:row[k]for k in('bytes','sha256','git_blob_sha')}})
 envelope={'schema':'heptatorch.complete-content-bounded-parts.v1','compressed':pin(packed),'decoded_tar':{'bytes':tar_bytes[0],'sha256':tar_hash.hexdigest()},'manifest':pin(manifest),'logical_files':len(rows),'logical_bytes':sum(r['bytes']for r in rows),'unique_content_members':len(unique),'unique_content_bytes':sum(x['pin']['bytes']for x in unique.values()),'parts':parts,'all_full_contents_independently_reconstructed':True,'all_original_physical_versions_unchanged':True,'context':spec['context']}
 install('COMPLETE_CONTENT_ENVELOPE.json',enc(envelope))
 for x in spec['direct_files']:
  raw,v=read(x['path']);raw.decode('utf-8','strict');install(safe(x['name']),raw)
 install('DELIVERY_SOURCE_SPEC.json',enc(spec))
 if 'BUILD_LOSSLESS_DELIVERY.py'not in names:install('BUILD_LOSSLESS_DELIVERY.py',Path(__file__).read_bytes())
 # Reconstruct the compressed stream exclusively from final UTF-8 parts.
 restored=bytearray()
 for row in parts:
  raw=(out/'files'/row['name']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'whole final part identity');j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True)
  need(j['offset']==len(restored)and pin(b)==j['raw'],'complete ordered raw part');restored.extend(b)
 need(bytes(restored)==packed,'all final transport parts reconstruct original gzip')
 result={'schema':'heptatorch.complete-content-installation-manifest.v1','files':installs,'files_count':len(installs),'total_bytes':sum(r['bytes']for r in installs),'context':spec['context'],'complete_lossless_envelope':envelope,'all_actual_contents_fully_reconstructed':True,'native_executed_by_exporter':False}
 (out/'INSTALL_FILES.json').write_bytes(enc(result));print(json.dumps({'files':len(installs),'bytes':result['total_bytes'],'logical_files':len(rows),'unique_contents':len(unique),'compressed':pin(packed),'install_manifest':pin(enc(result))},sort_keys=True))
if __name__=='__main__':main()
