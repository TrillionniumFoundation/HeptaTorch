"""Reconstruct one retained-row predicate and verify its exact recorded384 qualification."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 return b
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and".."not in p.parts,"relative member");return p
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,b):
 if not isinstance(b,bytes):b=enc(b)
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback")
def module(name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B required")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"combined_view_geometry_f64_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");M=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact package members")
 for n,e in M["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 dep=json.loads(read(here/"PARENT.json"))
 need(len(dep["files"])==52 and{p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"exact published combined52 parent")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"fixed published parent "+n)
 def audit(event,args):
  if event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):
   p=pathlib.Path(os.path.abspath(os.fsdecode(args[0])));allowed=(here,parent.parent,out,pathlib.Path(sys.base_prefix).absolute())
   need(any(p==r or r in p.parents for r in allowed),"portable reader accessed an undeclared physical path: "+str(p))
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("offline source/record materialization only")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no external numerical implementation")
 sys.addaudithook(audit)
 out.mkdir(parents=True);pm=module("fixed_combined52_retention_parent",parent/"materialize.py");oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"complete original combined52 materialization")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 spec=json.loads(read(here/"SOURCE_ENDPOINTS.json"));dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={}
 for g,d in dirs:
  need(len(spec["before"][g])==len(spec["after"][g])==(82 if g=="source82"else 14)and set(spec["before"][g])==set(spec["after"][g]),"all source/client endpoints")
  before[g]={}
  for n,e in spec["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"whole published feeb endpoint");before[g][n]=b
 T=module("retention_exact_function_transform",here/"source/TRANSFORM.py");V=module("retention_independent_predicate_verifier",here/"source/INDEPENDENT_VERIFIER.py")
 builder=module("retention_original_builder",out/"parent"/"candidate"/"source82"/"tools/current_runtime/build.py")
 after=dict(source82=T.forward(before["source82"]),client14=before["client14"],canonical_client14=before["canonical_client14"])
 need(T.inverse(after["source82"])==before["source82"]and T.forward(T.inverse(after["source82"]))==after["source82"],"entire82 bidirectional byte inverse")
 changed=[n for n in before["source82"]if before["source82"][n]!=after["source82"][n]]
 need(set(changed)=={T.RUNTIME,T.OWNER,T.MANIFEST},"single function/runtime/manifest scope")
 op=builder.parse_source(before["source82"][T.RUNTIME]);np=builder.parse_source(after["source82"][T.RUNTIME])
 need(op["definitions"][T.NAME]==T.BEFORE and np["definitions"][T.NAME]==T.AFTER,"complete exact before and after function")
 need(op["signatures"]==np["signatures"]and op["calls"]==np["calls"]and[n for n in op["definitions"]if op["definitions"][n]!=np["definitions"][n]]==[T.NAME],"entire runtime ABI/calls and all other functions unchanged")
 proof=V.verify(T.BEFORE,T.AFTER,op["signatures"])
 for g,d in dirs:
  for n,b in after[g].items():
   need(pin(b)==spec["after"][g][n],"whole new source/client endpoint")
   if g!="source82":need(b==before[g][n],"all28 client bytes unchanged");ast.parse(b,n)
   dump(out/"candidate"/d/rel(n),b)
 def check(source,root):
  def bind(p,digest):
   b=source["tools/current_runtime/source/"+p.relative_to(root).as_posix()];need(pin(b)["sha256"]==digest,"whole typed source input");return b
  return builder.check_sources(json.loads(source[T.MANIFEST]),root,bind)
 _,oldunits,oldsummary=check(before["source82"],out/"parent"/"candidate"/"source82"/"tools/current_runtime/source")
 _,units,summary=check(after["source82"],out/"candidate"/"source82"/"tools/current_runtime/source")
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14 and len(units)==len(oldunits)==64,"all original64 units/14 limits")
 for k in("functions","blocks","instructions"):need(summary[k]==spec["counts"][k],"typed count "+k)
 ext=sum(sum(x.decode()not in p["definitions"]for x in builder.CALL.findall(body))for e,b,p in units for body in p["definitions"].values())
 need(ext==spec["counts"]["external_calls"]and summary["instructions"]==oldsummary["instructions"]+4,"four pure instructions only")
 for (oe,ob,oo),(ne,nb,nn)in zip(oldunits,units):
  need(oe["name"]==ne["name"]and oo["signatures"]==nn["signatures"]and oo["imports"]==nn["imports"]and oo["exports"]==nn["exports"]and oo["calls"]==nn["calls"],"complete per-unit ABI/import/export/call equality")
  if ne["name"]=="scan3920v1_04":need(T.function(ob)==nb and T.function(nb,True)==ob,"whole owner forward/inverse")
  else:need(ob==nb,"other63 units byte identical")
 import base64,lzma
 bundle=json.loads(read(here/"RECORDS.json"));parts=[]
 for e in bundle["parts"]:
  b=read(here/rel(e["path"]));need(pin(b)==ident(e),"exact evidence part");parts.append(b)
 packed=base64.b64decode(b"".join(parts),validate=True);need(pin(packed)==bundle["packed"],"whole compressed evidence")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);decoded=decoder.decompress(packed);need(decoder.eof and not decoder.unused_data and pin(decoded)==bundle["decoded"],"one exact lossless evidence stream")
 table=json.loads(decoded);records={}
 for key,e in table["records"].items():
  b=e["utf8"].encode()if"utf8"in e else base64.b64decode(e["base64"],validate=True)
  need(pin(b)==ident(e)and key==e["sha256"]+":"+str(e["bytes"]),"whole original evidence bytes");records[key]=b
 need(len(table["paths"])==bundle["source_paths"]and len(records)==bundle["records"],"complete evidence membership")
 def record(e):
  need(e["path"]in table["paths"],"included original record "+e["path"]);b=records[table["paths"][e["path"]]];need(pin(b)==ident(e),"original record pin");return b
 def original_module(e,name):
  m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(record(e),e["path"],"exec"),m.__dict__);return m
 def packed_json(e):
  d=zlib.decompressobj();b=d.decompress(record(e["file"]))+d.flush();need(d.eof and not d.unused_data and pin(b)==e["decoded"],"complete original compressed record");return json.loads(b)
 def authority(A):
  whole=A.get("whole_six_utf8",A.get("whole_five_utf8"));files=A.get("six",A.get("five"));need(isinstance(whole,dict)and isinstance(files,dict)and set(whole)==set(files),"whole authority file set")
  expected={"request.json","stdout.log","stderr.log","exit.json","exit.witness.json"}
  L=A["expected_launch"]
  if"stdin"in L:expected.add("stdin.bin")
  else:need(A["stdin_absent"]is True,"actual no-stdin contract")
  need(set(files)==expected,"original five or six membership")
  for n,t in whole.items():need(pin(t.encode())==ident(files[n]),"whole durable original file")
  Q=json.loads(whole["request.json"]);E=json.loads(whole["exit.json"]);W=json.loads(whole["exit.witness.json"]);S=A["api_status"];V=A["api_streams"]
  need(Q["job_id"]==E["job_id"]==W["job_id"]==S["job_id"]==V["job_id"]==A["job_id"],"actual identity")
  need(Q["launch_nonce"]==E["launch_nonce"]==W["launch_nonce"]==S["launch_nonce"]==A["nonce"],"actual nonce")
  need(W["exit_sha256"]==files["exit.json"]["sha256"],"original terminal witness")
  need(Q["args"]==L["args"]and Q["executable"]==L["executable"]and Q["env"]==L["env"]and Q["cwd"]==L.get("cwd"),"original executable argv env cwd")
  need(Q["timeout_seconds"]==L["timeout_seconds"]and Q["memory_max_bytes"]==L.get("memory_max_bytes")and Q["nice"]==L.get("nice",0)and Q["cpu_quota_percent"]==L.get("cpu_quota_percent"),"original resource contract")
  if"stdin"in L:need(whole["stdin.bin"]==L["stdin"],"complete original stdin")
  for x in(E,S):
   need(x["exit_code"]==A["expected_exit_code"]and not x["timed_out"]and not x["cancelled"]and x["output_complete"]and x["output_durable"],"actual complete exit")
   need(all(x["log_synced"].values())and not any(x["log_truncated"].values())and all(v is None for v in x["log_errors"].values()),"durable whole streams")
   for stream in("stdout","stderr"):need(x["log_bytes"][stream]==dict(seen=files[stream+".log"]["bytes"],stored=files[stream+".log"]["bytes"]),"stream counts")
  for stream in("stdout","stderr"):
   e=V[stream];b=whole[stream+".log"].encode();need(e["offset"]==0 and e["eof"]and e["next_offset"]==e["size"]==len(b)and bytes.fromhex(e["bytes_hex"])==e["text"].encode()==b,"complete actual API stream")
  return json.loads(whole["stdout.log"].splitlines()[-1])if whole["stdout.log"].strip()else None
 refs=json.loads(read(here/"RECORDED.json"));FH=json.loads(record(refs["final_handoff"]));H=json.loads(record(FH["original384_handoff"]));R=json.loads(record(H["report"]));I=json.loads(record(FH["source_index"]))
 need(FH["native"]==H["native"]==R["native"]==spec["native"]and FH["source_index"]==spec["actual_source_index"],"same caaf source and recorded image")
 for g,d in dirs:need({n:ident(e)for n,e in I[g].items()}==spec["after"][g],"all110 actual endpoints")
 SH=json.loads(record(FH["static_handoff"]));P=json.loads(record(SH["proof"]));need(all(P[k]==v for k,v in proof.items()),"complete original static predicate proof")
 cold=json.loads(record(FH["cold_handoff"]));CR=json.loads(record(cold["report"]));J=json.loads(record(cold["original65"]));CA=json.loads(record(refs["cold_authority"]));ct=authority(CA)
 need(CA["expected_exit_code"]==0 and CA["expected_launch"]["timeout_seconds"]==600 and CA["expected_launch"]["memory_max_bytes"]==4294967296,"original actual cold resource")
 need(CA["expected_launch"]["args"]==["-I","-S","-B","-c",record(cold["controller"]).decode()]or CA["expected_launch"]["args"]==["-I","-B","-S","-c",record(cold["controller"]).decode()],"exact recorded cold controller")
 need(CA["expected_launch"]["stdin"]==record(cold["request"]).decode(),"exact recorded cold request")
 need(ct["handoff"]==FH["cold_handoff"]and ct["report"]==cold["report"]and ct["native"]==spec["native"],"actual cold published exact endpoint")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and J["link_exit"]==0 and J["units_planned"]==len(J["units"])==64 and len(J["processes"])==65,"all original65 actual records")
 need(J["limits"]==I["limits"]==builder.LIMITS and J["complete_core_bodies_matched"]==4444 and J["source_sha256"]==pin(after["source82"][T.RUNTIME])["sha256"],"all original source limits and definitions")
 need(J["stack"]["maximum_path_bytes"]<=builder.LIMITS["stack_path_bytes"]and J["native_bytes"]==spec["native"]["bytes"]and J["native_sha256"]==spec["native"]["sha256"],"actual native/stack identity")
 for row,proc in zip(J["units"],J["processes"][:64]):
  b=after["source82"]["tools/current_runtime/source/units/"+row["name"]+".hepta"]
  need(proc["name"]==row["name"]and row["source_sha256"]==pin(b)["sha256"]and pin(b)==dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]),"whole exact compiled source")
  need(dict(bytes=row["object_bytes"],sha256=row["object_sha256"])==dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]),"recorded original object identity")
 for p in J["processes"]:need(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0,"all65 actual successful children")
 need(CR["changed_objects"]==["scan3920v1_04"]and CR["unchanged_objects"]==63,"one changed object")
 C=record(refs["collector_controller"]);Qraw=record(refs["collector_request"]);CQ=json.loads(Qraw);A=json.loads(record(FH["collector_actual_authority"]));term=authority(A)
 need(A["expected_exit_code"]==0 and A["expected_launch"]["args"]==["-I","-B","-S","-c",C.decode()]and A["expected_launch"]["stdin"]==Qraw.decode(),"whole original complete collector execution")
 need(term["handoff"]==FH["original384_handoff"]and term["report"]==H["report"]and term["summary"]==H["summary"],"actual complete collector publication")
 fullcli=json.loads(record(refs["full_archive_cli_authority"]));ft=authority(fullcli)
 need(fullcli["expected_exit_code"]==0 and fullcli["expected_launch"]["timeout_seconds"]==300 and fullcli["expected_launch"]["memory_max_bytes"]==2147483648,"original full-archive public CLI resource")
 need(ft==json.loads(record(refs["full_archive_cli_report"]))and ft["status"]=="PASS_F64_NORMALIZATION_RETAINED_ROW_SOURCE_AND_RECORDED384"and ft["all_original_comparisons_owner_wire_recomputed"]and ft["recorded_actual_passed"]==384,"actual full archive offline replay completed")
 original=packed_json(H["complete_before_after"]);verified=packed_json(H["complete_verification"]);inputs=json.loads(record(H["all_inputs"]));artifacts=json.loads(record(H["all_output_artifacts"]))
 need(len(verified)==4 and len(original)==4,"all four complete record groups")
 prep=json.loads(record(H["original_four_controls"]));totals=dict(cases=0,passed=0,before=0,fixed=0,frames=0,owner=0,fields=0)
 for g in prep["groups"]:
  name=g["name"];saved=original[name];v=next(x for x in verified if x["name"]==name);r=next(x for x in R["groups"]if x["name"]==name)
  need({k:x for k,x in v.items()if k not in("cases_complete","artifacts","fixed_ids")}==r,"whole recorded group proof")
  cqraw=record(g["request"]);cq=json.loads(cqraw);L=json.loads(record(g["launch"]));cc=record(g["controller"]);inv=json.loads(record(g["complete_inverse"]));AA=saved["actual_authority"];t=authority(AA)
  need(AA==json.loads(record(r["actual_authority"]))and AA["expected_launch"]==L and AA["expected_exit_code"]==0,"same actual group")
  need(L["args"]==["-I","-B","-S","-c",cc.decode()]and L["stdin"]==cqraw.decode()and cq["program"].encode()==cc and L["timeout_seconds"]==1800 and"memory_max_bytes"not in L,"unchanged complete group control/resources")
  need(inv["before_controller"]==inv["after_controller"]==cc.decode()and inv["after_request_utf8"]==cqraw.decode()and inv["after_launch_utf8"].encode()==enc(L),"whole control forward")
  prior=json.loads(inv["before_request_utf8"]);rev=dict(cq)
  for k in("output","current_context","source"):rev[k]=prior[k]
  need(rev==prior,"whole original group request inverse");priorL=json.loads(inv["before_launch_utf8"]);rev=dict(L)
  for k in("stdin","idempotency_key"):rev[k]=priorL[k]
  need(rev==priorL,"whole original resource inverse")
  actual=json.loads(saved["actual_report_utf8"]);beforeR=json.loads(saved["baseline_report_utf8"]);comparison=json.loads(saved["actual_comparison_utf8"]);oldcmp=json.loads(saved["baseline_comparison_utf8"])
  need(pin(saved["actual_report_utf8"].encode())==ident(r["actual_report"])and pin(saved["actual_comparison_utf8"].encode())==ident(r["comparison"])and pin(saved["baseline_report_utf8"].encode())==ident(r["baseline"]["actual"])and pin(saved["baseline_comparison_utf8"].encode())==ident(r["baseline"]["comparison"]),"all complete original/before/after record bytes")
  need(t["report"]==r["report"]and t["comparison"]==r["comparison"]and t["passed"]==t["cases"]==g["cases"]and not t["failed_ids"]and t["failed_count"]==0 and t["error"]is None,"original all-pass terminal")
  plan=json.loads(record(cq["controls"]["plan"]));ref=json.loads(record(cq["controls"]["reference"]));CMP=original_module(cq["comparator"],"original384_comparator_"+name);CMP.P=plan
  need([x["id"]for x in plan["cases"]]==[x["id"]for x in ref["cases"]]==[x["id"]for x in actual["cases"]]==[x["id"]for x in beforeR["cases"]],"unaltered full population")
  rows=[]
  for p,e,a,b,pf in zip(plan["cases"],ref["cases"],actual["cases"],beforeR["cases"],v["cases_complete"]):
   ds,m,n=CMP.compare(e.get("observation"),a.get("observation"));complete=a["status"]=="PASS_OBSERVATION"and a.get("audit")is True and a.get("owner",{}).get("only_descriptor_pages_remain")is True and a.get("replay",{}).get("all_wire_bytes_equal")is True
   row=dict(id=p["id"],passed=not ds and complete,differences=ds,owner_and_fresh_replay=complete,numerical_fields=n,maximum_absolute_difference=m,runtime_errors={k:a[k]for k in("stage","error","cleanup_error","replay_error","close_error")if k in a});rows.append(row)
   need(row["passed"]and not row["runtime_errors"]and a["observation"]==b["observation"]and pf["id"]==p["id"]and pf["observations_byte_fields_identical"],"all complete recorded fields and original predicates")
   need(pf["frames"]==a["replay"]["frames"]and pf["owner"]["reads"]==a["replay"]["owner_reads"],"whole recorded wire/Owner proof identity")
  recomputed=dict(cases=cq["cases"],passed=sum(x["passed"]for x in rows),owner_and_fresh_replay=sum(x["owner_and_fresh_replay"]for x in rows),numerical_fields=sum(x["numerical_fields"]for x in rows),maximum_absolute_difference=max(x["maximum_absolute_difference"]for x in rows),rows=rows,plan=cq["controls"]["plan"],reference=cq["controls"]["reference"],actual=comparison["actual"],comparator=cq["comparator"])
  need(recomputed==comparison and enc(recomputed).decode()==saved["actual_comparison_utf8"],"original full numerical comparator output exact")
  fixed=[x["id"]for x,y in zip(oldcmp["rows"],rows)if not x["passed"]and y["passed"]];need(fixed==v["fixed_ids"]and not v["regressions"],"all original112 failure cases retained")
  for e in v["artifacts"]:need(artifacts[e["path"]]=={k:e[k]for k in("path","bytes","sha256")}and ident(inputs[e["path"]])==ident(e),"complete external artifact index tied to actual collector")
  totals["cases"]+=g["cases"];totals["passed"]+=comparison["passed"];totals["before"]+=oldcmp["passed"];totals["fixed"]+=len(fixed);totals["frames"]+=v["frames"];totals["owner"]+=v["owner_reads"];totals["fields"]+=comparison["numerical_fields"]
 need(totals==dict(cases=384,passed=384,before=272,fixed=112,frames=349152,owner=1760,fields=17184),"same full finite qualification")
 for g,d in dirs:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"whole final source/client reread")
 result=dict(status="PASS_F64_NORMALIZATION_RETAINED_ROW_SOURCE_AND_RECORDED384",source_files=82,client_files=28,changed_function=T.NAME,delta_instructions=4,counts=spec["counts"],all82_forward_inverse=True,all28_clients_unchanged=True,all_original64_units_and14_limits=True,recorded_native=spec["native"],recorded_original65=True,recorded_actual_passed=384,recorded_before_passed=272,fixed_cleanup_cases=112,regressions=0,original_numerical_comparisons_recomputed=True,numerical_fields=17184,recorded_frames=349152,recorded_owner_reads=1760,recorded_native_processes=768,complete_raw_wire_owner_external_index=H["all_output_artifacts"],raw_wire_owner_recomputed_by_this_cli=False,original_full_archive_cli_recomputed_all_wire_owner=True,recorded_test_client="matching",compiler_executed=False,native_executed=False,Torch_executed=False,full3918_on_this_image=None,full_SOURCE_admission=None)
 dump(out/"MATERIALIZATION_REPORT.json",result);print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
