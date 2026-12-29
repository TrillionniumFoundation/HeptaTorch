import hashlib,json,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(20)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)=={k:q[k]for k in("bytes","sha256")};return b
started=time.monotonic();Q=json.load(sys.stdin);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
packed=read(Q["compressed"]);z=zlib.decompressobj();raw=z.decompress(packed);raw+=z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==Q["decoded"]
F=json.loads(raw);M=F["model_failure"];vraw=read(Q["original_vm"]);V=types.ModuleType("complete_original_vm");exec(compile(vraw,Q["original_vm"]["path"],"exec"),V.__dict__)
modelraw=read(Q["source_model"]);rows=[]
for snapshot in M["snapshots"]:
 b=bytes.fromhex(M["whole_memory_objects"][snapshot["sha256"]]["hex"]);assert pin(b)=={k:snapshot[k]for k in("bytes","sha256")}
 v=V.VM({},b);tables={}
 for kind in range(1,9):
  entries=[]
  for index in range(1,v.slots+1):
   at=128+((kind-1)*v.slots+index-1)*64;words=[v.physical(139264+at+i*8)for i in range(8)]
   if words[1]==1:entries.append(dict(index=index,handle=(words[0]<<32)|(kind<<24)|index,words=words))
  tables[str(kind)]=entries
 live={}
 for n in range(1,v.end):
  p=v.node_pointer(n);words=[v.get(p+i*8)for i in range(84)]
  if words[38]==1:live[str(n)]=dict(pointer=p,words84=words,dtype=words[72],kind=words[5],requires_grad=words[4],public=words[25],refs=words[26],leaf_refs=words[11],queue=words[39],bound_refs=words[50],gradient_flag=words[45],gradient=words[48],gradient_generation=words[49])
 assert bytes(v.memory)==b
 rows.append(dict(snapshot=snapshot,error=v.physical(0),next_node=v.end,slots=v.slots,table_live_counts={k:len(x)for k,x in tables.items()},live_nodes=live,tables=tables))
R=dict(schema="r47.complex32.exact-failed-owner-census.v1",status="PASS_READ_ONLY_EXACT_FAILURE_SNAPSHOTS",inputs=Q,original_vm=pin(vraw),model=pin(modelraw),phase=M["phase"],snapshots=rows,source_error=F["error"],all_snapshot_bytes_verified=True,no_hia_or_model_reexecuted=True,source_gate_executed=False,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-started,limits=dict(cpu_seconds=resource.getrlimit(resource.RLIMIT_CPU),address_space_bytes=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=20))
for name,b in[("INPUTS.json",enc(Q)),("REPORT.json",enc(R))]:
 p=D/name
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b
print(json.dumps(dict(status=R["status"],report=dict(path=str(D/"REPORT.json"),**pin(enc(R))),elapsed_seconds=R["elapsed_seconds"],final=rows[-1]),sort_keys=True),flush=True)
