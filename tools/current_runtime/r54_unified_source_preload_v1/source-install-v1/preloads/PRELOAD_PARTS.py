import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
PRELOAD_PACKET_PIN={"bytes":980444,"sha256":"b8a3ca14b4feff8d8dc5f81805bd5003a30a9def21f03319d65ad8935d9a6a8c"}
PRELOAD_ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source-retry-inputs-v5"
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
 need(q["schema"]=="r54.unified.complete-source27.one-part-preload.v1"and q["expected_version"]=="absent"and q["create_only"]is True and q["no_overwrite_or_delete"]is True,"exact create-only one-part authority")
 need(q["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),"original bounded preload resources")
 need(all(q[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and q["full_SOURCE_admission"]is None,"unqualified transport bytes only")
 parent=ordinary(q["parent"]);target=ordinary(q["directory"]);staging=ordinary(str(target)+".staging");audit=ordinary(str(target)+"-materialization")
 need(parent.is_dir()and target.parent==staging.parent==audit.parent==parent and len({parent,target,staging,audit})==4,"one ordinary parent and three new sibling directories")
 need(all(not os.path.lexists(p)for p in(target,staging,audit)),"fresh create-only part/staging/audit paths")
 need(len(q["files"])==q["file_count"]==1 and type(q["part_index"])is int and 0<=q["part_index"]<q["part_count"]==len(q["bundle"]["parts"]),"one complete member of finite ordered parts")
 value=q["files"][0];need(set(value)=={"name","row","utf8"},"complete one-part payload")
 name=relative(value["name"]);need("/"not in name,"simple part filename");b=value["utf8"].encode("ascii");r=row(value["row"])
 need(name=="BUNDLE.part%02d.b64"%q["part_index"]and 0<len(b)<=600000 and len(b)%4==0,"bounded complete base64 block")
 need(r==q["bundle"]["parts"][q["part_index"]]==dict(path=str(target/name),**pin(b))and q["closed_names"]==[name]and q["complete_bytes"]==len(b),"exact ordered part identity and complete closed membership")
 import base64
 base64.b64decode(b,validate=True)
 need(len({r["path"]for r in q["bundle"]["parts"]})==q["part_count"]and all(row(r)for r in q["bundle"]["parts"]),"all distinct exact bundle part rows")
 return parent,target,staging,audit,{name:b},{name:r}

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
  report=dict(schema='r54.unified.complete-source27.one-part-preload-report.v1',status='PASS_ONE_EXACT_SOURCE_BUNDLE_PART_ONLY',directory=str(target),file_count=1,complete_bytes=q['complete_bytes'],written_files=rows,all1_complete_readbacks=readbacks,closed_names=sorted(files),atomic_directory_publish=True,all_validation_before_creation=True,all_complete_part_utf8_bytes_preserved=True,part_index=q['part_index'],part_count=q['part_count'],complete_bundle=q['bundle'],entire_bundle_decoded=False,request=dict(path=str(audit/'REQUEST.original.json'),**pin(request_raw)),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
  raw=encoded(report);write(audit,'REPORT.json',raw);closed_tree(audit,{'REQUEST.original.json','REPORT.json'});fsync_dir(audit)
  return dict(status=report['status'],report=dict(path=str(audit/'REPORT.json'),**pin(raw)),file_count=1,full_SOURCE_admission=None)
 except BaseException as e:
  if audit.is_dir()and not os.path.lexists(audit/'FAILURE.json'):
   try:write(audit,'FAILURE.json',encoded(dict(status='FAIL_WITH_DURABLE_STATE_RETAINED',error_type=type(e).__name__,error=str(e),publish_completed=published,no_overwrite_or_delete=True)))
   except BaseException:pass
  raise

def preload_main():
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized exact part preload")
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"complete part request below one MiB")
 q=parse(raw);expected=UNIFIED_PART_REQUEST_PINS.get(str(q.get("part_index")));need(expected is not None and pin(raw)==expected,"entire one frozen part request")
 need(q["parent"]==PRELOAD_PARENT and q["directory"]==PRELOAD_PARENT+"/r54-unified-matching-copy-phase64-source-preload-v1-part%02d"%q["part_index"],"exact new part namespace")
 result=materialize_preload(q,raw);signal.alarm(0);print(json.dumps(result,sort_keys=True),flush=True)

UNIFIED_PART_REQUEST_PINS={'0': {'bytes': 603115, 'sha256': '6bd7d87d48b6f9570caa1786dff048a898c5bf2773aa2d2e74e95a3306773e91'}, '1': {'bytes': 603115, 'sha256': '03fb7f4dfc1c82d64a4cf9803d40b391b684e38f09dc9ad37cd7817777915947'}, '2': {'bytes': 603115, 'sha256': '484a0e6b15ac94e8150408444d30698315ead52f6a19605780a95fc4a6e9e081'}, '3': {'bytes': 603115, 'sha256': '7d0d1f1639d4818f97a798152ea6b3a0033c3d9763e910559617ea1130d29117'}, '4': {'bytes': 108195, 'sha256': 'bee3bd8095402c418eee131ce3db8f840e6ffcac6267dc2ae1a654cc01c6c549'}}

if __name__=='__main__':preload_main()
