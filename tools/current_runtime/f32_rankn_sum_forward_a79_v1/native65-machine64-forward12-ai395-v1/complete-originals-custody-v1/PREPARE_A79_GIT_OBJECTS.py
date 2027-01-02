#!/usr/bin/env python3
import base64,binascii,hashlib,io,json,os,resource,signal,stat,struct,subprocess,sys,time,traceback,zipfile,zlib
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open('rb')as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();assert os.fstat(f.fileno())==a and p.stat()==a and len(b)==a.st_size
 return b
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=sys.stdin.buffer.read();q=json.loads(raw);R=Path(q['output']);assert str(R)=='/home/qq/HeptaTorch-work/root-git-cp269-v1/a79-custody-stage-v1'and not R.exists();R.mkdir()
def put(p,b):
 assert not p.exists()
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def git(args,data=None):
 p=subprocess.run(['/usr/bin/git','-C',q['repository']]+args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=25,check=False)
 assert p.returncode==0 and not p.stderr,(args,p.returncode,p.stderr.decode('utf8','replace')[:4096])
 return p.stdout
def row(name,b):
 v=pin(b);actual=git(['hash-object','-w','--stdin'],b).decode().strip();assert actual==v['git_blob_sha'] and git(['cat-file','blob',actual])==b
 return dict(path=q['prefix']+'/'+name,sha=actual,bytes=v['bytes'],sha256=v['sha256'],whole_local_Git_object_readback_equal=True)
put(R/'REQUEST.json',raw);put(R/'PREPARE_A79_GIT_OBJECTS.py',q['controller'].encode());assert pin(q['controller'].encode())==q['controller_pin']
start=time.monotonic();cpu=time.process_time();rows=[];report=dict(schema='heptatorch.a79.complete-originals.git-local-staging.v1',status='STARTED',source_originals_unchanged=True,remote_ref_written=False,remote_push_performed=False)
try:
 assert q['repository']=='/home/qq/HeptaTorch-work/root-git-cp269-v1/repository.git'
 assert git(['rev-parse','FETCH_HEAD']).decode().strip()==q['parent'] and git(['rev-parse','FETCH_HEAD^{tree}']).decode().strip()==q['base_tree']
 O=Path(q['original_root']);D=O/'complete-originals-custody-v1';rb=read(D/'REPORT.json');assert pin(rb)==q['capture_report'];r=json.loads(rb)
 assert r['status']=='PASS_COMPLETE_ORIGINALS_BYTE_CUSTODY'and r['original_files']==510 and r['original_bytes']==143699466 and len(r['parts'])==136
 ib=read(D/'INDEX.json');assert pin(ib)==r['index']==q['index'];idx=json.loads(ib);assert len(idx['files'])==510 and idx['unique_members']==310 and sum(f['content']['bytes']for f in idx['files'])==143699466
 a=read(D/'ORIGINALS.zip');assert pin(a)==r['archive']==q['archive'];parts=[];inverse=bytearray()
 for n,x in enumerate(r['parts']):
  assert x['index']==n and x['path']=='parts/%04d.json'%n and x['offset']==len(inverse)
  b=read(D/x['path']);assert pin(b)==x['content'];v=json.loads(b);assert v['index']==n and v['count']==136 and v['offset']==len(inverse)and v['archive']==q['archive']
  z=base64.b64decode(v['data_base64'],validate=True);assert pin(z)==v['chunk']==x['decoded']and len(z)==min(196608,len(a)-len(inverse));inverse.extend(z);parts.append((x['path'],x['content']))
 assert bytes(inverse)==a;del inverse;expected={}
 for f in idx['files']:
  p=PurePosixPath(f['path']);assert not p.is_absolute()and '..'not in p.parts and str(p)==f['path'] and f['member']=='objects/'+f['content']['git_blob_sha']
  assert f['member']not in expected or expected[f['member']]==f['content'];expected[f['member']]=f['content'];source=O.joinpath(*p.parts)
  assert pin(read(source))==f['content']and stat.S_IMODE(source.stat().st_mode)==f['mode']
 assert len(expected)==310;expected['INDEX.json']=pin(ib);members=[]
 with zipfile.ZipFile(io.BytesIO(a))as z:
  assert len(z.infolist())==311 and set(z.namelist())==set(expected)and z.testzip()is None
  for f in z.infolist():
   assert f.compress_type==8 and not(f.flag_bits&1)and stat.S_ISREG(f.external_attr>>16)
   h=struct.unpack_from('<IHHHHHIIIHH',a,f.header_offset);assert h[0]==0x04034b50 and h[3]==8 and not(h[2]&1)
   off=f.header_offset+30+h[-2]+h[-1];compressed=a[off:off+f.compress_size];d=zlib.decompressobj(-15);b=d.decompress(compressed,f.file_size+1)
   assert d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b'' and b==z.read(f.filename)and pin(b)==expected[f.filename]and(binascii.crc32(b)&0xffffffff)==f.CRC
   members.append(dict(member=f.filename,content=expected[f.filename],CRC32='%08x'%f.CRC,raw_DEFLATE_EOF=True))
 for name,w in parts:
  b=read(D/name);assert pin(b)==w;rows.append(row(name,b))
 rows.extend([row('INDEX.json',ib),row('CAPTURE_REPORT.json',rb),row('PREPARE_A79_GIT_OBJECTS.py',q['controller'].encode()),row('STAGING_REQUEST.json',raw)])
 readback=dict(schema='heptatorch.a79.independent-complete-originals-byte-readback.v1',status='PASS_ALL510_ORIGINALS_AND136_PARTS_AND311_ZIP_MEMBERS',archive=q['archive'],index=q['index'],original_files=510,original_bytes=143699466,unique_members=310,ZIP_members=members,all510_current_source_bytes_and_modes_equal=True,all136_part_inverses_equal=True,all311_raw_DEFLATE_EOF_CRC_SHA_GitSHA_equal=True,remote_ref_written=False,remote_original_bytes_read_back=False,wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
 rr=enc(readback);put(R/'READBACK_REPORT.json',rr);rows.append(row('READBACK_REPORT.json',rr))
 ledger=dict(schema='heptatorch.a79.complete-originals.archive-delivery.v1',status='COMPLETE_ORIGINALS_PREPARED_FOR_NONFORCED_GIT_PUBLICATION',prefix=q['prefix'],archive=q['archive'],index=q['index'],original_files=510,original_bytes=143699466,parts=136,all_raw_bytes_and_inverses_validated=True,all_local_Git_blobs_written_and_read_back=True,remote_ref_written_by_staging=False,original_executions_repeated=False,previous_UNKNOWN1435_not_requalified=True,full_PyTorch_qualification=False,files=rows)
 lr=enc(ledger);put(R/'COMPLETE_DELIVERY.json',lr);rows.append(row('COMPLETE_DELIVERY.json',lr))
 report.update(status='PASS_COMPLETE_LOCAL_GIT_BLOBS_AND_ALL_ORIGINAL_BYTES',parent=q['parent'],base_tree=q['base_tree'],archive=q['archive'],rows=rows,files=len(rows),payload_bytes=sum(x['bytes']for x in rows),readback=pin(rr),delivery=pin(lr),wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
except BaseException:report.update(status='FAIL_LOCAL_GIT_STAGING',error=traceback.format_exc(),wall_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
finally:
 put(R/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','files','payload_bytes','readback','delivery','CPU_seconds','wall_seconds','error')},sort_keys=True),flush=True)
signal.alarm(0)
raise SystemExit(0 if report['status'].startswith('PASS_')else 1)
