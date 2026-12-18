from pathlib import Path
import gzip,hashlib,io,json,os,resource,stat,sys,tarfile,time
SOURCE=Path('/tmp/HeptaTorch-training-joint3368-original257-native-v2/native257')
OUT=Path('/tmp/HeptaTorch-training-joint3368-original257-complete-reports-v1')
SOURCE_PIN=dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c')
NATIVE_PIN=dict(bytes=12451840,sha256='8449ca1e3e3ca64421f2ebfd42144b67d492fc068cc732d4af6fa67c52d418ee')
GROUPS=[
 ('numeric92',92,8556,17112,3929082,'0b152879f05526d1331a9fa87987baabe07061f0ded591f798736a5484ed0eab'),
 ('boundaries153',153,14229,28458,6450165,'675409c270690139b05a0c3288eefc8a3323984b12b2f0b09e890fb5f06c86e9'),
 ('nonfinite12',12,1116,2232,564369,'a1f02476ab0aaf497e451f4df7dea265e0c05b7d410cdd4951c17395864ae5db')]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pairs(v):
 d={}
 for k,x in v:
  assert k not in d,k
  d[k]=x
 return d
def loads(b):return json.loads(b,object_pairs_hook=pairs)
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p):
 a=identity(p);b=p.read_bytes();assert identity(p)==a and len(b)==a['bytes']
 return b,dict(path=str(p),physical=a,content=pin(b))
def put(p,b):
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def resources():
 st=os.statvfs(OUT.parent);m=[x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')]
 assert len(m)==1 and m[0].split()[2]=='kB'
 return dict(disk_free_bytes=st.f_bavail*st.f_frsize,memory_available_bytes=int(m[0].split()[1])*1024,rss_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
def audit(event,args):
 if event.startswith(('subprocess.','socket.')) or event in ('os.system','os.fork','os.posix_spawn','ctypes.dlopen'):
  raise RuntimeError('Archive-only reader disallows producer execution or network: '+event)
sys.addaudithook(audit)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
started=time.monotonic();before_resource=resources()
assert before_resource['disk_free_bytes']>=512<<20 and before_resource['memory_available_bytes']>=1<<30
OUT.mkdir(parents=True,exist_ok=False)
payload={};before={};summaries=[];allrows=[]
summary_raw,rec=read(SOURCE/'summary.json');assert pin(summary_raw)==dict(bytes=2374,sha256='ed1cf5c182bca5243ec5a922f7a68c3e7b24dadd37919073c9e6a49e1120e0c2')
summary=loads(summary_raw);payload['summary.json']=summary_raw;before['summary.json']=rec
assert summary['status']=='PASS_COMPLETE_ORIGINAL257' and summary['cases']==summary['full_population']==257
assert summary['source']==SOURCE_PIN and summary['native']==NATIVE_PIN and summary['functions']==3368
assert summary['frames']==23901 and summary['complete_owner_endpoints']==47802
assert summary['all_original_cases_observers_and_comparisons_unchanged'] and summary['all_complete_inputs_unchanged'] and not summary['prior_image_qualification_transferred'] and not summary['full_pytorch_rewrite_complete']
for index,(name,count,frames,owners,size,sha) in enumerate(GROUPS):
 rel=name+'/report.json';data,rec=read(SOURCE/name/'execution/report.json')
 assert pin(data)==dict(bytes=size,sha256=sha)
 obj=loads(data);assert obj['schema']=='heptatorch.f64-unary-numeric.native.v1' and obj['status']=='PASS'
 assert obj['cases']==obj['full_scope']==len(obj['rows'])==count and obj['diagnostic_prefix'] is False and obj['failed']==[]
 assert obj['source']==SOURCE_PIN and obj['native']==NATIVE_PIN
 assert obj['frames']==frames and obj['complete_owner_endpoints']==owners
 for k in ('exact_logical_and_storage_bits','exact_layout_and_versions','unchanged_execute_function','native_executed'):assert obj[k] is True
 assert obj['full_pytorch_rewrite_complete'] is False
 assert sum(row['frames'] for row in obj['rows'])==frames and sum(row['owners'] for row in obj['rows'])==owners
 names=[]
 for i,row in enumerate(obj['rows']):
  assert row['status']=='PASS' and row['differences']==[] and row['error'] is None
  names.append(row['name']);allrows.append(dict(group=name,index=i,name=row['name'],status=row['status'],frames=row['frames'],complete_owner_endpoints=row['owners']))
 assert len(set(names))==count
 sr=summary['groups'][index];assert sr['group']==name and sr['status']=='PASS' and sr['cases']==sr['expected_cases']==count and sr['failed']==[] and sr['process_exit_code']==0 and sr['report']==pin(data) and sr['frames']==frames and sr['complete_owner_endpoints']==owners
 payload[rel]=data;before[rel]=rec;summaries.append(dict(group=name,cases=count,frames=frames,complete_owner_endpoints=owners,complete_report=pin(data),all_complete_rows_checked=True))
assert len(allrows)==257
after={}
for rel,rec in before.items():
 b,r=read(Path(rec['path']));assert r==rec and b==payload[rel];after[rel]=r
manifest=dict(schema='heptatorch.joint3368.original257.complete-group-reports-archive.v1',files={k:pin(v) for k,v in payload.items()},original_paths_and_complete_physical_identities=before,source=SOURCE_PIN,native=NATIVE_PIN,cases=257,frames=23901,complete_owner_endpoints=47802,all_three_complete_original_reports=True,original_raw_packet_and_Owner_CAS_files_remain_at_H=True,new_native_or_Torch_executed=False,archive_header_mode_is_normalized_not_original_source_mode=True)
payload['archive-manifest.json']=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
bio=io.BytesIO()
with tarfile.open(fileobj=bio,mode='w',format=tarfile.PAX_FORMAT) as tar:
 for name,b in sorted(payload.items()):
  m=tarfile.TarInfo(name);m.size=len(b);m.mode=0o644;m.mtime=0;m.uid=m.gid=0;m.uname=m.gname=''
  tar.addfile(m,io.BytesIO(b))
raw=bio.getvalue();packed=gzip.compress(raw,compresslevel=9,mtime=0)
put(OUT/'complete-original257-reports.tar.gz',packed)
assert gzip.decompress((OUT/'complete-original257-reports.tar.gz').read_bytes())==raw
seen={}
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tar:
 for m in tar.getmembers():
  assert m.isfile() and m.name not in seen and m.mode==0o644 and not m.name.startswith('/') and '..' not in Path(m.name).parts
  data=tar.extractfile(m).read();assert data==payload[m.name];seen[m.name]=pin(data)
assert set(seen)==set(payload) and len(seen)==5
for rec in before.values():
 b,r=read(Path(rec['path']));assert r==rec
final_resource=resources();assert final_resource['disk_free_bytes']>=512<<20 and final_resource['memory_available_bytes']>=512<<20
result=dict(schema='heptatorch.joint3368.original257.complete-report-custody.v1',status='PASS_COMPLETE_THREE_GROUP_REPORTS_ALL257_ROWS_AND_ARCHIVE_READBACK',source=SOURCE_PIN,native=NATIVE_PIN,archive=pin(packed),uncompressed_tar=pin(raw),archive_members=seen,original_inputs_before=before,original_inputs_after=after,groups=summaries,rows=allrows,cases=257,failed=0,frames=23901,complete_owner_endpoints=47802,resource_before=before_resource,resource_after=final_resource,new_native_or_Torch_executed=False,raw_packet_and_CAS_archive_scope=False,elapsed_seconds=time.monotonic()-started)
put(OUT/'archive-manifest.json',payload['archive-manifest.json'])
put(OUT/'report.json',(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
print(json.dumps(dict(status=result['status'],archive=result['archive'],tar=result['uncompressed_tar'],report=pin((OUT/'report.json').read_bytes()),members=5,cases=257,frames=23901,complete_owner_endpoints=47802,elapsed_seconds=result['elapsed_seconds']),sort_keys=True),flush=True)
