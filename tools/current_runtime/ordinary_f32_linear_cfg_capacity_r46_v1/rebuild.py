import sys
if sys.flags.optimize:
 raise RuntimeError("Python assertions must remain enabled")
"""Replay the fixed F32 control-flow change and measure its original cold build."""
import argparse,copy,hashlib,json,os,stat,struct,subprocess,traceback,types
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 result={}
 for k,v in pairs:
  if k in result:raise ValueError("duplicate JSON key")
  result[k]=v
 return result
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(s):
 p=PurePosixPath(s)
 assert isinstance(s,str)and s and not p.is_absolute()and p.as_posix()==s and "\\"not in s and "\x00"not in s and all(x not in("","..",".")for x in p.parts)
 return p
def read(p,e=None):
 p=Path(p).absolute();assert not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
  identity=tuple(str(getattr(st,k))for k in FIELDS);b=f.read();assert identity==tuple(str(getattr(os.fstat(f.fileno()),k))for k in FIELDS)
 assert identity==tuple(str(getattr(p.stat(),k))for k in FIELDS)and len(b)==st.st_size
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b,mode=0o600):
 p=Path(p).absolute();assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
 return pin(b)
def inventory(ns,name,expected=None):
 L=parse(read(ns/name,expected));files=L["files"]
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(files)|{name}
 for rel,e in files.items():
  safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return L
def module(p,label):
 m=types.ModuleType(label);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def run(root,label,argv,timeout,payload=None):
 timed_out=False
 try:
  p=subprocess.run(argv,input=payload,capture_output=True,env={"PATH":""},cwd=root,timeout=timeout)
  out,err,code=p.stdout,p.stderr,p.returncode
 except subprocess.TimeoutExpired as e:
  out,err,code=e.stdout or b"",e.stderr or b"",None;timed_out=True
 stdout=put(root/"processes"/(label+".stdout"),out);stderr=put(root/"processes"/(label+".stderr"),err)
 rec={"argv":argv,"started":True,"exit_code":code,"stdout":stdout,"stderr":stderr,"stdout_EOF":not timed_out,"stderr_EOF":not timed_out,"timed_out":timed_out}
 if payload is not None:rec["input"]=put(root/"processes"/(label+".input"),payload)
 put(root/"processes"/(label+".json"),enc(rec))
 assert not timed_out and code==0 and not err,(label,code,err[-1024:])
 return out

def source(ns,parent_ns,root,L):
 inventory(parent_ns,"NAMESPACE.json",L["parent"]["namespace_lock"])
 P=root/"parent-source"
 restored=parse(run(root,"restore-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"restore_source.py"),"--output",str(P)],900))
 assert restored["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"and restored["count"]==2113
 verified=parse(run(root,"verify-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"verify_source.py"),"--package",str(P),"--inverse-output",str(root/"parent-inverse9")],1200))
 assert verified["status"]=="PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES"and verified["functions"]==4374 and verified["external_calls"]==24053 and verified["component_parent_count"]==9 and not verified["native_or_Torch_executed"]
 I=parse(read(P/"SOURCE_INDEX.json"));Q=parse(read(P/"PACKAGE.json"))
 assert Q["native"]==L["parent"]["native"]and Q["limits"]==L["limits"]and len(Q["limits"])==14 and len(Q["cold_products"])==65
 before={r:read(P/e["path"],e)for r,e in I["candidate"]["source"].items()};client={r:read(P/e["path"],e)for r,e in I["candidate"]["client"].items()}
 assert len(before)==82 and len(client)==14
 for rel,b in client.items():safe(rel);compile(b,rel,"exec")
 prefix="tools/current_runtime/source/";rr=prefix+"runtime.hepta";mr=prefix+"manifest.json";br="tools/current_runtime/build.py"
 assert pin(before[br])==L["parent"]["builder"]
 M=module(P/I["candidate"]["source"][br]["path"],"linear_original_builder");assert M.LIMITS==L["limits"]
 mf=parse(before[mr]);raw,units,summary=M.check_sources(mf,P/"candidate"/prefix,read);B=M.parse_source(raw)
 assert raw==before[rr]and len(B["definitions"])==4374 and len(units)==64
 original=read(ns/"functions/linear.before.hepta",L["files"]["functions/linear.before.hepta"]);expected=read(ns/"functions/linear.after.hepta",L["files"]["functions/linear.after.hepta"])
 assert B["definitions"]["linear"]==original
 G=module(ns/"symbolic.py","linear_frozen_symbolic");X=module(ns/"transform.py","linear_frozen_transform")
 made,effect=X.transform(original.decode(),G);changed=made.encode();assert changed==expected
 assert list(X.ROOTS)==["b0","b1","b4","b5","b11"]and list(X.REMOVED)==["b2","b6","b13"]
 owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert owners["linear"]=="scan3920v1_20"
 um={u["name"]:(u,b,p)for u,b,p in units};ue,ub,UP=um["scan3920v1_20"];ur=prefix+ue["path"];after=dict(before)
 for rel in(rr,ur):assert after[rel].count(original)==1;after[rel]=after[rel].replace(original,changed,1)
 A=M.parse_source(after[rr]);AU=M.parse_source(after[ur],unit=True)
 assert A["signatures"]==B["signatures"]and set(A["definitions"])==set(B["definitions"])
 assert all(A["definitions"][n]==(changed if n=="linear"else b)for n,b in B["definitions"].items())
 assert AU["imports"]==UP["imports"]and AU["exports"]==UP["exports"]and AU["signatures"]==UP["signatures"]
 assert {k:AU[k]for k in("functions","blocks","instructions")}=={"functions":128,"blocks":1318,"instructions":6287}
 assert {k:A[k]for k in("functions","blocks","instructions")}=={"functions":4374,"blocks":44663,"instructions":208073}
 nm=copy.deepcopy(mf);nm["name"]+="_private_linear_f32_transparent_cfg_r46_v1";nm.pop("expected_native_sha256",None)
 for e in nm["units"]:
  if e["name"]=="scan3920v1_20":e["sha256"]=pin(after[ur])["sha256"];e.pop("expected_object_sha256",None)
 nm["runtime"].update({k:A[k]for k in("functions","blocks","instructions")});nm["runtime"]["sha256"]=pin(after[rr])["sha256"];after[mr]=enc(nm)
 inverse=dict(after)
 for rel in(rr,ur):assert inverse[rel].count(changed)==1;inverse[rel]=inverse[rel].replace(changed,original,1)
 im=copy.deepcopy(nm);im["name"]=mf["name"];im["runtime"]=mf["runtime"];im["units"]=mf["units"];im.pop("expected_native_sha256",None)
 if "expected_native_sha256"in mf:im["expected_native_sha256"]=mf["expected_native_sha256"]
 inverse[mr]=enc(im);assert inverse==before and {r for r in before if before[r]!=after[r]}=={rr,mr,ur}
 C=root/"candidate/source82";T=root/"candidate/client14"
 for rel,b in after.items():safe(rel);put(C/rel,b,I["candidate"]["source"][rel]["mode"])
 for rel,b in client.items():put(T/rel,b,I["candidate"]["client"][rel]["mode"])
 for category,data in(("source82",inverse),("client14",client)):
  for rel,b in data.items():put(root/"parent-reconstructed"/category/rel,b)
 raw2,units2,summary2=M.check_sources(nm,C/prefix,read)
 assert raw2==after[rr]and summary2["module_dependencies"]==summary["module_dependencies"]
 assert owners=={n:u["name"]for u,b,p in units2 if u["name"]not in M.SUPPORT for n in p["definitions"]}
 external=0
 for u,b,p in units2:
  prior=um[u["name"]][2]
  assert p["imports"]==prior["imports"]and p["exports"]==prior["exports"]and p["signatures"]==prior["signatures"]
  external+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert external==24053 and sum(b!=um[u["name"]][1]for u,b,p in units2)==1
 actual_callers=sorted(n for n,b in B["definitions"].items()if b'"function":"linear"'in b)
 assert actual_callers==["softmin_protocol_previous_command"]
 assert b'"function":"valid"'in B["definitions"]["valid_f32"]and b'"function":"tensor_dtype"'in B["definitions"]["valid_f32"]
 proof=put(root/"EFFECT_CONTROL_PROOF.json",enc(effect))
 result={"status":"PASS_COMPLETE_F32_LINEAR_SOURCE_AND_PARENT82_CLIENT14_INVERSE","fixed_parent":L["parent"],"functions":4374,"units":64,"external_calls":external,"before":{r:pin(b)for r,b in before.items()},"after":{r:pin(b)for r,b in after.items()},"client_unchanged":{r:pin(b)for r,b in client.items()},"changed_functions":["linear"],"changed_units":["scan3920v1_20"],"original_parent_nine_inverses":verified,"effect_control_proof":proof,"function_before":pin(original),"function_after":pin(changed),"summary":summary2,"all14limits":L["limits"],"whole_source82_client14_inverse":True,"all4374_ABIs_owners_and_module_edges_preserved":True,"F64_and_shared_blocks_whole_unchanged":effect["all_F64_and_shared_blocks_whole_unchanged"],"actual_callers":actual_callers,"behavior_qualified":False}
 put(root/"SOURCE_VERIFICATION.json",enc(result))
 return P,Q,C,result

def elf(b):
 assert len(b)>=64 and b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",b,18)[0]==62
 off=struct.unpack_from("<Q",b,40)[0];stride,count,strings=struct.unpack_from("<HHH",b,58)
 assert stride==64 and count and strings<count and off+stride*count<=len(b)
 sections=[struct.unpack_from("<IIQQQQIIQQ",b,off+i*stride)for i in range(count)]
 sh=sections[strings];assert sh[1]==3 and sh[4]+sh[5]<=len(b);names=b[sh[4]:sh[4]+sh[5]]
 text_bytes=0;relocations=0
 for h in sections:
  assert h[0]<len(names)
  end=names.find(b"\x00",h[0]);assert end>=h[0];name=names[h[0]:end]
  if h[1]!=8:assert h[4]+h[5]<=len(b)
  if name==b".text":assert h[1]==1 and h[2]&4;text_bytes+=h[5]
  if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
 return {"text_bytes":text_bytes,"relocations":relocations}
def cold(ns,root,L,P,Q,C):
 for n,e in Q["toolchain"].items():safe(e["path"]);read(P/e["path"],e)
 O=root/"cold"
 argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(P/Q["toolchain"]["compiler"]["path"]),"--linker",str(P/Q["toolchain"]["linker"]["path"]),"--output",str(O)]
 run(root,"candidate-cold",argv,900)
 B=parse(read(O/"build.json"));mf=parse(read(C/"tools/current_runtime/source/manifest.json"))
 assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["limits"]==L["limits"]and B["functions"]==B["complete_core_bodies_matched"]==4374
 assert B["units_planned"]==64 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]
 assert B["all_inputs_unchanged"]and not B["historical_runtime_executed"]and not B["result_executable_executed"]and not B["torch_executed"]and not B["runtime_qualified"]and not B["full_pytorch_rewrite_complete"]
 assert read(O/"manifest.json")==read(C/"tools/current_runtime/source/manifest.json")and read(O/"runtime.hepta")==read(C/"tools/current_runtime/source/runtime.hepta")
 for path,e in B["inputs"].items():read(path,e)
 entries={u["name"]:u for u in mf["units"]};procs={p["name"]:p for p in B["processes"]}
 assert len(entries)==64 and len(procs)==65 and set(procs)==set(entries)|{"link"}
 assert [u["name"]for u in B["units"]]==[u["name"]for u in mf["units"]]
 objects=[];products={};views={};unchanged=[]
 for u in B["units"]:
  n=u["name"];safe(n);raw=read(C/"tools/current_runtime/source"/entries[n]["path"])
  assert read(O/(n+".hepta"))==raw and u["source_sha256"]==pin(raw)["sha256"]
  b=read(O/(n+".o"));err=read(O/(n+".stderr"));r=procs[n]
  assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and not err
  assert r["input_bytes"]==len(raw)and r["input_sha256"]==pin(raw)["sha256"]
  assert r["stdout_bytes"]==len(b)and r["stdout_sha256"]==pin(b)["sha256"]and r["stderr_bytes"]==0 and r["stderr_sha256"]==pin(err)["sha256"]
  assert pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}and len(b)<=L["limits"]["object_bytes"]and struct.unpack_from("<H",b,16)[0]==1
  products[n+".o"]=pin(b);views[n]=elf(b);objects.append(b)
  if n!="scan3920v1_20":assert products[n+".o"]=={k:Q["cold_products"][n+".o"][k]for k in("bytes","sha256")};unchanged.append(n)
 assert len(unchanged)==63 and sum(v["relocations"]for v in views.values())==24053
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
 assert len(request)<=L["limits"]["link_bytes"]and read(O/"link.request.bin")==request
 native=read(O/"heptatorch");err=read(O/"link.stderr");r=procs["link"]
 assert native[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",native,16)[0]==2 and struct.unpack_from("<H",native,18)[0]==62
 assert len(native)<=L["limits"]["image_bytes"]and len(native)==B["native_bytes"]and pin(native)["sha256"]==B["native_sha256"]
 assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and not err
 assert r["input_bytes"]==len(request)and r["input_sha256"]==pin(request)["sha256"]
 assert r["stdout_bytes"]==len(native)and r["stdout_sha256"]==pin(native)["sha256"]and r["stderr_bytes"]==0 and r["stderr_sha256"]==pin(err)["sha256"]
 assert B["stack"]["maximum_path_bytes"]<=L["limits"]["stack_path_bytes"]
 products["heptatorch"]=pin(native);assert len(products)==65
 for name,e in Q["toolchain"].items():assert read(P/e["path"],e)==read(O/"toolchain"/Path(e["path"]).name,e)
 parent_mf=parse(read(P/"candidate/tools/current_runtime/source/manifest.json"))
 base_entry=next(u for u in parent_mf["units"]if u["name"]=="scan3920v1_20")
 base_raw=read(P/"candidate/tools/current_runtime/source"/base_entry["path"],base_entry["sha256"])
 compiler=O/"toolchain"/Path(Q["toolchain"]["compiler"]["path"]).name
 baseline=run(root,"baseline-linear-unit20",[str(compiler)],120,base_raw)
 assert pin(baseline)=={k:Q["cold_products"]["scan3920v1_20.o"][k]for k in("bytes","sha256")}
 base_view=elf(baseline);assert base_view["relocations"]==views["scan3920v1_20"]["relocations"]
 for name,e in Q["toolchain"].items():assert read(P/e["path"],e)==read(O/"toolchain"/Path(e["path"]).name,e)
 products_pin=put(root/"COLD_PRODUCTS.json",enc(products))
 result={"status":"PASS_FIRST_COLD_MEASUREMENT","qualification":"source-and-cold-build-only","functions":4374,"units":64,"external_calls":24053,"original_cold_processes":65,"additional_exact_baseline_object_processes":1,"native":pin(native),"parent_native":Q["native"],"image_bytes_delta":len(native)-Q["native"]["bytes"],"headroom_bytes":L["limits"]["image_bytes"]-len(native),"unit20_text_bytes_before":base_view["text_bytes"],"unit20_text_bytes_after":views["scan3920v1_20"]["text_bytes"],"whole_runtime_text_bytes_delta":views["scan3920v1_20"]["text_bytes"]-base_view["text_bytes"],"all63_other_objects_whole_unchanged":True,"all65_products":products_pin,"all_original14limits":L["limits"],"original_build_report":pin(read(O/"build.json")),"full_link_request":pin(request),"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"full_pytorch_rewrite_complete":False,"native_or_Torch_behavior_executed":False}
 put(root/"COLD_MEASUREMENT.json",enc(result));return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--parent-namespace");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute()
 assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 L=inventory(ns,"LOCK.json");assert L["schema"]=="heptatorch.f32-linear-cfg-portable-first-measurement.r46.v1"
 parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/L["parent"]["namespace"]
 root.mkdir(parents=True,mode=0o700);phase="source";result={}
 try:
  P,Q,C,proof=source(ns,parent_ns,root,L);result["source"]=proof
  if a.build_native:phase="cold";result["cold"]=cold(ns,root,L,P,Q,C)
  phase="final-input-check"
  for category,expected in(("source82",proof["after"]),("client14",proof["client_unchanged"])):
   directory=root/"candidate"/category
   assert {p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}==set(expected)
   for rel,e in expected.items():read(directory/rel,e)
  for category,expected in(("source82",proof["before"]),("client14",proof["client_unchanged"])):
   directory=root/"parent-reconstructed"/category
   assert {p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}==set(expected)
   for rel,e in expected.items():read(directory/rel,e)
  inventory(ns,"LOCK.json");inventory(parent_ns,"NAMESPACE.json",L["parent"]["namespace_lock"])
  report={"status":"PASS_PORTABLE_SOURCE_AND_FIRST_COLD_MEASUREMENT"if a.build_native else"PASS_PORTABLE_SOURCE_ONLY","source_report":pin(read(root/"SOURCE_VERIFICATION.json")),"cold":result.get("cold"),"namespace_lock":pin(read(ns/"LOCK.json")),"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"full_pytorch_rewrite_complete":False,"native_or_Torch_behavior_executed":False}
  put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
 except Exception as e:
  failure={"status":"FAIL_PORTABLE_MEASUREMENT","phase":phase,"error_type":type(e).__name__,"error":str(e),"source_completed":bool(result.get("source")),"behavior_qualified":False,"full_pytorch_rewrite_complete":False}
  put(root/"REPORT.json",enc(failure));put(root/"FAILURE.txt",traceback.format_exc().encode())
  print(json.dumps(failure,sort_keys=True),flush=True);traceback.print_exc();return 1
if __name__=="__main__":raise SystemExit(main())
