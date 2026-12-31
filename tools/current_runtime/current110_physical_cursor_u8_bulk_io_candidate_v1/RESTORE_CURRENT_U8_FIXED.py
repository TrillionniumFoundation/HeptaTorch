"""Restore the exact frozen u8 fixed-prefix capsule; no compiler or native image executes."""
from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,os,resource,signal,stat,tarfile,time,zlib
ROOT=Path(__file__).resolve().parent
SRC=Path('/dev/shm/heptatorch-owner-bulk-current-audit-v1/u8-fixed-transport')
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/fixed-prefix-candidate')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 os.chmod(p,mode);need(p.read_bytes()==b,'whole restored file')
def alarm(a,b):raise TimeoutError('120second exact frozen native restoration wall')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);start=time.monotonic()
 need(not OUT.exists(),'fresh independent fixed-prefix restoration')
 lr=Path('/workspace/heptatorch-physical-cursor-u8-increments-v1/COMPLETE_DELIVERY_LEDGER.json').read_bytes()
 need(pin(lr)==dict(bytes=82743,sha256='059d7282bdb5522a3ca7ab7eeee307f4b37db47eb6122b3d080330f690f4073d'),'whole frozen u8 delivery ledger')
 j=json.loads(lr);rows=[r for r in j['files']if r['name'].startswith('fixed-capsule/')]
 need(len(rows)==12,'all12 fixed capsule components')
 files={}
 for row in rows:
  name=row['name'].split('/',1)[1];b=(SRC/name).read_bytes()
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'entire immutable Git component '+name);files[name]=b
 e=json.loads(files['CAPSULE.envelope.json']);mraw=files['CAPSULE.MANIFEST.json'];m=json.loads(mraw)
 need(pin(mraw)==e['complete_manifest'],'whole embedded manifest identity')
 blocks=[];offset=0
 for i,row in enumerate(e['parts']):
  b=files[row['name']];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole ordered transport JSON')
  v=json.loads(b);piece=base64.b64decode(v['data_base64'],validate=True)
  need(v['schema']=='heptatorch.complete-capsule-part.v1'and v['index']==i and v['offset']==offset and pin(piece)==v['raw'],'contiguous actual original compressed bytes');blocks.append(piece);offset+=len(piece)
 packed=b''.join(blocks);need(pin(packed)==e['compressed'],'entire frozen compressed capsule')
 d=zlib.decompressobj(31);raw=d.decompress(packed,e['decoded_tar']['bytes']+1);need(not d.unconsumed_tail,'decoded tar bound');raw+=d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==e['decoded_tar'],'single complete gzip CRC and EOF')
 content={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  for a in t:
   need(a.isfile()and not a.sparse and a.name not in content,'ordinary unique tar member');content[a.name]=t.extractfile(a).read();need(len(content[a.name])==a.size,'complete tar member')
 need(content.pop('MANIFEST.json')==mraw and set(content)=={r['member']for r in m['files']}and len(content)==e['unique_payloads'],'exact closed content population')
 need(m['files_count']==e['logical_files']==len(m['files'])==150,'all150 original logical files')
 observations=[]
 for row in m['files']:
  name=row['logical'];parts=PurePosixPath(name).parts;need(not PurePosixPath(name).is_absolute()and parts and all(p not in('','.','..')for p in parts),'safe complete logical path')
  b=content[row['member']];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole actual original payload')
  put(OUT/name,b,stat.S_IMODE(row['version_after']['mode'])&0o777);observations.append(dict(logical=name,**pin(b),git_blob_sha=git(b),original_historical_physical_version=row['version_after']))
 need(pin((OUT/'diagnostic-native').read_bytes())==dict(bytes=16777216,sha256='2c635b544f7ff86483b6e11435abf0b0d7eac0021550ad10f013cff535e19211'),'whole actual u8 fixed-prefix diagnostic image')
 report=dict(schema='heptatorch.u8-bulk.exact-u8-fixed-restoration.v1',status='PASS_ALL150_ORIGINAL_FIXED_FILES',complete_ledger=pin(lr),compressed=e['compressed'],decoded_tar=e['decoded_tar'],files=observations,native_or_compiler_execution=False,original_historical_versions_not_reassigned_to_new_files=True,elapsed_seconds=time.monotonic()-start)
 signal.alarm(0);put(ROOT/'U8_FIXED_RESTORATION_REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],files=len(observations),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
