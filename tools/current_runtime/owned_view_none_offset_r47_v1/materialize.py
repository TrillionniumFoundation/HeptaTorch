"""Materialize optional-offset sources and verify recorded finite results."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,re,zlib,base64,struct,math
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
def recorded_authority(a,controller,stdin,seconds,memory,launch=None):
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
 if launch is None:
  need(r["executable"]=="/usr/bin/python3"and r["args"]==["-I","-S","-B","-c",controller.decode()],"whole original executed controller")
  need(r["env"]=={}and r["cwd"]is None and r["nice"]==0,"original isolated controller context")
 else:
  need(launch["stdin"].encode()==stdin and launch["args"][:3]==["-I","-S","-B"]and len(launch["args"])==4,"original file-controller launch")
  for key in("executable","args","cwd","env","nice","timeout_seconds","memory_max_bytes"):need(r[key]==launch[key],"original launch context "+key)
 need(r["timeout_seconds"]==seconds and r["memory_max_bytes"]==memory and r["cpu_quota_percent"]is None,"original execution budget")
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
 parent=(a.parent_package or here.parent/"combined_view_geometry_f64_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json")
 need(pin(mb)==lock["manifest"],"manifest lock");pkg=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(pkg["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in pkg["files"].items():need(pin(read(here/rel(n)))==e,"whole package member "+n)
 dep=json.loads(read(here/"PARENT.json"))
 need(len(dep["files"])==52 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete published parent52")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"published parent member "+n)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only materialization")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical implementation")
 sys.addaudithook(audit)
 recordings=json.loads(read(here/"RECORDINGS.json"));cache={}
 def recorded(e):
  key=e["path"];row=recordings["files"][key];need(ident(e)==ident(row),"exact original recorded identity "+key)
  if key in cache:return cache[key]
  need(0<=row["bytes"]<=8388608 and row["codec"]=="zlib-base64","bounded recording")
  encoded=[]
  for part in row["parts"]:
   b=read(here/rel(part["member"]));need(pin(b)==ident(part)and len(b)<=48000,"complete bounded ASCII part");encoded.append(b)
  compressed=base64.b64decode(b"".join(encoded),validate=True);need(pin(compressed)==row["compressed"],"whole compressed record")
  d=zlib.decompressobj();b=d.decompress(compressed,row["bytes"]+1)
  need(len(b)<=row["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded exact decompression")
  b+=d.flush();need(pin(b)==ident(row),"whole decoded original record");cache[key]=b;return b
 out.mkdir(parents=True);pm=module("none_fixed_combined_parent",parent/"materialize.py");oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"original parent source materialization")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 refs=json.loads(read(here/"INPUTS.json"));H=json.loads(recorded(refs["static_handoff"]));I=json.loads(recorded(H["source_index"]))
 q=json.loads(recorded(H["composition_request"]));q["recorded_original_fact"]=H["complete_composition_proof"]
 AH=json.loads(recorded(q["analysis_handoff"]));AQ=json.loads(recorded(AH["request"]))
 NH=json.loads(recorded(AQ["none_static_handoff"]));NQ=json.loads(recorded(NH["request"]));PI=json.loads(recorded(NQ["parent_index"]))
 dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"))
 def maps(candidate,index):
  result={}
  for group,directory in dirs:
   need(len(index[group])==(82 if group=="source82"else 14),"complete source/client population");result[group]={}
   for n,e in index[group].items():
    b=read(candidate/directory/rel(n));need(pin(b)==ident(e),"whole materialized endpoint "+n);result[group][n]=b
  return result
 parentI=json.loads(recorded(AQ["combined_index"]));root=maps(out/"parent"/"candidate",parentI)
 ps=json.loads(read(parent/"SOURCE_ENDPOINTS.json"));common={}
 for group,directory in dirs:
  common[group]={}
  for n,e in ps["before"][group].items():
   b=read(out/"parent"/"parent"/"parent"/"candidate"/directory/rel(n));need(pin(b)==e,"complete a341 endpoint");common[group][n]=b
 M=module("none_fixed_original_builder",out/"parent"/"candidate"/"source82"/"tools/current_runtime/build.py")
 PC=module("none_parent_high_envelope",parent/"source/COMPOSE.py");HT=module("none_original_high_transform",parent/"source/HIGH_TRANSFORM.py");HV=module("none_original_high_verifier",parent/"source/HIGH_VERIFY.py")
 HS=PC.complete_high_spec(common["source82"],M,json.loads(read(parent/"source/HIGH_RAW_SPEC.json")))
 need(pin(encode(HS))==ps["complete_high_spec"],"original high envelope producer and complete spec")
 base=HT.apply(common["source82"],HS,M);HV.verify(common["source82"],base,HS,M);need(HT.apply(base,HS,M,True)==common["source82"],"whole common-high inverse")
 for n,b in base.items():need(pin(b)==ident(PI["source82"][n]),"common high source endpoint")
 bc={role:common[role]for role in("client14","canonical_client14")}
 for role in bc:
  for n,b in bc[role].items():need(pin(b)==ident(PI[role][n]),"common whole client endpoint")
 whole=json.loads(read(here/"source/COMPOSE_CODE_INVERSE.json"));old=recorded(H["compose"]);new=read(here/"source/COMPOSE.py")
 need(old.decode()==whole["whole_before_utf8"]and new.decode()==whole["whole_after_utf8"],"complete composition code endpoints");made=old
 for e in whole["edits"]:
  x,y=e["before"].encode(),e["after"].encode();need(made.count(x)==e["count"],"exact forward control edit");made=made.replace(x,y)
 need(made==new,"whole forward code")
 for e in reversed(whole["edits"]):
  x,y=e["before"].encode(),e["after"].encode();need(made.count(y)==e["count"],"exact reverse control edit");made=made.replace(y,x)
 need(made==old,"whole reverse code");C=module("none_portable_exact_composition",here/"source/COMPOSE.py")
 result=C.compose(recorded,q,M,base,bc,root["source82"],{r:root[r]for r in bc});fact=result["fact"]
 original_fact=C.decoded(recorded,H["complete_composition_proof"]);fresh=dict(fact);need(fresh.pop("recorded_parent_facts_not_reexecuted")is True,"historical parent facts not reexecuted")
 need(fresh==original_fact,"complete original source composition proof reproduced");after=dict(source82=result["source"],**result["clients"])
 for group,directory in dirs:
  need(set(after[group])==set(I[group]),"complete candidate membership")
  for n,b in after[group].items():
   need(pin(b)==ident(I[group][n]),"complete final endpoint "+group+"/"+n)
   if group!="source82":ast.parse(b,n)
   dump(out/"candidate"/directory/rel(n),b)
 finalroot=out/"candidate"/"source82"/"tools/current_runtime/source"
 def typed_read(path,digest):
  b=read(path);need(pin(b)["sha256"]==digest,"full typed input");return b
 _,units,summary=M.check_sources(json.loads(result["source"][C.MR]),finalroot,typed_read)
 counts={k:summary[k]for k in("functions","blocks","instructions")}
 counts["external_calls"]=sum(sum(x.decode()not in parsed["definitions"]for x in M.CALL.findall(body))for e,b,parsed in units for body in parsed["definitions"].values());counts["unit_count"]=len(units)
 need(counts==H["counts"]==dict(functions=4444,blocks=45460,instructions=214769,external_calls=25030,unit_count=64),"all64 typed and aggregate counts")
 need(M.LIMITS==I["limits"]==H["original14limits"]and len(M.LIMITS)==14,"all original14 limits")
 need(fact["removed_constants"]==465 and len(fact["constant_selected"])==127 and len(fact["changed_owners"])==5,"exact capacity transformation")
 need(fact["both_source82_orders_equal"]and fact["both_two14_orders_equal"]and fact["all_complete_inverses"],"complete orders and all inverses")
 acts=json.loads(read(here/"ACTUALS.json"))
 sa=acts["static"];st=recorded_authority(sa,recorded(H["controller"]),recorded(H["request"]),120,1073741824)
 need(st["handoff"]==refs["static_handoff"]and st["source_index"]==H["source_index"],"recorded static execution binds the exact source")
 ch=json.loads(recorded(refs["cold_handoff"]));cr=json.loads(recorded(ch["report"]));J=json.loads(recorded(ch["original65"]))
 ca=acts["cold"];ct=recorded_authority(ca,recorded(ch["controller"]),recorded(ch["request"]),600,4294967296)
 need(ct["handoff"]==refs["cold_handoff"]and ct["report"]==ch["report"]and ct["native"]==ch["native"]==cr["native"],"whole actual cold endpoints")
 need(ct["status"]==ch["status"]==cr["status"]=="PASS_COMBINED_FEEB_NONE_OFFSET_CONST_ORIGINAL64_COLD_BUILD_ONLY","recorded successful original65")
 need(ch["source_index"]==cr["source_index"]==H["source_index"]and ch["static_handoff"]==refs["static_handoff"],"same complete source revision")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False,"fresh original compiler record")
 need(J["limits"]==M.LIMITS and len(J["processes"])==len(cr["children"])==65 and len(J["units"])==J["units_planned"]==64,"all65 and original limits")
 need(J["complete_core_bodies_matched"]==4444 and J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"],"core identity and original stack bound")
 need(J["source_sha256"]==pin(result["source"][C.RR])["sha256"],"whole original compiler aggregate")
 need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and not x.get("timed_out",False)and x["stderr_bytes"]==0 for x in J["processes"]),"all original compiler/linker processes")
 need(ident(ch["native"])==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=16773120,sha256="45022a7b5d944600ddedc7a977bc0e4ba84822954278b13acc5b4bf376cc380d")and J["native_bytes"]<=M.LIMITS["image_bytes"],"unchanged16MiB image bound")
 products=json.loads(recorded(cr["product_readback"]));cold=pathlib.PurePosixPath(ch["original65"]["path"]).parent
 need(products["all65_original_records"]==J["processes"]and products["children"]==cr["children"]and products["native"]==ch["native"],"complete actual product readback record")
 for i,(row,proc,product)in enumerate(zip(J["units"],J["processes"][:64],products["units"])):
  n=row["name"];b=result["source"]["tools/current_runtime/source/units/"+n+".hepta"]
  need(n==proc["name"]==product["name"]and pin(b)==product["source"]==dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]),"all64 complete source identities")
  need(product["object"]==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])==dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]),"complete object record identity")
 for i,child in enumerate(cr["children"]):
  path=str(cold/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  need(child==dict(executable=path,argv=[path],cwd=str(cold),env={"PATH":""}),"original child execution context")
 owner_prefix="tools/current_runtime/source/units/"
 need(set(cr["changed_objects"])=={x[len(owner_prefix):-6]for x in fact["changed_owners"]}and len(cr["changed_objects"])==5 and cr["unchanged_objects"]==59,"five exact changed objects and59 unchanged")
 F=json.loads(recorded(refs["final_handoff"]));NR=json.loads(recorded(F["actual_native_report"]));nqraw=recorded(F["request"]);nq=json.loads(nqraw);nc=recorded(F["controller"]);nl=json.loads(recorded(F["launch"]))
 na=acts["native"];nt=recorded_authority(na,nc,nqraw,300,4294967296,nl)
 need(nt["report"]==F["actual_native_report"]and nt["counts"]==NR["counts"]==F["counts"],"original finite native terminal")
 need(nt["status"]==NR["status"]=="PASS_NATIVE_SAVED_PARAMETER58_AND_RAW144"and NR.get("failure")is None,"successful original finite observation")
 need(nq["source_index"]==NR["source_index"]==H["source_index"]and nq["native"]==NR["native"]==F["native"]==ch["native"]and nq["cold_report"]==ch["report"],"exact finite source/client/image")
 for n,e in I["client14"].items():need(e["path"]==str(pathlib.PurePosixPath(nq["client_root"])/n),"complete actual matching14")
 need(NR["actual_children"]==F["children"]and len(F["children"])==2,"two recorded native processes")
 for child in F["children"]:need(child==dict(executable=ch["native"]["path"],argv=[ch["native"]["path"]],cwd=None,env={"PATH":""}),"native child context")
 collector=recorded(F["collector_controller"]);cqraw=recorded(F["collector_request"]);cq=json.loads(cqraw)
 co=acts["collector"];cot=recorded_authority(co,collector,cqraw,180,1073741824)
 need(cot["handoff"]==refs["final_handoff"]and cot["report"]==F["report"]and cot["authority"]==F["actual_authority"],"original complete collector terminal")
 need(cot["frames"]==F["frames"]==3440 and cot["owner_reads"]==F["owner_reads"]==572,"complete recorded frame/Owner population")
 need(F["all84_words_and_eight_tables_redecoded"]and F["all_public_handles_released"]and F["full_wire_replay"],"actual complete Owner and wire collection")
 need(F["counts"]["cases"]==F["counts"]["matched"]==58 and F["counts"]["fields"]==F["counts"]["mismatched"]==0 and F["offset_raw_counts"]==dict(expected=54,matched=54,observed=54),"exact finite outcomes")
 start=collector.index(b"observations=json.loads(read(R[");stop=collector.index(b'delta=put("PARENT_CASE_DELTAS.json",deltas)')
 section=collector[start:stop];need(section and b'for name,entry in p["parents"].items()'in section,"whole original finite comparisons and both parent deltas")
 env=dict(read=recorded,R=NR,q=nq,p=cq,json=json,ast=ast,struct=struct,math=math)
 exec(compile(section,F["collector_controller"]["path"],"exec"),env)
 need(env["deltas"]==json.loads(recorded(F["parent_delta"])),"complete original parent delta reproduced")
 need(F["parent_added"]=={"feeb_combined":[40,41,44,45,49,50,53,54],"independent_none":list(range(18,28))}and all(not x for x in F["parent_regressed"].values()),"eight and ten actual improvements without regressions")
 pre=collector[collector.index(b'prep=json.loads(read(p["preparation"]))'):collector.index(b'B=types.ModuleType("combined58_actual_source_cold_binding")')]
 control_env=dict(read=recorded,p=cq,q=nq,c=nc,qraw=nqraw,lraw=recorded(F["launch"]),L=nl,json=json,ast=ast,hashlib=hashlib,pin=pin)
 exec(compile(pre,F["collector_controller"]["path"],"exec"),control_env)
 ra=nq["reference_authority"];rb={n:ra["whole_six_utf8"][n].encode()for n in ra["six"]}
 need(set(rb)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete actual fixed reference six")
 for n,b in rb.items():need(pin(b)==ident(ra["six"][n]),"whole fixed reference record")
 rrun=json.loads(rb["request.json"]);rex=json.loads(rb["exit.json"]);rw=json.loads(rb["exit.witness.json"])
 for x in(rrun,rex,rw):need(x["job_id"]==ra["job_id"]and x["launch_nonce"]==ra["nonce"],"actual fixed reference identity")
 need(rex["exit_code"]==0 and rex["output_complete"]and rex["output_durable"]and not rex["cancelled"]and not rex["timed_out"]and not rb["stderr.log"],"complete original reference success")
 need(rw["exit_sha256"]==pin(rb["exit.json"])["sha256"],"original reference witness")
 refR=json.loads(recorded(nq["reference"]));refterm=json.loads(rb["stdout.log"])
 need(refterm["report"]==nq["reference"]and refterm["observations"]==refR["observations"]and refR["calls"]==58,"original fixed58 reference identity")
 need(len(refR["eleven_checks"])==11 and all(refR["eleven_checks"].values())and refR["torch"]==dict(version="2.15.0+cpu",git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"),"recorded eleven predicates and actual upstream wheel")
 for key,row in recordings["files"].items():recorded(dict(path=key,**ident(row)))
 for group,directory in dirs:
  for n,b in after[group].items():need(read(out/"candidate"/directory/rel(n))==b,"complete final source/client readback")
 dump(out/"COMPLETE_COMPOSITION_PROOF.json",encode(fact))
 dump(out/"ORIGINAL58_AND_RAW_QUERY_COMPARISONS.json",encode(dict(differences=env["differences"],parents=env["deltas"],raw144=len(env["raw_checks"]),raw54=len(env["offset_checks"]))))
 report=dict(status="PASS_NONE_OFFSET_SOURCE_MATERIALIZATION_AND_RECORDED_FINITE_EVIDENCE",counts=counts,source_files=82,client_files=28,original14_limits=M.LIMITS,recorded_native=ch["native"],recorded_static_job=sa["job_id"],recorded_cold_job=ca["job_id"],recorded_finite_job=na["job_id"],recorded_collector_job=co["job_id"],all_source_and_client_inverses=True,same_block_constants_removed=465,same_block_functions=127,original58_matched=58,raw144_matched=144,raw54_matched=54,recorded_frames=3440,recorded_owner_snapshots=572,original_comparison_predicates_reexecuted=True,complete_recordings_verified=len(recordings["files"]),compiler_executed=False,native_executed=False,Torch_executed=False,raw_owner_and_object_trees_reexecuted=False,scope="Exact source reconstruction and recorded65/58/raw144/raw54 evidence. Complete native Owner/wire trees were read by the pinned actual collector; this offline CLI does not run native or re-decode external trees.",full_SOURCE_admission=None,full_PyTorch_qualification=None,original3043_qualification=None)
 dump(out/"MATERIALIZATION_REPORT.json",encode(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
