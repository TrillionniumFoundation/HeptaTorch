"""Reconstruct saved-axis HIA sources and verify frozen records."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 return b
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def dump(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback")
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def recorded_authority(a,controller,stdin,seconds,memory):
 keys={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 need(set(a["six"])==set(a["whole_six_utf8"])==keys,"complete original six records")
 bs={n:a["whole_six_utf8"][n].encode()for n in keys}
 for n,b in bs.items():need(pin(b)==ident(a["six"][n]),"complete original record "+n)
 r=json.loads(bs["request.json"]);e=json.loads(bs["exit.json"]);w=json.loads(bs["exit.witness.json"]);s=a["api_status"];streams=a["api_streams"]
 for x in(r,e,w,s,streams):need(x["job_id"]==a["job_id"],"actual original job identity")
 for x in(r,e,w,s):need(x["launch_nonce"]==a["nonce"],"actual original launch nonce")
 need(w["exit_sha256"]==pin(bs["exit.json"])["sha256"],"actual terminal witness")
 for x in(e,s):
  need(x["exit_code"]==0 and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual original complete exit0")
  need(not any(x["log_truncated"].values())and all(x["log_synced"].values())and all(v is None for v in x["log_errors"].values()),"whole durable streams")
  for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(bs[n+".log"]),stored=len(bs[n+".log"])),"exact recorded stream lengths")
 need(s["state"]=="succeeded"and s["terminal_publication_confirmed"],"confirmed actual success")
 need(r["executable"]=="/usr/bin/python3"and r["args"]==["-I","-S","-B","-c",controller.decode()],"whole original executed controller")
 need(r["timeout_seconds"]==seconds and r["memory_max_bytes"]==memory and r["env"]=={}and r["cwd"]is None and r["nice"]==0 and r["cpu_quota_percent"]is None,"original execution context")
 need(bs["stdin.bin"]==stdin and not bs["stderr.log"],"whole executed input and empty stderr")
 for n in("stdout","stderr"):
  x=streams[n];need(x["offset"]==0 and x["eof"]and x["size"]==x["next_offset"]==len(bs[n+".log"]),"complete API byte ranges")
  need(bytes.fromhex(x["bytes_hex"])==x["text"].encode()==bs[n+".log"],"complete API/raw stream equality")
 return json.loads(bs["stdout.log"].splitlines()[-1])

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--output",required=True,type=pathlib.Path)
 ap.add_argument("--parent-package",type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent
 parent=(a.parent_package or here.parent/"f64_strided_cast_self_root_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");pkg=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(pkg["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in pkg["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 dep=json.loads(read(here/"PARENT.json"))
 need(len(dep["files"])==42 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete fixed F64 parent42")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"parent member "+n)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only reconstruction")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no external numerical implementation")
 sys.addaudithook(audit)
 out.mkdir(parents=True);pm=module("fixed_f64_source_parent",parent/"materialize.py");saved_argv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"complete original F64 parent materialization")
 finally:sys.argv=saved_argv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 spec=json.loads(read(here/"SOURCE_ENDPOINTS.json"))
 dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"))
 before={}
 for g,d in dirs:
  need(len(spec["before"][g])==len(spec["after"][g])==(82 if g=="source82"else 14)and set(spec["before"][g])==set(spec["after"][g]),"whole source/client population")
  before[g]={}
  for n,e in spec["before"][g].items():
   b=read(out/"parent"/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"whole a341 parent endpoint");before[g][n]=b
 for n,e in spec["components"]["f64"].items():need(pin(read(out/"parent"/"candidate"/"source82"/rel(n)))==e,"actual parent F64 source endpoint")
 for g,d in dirs[1:]:
  for n,b in before[g].items():need(read(out/"parent"/"candidate"/d/rel(n))==b,"F64 parent preserves both complete clients")
 bp="tools/current_runtime/build.py";rp="tools/current_runtime/source/runtime.hepta";mp="tools/current_runtime/source/manifest.json"
 builder=module("fixed_view_f64_builder",out/"parent"/"candidate"/"source82"/bp)
 root=out/"parent"/"parent"/"candidate"/"source82"/"tools/current_runtime/source"
 compose=module("whole_view_f64_composition",here/"source/COMPOSE.py")
 T=module("high_named_geometry_transform",here/"source/HIGH_TRANSFORM.py")
 V=module("high_named_geometry_verifier",here/"source/HIGH_VERIFY.py")
 FT=module("published_f64_function_transform",parent/"source/TRANSFORM.py")
 FV=module("published_f64_predicate_verifier",parent/"source/INDEPENDENT_VERIFIER.py")
 FA=module("published_f64_source_application",parent/"source/APPLY_FUNCTION_INCREMENT.py")
 low=json.loads(read(here/"source/LOW_SPEC.json"));high=json.loads(read(here/"source/HIGH_RAW_SPEC.json"))
 source,proof=compose.compose(before["source82"],builder,low,high,T,V,FT,FV,FA,root,spec)
 after=dict(source82=source,client14=before["client14"],canonical_client14=before["canonical_client14"])
 for g,d in dirs:
  for n,b in after[g].items():
   need(pin(b)==spec["after"][g][n],"whole candidate endpoint "+g+"/"+n)
   if g!="source82":need(b==before[g][n],"all28 clients unchanged");ast.parse(b,n)
   dump(out/"candidate"/d/rel(n),b)
 finalroot=out/"candidate"/"source82"/"tools/current_runtime/source"
 def bind(p,digest):
  b=read(p);need(pin(b)["sha256"]==digest,"whole typed input");return b
 _,units,summary=builder.check_sources(json.loads(source[mp]),finalroot,bind)
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14 and len(units)==64,"original64 and14 limits")
 for k in("functions","blocks","instructions"):need(summary[k]==spec["counts"][k],"original typed counts "+k)
 ext=sum(sum(x.decode()not in parsed["definitions"]for x in builder.CALL.findall(body))for e,b,parsed in units for body in parsed["definitions"].values())
 need(ext==spec["counts"]["external_calls"]and len(units)==spec["counts"]["unit_count"],"all external calls and units")
 sa=json.loads(read(here/"evidence/STATIC_ACTUAL.json"))
 st=recorded_authority(sa,read(here/"evidence/STATIC_CONTROLLER.py"),read(here/"evidence/STATIC_REQUEST.json"),300,2147483648)
 need(st==json.loads(read(here/"evidence/STATIC_TERMINAL.json"))and st["status"]=="PASS_SIX_ORDER_SOURCE_COMPOSITION_ONLY","complete recorded source execution")
 need(st["counts"]==spec["counts"]and len(proof["orders"])==6 and all(x["all82_identical"]and x["each_component_inverse"]for x in proof["orders"]),"same complete typed source and six orders")
 need(len(proof["changed_functions"])==len(proof["changed_owners"])==8 and len(proof["new_helpers"])==1 and proof["all28_clients_unchanged"],"exact source/client scope")
 ca=json.loads(read(here/"evidence/COLD_ACTUAL.json"));ch=json.loads(read(here/"evidence/COLD_HANDOFF.json"));cr=json.loads(read(here/"evidence/COLD_REPORT.json"))
 ct=recorded_authority(ca,read(here/"evidence/COLD_CONTROLLER.py"),read(here/"evidence/COLD_REQUEST.json"),600,4294967296)
 need(ct["report"]==ch["report"]and ct["native"]==ch["native"]==cr["native"]and ct["status"]==cr["status"]==ch["status"]=="PASS_COMBINED_VIEW_F64_ORIGINAL64_COLD_BUILD_ONLY","same actual cold image")
 need(ct["handoff"]==ca["handoff"]and ch["source_index"]==st["source_index"]and cr["source_index"]==st["source_index"]and cr["counts"]==spec["counts"],"same complete source and cold identity")
 need(pin(read(here/"evidence/COLD_REPORT.json"))==ident(ch["report"]),"complete recorded cold report")
 owner_prefix="tools/current_runtime/source/units/"
 need(len(cr["changed_objects"])==8 and set(cr["changed_objects"])=={n[len(owner_prefix):-6]for n in proof["changed_owners"]}and cr["unchanged_objects"]==56,"eight changed and56 unchanged objects")
 need(cr["all65_original_child_records_preserved"]and cr["all65_products_fully_reread"]and cr["all_clients_unchanged"]and len(cr["children"])==65,"actual all65 product checks")
 cold=pathlib.PurePosixPath(ch["original65"]["path"]).parent
 for i,c in enumerate(cr["children"]):
  p=str(cold/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  need(c==dict(executable=p,argv=[p],cwd=str(cold),env={"PATH":""}),"original compiler/linker launch context")
 origin=spec["low_component_endpoint_origin"]
 need(origin["report"]==ch["report"]and len(origin["whole_input_entries"])==110 and origin["original_index_json_reconstructed"]is False,"original low component readback provenance")
 for e in origin["whole_input_entries"]:need(cr["watched_inputs"][e["path"]]==e,"actual whole source readback pin")
 ci=json.loads(read(here/"evidence/SOURCE_INDEX.json"))
 for g,d in dirs:
  need(set(ci[g])==set(spec["after"][g]),"same original current index membership")
  for n,e in ci[g].items():need(ident(e)==spec["after"][g][n],"same actual current source index")
 state=json.loads(read(here/"QUALIFICATION.json"))
 need(state["combined_native"]==ch["native"]and state["combined_cold_job"]==ca["job_id"]and state["combined_static_job"]==sa["job_id"],"recorded qualification identities")
 need(state["full_SOURCE_admission"]is None and state["full_PyTorch_qualification"]is None and state["full_long_qualification"]is None,"full qualifications remain open")
 for g,d in dirs:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"complete final source/client reread")
 dump(out/"SOURCE_COMPOSITION_PROOFS.json",encode(proof))
 result=dict(status="PASS_COMBINED_VIEW_F64_SOURCE_MATERIALIZATION_AND_RECORDED_COLD",counts=spec["counts"],source_files=82,client_files=28,all_six_compositions_equal=True,all_component_inverses=True,changed_existing_functions=proof["changed_functions"],new_helpers=proof["new_helpers"],original14_limits=builder.LIMITS,recorded_cold_native=ch["native"],recorded_cold_job=ca["job_id"],compiler_executed=False,native_executed=False,Torch_executed=False,combined_runtime_qualification=state["combined_runtime_qualification"],full_SOURCE_admission=None,full_PyTorch_qualification=None,full_long_qualification=None)
 dump(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
