"""Materialize the exact None-offset/117 composition and verify recorded finite evidence."""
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
def recorded_authority(a,controller,stdin,seconds,memory,launch=None,exit_code=0,inline_cwd=None):
 keys={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 need(set(a["six"])==set(a["whole_six_utf8"])==keys,"complete original six records")
 bs={n:a["whole_six_utf8"][n].encode()for n in keys}
 for n,b in bs.items():need(pin(b)==ident(a["six"][n]),"complete original record "+n)
 r=json.loads(bs["request.json"]);e=json.loads(bs["exit.json"]);w=json.loads(bs["exit.witness.json"]);s=a["api_status"];streams=a["api_streams"]
 for x in(r,e,w,s,streams):need(x["job_id"]==a["job_id"],"actual original job identity")
 for x in(r,e,w,s):need(x["launch_nonce"]==a["nonce"],"actual original launch nonce")
 need(w["exit_sha256"]==pin(bs["exit.json"])["sha256"],"actual terminal witness")
 for x in(e,s):
  need(x["exit_code"]==exit_code and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"actual original complete exit0")
  need(not any(x["log_truncated"].values())and all(x["log_synced"].values())and all(v is None for v in x["log_errors"].values()),"whole durable streams")
  for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(bs[n+".log"]),stored=len(bs[n+".log"])),"exact recorded stream lengths")
 need(s["state"]==("succeeded"if exit_code==0 else"failed")and s["terminal_publication_confirmed"],"confirmed actual terminal")
 if launch is None:
  need(r["executable"]=="/usr/bin/python3"and r["args"]==["-I","-S","-B","-c",controller.decode()],"whole original executed controller")
  need(r["env"]=={}and r["cwd"]==inline_cwd and r["nice"]==0,"original isolated controller context")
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"owned_view_none_offset_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");pkg=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(pkg["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in pkg["files"].items():need(pin(read(here/rel(n)))==e,"complete package member "+n)
 dep=json.loads(read(here/"PARENT.json"));need(len(dep["files"])==176,"single complete published None parent")
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete176 parent members")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"complete parent member "+n)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only materialization")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical fallback")
 sys.addaudithook(audit)
 recordings=json.loads(read(here/"RECORDINGS.json"));parent_recordings=json.loads(read(parent/"RECORDINGS.json"));cache={}
 def recorded(e):
  key=e["path"]
  if key in cache:
   need(pin(cache[key])==ident(e),"cached exact identity");return cache[key]
  catalog,location=(recordings,here)if key in recordings["files"]else(parent_recordings,parent)
  row=catalog["files"][key];need(ident(e)==ident(row),"exact recorded identity "+key)
  need(0<=row["bytes"]<=33554432 and row["codec"]=="zlib-base64","bounded original record")
  encoded=[]
  for part in row["parts"]:
   b=read(location/rel(part["member"]));need(pin(b)==ident(part)and len(b)<=48000,"complete bounded ASCII part");encoded.append(b)
  compressed=base64.b64decode(b"".join(encoded),validate=True);need(pin(compressed)==row["compressed"],"whole compressed record")
  d=zlib.decompressobj();b=d.decompress(compressed,row["bytes"]+1)
  need(len(b)<=row["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded exact decompression")
  b+=d.flush();need(pin(b)==ident(row),"whole decoded original record");cache[key]=b;return b
 out.mkdir(parents=True);pm=module("none117_published_none_parent",parent/"materialize.py");oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"unchanged published None parent")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 refs=json.loads(read(here/"INPUTS.json"));H=json.loads(recorded(refs["static_handoff"]));I=json.loads(recorded(H["source_index"]));Q=json.loads(recorded(H["request"]));q=Q["composition"]
 C=module("none117_original_exact_composition",here/"source/COMPOSE.py");need(read(here/"source/COMPOSE.py")==recorded(H["compose"]),"unchanged complete original compose")
 proof=C.unzip(recorded,H["complete_proof"]);NH=json.loads(recorded(q["none_handoff"]));EH=json.loads(recorded(q["export_handoff"]))
 NI=json.loads(recorded(NH["source_index"]));EI=json.loads(recorded(EH["source_index"]));BI=json.loads(recorded(q["common_index"]))
 dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));none={}
 for group,directory in dirs:
  none[group]={};need(len(NI[group])==(82 if group=="source82"else 14),"complete None endpoint")
  for n,e in NI[group].items():
   b=read(out/"parent"/"candidate"/directory/rel(n));need(pin(b)==ident(e),"whole parent endpoint "+n);none[group][n]=b
 RR=C.RR;MR=C.MR;whole=proof["full_functions"]
 def bodies(src,oldkey,newkey,manifestkey):
  result=dict(src)
  for n,r in whole.items():
   old,new=r[oldkey].encode(),r[newkey].encode()
   if old==new:continue
   for owner in(RR,r["owner"]):
    need(result[owner].count(old)==1,"complete exact function preimage "+n);result[owner]=result[owner].replace(old,new,1)
  result[MR]=proof["whole_manifests"][manifestkey].encode();return result
 base=bodies(none["source82"],"none_utf8","common_utf8","base")
 export=bodies(base,"common_utf8","export117_utf8","export117")
 changed117={n for n,r in whole.items()if r["common_utf8"]!=r["export117_utf8"]}
 need(changed117=={"sd_accumulator_variable","sd_accumulator_command"},"exact two published export bodies")
 need(sum(map(len,proof["additional_imports"].values()))==4,"exact four export imports")
 for owner,imports in proof["additional_imports"].items():
  need(owner=="tools/current_runtime/source/units/scan3920v1_27.hepta","original import owner")
  additions=b"".join(s.encode()for s in imports);need(all(s.encode()not in export[owner]for s in imports),"exact fresh imports")
  at=export[owner].index(b"\nfn ")+1;export[owner]=export[owner][:at]+additions+export[owner][at:]
 common_clients={g:{n:r["whole_common_utf8"].encode()for n,r in proof["complete_two14_inverse"][g].items()}for g in("client14","canonical_client14")}
 data={"base":dict(source82=base,**common_clients),"none":none,"export117":dict(source82=export,**common_clients)}
 for name,index in(("base",BI),("none",NI),("export117",EI)):
  for group,_ in dirs:
   need(set(data[name][group])==set(index[group]),"complete reconstructed source/client membership")
   for n,b in data[name][group].items():
    e=index[group][n];need(pin(b)==ident(e),"full reconstructed parent byte identity "+name+"/"+n)
    if e["path"]in cache:need(cache[e["path"]]==b,"shared historical content identity")
    cache[e["path"]]=b
 result=C.compose(recorded,q);need(result["fact"]==proof,"whole original source composition proof reproduced")
 M=result["builder"];after=dict(source82=result["source"],**result["clients"])
 for group,directory in dirs:
  need(set(after[group])==set(I[group]),"complete final source/client set")
  for n,b in after[group].items():
   need(pin(b)==ident(I[group][n]),"complete final endpoint "+group+"/"+n)
   if group!="source82":ast.parse(b,n)
   dump(out/"candidate"/directory/rel(n),b)
 def typed_read(p,digest):
  b=read(p);need(pin(b)["sha256"]==digest,"complete typed source");return b
 _,units,summary=M.check_sources(json.loads(after["source82"][MR]),out/"candidate"/"source82"/"tools/current_runtime/source",typed_read)
 counts={k:summary[k]for k in("functions","blocks","instructions")}
 counts["external_calls"]=sum(sum(x.decode()not in p["definitions"]for x in M.CALL.findall(b))for _,b,p in units);counts["unit_count"]=len(units)
 need(counts==H["counts"]==dict(functions=4444,blocks=45472,instructions=213944,external_calls=25045,unit_count=64),"all64 typed and exact counts")
 need(M.LIMITS==I["limits"]==H["original14limits"]and len(M.LIMITS)==14,"all original14 limits")
 need(summary["module_dependencies"]==H["module_dependencies"]==proof["expected_module_dependencies"],"complete original64 DAG")
 S=C.unzip(recorded,H["additional_constant_spec"])
 need(S==dict(functions=proof["selected_constant_functions"],proofs=proof["additional_constant_proofs"],owners=proof["selected_constant_owners"],removed=proof["additional_constants_removed"],policy=proof["additional_constant_policy"]),"complete140 self-contained bodies and independent proofs")
 need(len(S["functions"])==140 and S["removed"]==872,"exact additional capacity transformation")
 need(C.unzip(recorded,H["complete_functions"])==proof["full_functions"]and json.loads(recorded(H["complete82_inverse"]))==proof["complete82_inverse"],"all original complete function/source inverses")
 need(C.unzip(recorded,H["complete_two14_inverse"])==proof["complete_two14_inverse"],"whole two14 client inverses")
 F=json.loads(recorded(refs["final_handoff"]));acts=json.loads(recorded(F["authorities"]))
 need(len(acts)==9 and F["source_index"]==H["source_index"]and F["all3043_equal_export117"],"unique final recorded endpoint")
 sa=acts["static"];st=recorded_authority(sa,recorded(H["controller"]),recorded(H["request"]),120,1073741824)
 need(st["handoff"]==refs["static_handoff"]and st["source_index"]==H["source_index"],"original complete static terminal")
 CH=json.loads(recorded(F["cold_handoff"]));CR=json.loads(recorded(CH["report"]));J=json.loads(recorded(CH["original65"]))
 ct=recorded_authority(acts["cold"],recorded(CH["controller"]),recorded(CH["request"]),600,4294967296)
 need(ct["handoff"]==F["cold_handoff"]and ct["report"]==CH["report"]==F["cold_report"]and ct["native"]==CH["native"]==F["native"],"same actual cold source/image")
 need(ct["status"]==CR["status"]==CH["status"]=="PASS_NONE117_VERIFIED_CONST_ORIGINAL64_COLD_BUILD_ONLY","actual complete original65")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and J["limits"]==M.LIMITS,"fresh original cold contract")
 need(len(J["processes"])==len(CR["children"])==65 and len(J["units"])==64 and J["link_exit"]==0 and J["complete_core_bodies_matched"]==4444,"original64 compiler plus1 linker")
 need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and not x.get("timed_out",False)and x["stderr_bytes"]==0 for x in J["processes"]),"all original65 complete successful children")
 need(J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]and J["source_sha256"]==pin(after["source82"][RR])["sha256"],"whole compiler source and unchanged stack limit")
 need(ident(CH["native"])==dict(bytes=16764928,sha256="c9b015547eefe68edd814cd6349be5ab018d493381c54bee2945e5f15e41f24b")==dict(bytes=J["native_bytes"],sha256=J["native_sha256"]),"actual native identity")
 need(J["native_bytes"]<=M.LIMITS["image_bytes"]==16777216 and F["image_headroom_bytes"]==12288,"unchanged original16MiB limit")
 product=json.loads(recorded(CR["product_readback"]));need(product["all65_original_records"]==J["processes"]and product["children"]==CR["children"]and product["native"]==CH["native"],"complete actual product readback")
 for row,proc,rec in zip(J["units"],J["processes"][:64],product["units"]):
  name=row["name"];need(name==proc["name"]==rec["name"],"same original unit")
  b=after["source82"]["tools/current_runtime/source/units/"+name+".hepta"]
  need(pin(b)==rec["source"]==dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"]),"whole64 compiled source")
  need(rec["object"]==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])==dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"]),"all64 actual object identity")
 need(CR["unchanged_objects"]==60 and set(CR["changed_objects"])=={"scan3920v1_03","scan3920v1_09","scan3920v1_18","scan3920v1_27"},"exact four changed and60 unchanged")
 for i,child in enumerate(CR["children"]):
  cold=pathlib.PurePosixPath(CH["original65"]["path"]).parent;tool=str(cold/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  need(child==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""}),"original65 exact child context")
 P=json.loads(recorded(F["native_controls"]));need(P["source_index"]==H["source_index"]and P["native"]==CH["native"],"original native preparation endpoint")
 prun=json.loads(acts["native_preparation"]["whole_six_utf8"]["request.json"]);praw=acts["native_preparation"]["whole_six_utf8"]["stdin.bin"].encode()
 pt=recorded_authority(acts["native_preparation"],prun["args"][-1].encode(),praw,120,1073741824)
 need(pt["handoff"]==F["native_controls"],"whole native preparation terminal")
 def whole_inverse(row):
  b=recorded(row["before"]);a=recorded(row["after"]);need(b==row["whole_before_utf8"].encode()and a==row["whole_after_utf8"].encode(),"whole before/after code")
  made=b
  for old,new in row["edits"]:
   need(made.count(old.encode())==1,"unique forward literal");made=made.replace(old.encode(),new.encode(),1)
  need(made==a,"complete forward")
  for old,new in reversed(row["edits"]):
   need(made.count(new.encode())==1,"unique inverse literal");made=made.replace(new.encode(),old.encode(),1)
  need(made==b,"complete inverse");return b,a
 biv=json.loads(recorded(P["complete_binding_inverse"]));whole_inverse(biv["binding"])
 for side in("before","after"):need(recorded(biv["request"][side])==biv["request"]["whole_"+side+"_utf8"].encode(),"whole binding request")
 need(biv["binding"]["after"]==P["binding"]and biv["request"]["after"]==P["binding_request"]and biv["all_original_predicates_preserved"],"explicit whole source/cold binding revision")
 controls={}
 for label,g in P["groups"].items():
  iv=json.loads(recorded(g["complete_inverse"]));c=recorded(g["controller"]);qr=recorded(g["request"]);lraw=recorded(g["launch"]);nq=json.loads(qr);nl=json.loads(lraw)
  need(whole_inverse(iv["controller"])==(c,c)and iv["controller"]["edits"]==[],"unchanged original complete controller")
  need(iv["controller"]["after"]==g["controller"]and iv["source_binding_inverse"]==P["complete_binding_inverse"]and iv["original_all_cases_and_comparer_preserved"],"original complete population")
  rv=iv["request"];old=json.loads(recorded(rv["before"]));made=dict(old)
  need(recorded(rv["before"])==rv["whole_before_utf8"].encode()and qr==rv["whole_after_utf8"].encode()and rv["after"]==g["request"],"whole original request bytes")
  for e in rv["edits"]:need(made.get(e["key"])==e["before"],"request forward preimage");made[e["key"]]=e["after"]
  need(made==nq,"whole request forward")
  for e in reversed(rv["edits"]):made[e["key"]]=e["before"]
  need(made==old,"whole request inverse")
  for k in("reference","reference_authority","plan","strict_comparer","owner_dependencies","python"):need(old[k]==nq[k],"unchanged original test/reference "+k)
  lv=iv["launch"];ol=json.loads(recorded(lv["before"]))
  need(recorded(lv["before"])==lv["whole_before_utf8"].encode()and lraw==lv["whole_after_utf8"].encode()and lv["after"]==g["launch"],"whole original launch bytes")
  need(lv["changed_fields"]==["args","stdin","idempotency_key"]and {k:v for k,v in ol.items()if k not in lv["changed_fields"]}=={k:v for k,v in nl.items()if k not in lv["changed_fields"]},"unchanged original execution resources")
  need(nl["stdin"].encode()==qr and nl["args"]==["-I","-S","-B",g["controller"]["path"]],"exact original argv/stdin")
  need(nq["source_index"]==H["source_index"]and nq["native"]==CH["native"]and nq["cold_report"]==CH["report"]and nq["binding"]==P["binding"]and nq["binding_request"]==P["binding_request"],"same source/cold/behavior binding")
  for n,e in I["client14"].items():need(e["path"]==str(pathlib.PurePosixPath(nq["client_root"])/n),"full matching14 physical binding")
  controls[label]=(c,qr,nq,nl)
 SH=json.loads(recorded(F["saved58_handoff"]));NR=json.loads(recorded(SH["actual_native_report"]));nc,nqraw,nq,nl=controls["saved58"]
 nt=recorded_authority(acts["saved58"],nc,nqraw,300,4294967296,nl)
 need(nt["report"]==SH["actual_native_report"]and nt["counts"]==NR["counts"]==SH["counts"]and nt["status"]==NR["status"]=="PASS_NATIVE_SAVED_PARAMETER58_AND_RAW144"and NR.get("failure")is None,"complete original58 native success")
 need(NR["source_index"]==H["source_index"]and NR["native"]==SH["native"]==CH["native"]and NR["client14"]==I["client14"],"same actual finite endpoint")
 need(NR["actual_children"]==SH["children"]and len(SH["children"])==2,"complete two native children")
 for child in SH["children"]:need(child==dict(executable=CH["native"]["path"],argv=[CH["native"]["path"]],cwd=None,env={"PATH":""}),"original native context")
 collector=recorded(SH["collector_controller"]);cqraw=recorded(SH["collector_request"]);cq=json.loads(cqraw)
 co=recorded_authority(acts["saved58_collection"],collector,cqraw,180,1073741824)
 need(co["handoff"]==F["saved58_handoff"]and co["report"]==SH["report"]and co["authority"]==SH["actual_authority"],"original full finite collector terminal")
 need(co["frames"]==SH["frames"]==3440 and co["owner_reads"]==SH["owner_reads"]==572 and SH["all84_words_and_eight_tables_redecoded"]and SH["all_public_handles_released"]and SH["full_wire_replay"],"all original finite frames and Owner")
 start=collector.index(b"observations=json.loads(read(R[");stop=collector.index(b'delta=put("PARENT_CASE_DELTAS.json",deltas)')
 section=collector[start:stop];need(section and b'for name,entry in p["parents"].items()'in section,"complete original finite comparison")
 env=dict(read=recorded,R=NR,q=nq,p=cq,json=json,ast=ast,struct=struct,math=math)
 exec(compile(section,SH["collector_controller"]["path"],"exec"),env)
 need(env["deltas"]==json.loads(recorded(SH["parent_delta"]))and env["differences"]==[],"all58 and both raw populations re-compared without changes")
 need(env["deltas"]["combined_none"]["unchanged_ids"]==list(range(58)),"all58 exactly equal None parent")
 ra=nq["reference_authority"];rb={n:ra["whole_six_utf8"][n].encode()for n in ra["six"]}
 need(set(rb)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete actual reference six")
 for n,b in rb.items():need(pin(b)==ident(ra["six"][n]),"complete reference record")
 rrun=json.loads(rb["request.json"]);rex=json.loads(rb["exit.json"]);rw=json.loads(rb["exit.witness.json"])
 for x in(rrun,rex,rw):need(x["job_id"]==ra["job_id"]and x["launch_nonce"]==ra["nonce"],"fixed reference actual identity")
 need(rex["exit_code"]==0 and rex["output_complete"]and rex["output_durable"]and not rex["cancelled"]and not rex["timed_out"]and not rb["stderr.log"],"original fixed reference success")
 need(rw["exit_sha256"]==pin(rb["exit.json"])["sha256"],"fixed reference witness")
 refR=json.loads(recorded(nq["reference"]));refterm=json.loads(rb["stdout.log"])
 need(refterm["report"]==nq["reference"]and refterm["observations"]==refR["observations"]and refR["calls"]==58,"complete58 reference binding")
 need(len(refR["eleven_checks"])==11 and all(refR["eleven_checks"].values())and refR["torch"]==dict(version="2.15.0+cpu",git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"),"actual original eleven oracle predicates")
 ac,aqraw,aq,al=controls["original3043"];at=recorded_authority(acts["original3043"],ac,aqraw,1200,4294967296,al,exit_code=1)
 AR=json.loads(recorded(F["original3043_report"]))
 need(pin(ac)==dict(bytes=14916,sha256="86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e")and len(ac[ac.index(b"for rel,e in client14.items():"):])==9707,"unchanged original3043 controller and comparison tail")
 need(at["report"]==F["original3043_report"]and AR["source_index"]==H["source_index"]and AR["native"]==CH["native"],"same actual3043 endpoint")
 need(AR["counts"]==F["original3043_counts"]==dict(cases=3043,errors=2659,fields=5392,matched=159,mismatched=2884,observed=3043,values=384),"complete original3043 partial result")
 need(AR["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and len(AR["batches"])==AR["expected_native_sessions"]==24 and len(AR["actual_children"])==48,"preserve full1 and all24 original batches")
 need(not AR["Python_numerical_fallback"]and not AR["Torch_executed"]and not AR["SOURCE_admission"],"native observation scope")
 for child in AR["actual_children"]:need(child==dict(executable=CH["native"]["path"],argv=[CH["native"]["path"]],cwd=None,env={"PATH":""}),"all48 original native contexts")
 frame_total=owner_total=0
 for batch in AR["batches"]:
  need(batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["audit_after_release"]is True,"complete original batch")
  for T in(batch["native_terminal"],batch["replay"]["terminal"]):
   need(T["exit_code"]==0 and T["clean_eof"]and T["process_stopped"]and T["error"]is None and not T["cleanup_errors"]and T["stderr"]["bytes"]==T["stdout_after_responses"]["bytes"]==0,"all48 clean terminal records")
   need(T["binary_before"]==T["binary_after"]==ident(CH["native"]),"same actual child image")
  frame_total+=batch["replay"]["frames"];owner_total+=batch["owner_summary"]["full_owner_reads"]
 need(frame_total==231089 and owner_total==12957,"complete recorded3043 frame and Owner denominator")
 def inline_actual(label,seconds,memory,expected_code):
  a=acts[label];r=json.loads(a["whole_six_utf8"]["request.json"]);code=r["args"][-1].encode();raw=a["whole_six_utf8"]["stdin.bin"].encode()
  need(pin(code)==expected_code,"original unchanged readback controller");return recorded_authority(a,code,raw,seconds,memory,inline_cwd="/home/qq/HeptaTorch-work"),json.loads(raw),code
 dc=dict(bytes=3612,sha256="441638c21c4dac0bd59ac337d0b0cbeeb4b6b301071e6e3a0f377a7625f22531")
 dts={};deltas3043={}
 for label,key in(("delta_none","original3043_delta_none"),("delta_export117","original3043_delta_export117")):
  term,dq,dcode=inline_actual(label,120,1073741824,dc);D=json.loads(recorded(F[key]))
  need(term["report"]==F[key]and D["candidate"]==dq["candidate"]==F["original3043_report"]and D["parent"]==dq["parent"],"complete original3043 delta endpoints")
  need(D["status"]=="PASS_FULL3043_REPORT_AND_ORIGINAL_COMPARER_READBACK_ONLY"and D["counts"][1]==AR["counts"]and D["matched_to_mismatched"]==[],"original full population delta")
  need(all(dq[k]==aq[k]for k in("plan","reference"))and dq["comparer"]==aq["strict_comparer"],"same fixed population/reference/comparer")
  src=recorded(dq["comparer"]).decode();nodes=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];need(len(nodes)==1,"original sole comparer");n=nodes[0]
  need(D["original_diff"]=="".join(src.splitlines(keepends=True)[n.lineno-1:n.end_lineno]),"whole original comparison function")
  deltas3043[label]=D;dts[label]=term
 D=deltas3043["delta_none"];E=deltas3043["delta_export117"]
 need(D["changed_observations"]==40 and D["unchanged_observations"]==3003 and D["newly_matched"]==F["new_matches_vs_none"]and len(D["newly_matched"])==20,"twenty actual improvements from None")
 need(E["changed_observations"]==0 and E["unchanged_observations"]==3043 and E["newly_matched"]==[]and E["all_changed_case_records"]==[]and E["counts"][0]==E["counts"][1],"all3043 observations identical to published117")
 ct,cq3043,cc=inline_actual("original3043_collection",600,4294967296,dict(bytes=9343,sha256="a2bfd7611890347cfdb9b28433f47318e4661512447ed55fadc9add99d03c9e5"))
 collected=json.loads(recorded(F["original3043_collector"]))
 need(ct["report"]==F["original3043_collector"]and cq3043["native_report"]==F["original3043_report"]and cq3043["delta"]==F["original3043_delta_none"],"complete original collector binding")
 need(collected["status"]=="PASS_ORIGINAL3043_FULL_ARTIFACT_WIRE_OWNER_READBACK_ONLY"and collected["counts"]==AR["counts"]and collected["native"]==CH["native"],"actual complete original collection")
 need(collected["artifacts_fully_read"]==len(AR["artifacts"])==17015 and collected["watched_inputs_fully_read"]==len(AR["watched_inputs"])==723,"all actual artifacts and inputs")
 need(collected["complete_frames"]==frame_total and collected["owner_reads"]==owner_total and collected["all48_children_exit0"]and len(collected["batches"])==24,"complete original recorded collection denominator")
 for b in collected["batches"]:need(b["all84_and_all8_redecoded"]and b["both_processes_exit0"]and b["descriptor_only_after_release"]and b["whole_wire_replay_equal"],"all84 words/all8 tables and whole wire")
 need(F["full_SOURCE_admission"]is None and F["full_PyTorch_qualification"]is None and collected["full_SOURCE_admission"]is None and collected["full_PyTorch_qualification"]is None,"preserve open cumulative qualification")
 sf=json.loads(recorded(F["preserved_static_failure"]));sa0=sf["actual"]
 def failed_six(a):
  bs={n:v.encode()for n,v in a["whole_six_utf8"].items()};need(set(bs)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete preserved failure")
  for n,b in bs.items():need(pin(b)==ident(a["six"][n]),"whole preserved failure bytes")
  r=json.loads(bs["request.json"]);e=json.loads(bs["exit.json"]);w=json.loads(bs["exit.witness.json"])
  need(all(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"]for x in(r,e,w))and e["exit_code"]==1 and e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"],"original actual failure identity")
  need(w["exit_sha256"]==pin(bs["exit.json"])["sha256"]and not bs["stdout.log"]and bs["stderr.log"],"preserved complete failure logs");return r,bs
 fr,fb=failed_six(sa0);iv=sf["code_inverse"];made=iv["whole_before"]
 need(fr["args"][-1]==made and "cannot use 'dict' as a dict key"in fb["stderr.log"].decode(),"original serialization-only static failure")
 for a,b in iv["edits"]:need(made.count(a)==1,"static control exact forward");made=made.replace(a,b,1)
 need(made.encode()==recorded(H["controller"]),"complete corrected static controller")
 for a,b in reversed(iv["edits"]):need(made.count(b)==1,"static control exact inverse");made=made.replace(b,a,1)
 need(made==iv["whole_before"],"whole failed static inverse")
 need(len(F["preserved_collection_failures"])==1,"all collection failures preserved")
 for e in F["preserved_collection_failures"]:
  x=json.loads(recorded(e));fr,fb=failed_six(x);need("NameError: name 'qraw' is not defined"in fb["stderr.log"].decode()and not x["native_repeated"],"original read-only collector failure")
  made=x["whole_before_utf8"];need(fr["args"][-1]==made,"original failed code")
  for ed in x["edits"]:need(made.count(ed["before"])==ed["count"],"collector exact forward");made=made.replace(ed["before"],ed["after"])
  need(made==x["whole_after_utf8"]and made.encode()==collector,"whole corrected collector")
  for ed in reversed(x["edits"]):need(made.count(ed["after"])==ed["count"],"collector exact inverse");made=made.replace(ed["after"],ed["before"])
  need(made==x["whole_before_utf8"],"complete failed collector inverse")
 cli_history=json.loads(read(here/"PRESERVED_DECLARED_CLI_V1_FAILURE.json"));cli_logs={n:v.encode()for n,v in cli_history["whole_present_utf8"].items()}
 need(set(cli_logs)=={"request.json","stdout.log","stderr.log","exit.json","exit.witness.json"}and cli_history["stdin_absent"]is True,"exact default CLI without stdin file")
 for n,b in cli_logs.items():need(pin(b)==ident(cli_history["present_files"][n]),"whole recorded default CLI file")
 cli_run=json.loads(cli_logs["request.json"]);cli_exit=json.loads(cli_logs["exit.json"]);cli_witness=json.loads(cli_logs["exit.witness.json"])
 need(all(x["job_id"]==cli_history["job_id"]and x["launch_nonce"]==cli_history["nonce"]for x in(cli_run,cli_exit,cli_witness)),"actual original CLI identity")
 need(cli_run.get("stdin_path")is None and cli_exit["exit_code"]==1 and cli_exit["output_complete"]and cli_exit["output_durable"]and not cli_exit["timed_out"]and not cli_exit["cancelled"]and cli_witness["exit_sha256"]==pin(cli_logs["exit.json"])["sha256"]and not cli_logs["stdout.log"],"complete original CLI failure and explicit absent input")
 need("ValueError: original isolated controller context"in cli_logs["stderr.log"].decode(),"original recorded CLI context failure")
 made=cli_history["whole_before_utf8"]
 need(pin(made.encode())==ident(cli_history["controller_before"])and cli_run["args"]==["-I","-S","-B",cli_history["controller_before"]["path"],"--output",cli_history["original_output"]],"whole original default CLI input")
 for old,new in cli_history["edits"]:need(made.count(old)==1,"CLI control exact forward");made=made.replace(old,new,1)
 need(made==cli_history["whole_after_utf8"]and made.encode()==read(here/"materialize.py"),"complete corrected portable reader")
 for old,new in reversed(cli_history["edits"]):need(made.count(new)==1,"CLI control exact inverse");made=made.replace(new,old,1)
 need(made==cli_history["whole_before_utf8"]and cli_run["timeout_seconds"]==300 and cli_run["memory_max_bytes"]==2147483648,"original declared CLI budget")
 for key,row in recordings["files"].items():recorded(dict(path=key,**ident(row)))
 for group,directory in dirs:
  for n,b in after[group].items():need(read(out/"candidate"/directory/rel(n))==b,"all110 final files read back")
 dump(out/"COMPLETE_COMPOSITION_PROOF.json",encode(proof))
 dump(out/"ORIGINAL58_AND_RAW_QUERY_COMPARISONS.json",encode(dict(differences=env["differences"],parents=env["deltas"],raw144=len(env["raw_checks"]),raw54=len(env["offset_checks"]))))
 report=dict(status="PASS_NONE117_SOURCE_MATERIALIZATION_AND_RECORDED_FINITE_EVIDENCE",counts=counts,source_files=82,client_files=28,original14_limits=M.LIMITS,
 recorded_native=CH["native"],recorded_jobs={k:dict(job_id=v["job_id"],nonce=v["nonce"],exit_code=v["actual_exit_code"])for k,v in acts.items()},
 both_source_orders_equal=True,all_source_and_client_inverses=True,additional_constants_removed=872,additional_full_functions=140,all28_clients_equal_none=True,
 original58_matched=58,raw144_matched=144,raw54_matched=54,recorded58_frames=3440,recorded58_owner_snapshots=572,original58_comparison_predicates_reexecuted=True,
 original3043_counts=AR["counts"],original3043_observations_equal_published117=True,new_original3043_matches_vs_none=D["newly_matched"],original3043_matched_regressions=[],
 recorded3043_frames=frame_total,recorded3043_owner_snapshots=owner_total,recorded3043_artifacts=17015,recorded3043_inputs=723,complete_recordings_verified=len(recordings["files"]),
 compiler_executed=False,native_executed=False,Torch_executed=False,external_owner_and_object_trees_reexecuted=False,original3043_comparer_reexecuted=False,
 full_SOURCE_admission=None,full_PyTorch_qualification=None,
 scope="Exact complete source and client reconstruction, unchanged full source composition and independent constant verifier replay, original58/raw144/raw54 recorded comparison replay, and whole actual65/3043 authorities. Original3043 remains partial159/3043; all3043 observations equal the separately published117 parent. Raw Owner/object trees and full3043 comparisons were checked by the pinned actual collectors; this source-only CLI verifies their complete records without running native, Torch or compiler.")
 dump(out/"MATERIALIZATION_REPORT.json",encode(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
