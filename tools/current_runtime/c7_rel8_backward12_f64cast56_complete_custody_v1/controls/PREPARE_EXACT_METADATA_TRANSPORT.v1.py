import pathlib,json,hashlib,resource,signal,os
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=pathlib.Path('/home/qq/HeptaTorch-work/precision-c7-regressions-custody-r70-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
dest=R/'metadata-transfer-v1';dest.mkdir();rows=[]
for name,p in [('ORIGINALS.json',R/'capsule/ORIGINALS.json'),('RESTORATION_REPORT.json',R/'restored-v1/RESTORATION_REPORT.json')]:
 st=p.stat();b=p.read_bytes();assert len(b)<1048576
 if name=='ORIGINALS.json':assert pin(b)['sha256']=='ecb2e333e12a300ea43fe3446a40fd2d1a30d6fd1253768462a92f7b8dd935dd'
 else:
  j=json.loads(b);assert j['status']=='PASS_COMPLETE_BYTES_AND_NEW_PHYSICAL_READBACK' and j['file_count']==557 and j['archive_member_count']==558 and j['index']['sha256']=='0959f134243e8d01c35de1d441d0b2dfd40e18924c5015399ad02c39472afe18'
 parts=[]
 for off in range(0,len(b),30000):
  part=b[off:off+30000];part.decode('utf-8');q=dest/(name+'.part-%03d'%(off//30000))
  with q.open('xb')as f:f.write(part);f.flush();os.fsync(f.fileno())
  assert q.read_bytes()==part;parts.append({'path':str(q),'offset':off,'content':pin(part)})
 assert p.read_bytes()==b and (p.stat().st_ino,p.stat().st_mtime_ns,p.stat().st_ctime_ns)==(st.st_ino,st.st_mtime_ns,st.st_ctime_ns)
 rows.append({'name':name,'original_path':str(p),'content':pin(b),'parts':parts})
out={'schema':'heptatorch.c7-regressions.raw-json-metadata-transport.v1','files':rows,'native_or_Torch_executed':False};raw=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode();q=dest/'TRANSFER.json'
with q.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert q.read_bytes()==raw
print(json.dumps(out))
