"""Create an exact archive and run its unchanged record verifier in one bounded process."""
import ast,base64,hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,q=None):
 p=Path(p);need(p.is_file()and not p.is_symlink(),"original regular file")
 b=p.read_bytes()
 if q:need(pin(b)=={k:q[k]for k in("bytes","sha256")},"whole original file identity "+str(p))
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"entire write");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"entire independent readback");return dict(path=str(p),**pin(b))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def timeout(s,f):raise TimeoutError("record-only preparation and verification total sixty-second alarm")
 signal.signal(signal.SIGALRM,timeout);signal.alarm(60)
 need(len(sys.argv)==2,"one explicit request")
 qpath=Path(sys.argv[1]).absolute();qraw=read(qpath);Q=json.loads(qraw)
 need(pin(read(Path(__file__).absolute()))==Q["controller"],"whole executing controller")
 need(Q["budget"]==dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),"one shared record-reader budget")
 root=Path(Q["output_root"]);need(root.is_absolute(),"absolute new output")
 root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
 out=root/"verification";out.mkdir()
 started=time.time_ns();clock=time.monotonic();cpu=time.process_time();code=1
 R=dict(schema="r47.to-route.exact-archive-materialize-and-read.v1",status="FAIL_RECORD_ONLY_ARCHIVE_VERIFICATION",input=dict(path=str(qpath),**pin(qraw)),
        pid=os.getpid(),started_ns=started,budget=Q["budget"],original_model_reexecuted=False,HIA_executed=False,SOURCE_executed=False,native_executed=False)
 try:
  expected=Q["files"];jobs=[];watched={};proof_source=Q["compressed_proof"]
  proof=read(proof_source["path"],proof_source);watched[proof_source["path"]]=proof
  need(len({r["path"]for r in expected})==len(expected),"unique complete archive paths")
  for item in expected:
   rel=Path(item["path"]);need(not rel.is_absolute()and rel.parts and all(x not in(".","..")for x in rel.parts),"safe original archive member")
   source=item["source"]
   if source["kind"]=="utf8":raw=source["whole_utf8"].encode()
   elif source["kind"]=="original_file":
    raw=read(source["path"],item);watched[source["path"]]=raw
   elif source["kind"]=="compressed_part":
    raw=base64.b64encode(proof[source["offset"]:source["offset"]+source["decoded_bytes"]])+b"\n"
   else:raise AssertionError("known exact materialization source")
   need(pin(raw)=={k:item[k]for k in("bytes","sha256")},"exact archive member bytes "+item["path"])
   jobs.append((item["path"],raw))
  with ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,package/name,raw)for name,raw in jobs]
   materialized=[f.result()for f in futures]
  syntax={}
  for name,raw in jobs:
   if name.endswith(".py"):
    tree=ast.parse(raw,filename=name);compile(tree,name,"exec");syntax[name]=dict(nodes=sum(1 for _ in ast.walk(tree)),**pin(raw))
  reader_raw=read(package/"READ_PACKAGE.py",Q["reader"]);reader=types.ModuleType("_r47_original_route_record_reader")
  reader.__file__=str(package/"READ_PACKAGE.py");sys.modules[reader.__name__]=reader
  exec(compile(reader_raw,reader.__file__,"exec"),reader.__dict__)
  stage=time.monotonic();stage_cpu=time.process_time();result=reader.run(package,True)
  result.update(wall_seconds=time.monotonic()-stage,cpu_seconds=time.process_time()-stage_cpu,budget=Q["budget"])
  rp=put(out/"READER_REPORT.json",encode(result))
  need(qpath.read_bytes()==qraw,"whole original request unchanged")
  for p,raw in watched.items():need(read(p)==raw,"all original source and proof bytes remain unchanged")
  R.update(status="PASS_EXACT_ARCHIVE_AND_FULL_ORIGINAL_RECORD_ORACLE",materialized=materialized,python_AST=syntax,reader_report=rp,
   record_reader_result=result,complete_original_inputs_unchanged={p:pin(b)for p,b in watched.items()},archive_manifest=pin(read(package/"PACKAGE_MANIFEST.json")))
  code=0
 except BaseException as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  R.update(exit_code=code,finished_ns=time.time_ns(),wall_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",encode(R));ap=put(out/"ACTUAL.json",encode(dict(schema="r47.to-route.archive-read-actual.v1",status=R["status"],exit_code=code,report=rp,pid=os.getpid(),budget=Q["budget"],wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"],maxrss_kib=R["maxrss_kib"])))
  print(json.dumps(dict(status=R["status"],report=rp,actual=ap),sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
