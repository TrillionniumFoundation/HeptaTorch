"""Execute the full original3043 dependency prefix and exact128 selection; no native session."""
import ast,copy,hashlib,io,json,os,resource,stat,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as stream:
  a=os.fstat(stream.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=stream.read();z=os.fstat(stream.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as stream:stream.write(b);stream.flush();os.fsync(stream.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==4
request_path=Path(sys.argv[1]).absolute();expected_request_sha=sys.argv[2];out=Path(sys.argv[3]).absolute()
assert not out.exists();out.mkdir(parents=True)
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
started=time.monotonic()
R=dict(schema="r47.original128.diagnostic-complete-prefix-preflight.v1",status="CHECKING_COMPLETE_ORIGINAL128_DIAGNOSTIC_PREFIX_ONLY",numerical_tail_executed=False,native_executed=False,compiler_executed=False,Torch_executed=False,declared_outer_timeout_seconds=600,posix_address_space_max_bytes=4294967296,cgroup_claim=False)
oldin=sys.stdin
def guard(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("prefix forbids external numerical imports")
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("prefix preflight forbids native/compiler/subprocess/network")
sys.addaudithook(guard)
try:
 raw=request_path.read_bytes();assert pin(raw)["sha256"]==expected_request_sha
 q=json.loads(raw);text=read(q["worker"]);boundary=b"batch_size=128;expected_native_sessions="
 assert text.count(boundary)==1
 prefix=text[:text.index(boundary)]
 assert b"sys.addaudithook(audit);sys.path.insert(0,q["not in prefix and b"import heptatorch as L"not in prefix
 compile(text,q["worker"]["path"],"exec");ast.parse(text)
 prior_projection_raw=read(q["current_request_projection"]);projection=json.loads(prior_projection_raw)
 assert projection["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
 cq=copy.deepcopy(q);cq["output"]=str(out/"prefix");cq.pop("current_request_projection")
 projection["after_without_projection_pin"]=copy.deepcopy(cq)
 projection["whole_after_without_projection_pin_utf8"]=enc(cq).decode()
 for key in("field_changes","actual_544_field_changes"):
  rows=[e for e in projection[key]if e["key"]=="output"];assert len(rows)==1 and rows[0]["after"]==q["output"]
  rows[0]["after"]=cq["output"]
 paired=projection["paired_from_original128"]
 assert paired["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
 paired["after_without_projection_pin"]=copy.deepcopy(cq)
 paired_output=[e for e in paired["changes"]if e["key"]=="output"]
 assert len(paired_output)==1 and paired_output[0]["after"]==q["output"]
 paired_output[0]["after"]=cq["output"]
 prefproj=put(out/"COMPLETE_PREFIX_REQUEST_PROJECTION.json",projection)
 cq["current_request_projection"]=prefproj
 changed=[k for k in q if q[k]!=cq[k]]
 assert changed==sorted(changed)and set(changed)=={"current_request_projection","output"}
 prefreq=put(out/"PREFIX_REQUEST.json",cq)
 projection_inverse=put(out/"COMPLETE_PREFIX_PROJECTION_INVERSE.json",dict(before=q["current_request_projection"],after=prefproj,whole_before_utf8=prior_projection_raw.decode(),whole_after_utf8=enc(projection).decode(),only_output_and_its_exact_recorded_projections_changed=True))
 put(out/"COMPLETE_PREFIX_REQUEST_INVERSE.json",dict(original=dict(path=str(request_path),**pin(raw)),new=prefreq,whole_before_utf8=raw.decode(),whole_after_utf8=enc(cq).decode(),changes=[dict(key=k,before=q[k],after=cq[k])for k in changed],projection_inverse=projection_inverse))
 pp=put(out/"PREFIX_CONTROLLER.py",prefix)
 ns={"__name__":"_complete_original3043_prefix_only","__file__":q["worker"]["path"]}
 sys.stdin=io.TextIOWrapper(io.BytesIO(enc(cq)),encoding="utf-8")
 exec(compile(prefix,q["worker"]["path"],"exec"),ns)
 assert len(ns["full_original_plan"]["cases"])==len(ns["full_original_expected"])==3043
 assert [c["id"]for c in ns["full_original_plan"]["cases"]]==[c["case_id"]for c in ns["full_original_expected"]]==list(range(3043))
 assert [c["id"]for c in ns["plan"]["cases"]]==[c["case_id"]for c in ns["expected"]]==list(range(512,640))
 assert len(ns["plan"]["cases"])==len(ns["expected"])==128
 observer_raw=ns["read"](ns["diagnostic_inputs"]["observer"]);ast.parse(observer_raw);compile(observer_raw,ns["diagnostic_inputs"]["observer"]["path"],"exec")
 assert len(ns["original_definitions"])==13 and ns["current_definitions"]==ns["original_definitions"]
 assert ns["current_tail"]==ns["original_tail"]and pin(ns["current_tail"])=={"bytes":9567,"sha256":"fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5"}
 fact=ns["bound_fact"];assert fact["all65_record_bytes_checked"]and fact["all_stack_paths_recomputed"]
 assert fact["complete_current_clients"]["all28_whole_files_checked"]and fact["complete_current_clients"]["separate_post_cold_overlay"]is False
 for e in list(ns["watched"].values()):ns["read"](e)
 R.update(status="PASS_COMPLETE_ORIGINAL128_DIAGNOSTIC_PREFIX_ONLY",client_kind=q["client_kind"],original_worker=q["worker"],original_request=dict(path=str(request_path),**pin(raw)),prefix_controller=pp,prefix_request=prefreq,original3043_ids=list(range(3043)),selected128_ids=list(range(512,640)),diagnostic_only=True,full3043_qualification=False,source_index=q["source_index"],native=q["native"],source_cold_fact=fact,read_inputs=ns["watched"],original_functions=13,whole_original_numerical_owner_tail=pin(ns["current_tail"]),historical_population_and_comparer_checks_preserved=True)
except BaseException as exc:
 R.update(status="FAIL_COMPLETE_ORIGINAL128_DIAGNOSTIC_PREFIX_ONLY",error=dict(type=type(exc).__name__,text=str(exc),traceback=traceback.format_exc()))
finally:sys.stdin=oldin
R["elapsed_seconds"]=time.monotonic()-started
rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,native_executed=False,compiler_executed=False))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_ORIGINAL128_DIAGNOSTIC_PREFIX_ONLY"else 1)
