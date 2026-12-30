import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
PRELOAD_PACKET_PIN={'bytes': 967276, 'sha256': '2e03bad38aa8f540877e41e6ebae289d982503c30ccc7c1e2f2382527652bc81'}
PRELOAD_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source-retry-inputs-v3'
PRELOAD_PARENT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def need(x,m):
 if not x:raise ValueError(m)


def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d


def parse(b):return json.loads(b,object_pairs_hook=unique)


def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p


def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)


def ident(r):return {k:r[k]for k in("bytes","sha256")}


def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0
      and type(r["sha256"])is str and len(r["sha256"])==64 and all(c in "0123456789abcdef"for c in r["sha256"]),"exact whole row")
 p=PurePosixPath(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts,"normalized absolute input")
 return r


def relative(n):
 p=PurePosixPath(n);need(type(n)is str and not p.is_absolute()and str(p)==n and ".."not in p.parts and n not in(".",""),"normalized relative member")
 return n


def write(staging,name,b):
 p=staging/relative(name);ordinary(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"entire newly written member")
 fsync_dir(p.parent)


def publish(staging,target):
 import ctypes
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
 need(rename(-100,os.fsencode(staging),-100,os.fsencode(target),1)==0,"atomic directory RENAME_NOREPLACE; staging retained on failure")
 fsync_dir(target.parent)


def closed_tree(root,expected):
 ordinary(root);need(root.is_dir(),"real complete source directory");found=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlinked source inventory")
  if p.is_file():need(p.lstat().st_nlink==1,"single-link source inventory");found.append(p.relative_to(root).as_posix())
  else:need(p.is_dir(),"only files and directories in source inventory")
 need(sorted(found)==sorted(expected),"closed entire110 source membership")
 return sorted(found)


def validate_preload(q):
 need(q['schema']=='r54.matching-inspection.source-retry-complete-preload.v3'
  and q['expected_version']=='absent'and q['create_only']is True
  and q['no_overwrite_or_delete']is True,'exact create-only preload contract')
 need(q['model_executed']is False and q['H_executed']is False and q['full_SOURCE_admission']is None,'unqualified complete inputs only')
 parent=ordinary(q['parent']);target=ordinary(q['directory']);staging=ordinary(str(target)+'.staging');audit=ordinary(str(target)+'-materialization')
 need(parent.is_dir()and target.parent==staging.parent==audit.parent==parent
  and len({parent,target,staging,audit})==4,'one ordinary parent and three independent new directories')
 need(all(not os.path.lexists(p)for p in(target,staging,audit)),'fresh create-only input/staging/audit paths')
 files={};rows={}
 for value in q['files']:
  need(set(value)=={'name','row','utf8'},'complete exact preload payload')
  name=relative(value['name']);need('/'not in name and name not in files,'unique simple preload filename')
  b=value['utf8'].encode();r=row(value['row'])
  need(r==dict(path=str(target/name),**pin(b))and b.decode()==value['utf8'],'whole exact UTF8 preload identity')
  files[name]=b;rows[name]=r
 need(len(files)==q['file_count']==14 and sum(len(b)for b in files.values())==q['complete_bytes']
  and sorted(files)==q['closed_names'],'all fourteen complete declared input files')
 parts=q['bundle']['parts'];need(len(parts)==8 and len({e['path']for e in parts})==8,'all eight ordered bundle inputs')
 for r in parts:need(rows.get(Path(r['path']).name)==r,'exact full part membership')
 joined=b''.join(files[Path(r['path']).name]for r in parts);need(pin(joined)==q['bundle']['base64'],'whole concatenated base64 authority')
 import base64,zlib
 packed=base64.b64decode(joined,validate=True);need(pin(packed)==q['bundle']['compressed'],'whole compressed source/inverse bundle')
 d=zlib.decompressobj();decoded=d.decompress(packed,q['bundle']['decoded']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==q['bundle']['decoded'],'one complete bounded source/inverse decode')
 bundle=parse(decoded);need(set(bundle)=={'stage','proofs','query_contract'}and len(bundle['stage'])==27 and len(bundle['proofs'])==18,'full27 controls and18 inverse roles')
 for key in('failed_source_original_MCP_copies','failed_source_v2_original_MCP_copies'):
  copies=q[key];need(set(copies)=={'START.raw.json','STATUS.raw.json','STREAMS.raw.json'},'both whole original failed process receipt triples')
  for r in copies.values():need(rows.get(Path(r['path']).name)==r,'raw failure receipt complete identity')
 return parent,target,staging,audit,files,rows

def materialize_preload(q,request_raw):
 parent,target,staging,audit,files,rows=validate_preload(q);published=False
 started=time.monotonic();cpu=time.process_time()
 try:
  audit.mkdir(mode=0o700);fsync_dir(parent);write(audit,'REQUEST.original.json',request_raw)
  staging.mkdir(mode=0o700);fsync_dir(parent)
  for name in sorted(files):write(staging,name,files[name])
  closed_tree(staging,sorted(files))
  for name,b in files.items():need((staging/name).read_bytes()==b,'every complete staged preload byte')
  publish(staging,target);published=True;closed_tree(target,sorted(files));readbacks=[]
  for name,b in sorted(files.items()):
   need((target/name).read_bytes()==b,'every complete published preload byte');readbacks.append(dict(name=name,row=rows[name],entire_bytes_read=True))
  report=dict(schema='r54.matching-inspection.exact-source-preload-materialization.v3',status='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY',directory=str(target),file_count=14,complete_bytes=q['complete_bytes'],written_files=rows,all14_complete_readbacks=readbacks,closed_names=sorted(files),atomic_directory_publish=True,all_validation_before_creation=True,all_original_MCP_utf8_bytes_preserved=True,request=dict(path=str(audit/'REQUEST.original.json'),**pin(request_raw)),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
  raw=encoded(report);write(audit,'REPORT.json',raw);closed_tree(audit,{'REQUEST.original.json','REPORT.json'});fsync_dir(audit)
  return dict(status=report['status'],report=dict(path=str(audit/'REPORT.json'),**pin(raw)),file_count=14,full_SOURCE_admission=None)
 except BaseException as e:
  if audit.is_dir()and not os.path.lexists(audit/'FAILURE.json'):
   try:write(audit,'FAILURE.json',encoded(dict(status='FAIL_WITH_DURABLE_STATE_RETAINED',error_type=type(e).__name__,error=str(e),publish_completed=published,no_overwrite_or_delete=True)))
   except BaseException:pass
  raise

def preload_main():
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576 and pin(raw)==PRELOAD_PACKET_PIN,'whole frozen sub-MiB preload input')
 q=parse(raw);need(q['directory']==PRELOAD_ROOT and q['parent']==PRELOAD_PARENT,'exact fresh authorized preload root')
 result=materialize_preload(q,raw);signal.alarm(0);print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':preload_main()
