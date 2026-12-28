"""Read the complete original344 prefix with the current endpoint; never run a numerical session."""
import ast,hashlib,io,json,os,pathlib,resource,sys,time,traceback
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def read(e):
 p=P(e["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert a.st_nlink==1 and all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
rp=P(sys.argv[1]).absolute();out=P(sys.argv[2]).absolute();assert not out.exists();out.mkdir()
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
raw=rp.read_bytes();q=json.loads(raw);oldq=raw
cq={**q,"output":str(out/"prefix")}
text=read(q["worker"]);boundary=b"batch_size=128;expected_native_sessions="
assert text.count(boundary)==1
prefix=text[:text.index(boundary)]
assert b"sys.addaudithook(audit);sys.path.insert(0,q[" not in prefix and b"import heptatorch as L" not in prefix
request=put(out/"PREFIX_REQUEST.json",enc(cq))
put(out/"COMPLETE_PREFIX_REQUEST_INVERSE.json",dict(original=dict(path=str(rp),**pin(oldq)),new=request,whole_before_utf8=oldq.decode(),whole_after_utf8=enc(cq).decode(),only_output_changed=True))
put(out/"PREFIX_CONTROLLER.py",prefix)
R=dict(status="CHECKING_COMPLETE_ORIGINAL344_PREFIX_ONLY",original_worker=q["worker"],original_request=dict(path=str(rp),**pin(raw)),prefix_controller=dict(path=str(out/"PREFIX_CONTROLLER.py"),**pin(prefix)),numerical_tail_executed=False,native_executed=False,compiler_executed=False,Torch_executed=False,declared_outer_timeout_seconds=600,posix_address_space_max_bytes=4294967296,cgroup_claim=False)
def guard(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("prefix preflight forbids native/compiler/subprocess/network")
sys.addaudithook(guard)
ns={"__name__":"_complete_original344_prefix_only","__file__":q["worker"]["path"]};oldin=sys.stdin;start=time.monotonic()
try:
 sys.stdin=io.TextIOWrapper(io.BytesIO(enc(cq)),encoding="utf-8")
 exec(compile(prefix,q["worker"]["path"],"exec"),ns)
 assert len(ns["selected_cases"])==len(ns["selected_expected"])==344 and ns["selected_ids"]==sorted(ns["selected_ids"])
 assert ns["current_fact"]["all65_record_bytes_checked"]and ns["current_fact"]["all_stack_paths_recomputed"]
 assert ns["current_fact"]["new344_qualification"]is None
 for e in list(ns["watched"].values()):ns["read"](e)
 R.update(status="PASS_COMPLETE_ORIGINAL344_PREFIX_ONLY",source_index=ns["endpoint"]["source_index"],cold_source_index=ns["endpoint"]["cold_source_index"],native=ns["endpoint"]["native"],selected344_ids=ns["selected_ids"],read_inputs=ns["watched"],source_cold_fact=ns["current_fact"],historical_population_and_comparer_checks_preserved=True)
except BaseException as e:R.update(status="FAIL_COMPLETE_ORIGINAL344_PREFIX_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:sys.stdin=oldin
R["elapsed_seconds"]=time.monotonic()-start
result=put(out/"REPORT.json",R);h=put(out/"HANDOFF.json",dict(status=R["status"],report=result,native_executed=False))
print(json.dumps(dict(status=R["status"],handoff=h,report=result),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_ORIGINAL344_PREFIX_ONLY"else 1)
