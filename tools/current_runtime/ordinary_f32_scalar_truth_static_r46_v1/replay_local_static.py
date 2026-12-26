"""Offline verification of an isolated ordinary F32 scalar-truth increment."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ep(x):return{k:x[k]for k in("bytes","sha256")}
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def splice_inverse(x):
 a=x["whole_before"];b=x["whole_after"];z=a
 for e in x["edits"]:
  p=e["offset"];assert z[p:p+len(e["before"])]==e["before"];z=z[:p]+e["after"]+z[p+len(e["before"]):]
 assert z==b
 for e in reversed(x["edits"]):
  p=e["offset"];assert z[p:p+len(e["after"])]==e["after"];z=z[:p]+e["before"]+z[p+len(e["after"]):]
 assert z==a
 return a.encode(),b.encode()
def whole_inverse(x):
 a,b=splice_inverse(x);assert pin(a)==ep(x["before"])and pin(b)==ep(x["after"]);return a,b
def json_inverse(x):
 assert set(x)=={"status","whole_before","whole_after","before","after","edits","whole_forward_reverse","public_template_not_private_original_runtime_request"}
 assert x["whole_forward_reverse"]is True and x["public_template_not_private_original_runtime_request"]is True
 a=json.loads(x["whole_before"]);b=json.loads(x["whole_after"]);assert a==x["before"]and b==x["after"];z=copy.deepcopy(a)
 def apply(e,forward):
  assert set(e)in({"path","before","after"},{"path","before","after","before_present","after_present"})
  path=e["path"];assert isinstance(path,list)and path;o=z
  for k in path[:-1]:o=o[int(k)]if isinstance(o,list)else o[k]
  k=int(path[-1])if isinstance(o,list)else path[-1]
  present=True if isinstance(o,list)else k in o
  src,dst=("before","after")if forward else("after","before")
  if set(e)=={"path","before","after"}:sp=dp=True
  else:sp=e[src+"_present"];dp=e[dst+"_present"];assert type(sp)is bool and type(dp)is bool
  assert present==sp and(not sp or o[k]==e[src])
  if dp:o[k]=copy.deepcopy(e[dst])
  else:assert isinstance(o,dict);del o[k]
 for e in x["edits"]:apply(e,True)
 assert z==b
 for e in reversed(x["edits"]):apply(e,False)
 assert z==a
 return a,b
def inflate(x):
 packed=base64.b64decode(x["zlib_base64"],validate=True);assert pin(packed)==x["zlib"]
 assert 0<x["raw"]["bytes"]<=1048576
 d=zlib.decompressobj();raw=d.decompress(packed,x["raw"]["bytes"]+1)
 assert d.eof and not d.unconsumed_tail and not d.unused_data and len(raw)==x["raw"]["bytes"] and pin(raw)==x["raw"]
 return raw
def module(n,b):
 m=types.ModuleType(n);m.__file__=n+".py";exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def elf(raw):
 assert raw[:16]==b"\x7fELF\x02\x01\x01"+b"\0"*9
 assert struct.unpack_from("<HHI",raw,16)==(1,62,1)
 off=struct.unpack_from("<Q",raw,40)[0];stride,count,si=struct.unpack_from("<HHH",raw,58)
 assert stride==64 and count and off+stride*count<=len(raw)and si<count
 sh=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)for i in range(count)]
 syms=[];relas=[]
 for i,h in enumerate(sh):
  assert h[1]==8 or h[4]+h[5]<=len(raw)
  if h[1]==2:
   assert h[9]==24 and h[5]%24==0 and h[6]<count
   s=sh[h[6]];tab=raw[s[4]:s[4]+s[5]]
   for at in range(h[4],h[4]+h[5],24):
    no,typ,other,sec,value,size=struct.unpack_from("<IBBHQQ",raw,at);assert no<len(tab);name=tab[no:tab.index(b"\0",no)].decode()
    syms.append(dict(name=name,bytes=size,value=value,section=sec,type=typ))
  if h[1]==4:
   assert h[9]==24 and h[5]%24==0
   relas.extend(struct.unpack_from("<QQq",raw,at)for at in range(h[4],h[4]+h[5],24))
 assert syms
 return dict(text_bytes=sum(h[5]for h in sh if h[2]&4),object_bytes=len(raw),external_relocations=len(relas),symbols=syms)
def verify(files):
 J=lambda n:json.loads(files[n])
 M=module("original_builder",files["code/build.py"]);P=module("original_typed_parser",files["code/READBUF_TYPED_PARSER.py"])
 T=module("original_transform",files["code/TRANSFORM.py"]);V=module("original_independent_verifier",files["code/INDEPENDENT_VERIFIER.py"])
 MT=module("separate_main_client_transform",files["code/MAIN_CLIENT_TRANSFORM.py"])
 S=J("evidence/ORIGINAL_FROZEN4410_INDEX.json");I=J("evidence/ORIGINAL_COMPLETE_INTAKE_REPORT.json")
 SR=J("evidence/STATIC_REPORT.json");MR=J("evidence/MEASUREMENT_REPORT.json")
 assert S["status"]=="STATIC_TREE_ONLY_NOT_SOURCE_PROOF_OR_COMPLETED_PARENT"and S["functions"]==4410 and S["external_calls"]==24231
 assert len(S["source82"])==82 and len(S["client14"])==14 and S["unit_count"]==64
 assert len(M.LIMITS)==14 and M.LIMITS==SR["original14limits"]==MR["original14_limits"]
 assert I["status_63326_63327_occurrences"]==[]
 U={};AU={};rawU={};rawAU={};F={};sig={}
 owners=("scan3920v1_27","f32_f64_fill_joint_partition_r40_v1_extra_1","scan3920v1_28")
 for n in owners:
  a=files["units/before/"+n+".hepta"];b=files["units/after/"+n+".hepta"]if n!="scan3920v1_28"else a
  assert pin(a)==ep(S["source82"]["tools/current_runtime/source/units/"+n+".hepta"])
  U[n]=M.parse_source(a,unit=True);AU[n]=M.parse_source(b,unit=True);rawU[n]=a;rawAU[n]=b
  for f,t in U[n]["definitions"].items():assert f not in F;F[f]=t
  for f,s in U[n]["signatures"].items():assert f not in sig or sig[f]==s;sig[f]=s
  assert U[n]["imports"]==AU[n]["imports"]
  assert all(AU[n]["signatures"][f]==s for f,s in U[n]["signatures"].items())
  if n!="scan3920v1_28":
   ia,ib=whole_inverse(J("inverse/"+n+"_WHOLE_INVERSE.json"));assert(a,b)==(ia,ib)
 CB={k:files["client/frozen4410/before/"+k]for k in("heptatorch/_tensor.py","heptatorch/_native.py")}
 CA={k:files["client/frozen4410/after/"+k]for k in CB}
 for k in CB:
  assert pin(CB[k])==ep(S["client14"][k])
  a,b=whole_inverse(J("inverse/"+k.split("/")[-1]+"_WHOLE_INVERSE.json"));assert(a,b)==(CB[k],CA[k])
 N,NC,D=T.transform(F,CB);assert NC==CA and T.reverse(N,NC,D)==(F,CB)
 assert enc(D)==files["evidence/FUNCTION_AND_CLIENT_EXACT_INVERSE.json"]
 assert {f for f in F if F[f]!=N[f]}=={"publicinspect_typed_dispatch_v1","publicinspect_frame_v1"}
 assert set(N)-set(F)=={T.HELPER_NAME}
 for owner in owners:
  assert all(AU[owner]["definitions"][f]==N[f]for f in U[owner]["definitions"])
  if owner=="scan3920v1_27":assert AU[owner]["definitions"][T.HELPER_NAME]==N[T.HELPER_NAME]
 assert len(AU["scan3920v1_27"]["signatures"])==242 and len(AU["f32_f64_fill_joint_partition_r40_v1_extra_1"]["signatures"])==256
 sig[T.HELPER_NAME]=M.signature(M.HEADER.match(N[T.HELPER_NAME]))
 contracts={}
 for f,row in I["functions"].items():
  t=row["whole_body"].encode();assert pin(t)==ep(row["body"]);s=M.signature(M.HEADER.match(t));assert f not in sig or sig[f]==s
  if f in F:assert F[f]==t
  contracts[f]=t.decode()
 for target,rows in I["callers"].items():
  actual=[]
  for owner,p in U.items():
   for f,t in p["definitions"].items():
    count=sum(n.decode()==target for n in M.CALL.findall(t))
    if count:actual.append(dict(owner="tools/current_runtime/source/units/"+owner+".hepta",caller=f,count=count,whole=pin(t)))
  expected=[{k:r[k]for k in("owner","caller","count","whole")}for r in rows]
  key=lambda r:(r["owner"],r["caller"]);assert sorted(actual,key=key)==sorted(expected,key=key)
 signatures={n:tuple(tuple(x.decode()for x in p)for p in s)for n,s in sig.items()}
 names=("publicinspect_typed_dispatch_v1","publicinspect_frame_v1")
 proof=V.verify(P,{n:F[n].decode()for n in names},{n:N[n].decode()for n in names},N[T.HELPER_NAME].decode(),CB,CA,signatures,contracts)
 assert enc(proof)==files["evidence/COMPLETE_TYPED_GUARD_PROTOCOL_AND_F32_TRUTH_PROOF.json"]
 # Full raw runtime is carried in bounded compressed parts. Only the two exact
 # functions and appended helper change; every other complete body is identical.
 RI=J("runtime/INDEX.json");chunks=[]
 for e in RI["parts"]:
  x=J("runtime/"+e["name"]);assert x["offset"]==sum(map(len,chunks));chunks.append(inflate(x))
 runtime=b"".join(chunks);assert pin(runtime)==ep(RI["source"])==ep(S["source82"]["tools/current_runtime/source/runtime.hepta"])
 RP=M.parse_source(runtime);assert RP["functions"]==4410
 FN,CC,DD=T.transform(RP["definitions"],CB);assert CC==CA
 after=runtime
 for n in names:
  a=RP["definitions"][n];assert a==F[n]and after.count(a)==1;after=after.replace(a,FN[n])
 after+=FN[T.HELPER_NAME]
 RA=M.parse_source(after);assert RA["definitions"]==FN and RA["functions"]==4411
 assert all(RA["signatures"][n]==v for n,v in RP["signatures"].items())
 assert T.reverse(FN,CC,DD)==(RP["definitions"],CB)
 RC=J("runtime/RUNTIME_AND_MANIFEST_INVERSE.json")
 assert pin(runtime)==RC["runtime_before"]and pin(after)==RC["runtime_after"]
 z=runtime
 for e in RC["runtime_edits"]:
  p=e["offset"];a=e["before"].encode();b=e["after"].encode();assert z[p:p+len(a)]==a;z=z[:p]+b+z[p+len(a):]
 assert z==after
 for e in reversed(RC["runtime_edits"]):
  p=e["offset"];a=e["before"].encode();b=e["after"].encode();assert z[p:p+len(b)]==b;z=z[:p]+a+z[p+len(b):]
 assert z==runtime
 ma,mb=whole_inverse(RC["manifest_inverse"]);assert ma==files["runtime/manifest.before.json"]and mb==files["runtime/manifest.after.json"]
 oldm=json.loads(ma);newm=copy.deepcopy(oldm);newm["name"]+="_f32_scalar_truth_query8_r46_v1"
 newm["runtime"].update({k:RA[k]for k in("functions","blocks","instructions")});newm["runtime"]["sha256"]=pin(after)["sha256"]
 for row in newm["units"]:
  owner=Path(row["path"]).stem
  if owner in rawAU:row["sha256"]=pin(rawAU[owner])["sha256"]
 assert enc(newm)==mb
 assert len(RC["source82_before"])==len(RC["source82_after"])==82 and len(RC["client14_before"])==len(RC["client14_after"])==14
 assert RC["source82_before"]=={k:ep(v)for k,v in S["source82"].items()}and RC["client14_before"]=={k:ep(v)for k,v in S["client14"].items()}
 assert {k for k in RC["source82_before"]if RC["source82_before"][k]!=RC["source82_after"][k]}=={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","tools/current_runtime/source/units/scan3920v1_27.hepta","tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta"}
 # Separate main client context. The setter/deleter and all other methods remain.
 mainbefore={k:files["client/main/before/"+k]for k in CB};mainafter,mainproof=MT.apply(T,mainbefore)
 for k in CB:assert mainafter[k]==files["client/main/after/"+k]
 assert enc(mainproof)==files["client/main/EXACT_CLIENT_PATCH.json"]
 # Whole control inverse and original eleven function bodies, never execute run().
 control=J("measurement/CONTROLLER_WHOLE_INVERSE.json")
 assert set(control)=={"status","public_template_git_blob","whole_before","whole_after","edits","all11_original_functions_unchanged","source_schema_adaptation_only","whole_forward_reverse_verified","no_source_admission_or_native_execution"}
 oc,nc=splice_inverse(control)
 assert blob(oc)==control["public_template_git_blob"]=="68277f0442323e0a06957dad9fc9937f71e3cd7c"
 assert nc==files["measurement/MEASUREMENT_CONTROLLER.py"]
 oq,nq=json_inverse(J("measurement/REQUEST_WHOLE_INVERSE.json"));ol,nl=json_inverse(J("measurement/LAUNCH_WHOLE_INVERSE.json"))
 assert nq==J("measurement/MEASUREMENT_REQUEST.json")and nl==J("measurement/PREPARED_MEASUREMENT_LAUNCH.json")
 assert json.loads(ol["stdin"])==oq and json.loads(nl["stdin"])==nq
 assert nq["limits"]==M.LIMITS and nq["timeout_seconds_per_tool"]==120
 assert nl["timeout_seconds"]==330 and nl["memory_max_bytes"]==4294967296
 def defs(c):
  text=c.decode();ll=text.splitlines(keepends=True);return {n.name:"".join(ll[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
 assert defs(oc)==defs(nc)and len(defs(oc))==11
 objects={};object_rows={}
 for side in("before","after"):
  obj=inflate(J("objects/"+side+".json"));assert pin(obj)==ep(MR["products"][side]["object"]);objects[side]=obj;row=elf(obj);object_rows[side]=row
  assert row["text_bytes"]==MR["products"][side]["elf"]["text_bytes"]and row["external_relocations"]==MR["products"][side]["external_relocations"]
  assert pin(rawU["scan3920v1_27"]if side=="before"else rawAU["scan3920v1_27"])==ep(MR["products"][side]["source"])
  assert MR["products"][side]["stderr"]["bytes"]==0
 assert len(MR["processes"])==2 and all(p["exit_code"]==0 and p["stderr_bytes"]==0 and p["stderr_EOF"]and p["stdout_EOF"]for p in MR["processes"])
 b,a=object_rows["before"],object_rows["after"]
 delta=dict(text=a["text_bytes"]-b["text_bytes"],object=a["object_bytes"]-b["object_bytes"],relocations=a["external_relocations"]-b["external_relocations"])
 assert delta==dict(text=9548,object=10488,relocations=22)
 sy=lambda o:{s["name"]:s for s in o["symbols"]if s["section"]and s["type"]&15==2}
 bs,as_=sy(b),sy(a);assert set(as_)-set(bs)=={T.HELPER_NAME}
 assert {n for n in bs if bs[n]["bytes"]!=as_[n]["bytes"]}=={"publicinspect_typed_dispatch_v1"}
 # Original four F32 clauses are only mapped, never executed or scored.
 plan=J("evidence/ORIGINAL_F32_REGRESSION_PLAN_UNBOUND.json")
 assert plan["selected_original_statement_indices"]==[0,8,9,10]and plan["selected_clauses"]==4 and plan["actual_score"]is None
 tree=ast.parse("class Original:\n"+plan["original_complete_method"]);method=tree.body[0].body[0];assert len(method.body)==15
 assert all(plan[k]is None for k in("actual_source","actual_cold","actual_client14","reference_python","actual_owner","actual_frames_replay"))
 # Original known failure and complete projected terminal streams remain data.
 hist=J("history/CACHED_INTAKE_FAILURE_AND_REPAIR.json");assert [r["exit_code"]for r in hist["jobs"]]==[1,0]
 for k in("controller_inverse","request_inverse"):whole_inverse(hist[k])
 ph=J("history/PACKAGING_V1_FAILURE_AND_SCHEMA_REPAIR.json")
 assert ph["status"]=="PRESERVED_FIRST_PACKAGING_FAILURE_AND_EXACT_METADATA_SCHEMA_REPAIR"
 assert ph["job_status"]["exit_code"]==1 and ph["job_status"]["output_complete"]and ph["job_status"]["output_durable"]
 assert set(ph["original_six_files"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 for stream in("stdout","stderr"):
  ss=ph["streams"][stream];raw=ss["text"].encode();assert bytes.fromhex(ss["bytes_hex"])==raw and ss["eof"]and ss["offset"]==0 and ss["next_offset"]==ss["size"]==len(raw)
  assert ph["original_six_files"][stream+".log"]["whole_utf8"].encode()==raw
 assert ph["streams"]["stdout"]["size"]==0 and ph["streams"]["stderr"]["size"]==1974
 assert "KeyError: 'bytes'"in ph["streams"]["stderr"]["text"]
 pc=ph["producer_exact_changes"];assert pc["full_endpoints_private_only"]is True and pc["public_whole_replay"]is False
 assert len(pc["edits"])==5 and all(set(e)=={"offset","before","after"}for e in pc["edits"])
 _,prior_runner=whole_inverse(ph["runner_inverse"])
 ph2=J("history/PACKAGING_V2_FAILURE_AND_PROJECTION_REPAIR.json")
 assert ph2["status"]=="PRESERVED_SECOND_PACKAGING_FAILURE_AND_EXPLICIT_PRIVATE_EVIDENCE_PROJECTION"
 assert ph2["job_status"]["exit_code"]==1 and ph2["job_status"]["output_complete"]and ph2["job_status"]["output_durable"]
 assert ph2["job_status"]["log_bytes"]["stdout"]["stored"]==0 and ph2["job_status"]["log_bytes"]["stderr"]["stored"]==630
 assert ph2["raw_failure_streams_private_only"]is True and {e["name"]for e in ph2["original_six_files_private_only"]}=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 assert ph2["producer_exact_changes"]["full_endpoints_private_only"]is True and ph2["producer_exact_changes"]["public_whole_replay"]is False
 rr0,rr1=whole_inverse(ph2["runner_inverse"]);assert rr0==prior_runner and rr1==files["replay_local_static.py"]
 auth=J("history/TERMINAL_AUTHORITIES.json")
 for label in("static","measurement"):
  h=auth[label];assert h["status"]["exit_code"]==0 and h["status"]["output_complete"]and h["status"]["output_durable"]
  for stream in("stdout","stderr"):
   ss=h["streams"][stream];raw=ss["complete_original_utf8"].encode()
   assert bytes.fromhex(ss["complete_original_bytes_hex"])==raw
   assert "".join(p["text"]for p in ss["pages"]).encode()==raw
   for p in ss["pages"]:assert bytes.fromhex(p["bytes_hex"])==p["text"].encode()and len(p["text"].encode())==p["next_offset"]-p["offset"]
   assert len(raw)==ss["bytes"]and ss["pages"][-1]["eof"]
   assert h["original_six_files"][stream+".log"]["whole_utf8"].encode()==raw
 return dict(status="PASS_OFFLINE_F32_SCALAR_TRUTH_LOCAL_REPLAY",functions=4411,external_calls_derived=24253,
  runtime_before=pin(runtime),runtime_after=pin(after),whole_runtime_function_inverse=True,complete_owner_and_client_inverses=True,
  full82_14_file_inventory_bound=True,unchanged_full_parent_files_freshly_read=False,source_admission_executed=False,
  original_typed_proof=pin(files["evidence/COMPLETE_TYPED_GUARD_PROTOCOL_AND_F32_TRUTH_PROOF.json"]),
  original_T_V_unchanged=True,helper_blocks=17,query=8,ordinary_F32_rank=[0,4],all_u64_cardinality_partition=True,
  whole_original_mixed_dtype_test_qualified=False,original_default_F32_clauses=4,upstream_execution=None,
  owner27_object_measurement=delta,fill_object_compile=None,link=None,native_execution=None,Torch_execution=None,
  all_original14limits=M.LIMITS,main_client_projection_base=MT.BASE_COMMIT,main_projection_requires_native_query8=True,
  original_eleven_measurement_functions_unchanged=True,metadata_projection_only=True,packaging_full_producer_replayed=False,private_packaging_evidence_omissions_declared=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args()
 root=Path(__file__).resolve().parent;O=Path(a.output).absolute()
 assert not O.exists()and not O.is_relative_to(root)and not any(p.is_symlink()for p in(O,*O.parents))
 def audit(e,v):
  if e.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or e in("os.system","os.fork","os.forkpty"):raise AssertionError(("offline_only",e))
  if e=="open":
   p,m,f=v;w=isinstance(m,str)and any(x in m for x in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
   if w:assert not isinstance(p,int)and Path(os.fsdecode(p)).absolute().is_relative_to(O)
  if e=="os.mkdir":assert Path(v[0]).absolute().is_relative_to(O)
  if e in("os.remove","os.rmdir","os.rename","os.link","os.symlink"):raise AssertionError(e)
 sys.addaudithook(audit)
 lock=json.loads((root/"LOCK.json").read_bytes());files={}
 for e in lock["files"]:
  p=root/e["path"];assert not p.is_symlink()and p.resolve().is_relative_to(root)
  x=p.read_bytes();assert pin(x)==ep(e)and blob(x)==e["git_blob"];files[e["path"]]=x
 assert set(files)=={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}-{"LOCK.json"}
 assert files["replay_local_static.py"]==Path(__file__).read_bytes()
 r=verify(files);assert enc(r)==files["EXPECTED_LOCAL_REPORT.json"]
 O.mkdir(parents=True);(O/"REPORT.json").write_bytes(enc(r))
 print(json.dumps(dict(status=r["status"],report=pin(enc(r))),sort_keys=True),flush=True)
if __name__=="__main__":main()
