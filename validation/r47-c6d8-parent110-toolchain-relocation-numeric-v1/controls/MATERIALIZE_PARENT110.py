import os,sys,json,hashlib,zlib,stat,resource,signal,time,concurrent.futures
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
started=time.monotonic();D=Path("/home/qq/HeptaTorch-work/r47-complex32-c6d8-parent110-recovered-numeric-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(c,m):
 if not c:raise AssertionError(m)
def put(p,b):
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"full output readback "+str(p))
 return dict(path=str(p),**pin(b))
archive=D/"ORIGINAL_PARENT110.json.zlib"
fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW)
try:
 a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular archive")
 with os.fdopen(fd,"rb",closefd=False)as f:zraw=f.read()
 b=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable archive")
finally:os.close(fd)
need(pin(zraw)==dict(bytes=7611998,sha256="e3b4933233f6e2aa291bdb48ea3d9a42aa913bdc7d3ed26ed6cebdfcff7149db"),"whole original compressed source")
z=zlib.decompressobj();raw=z.decompress(zraw,34274456);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==dict(bytes=34274455,sha256="58b4f7f28b4e9d97b418b6643eaf78010b04f630193dad2b0f434487c3a183ff"),"bounded single exact full source stream")
A=json.loads(raw);need(A["schema"]=="r47.complex32.original-c6d8-parent110.transport.v1","exact archive schema")
ir=A["index"]["whole_utf8"].encode();need(pin(ir)==dict(bytes=44162,sha256="c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f"),"original I retained verbatim")
I=json.loads(ir);groups={"source82":"source82","client14":"client14","canonical_client14":"canonical-client14"}
need(set(A["groups"])==set(groups),"exact original groups")
base=D/"candidate";todo=[];physical={g:{}for g in groups};seen=set()
for g,dir_name in groups.items():
 need(set(A["groups"][g])==set(I[g]),"complete original group")
 need(len(I[g])==({"source82":82,"client14":14,"canonical_client14":14}[g]),"complete population")
 for rel in sorted(I[g]):
  parts=Path(rel).parts;need(not Path(rel).is_absolute()and all(x not in(".","..")for x in parts),"bounded logical member")
  row=A["groups"][g][rel];b=row["whole_utf8"].encode();identity={k:I[g][rel][k]for k in("bytes","sha256")}
  need(pin(b)==identity and row["path"]==I[g][rel]["path"],"whole exact original member "+g+"/"+rel)
  p=base/dir_name/rel;need(str(p)not in seen,"unique physical target");seen.add(str(p));todo.append((g,rel,p,b,identity))
need(len(todo)==110,"all 110 complete inputs validated before materialization")
base.mkdir(mode=0o700,exist_ok=False)
for _,_,p,_,_ in todo:p.parent.mkdir(parents=True,exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:
 futures=[ex.submit(put,p,b)for _,_,p,b,_ in todo]
 for item,future in zip(todo,futures):
  g,rel,p,b,identity=item;row=future.result();need({k:row[k]for k in("bytes","sha256")}==identity,"same original file identity");physical[g][rel]=row
ip=put(D/"ORIGINAL_STATIC_SOURCE_INDEX.json",ir);mp=put(D/"PHYSICAL_INPUTS.json",enc(physical))
for g,rows in physical.items():
 for rel,row in rows.items():need(pin(Path(row["path"]).read_bytes())=={k:I[g][rel][k]for k in("bytes","sha256")},"final full original 110 reread")
cp=put(D/"MATERIALIZE.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode())
report=dict(schema="r47.complex32.c6d8-parent110-physical-relocation.v1",status="PASS_ALL110_EXACT_WORKING_COPY_AND_ORIGINAL_INDEX",original_index=ip,physical_inputs=mp,source_archive=dict(path=str(archive),**pin(zraw)),decoded=pin(raw),counts={g:len(physical[g])for g in groups},all110_original_bytes_unchanged=True,all110_final_readback=True,working_copy_no_per_file_fsync=True,controller=cp,budget=dict(cpu_seconds=60,wall_seconds=60,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time(),SOURCE_executed=False,compiler_executed=False,native_executed=False)
rp=put(D/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,original_index=ip,physical_inputs=mp,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
