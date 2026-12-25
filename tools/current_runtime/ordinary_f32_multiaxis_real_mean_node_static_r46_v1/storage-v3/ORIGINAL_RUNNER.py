#!/usr/bin/env python3
"""Replay genuine Mean, conditional Node ownership, SSA repair and recorded ELF evidence only."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def native_enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,("duplicate JSON key",k)
  d[k]=v
 return d
def js(b):return json.loads(b,object_pairs_hook=unique)
def read_regular(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return b
def module(raw,label,filename):
 m=types.ModuleType(label);m.__file__=str(filename);sys.modules[label]=m
 exec(compile(raw,str(filename),"exec"),m.__dict__)
 return m
def elf(raw):
 assert raw[:6]==b"\x7fELF\x02\x01"and len(raw)>=64
 assert struct.unpack_from("<HH",raw,16)==(1,62)
 off=struct.unpack_from("<Q",raw,40)[0];size,count,names=struct.unpack_from("<HHH",raw,58)
 assert size==64 and count>0 and 0<names<count and off+size*count<=len(raw)
 ss=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*size)for i in range(count)]
 def payload(i):
  s=ss[i];assert s[4]+s[5]<=len(raw)
  return raw[s[4]:s[4]+s[5]]
 def cstr(b,n):
  assert 0<=n<len(b);end=b.index(b"\0",n)
  return b[n:end].decode("ascii")
 section_names=payload(names);sections=[]
 for i,s in enumerate(ss):
  if s[1]!=8:payload(i)
  sections.append(dict(index=i,name=cstr(section_names,s[0]),type=s[1],flags=s[2],bytes=s[5]))
 text=sum(s[5]for s in ss if s[2]&4);relocations=0;symbols=[]
 for i,s in enumerate(ss):
  if s[1]==4:
   assert s[9]==24 and s[5]%24==0
   relocations+=s[5]//24
  if s[1]!=2:continue
  assert s[9]==24 and s[5]%24==0 and s[6]<len(ss)
  strings=payload(s[6]);table=payload(i)
  for at in range(0,len(table),24):
   no,info,other,sh,value,nbytes=struct.unpack_from("<IBBHQQ",table,at)
   name=cstr(strings,no)
   if name:symbols.append(dict(name=name,type=info,section=sh,value=value,bytes=nbytes))
 return dict(text_bytes=text,external_relocations=relocations,symbols=symbols,sections=sections)
def verify(root):
 raw=read_regular(root/"LOCK.json");lock=js(raw)
 assert lock["schema"]=="heptatorch.genuine-mean-owned-node-static.v1"and lock["no_runtime_or_compiler_execution"]is True
 files={}
 for rel,e in lock["files"].items():
  p=PurePosixPath(rel);assert not p.is_absolute()and ".."not in p.parts and str(p)==rel
  b=read_regular(root/rel);assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob"]and e["mode"]=="100644";files[rel]=b
 ctx=js(files["REPLAY_CONTEXT.json"])
 assert ctx["functions"]==4408 and ctx["source_files"]==82 and ctx["client_files"]==14 and ctx["unit_count"]==64
 M=module(files["proof/build.py"],"_mean_original_source_checker",root/"proof/build.py")
 P=module(files["proof/READBUF_TYPED_PARSER.py"],"_mean_original_typed_parser",root/"proof/READBUF_TYPED_PARSER.py")
 OV=module(files["proof/ORIGINAL_TYPED_SYMBOLIC_VERIFIER.py"],"_mean_original_symbolic_engine",root/"proof/ORIGINAL_TYPED_SYMBOLIC_VERIFIER.py")
 T=module(files["proof/GENUINE_MEAN_TRANSFORM.py"],"_mean_original_transform",root/"proof/GENUINE_MEAN_TRANSFORM.py")
 V=module(files["proof/GENUINE_MEAN_VERIFIER.py"],"_mean_original_verifier",root/"proof/GENUINE_MEAN_VERIFIER.py")
 LT=module(files["proof/LIFETIME_REPAIR_TRANSFORM.py"],"_mean_lifetime_transform",root/"proof/LIFETIME_REPAIR_TRANSFORM.py")
 LV=module(files["proof/LIFETIME_REPAIR_VERIFIER.py"],"_mean_lifetime_verifier",root/"proof/LIFETIME_REPAIR_VERIFIER.py")
 AT=module(files["proof/BACKEND_SSA_REPAIR_TRANSFORM.py"],"_mean_ssa_transform",root/"proof/BACKEND_SSA_REPAIR_TRANSFORM.py")
 AV=module(files["proof/BACKEND_SSA_REPAIR_VERIFIER.py"],"_mean_ssa_verifier",root/"proof/BACKEND_SSA_REPAIR_VERIFIER.py")
 assert ctx["limits"]==M.LIMITS
 prefix="tools/current_runtime/source/";mp=prefix+"manifest.json";rp=ctx["runtime_relative"]
 def render(frame,defs):
  return b"".join(x["literal_before"].encode()+defs[x["function"]]for x in frame["entries"])+frame["tail"].encode()
 def assemble(description,runtime):
  defs=M.parse_source(runtime)["definitions"];out={rp:runtime}
  for rel,row in description["files"].items():
   if row["kind"]=="exact":out[rel]=files[row["member"]]
   elif row["kind"]=="unit_frame":out[rel]=render(row["frame"],defs)
   else:raise AssertionError(row["kind"])
  assert len(out)==82 and {r:pin(b)for r,b in out.items()}==description["source82"]
  return out
 def inspect(mapping,label):
  mf=js(mapping[mp]);where=root/"recorded-source-frames"/label
  def rd(path,digest):
   rel=prefix+str(Path(path).relative_to(where/prefix));b=mapping[rel];assert pin(b)["sha256"]==digest;return b
  return M.check_sources(mf,where/prefix,rd)
 def sigs(runtime):
  return{n:([t.decode()for t in s[0]],[t.decode()for t in s[1]])for n,s in M.parse_source(runtime)["signatures"].items()}
 def apply_runtime(runtime,changed,added):
  p=M.parse_source(runtime);b=runtime
  for n,body in changed.items():
   old=p["definitions"][n];assert b.count(old)==1;b=b.replace(old,body.encode(),1)
  return b+b"".join(x.encode()for x in added.values())
 base_runtime=files["source/gradient/runtime.hepta"];B=assemble(ctx["baseline_source"],base_runtime);BR,BU,BS=inspect(B,"gradient-v2")
 before=M.parse_source(BR);old={n:b.decode()for n,b in before["definitions"].items()}
 bc={r:files[v]for r,v in ctx["baseline_clients"].items()};assert len(bc)==14 and{r:pin(b)for r,b in bc.items()}==ctx["stages"]["gradient_v2"]["client14"]
 changed,added,tensor,native,records=T.apply_all(old,bc["heptatorch/_tensor.py"].decode(),bc["heptatorch/_native.py"].decode())
 rr=apply_runtime(BR,changed,added);assert pin(rr)==ctx["stages"]["genuine_mean_v1"]["runtime"]
 real_clients=dict(bc);real_clients["heptatorch/_tensor.py"]=tensor.encode();real_clients["heptatorch/_native.py"]=native.encode()
 assert{r:pin(b)for r,b in real_clients.items()}==ctx["stages"]["genuine_mean_v1"]["client14"]
 contracts={n:old[n]for n in ctx["genuine_mean_native_contracts"]}
 proof=V.verify(P,OV,old,changed,added,bc["heptatorch/_tensor.py"].decode(),tensor,bc["heptatorch/_native.py"].decode(),native,sigs(rr),contracts)
 assert native_enc(proof)==files["proof/GENUINE_MEAN_TYPED_EFFECT.json"]
 real_defs={n:b.decode()for n,b in M.parse_source(rr)["definitions"].items()}
 lchanged,ladded,ltensor,lrecords=LT.apply(T,real_defs,tensor)
 lr=apply_runtime(rr,lchanged,ladded);assert pin(lr)==ctx["stages"]["lifetime_v4"]["runtime"]
 lifetime_clients=dict(real_clients);lifetime_clients["heptatorch/_tensor.py"]=ltensor.encode()
 assert{r:pin(b)for r,b in lifetime_clients.items()}==ctx["stages"]["lifetime_v4"]["client14"]
 lifeproof=LV.verify(P,T,real_defs,lchanged,ladded,tensor,ltensor,{"client":{"tensor":lrecords["client_edits"],"native":[]},"lifetime_repair":lrecords},sigs(lr))
 assert native_enc(lifeproof)==files["proof/LIFETIME_TYPED_EFFECT.json"]
 lifedefs={n:b.decode()for n,b in M.parse_source(lr)["definitions"].items()}
 achanged,arecords=AT.transform(P,lifedefs)
 ar=apply_runtime(lr,achanged,{});assert pin(ar)==ctx["stages"]["backend_ssa_v1"]["runtime"]
 alphaproof={n:AV.verify(P,lifedefs[n],b,sigs(ar))for n,b in achanged.items()}
 assert native_enc(alphaproof)==files["proof/BACKEND_SSA_TYPED_EFFECT.json"]
 assert native_enc(arecords)==files["proof/EXACT_FUNCTION_VALUE_RENAMINGS.json"]
 A=assemble(ctx["final_source"],ar);AR,AU,AS=inspect(A,"backend-ssa-v1")
 ac={r:files[v]for r,v in ctx["final_clients"].items()};assert ac==lifetime_clients and len(ac)==14
 assert{r:pin(b)for r,b in ac.items()}==ctx["stages"]["backend_ssa_v1"]["client14"]
 after=M.parse_source(AR);assert before["functions"]==4403 and after["functions"]==4408 and AS["units_planned"]==64
 oo={n:e["name"]for e,b,p in BU if e["name"]not in M.SUPPORT for n in p["definitions"]};no={n:e["name"]for e,b,p in AU if e["name"]not in M.SUPPORT for n in p["definitions"]}
 assert all(no[n]==owner and before["signatures"][n]==after["signatures"][n]for n,owner in oo.items())
 assert set(after["definitions"])-set(before["definitions"])==set(added)|set(ladded)
 targets=set(changed)|set(lchanged)|set(achanged)
 assert all(after["definitions"][n]==body for n,body in before["definitions"].items()if n not in targets)
 assert all(no[n]=="scan3920v1_27"for n in set(added)|set(ladded))
 units_before={e["name"]:(e,b,p)for e,b,p in BU};units_after={e["name"]:(e,b,p)for e,b,p in AU}
 changed_owner_units={name for name in units_before if units_before[name][1]!=units_after[name][1]}
 assert changed_owner_units=={no[n]for n in targets|set(added)|set(ladded)}=={"scan3920v1_15","scan3920v1_17","scan3920v1_27","f32_f64_fill_joint_partition_r40_v1_extra_1"}
 assert changed_owner_units==set(ctx["changed_owner_units"])
 assert len(units_after["scan3920v1_15"][2]["signatures"])==len(units_after["scan3920v1_22"][2]["signatures"])==256
 assert len(units_after["scan3920v1_27"][2]["signatures"])==241
 inverse=js(files["proof/COMPLETE_FOUR_PARENT_INVERSE.json"]);assert set(inverse)=={"lifetime_v4","genuine_mean_v1","gradient_v2","actual4402"}
 recovered={}
 for label,row in inverse.items():
  assert row["source82_after"]=={r:pin(b)for r,b in A.items()}and row["client14_after"]=={r:pin(b)for r,b in ac.items()}
  defs=dict(after["definitions"])
  for n,z in row["added_functions"].items():assert defs.pop(n)==z["whole"].encode()and no[n]==z["owner"]
  for n,z in row["changed_functions"].items():
   assert defs[n]==z["whole_after"].encode()and pin(defs[n])==z["after"];defs[n]=z["whole_before"].encode();assert pin(defs[n])==z["before"]
  back=dict(A);back[rp]=render(row["runtime_frames"]["before"],defs)
  for rel,z in row["whole_nonruntime_files"].items():
   assert back[rel]==z["whole_after"].encode()and pin(back[rel])==z["after"];back[rel]=z["whole_before"].encode();assert pin(back[rel])==z["before"]
  cb=dict(ac)
  for rel,z in row["client_deltas"].items():
   assert cb[rel]==z["whole_after"].encode()and pin(cb[rel])==z["after"];cb[rel]=z["whole_before"].encode();assert pin(cb[rel])==z["before"]
  assert len(back)==82 and len(cb)==14 and{r:pin(b)for r,b in back.items()}==row["source82_before"]and{r:pin(b)for r,b in cb.items()}==row["client14_before"]
  ir,iu,isum=inspect(back,label+"-inverse");ip=M.parse_source(ir)
  assert all(ip["signatures"][n]==after["signatures"][n]for n in ip["definitions"])
  io={n:e["name"]for e,b,p in iu if e["name"]not in M.SUPPORT for n in p["definitions"]};assert all(no[n]==o for n,o in io.items())
  for n,z in row["changed_functions"].items():assert defs[n]==z["whole_before"].encode();defs[n]=z["whole_after"].encode()
  for n,z in row["added_functions"].items():assert n not in defs;defs[n]=z["whole"].encode()
  forward=dict(back);forward[rp]=render(row["runtime_frames"]["after"],defs)
  for rel,z in row["whole_nonruntime_files"].items():assert forward[rel]==z["whole_before"].encode();forward[rel]=z["whole_after"].encode()
  cf=dict(cb)
  for rel,z in row["client_deltas"].items():assert cf[rel]==z["whole_before"].encode();cf[rel]=z["whole_after"].encode()
  assert forward==A and cf==ac
  recovered[label]={"source":back,"clients":cb,"runtime":ir,"parsed":ip}
 assert recovered["gradient_v2"]["source"]==B and recovered["gradient_v2"]["clients"]==bc
 assert recovered["genuine_mean_v1"]["runtime"]==rr and recovered["genuine_mean_v1"]["clients"]==real_clients
 assert recovered["lifetime_v4"]["runtime"]==lr and recovered["lifetime_v4"]["clients"]==lifetime_clients
 def check_callers(scope,definitions):
  result={}
  for target,rows in scope["callers"].items():
   actual={}
   for name,body in definitions.items():
    lines=[line for line in body.decode().splitlines()if re.search(r' = call\([^)]*\) \{"function":"'+re.escape(target)+r'"\}',line)]
    if lines:actual[name]=lines
   claimed={row.get("caller",row.get("name")):row for row in rows};assert set(actual)==set(claimed),(target,set(actual),set(claimed))
   for name,lines in actual.items():
    row=claimed[name];assert pin(definitions[name])=={k:row["whole"][k]for k in("bytes","sha256")}
    assert lines==row.get("exact_call_lines",row.get("calls")),(target,name)
   result[target]=sorted(actual)
  return result
 callscopes={}
 for label,rel in ctx["scope_members"].items():
  defs=after["definitions"]if label=="backend_ssa_v1"else recovered[label]["parsed"]["definitions"]
  scope=js(files[rel]);callscopes[label]=check_callers(scope,defs)
  for name,e in scope.get("old_unchanged_functions",{}).items():assert pin(defs[name])==e
  for name,e in scope.get("native_contracts",scope.get("original_contracts",{})).items():assert pin(defs[name])=={k:e[k]for k in("bytes","sha256")}
 measurements={}
 for owner,case in ctx["measurements"].items():
  mr=js(files[case["report_member"]]);assert mr["status"]=="PASS_REAL_MEAN_CHANGED_OWNER_ABI_COMPILE_ONLY"
  assert mr["original14_limits"]==M.LIMITS and mr["compiler"]["sha256"]==M.COMPILER
  assert len(mr["processes"])==len(mr["exact_subprocess_stdin_FIFO_write_opens"])==2
  for p in mr["processes"]:assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
  result={}
  for side in("before","after"):
   objrecord=js(files[case["objects"][side]]);compressed=base64.b64decode(objrecord["base64"],validate=True)
   assert pin(compressed)==objrecord["compressed"];obj=zlib.decompress(compressed);assert pin(obj)==objrecord["uncompressed"]
   product=mr["products"][side];assert pin(obj)=={k:product["object"][k]for k in("bytes","sha256")}and len(obj)<=M.LIMITS["object_bytes"]
   u=(units_before if side=="before"else units_after)[owner][1];assert pin(u)=={k:product["source"][k]for k in("bytes","sha256")}
   em=elf(obj);assert em["text_bytes"]==product["elf"]["text_bytes"]and em["external_relocations"]==product["external_relocations"]
   byname={r["name"]:r for r in em["symbols"]}
   for row in product["elf"]["symbols"]:assert byname[row["name"]]==row
   definitions=(units_before if side=="before"else units_after)[owner][2]["definitions"]
   assert set(definitions)<=set(byname)and all(byname[n]["section"]for n in definitions)
   result[side]={"object":pin(obj),"text_bytes":em["text_bytes"],"external_relocations":em["external_relocations"]}
  td=result["after"]["text_bytes"]-result["before"]["text_bytes"];od=result["after"]["object"]["bytes"]-result["before"]["object"]["bytes"]
  assert td==mr["text_bytes_delta"]==case["text_delta"]and od==mr["object_bytes_delta"]==case["object_delta"]
  measurements[owner]={"before":result["before"],"after":result["after"],"text_bytes_delta":td,"object_bytes_delta":od,"isolated_measurement_only":True}
 failure=js(files["evidence/ORIGINAL_OWNER15_COMPILER_FAILURE.json"]);assert failure["status"]=="FAIL_TWO_UNIT_ABI_COMPILE_ONLY"and failure["compiler_launch_count"]==2 and [p["exit_code"]for p in failure["processes"]]==[0,2]
 assert failure["processes"][0]["stdout_sha256"]==measurements["scan3920v1_15"]["before"]["object"]["sha256"]
 assert failure["processes"][1]["stdout_bytes"]==failure["processes"][1]["stderr_bytes"]==0
 v4unit=recovered["lifetime_v4"]["source"]["tools/current_runtime/source/units/scan3920v1_15.hepta"]
 assert failure["processes"][1]["input_sha256"]==pin(v4unit)["sha256"]
 def fnmap(raw):
  text=raw.decode();ls=text.splitlines(True);tree=ast.parse(text)
  return{n.name:"".join(ls[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 assert fnmap(files["evidence/MEASUREMENT_CONTROLLER_ORIGINAL.py"])==fnmap(files["evidence/MEASUREMENT_CONTROLLER_REPAIRED.py"])
 assert fnmap(files["evidence/MEASUREMENT_CONTROLLER_TEMPLATE.py"])==fnmap(files["evidence/MEASUREMENT_CONTROLLER_REPAIRED.py"])
 endpoints=js(files["evidence/PUBLIC_WHOLE_ENDPOINT_INVERSES.json"])
 for row in endpoints:
  a=row["whole_before"];b=row["whole_after"];at=row["offset"];old=row["old"];new=row["new"]
  assert a[at:at+len(old)]==old and a[:at]+new+a[at+len(old):]==b
  assert b[at:at+len(new)]==new and b[:at]+old+b[at+len(new):]==a
 authorities=js(files["evidence/ORIGINAL_AUTHORITIES.json"])
 for label,row in authorities.items():
  st=row["status"];assert st["output_complete"]and st["output_durable"]and st["exit_code"]==row["expected_exit_code"]
  assert len(row["six_original_file_pins"])==6
  assert row["complete_public_stdout_bytes"]==len(row["complete_public_stdout"].encode())and row["complete_public_stderr_bytes"]==len(row["complete_public_stderr"].encode())
  assert row["no_original_bytes_rewritten"]and row["public_identity_projection_explicit"]
 return {"status":"PASS_LOCAL_GENUINE_MEAN_OWNERSHIP_SSA_AND_RECORDED_ELF_STATIC_REPLAY","scope":lock["scope"],"files_checked":len(files)+1,"functions":4408,"unit_count":64,"complete_source82_reconstructed":True,"complete_client14_reconstructed":True,"four_parents_full82_14_both_directions":sorted(recovered),"all_original_ABI_owners_imports_and_14limits_checked":True,"owner15_signatures":256,"owner22_signatures":256,"owner27_signatures":241,"complete_genuine_mean_effect_byte_identical":True,"complete_conditional_ownership_effect_byte_identical":True,"complete_SSA_alpha_effect_byte_identical":True,"all_stages_native_callers":callscopes,"recorded_measurements":measurements,"original_failed_compile_preserved":True,"all_control_functions_unchanged":True,"changed_owner_units":sorted(changed_owner_units),"recorded_compiled_owners_only":sorted(measurements),"public_whole_endpoint_inverse_records":len(endpoints),"original_authority_records":len(authorities),"source_admission_executed":False,"compiler_executed":False,"native_or_Torch_executed":False,"GC_tests_executed":False,"full65_or_linked_image_qualified":False,"legacy_MeanBackward0_saved_fields_not_implemented":True,"global_native_owner_cycle_collection_not_claimed":True}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 assert not sys.flags.optimize and sys.flags.dont_write_bytecode
 root=Path(__file__).resolve().parent;out=args.output.absolute()
 assert not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)
 def audit(event,values):
  if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static package forbids process or network",event))
  if event=="open":
   p,m,f=values;writing=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(x in m for x in"wax+")
   if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(out),(event,p)
  if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):
   assert Path(os.fsdecode(values[0])).absolute().is_relative_to(out),(event,values[0])
   if event=="os.rename":assert Path(os.fsdecode(values[1])).absolute().is_relative_to(out)
 sys.addaudithook(audit)
 report=verify(root);out.mkdir(parents=True,exist_ok=False);raw=enc(report);path=out/"REPORT.json"
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert read_regular(path)==raw
 print(json.dumps({"status":report["status"],"report":pin(raw),"recorded_measurements":report["recorded_measurements"],"compiler_native_Torch_GC_executed":False},sort_keys=True))
if __name__=="__main__":main()
