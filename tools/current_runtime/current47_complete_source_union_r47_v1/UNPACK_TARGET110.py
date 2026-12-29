"""Create-only whole110 path relocation with original byte identities; no model or SOURCE qualification."""
import concurrent.futures,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
PREFIX=Path("/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1")
OUT=PREFIX/"target110-materialized-v1"
ARCHIVE=Path(str(PREFIX)+".COMPLETE110.json.zlib")
AI_REPORT=Path(str(PREFIX)+".AI395_TRANSPORT_REPORT.json")
SOURCE=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py")
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable input")
 finally:os.close(fd)
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole original identity")
 return b
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original strict Python")
need(not OUT.exists(),"fresh destination");OUT.mkdir(parents=True)
start=time.monotonic_ns();cpu=time.process_time_ns()
code=read(SOURCE,dict(bytes=46957,sha256="0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"))
S=types.ModuleType("_original_stable_read_and_durable_put");S.__file__=str(SOURCE);exec(compile(code,str(SOURCE),"exec"),S.__dict__)
R=dict(schema="r47.current47-float8.complete110-desktop-relocation.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
try:
 zraw=S.read(ARCHIVE,dict(bytes=5746356,sha256="3cdf9f32f7e335ba05b71a13cafc448db4efc5a82239c5156ff5950cd5ea8ca3"))
 decoder=zlib.decompressobj();plain=decoder.decompress(zraw,34421356)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(plain)==dict(bytes=34421355,sha256="aa8ca0ee568f82f8a1590d573775251823a1e942da3ad245fa2840715a9ea578"),"whole bounded original package")
 P=S.parse(plain);index_raw=P["index_utf8"].encode();index=S.parse(index_raw)
 need(pin(index_raw)==dict(bytes=41555,sha256="2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b")and index==P["index"]and S.ident(P["source_index"])==pin(index_raw),"original ai395 index bytes unchanged")
 need(set(P["groups"])=={g for g,d,n in GROUPS},"exact original three groups")
 report_raw=S.read(AI_REPORT,dict(bytes=55086,sha256="55fd045a689306915844903ea38e7038ae98d0f93a40d89360026d976e249664"));report=S.parse(report_raw)
 need(report["status"]=="PASS_COMPLETE110_TRANSFER_CUSTODY_ONLY"and report["source_index"]==P["source_index"]and report["compressed"]["sha256"]==pin(zraw)["sha256"]and report["decoded"]==pin(plain),"exact original transfer-only report")
 todo=[]
 for g,d,count in GROUPS:
  need(set(P["groups"][g])==set(index[g])and len(index[g])==count,"entire original group membership")
  for n,row in index[g].items():
   rel=Path(n);need(not rel.is_absolute()and all(x not in("..",".","")for x in rel.parts),"safe original relative member")
   entry=P["groups"][g][n];b=entry["utf8"].encode()
   need(entry["pin"]==row and pin(b)==S.ident(row),"every original complete member row and whole bytes")
   todo.append((g,d,n,row,b))
 need(len(todo)==110 and sum(len(x[4])for x in todo)==32920153,"all110 exact bytes")
 def materialize(t):
  g,d,n,original,b=t;p=OUT/"candidate"/d/n
  actual=S.put(p,b);need(S.ident(actual)==S.ident(original),"same complete member identity at destination")
  return dict(group=g,name=n,original=original,desktop=actual,whole_utf8_roundtrip=True,original_put_fsync_and_full_readback=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:
  futures=[pool.submit(materialize,t)for t in todo]
  rows=[f.result()for f in futures]
 need([(r["group"],r["name"])for r in rows]==[(t[0],t[2])for t in todo],"original complete member order")
 for g,d,count in GROUPS:
  actual={p.relative_to(OUT/"candidate"/d).as_posix()for p in(OUT/"candidate"/d).rglob("*")if p.is_file()}
  need(actual==set(index[g]),"exact actual desktop member closure")
 for row,t in zip(rows,todo):need(S.read(row["desktop"]["path"],row["desktop"])==t[4],"entire final110 physical reread")
 need(S.read(ARCHIVE)==zraw and S.read(AI_REPORT)==report_raw and S.read(SOURCE)==code,"all complete immutable inputs unchanged")
 original_index=S.put(OUT/"ORIGINAL_AI395_SOURCE_INDEX.json",index_raw);original_report=S.put(OUT/"ORIGINAL_AI395_TRANSFER_REPORT.json",report_raw)
 mapping=S.put(OUT/"LOCAL_MEMBER_PATH_MAP.json",dict(schema="r47.current47-float8.whole110-original-to-desktop-path-map.v1",original_source_index=P["source_index"],original_index_bytes=original_index,candidate=str(OUT/"candidate"),member_counts={g:count for g,d,count in GROUPS},total_bytes=32920153,members=rows,only_locator_changes=True,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None))
 R.update(status="PASS_COMPLETE110_DESKTOP_BYTE_RELOCATION_ONLY",archive=dict(path=str(ARCHIVE),**pin(zraw)),decoded=pin(plain),source_index=P["source_index"],original_index_bytes=original_index,original_transfer_report=original_report,path_map=mapping,candidate=str(OUT/"candidate"),member_count=110,member_bytes=32920153,all_original_member_bytes_identical=True,all_actual_member_closures_exact=True,all110_final_readbacks_complete=True,all_original_read_put_fsync_semantics_retained=True,all_workers_joined=True)
except BaseException as e:R.update(status="FAIL_COMPLETE110_DESKTOP_BYTE_RELOCATION_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=20,alarm_seconds=60,memory_max_bytes=2147483648))
result=S.put(OUT/"REPORT.json",R);handoff=S.put(OUT/"HANDOFF.json",dict(status=R["status"],report=result,source_index=R.get("source_index"),original_index_bytes=R.get("original_index_bytes"),path_map=R.get("path_map"),candidate=R.get("candidate"),full_SOURCE_admission=None,cold_qualification=None,native_qualification=None))
print(json.dumps(dict(status=R["status"],report=result,handoff=handoff),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
