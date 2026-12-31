"""Restore the five fixed physical-cursor capsules by their complete immutable bytes."""
from pathlib import Path,PurePosixPath
import hashlib,io,json,os,stat,tarfile,zlib,time
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2')
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/parent')
EXPECTED=json.loads("{\"model\":{\"CAPSULE.envelope.json\":{\"bytes\":1669,\"sha256\":\"3e4ca852dda2100fb4709fe7e5261bfb35b94c1d6d178194e5b8a2e665e0eaaa\",\"git_blob_sha\":\"702cc00240a9a7b52fee2fc6f07857cedb2d155d\"},\"CAPSULE.MANIFEST.json\":{\"bytes\":2210,\"sha256\":\"dbdc11cb0d4177e95c77a59ce8f71b38ac6ef6ce6613d69cdf9a02cad2b17f94\",\"git_blob_sha\":\"5aa306d6ab931c9349258fde45bad630be7061b3\"}},\"source\":{\"CAPSULE.envelope.json\":{\"bytes\":5895,\"sha256\":\"4fffbe4f64f7939fa0a89f6c2f2a76a1df7c64b9f1cae811b5e5cbbce39a83be\",\"git_blob_sha\":\"df7cb1f553b7e3421ba23279e3da936812481ef0\"},\"CAPSULE.MANIFEST.json\":{\"bytes\":123803,\"sha256\":\"76fc7041edb5a1328dee4414b0d998668e7d315a5cb0274a2aaee26409cecd63\",\"git_blob_sha\":\"eb5a6939ffec0aee3d573e171a1a2e15cf35225c\"}},\"native\":{\"CAPSULE.envelope.json\":{\"bytes\":5892,\"sha256\":\"fe02c6968341b6365d4a9da9cc2779a3bf6a2499dcf4b11b017637784013287b\",\"git_blob_sha\":\"062e9fb8102d4ff19d9af3299cb8c3a8437386b8\"},\"CAPSULE.MANIFEST.json\":{\"bytes\":73843,\"sha256\":\"e753b67256a489afb621b8c4261be0a93d66e08480ac023e2377acee293c07c1\",\"git_blob_sha\":\"905f8e48a84cd3ee3aec11449233a792be830fe9\"}},\"fixed\":{\"CAPSULE.envelope.json\":{\"bytes\":2564,\"sha256\":\"03fa2ea65a39f76eef6094c481c553b23714630ef369e6639f8ab4474bbd7a63\",\"git_blob_sha\":\"5af3cbd2a470b634543444a223cbd05158172a77\"},\"CAPSULE.MANIFEST.json\":{\"bytes\":149434,\"sha256\":\"448ba22a6b1dd19704cfcb928d85b28008ddf729bc3e23a20040180b17d44ff2\",\"git_blob_sha\":\"75593754bf9204011461dafe52ac4da83bdeaa59\"}},\"paired\":{\"CAPSULE.envelope.json\":{\"bytes\":1008,\"sha256\":\"c1a05ea0cb02e565a28f499cbfa0de7f2a535048e6481b7d1fa94f1663492128\",\"git_blob_sha\":\"ec98c84ee83ef221adedf6fb3d8093b5492a93d5\"},\"CAPSULE.MANIFEST.json\":{\"bytes\":430167,\"sha256\":\"63f213aef58b7cf0761f2d3f15e527d44de4fa8c50f2d6e8ee7f09fa72eaa0f3\",\"git_blob_sha\":\"6a09563abed5e07cf4fbdbffd9fdc378dccac9ee\"}}}")
READS=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return{k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),'ordinary input')
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb')as f:
  b0=os.fstat(f.fileno());b=f.read();b1=os.fstat(f.fileno())
 c=p.lstat();need(version(a)==version(b0)==version(b1)==version(c)and len(b)==a.st_size,'whole stable physical read')
 READS.append(dict(path=str(p),**pin(b),git_blob_sha=gitsha(b),version_before=version(b0),version_after=version(b1)))
 return b
def fixed(p,e):
 b=read(p);need(pin(b)=={k:e[k]for k in('bytes','sha256')}and gitsha(b)==e['git_blob_sha'],'whole fixed Git component');return b
def put(p,b,mode):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,stat.S_IMODE(mode)&0o777)
 need(read(p)==b,'entire create-only restored file')
def main():
 start=time.monotonic();need(not OUT.exists(),'fresh independent restoration root');reports=[]
 for stage in('model','source','native','fixed','paired'):
  parent=SOURCE/(stage+'-capsule')
  eraw=fixed(parent/'CAPSULE.envelope.json',EXPECTED[stage]['CAPSULE.envelope.json']);e=json.loads(eraw)
  mraw=fixed(parent/'CAPSULE.MANIFEST.json',EXPECTED[stage]['CAPSULE.MANIFEST.json']);m=json.loads(mraw)
  need(e['schema']=='heptatorch.complete-directory-lossless-capsule-envelope.v1'and e['complete_roundtrip_equal']is True,'frozen complete capsule contract')
  need(pin(mraw)==e['complete_manifest']and m['files_count']==len(m['files'])==e['logical_files'],'fixed full logical population')
  packed=read(parent/'COMPLETE.tar.gz');need(pin(packed)==e['compressed'],'whole original compressed capsule')
  d=zlib.decompressobj(31);raw=d.decompress(packed,e['decoded_tar']['bytes']+1)
  need(len(raw)<=e['decoded_tar']['bytes']and not d.unconsumed_tail,'exact decoded bound');raw+=d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==e['decoded_tar'],'entire single gzip CRC EOF and full decoded identity')
  content={}
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
   for member in t:
    need(member.isfile()and not member.sparse and member.name not in content,'unique ordinary tar payload')
    b=t.extractfile(member).read();need(len(b)==member.size,'whole tar member');content[member.name]=b
  need(content.pop('MANIFEST.json')==mraw,'whole embedded original manifest')
  need(set(content)=={x['member']for x in m['files']}and len(content)==e['unique_payloads'],'complete closed unique payload population')
  seen=set();outputs=[]
  for row in m['files']:
   b=content[row['member']];name=row['logical'];parts=PurePosixPath(name).parts
   need(name not in seen and not PurePosixPath(name).is_absolute()and parts and all(x not in('','.','..')for x in parts),'unique safe logical path');seen.add(name)
   need(row['member']=='content/'+row['sha256']and pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'every original whole payload')
   need(row['version_before']==row['version_after'],'all original physical fields retained as historical')
   p=OUT/stage/name;put(p,b,row['version_after']['mode']);outputs.append(dict(logical=name,**pin(b),git_blob_sha=gitsha(b),historical_version=row['version_after']))
  reports.append(dict(stage=stage,compressed=e['compressed'],decoded_tar=e['decoded_tar'],manifest=e['complete_manifest'],files=outputs))
 result=dict(schema='heptatorch.physical-cursor.u8-increments.complete-parent-restoration.v1',status='PASS_ALL_FIVE_COMPLETE_FIXED_CAPSULES',elapsed_seconds=time.monotonic()-start,root_candidate_ledger_git='dd38486c68092e865f5f2c762b79a9144a4773c4',stages=reports,current_physical_reads=READS,original_physical_versions_preserved_without_new_historical_claim=True,semantic_execution_performed=False,native_execution_performed=False)
 (ROOT/'PARENT_RESTORATION_REPORT.json').write_bytes(enc(result))
 print(json.dumps(dict(status=result['status'],elapsed_seconds=result['elapsed_seconds'],logical_files=sum(len(x['files'])for x in reports),current_reads=len(READS)),sort_keys=True))
if __name__=='__main__':main()
