#!/usr/bin/env python3
"""Offline replay of all64 source projection, separate alpha repair and recorded ELF evidence."""
import argparse,ast,base64,hashlib,json,os,stat,struct,sys,types,zlib
from collections import OrderedDict
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,msg):
 if not v:raise ValueError(msg)
def read(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"nonregular input");b=f.read();e=os.fstat(f.fileno())
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(e.st_dev,e.st_ino,e.st_size,e.st_mtime_ns,e.st_ctime_ns),"input changed")
 return b
def module(name,raw):
 m=types.ModuleType(name);m.__file__=str(Path(__file__).resolve().parent/"code"/name);exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def functions(raw):
 ls=raw.decode().splitlines(keepends=True)
 return{n.name:"".join(ls[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def both_inverse(x):
 old=x["whole_before"];new=x["whole_after"];a=old
 for e in sorted(x["exact_edits"],key=lambda e:e["before_offset"],reverse=True):
  i=e["before_offset"];need(a[i:i+len(e["before"])]==e["before"],"before offset");a=a[:i]+e["after"]+a[i+len(e["before"]):]
 need(a==new,"control forward")
 for e in sorted(x["exact_edits"],key=lambda e:e["after_offset"],reverse=True):
  i=e["after_offset"];need(a[i:i+len(e["after"])]==e["after"],"after offset");a=a[:i]+e["before"]+a[i+len(e["after"]):]
 need(a==old,"control inverse")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args()
 root=Path(__file__).resolve().parent;out=Path(args.output).absolute();need(not out.exists(),"output must be absent")
 def audit(ev,a):
  if ev.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or ev in("os.system","os.fork","os.forkpty"):raise RuntimeError("offline replay only")
  if ev=="open":
   p,m,f=a;w=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
   if w:need(isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(out),"output writes only")
 sys.addaudithook(audit)
 lock=json.loads(read(root/"LOCK.json"));mr=read(root/"PACKAGE_MANIFEST.json");need(pin(mr)==lock["manifest"],"manifest identity")
 man=json.loads(mr);expected=set(man["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"}
 need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==expected,"physical membership")
 raw={}
 for name,p in man["files"].items():
  need(not Path(name).is_absolute()and".."not in Path(name).parts,"unsafe member")
  x=read(root/name);need(pin(x)=={k:p[k]for k in("bytes","sha256")},"member "+name);raw[name]=x
 ix=json.loads(raw["LOGICAL_INDEX.json"]);ct=json.loads(raw["CONTRACT.json"]);cache=OrderedDict();cached=0
 def b(name):
  nonlocal cached
  e=ix["records"][name]
  if "direct"in e:x=raw[e["direct"]]
  else:
   sha=e["public"]["sha256"]
   if sha in cache:cache.move_to_end(sha);return cache[sha]
   material=ix["materials"][sha];packed=b"".join(raw[p]for p in material["parts"])
   x=zlib.decompress(base64.b64decode(packed,validate=True));need(pin(x)==material["raw"],"compressed identity")
   if len(x)<=32*1024*1024:
    cache[sha]=x;cached+=len(x)
    while cached>64*1024*1024:_,v=cache.popitem(last=False);cached-=len(v)
  need(pin(x)==e["public"],"logical identity "+name);return x
 def j(n):return json.loads(b(n))
 def bref(e):
  n=ct["path_to_logical"][e["path"]];need(ix["records"][n]["original"]=={k:e[k]for k in("bytes","sha256")},"reference original");return b(n)
 for n in ix["records"]:b(n)
 C=module("HIA_CFG.py",b("code/HIA_CFG.py"));T=module("TRANSFORM.py",b("code/TRANSFORM.py"));V=module("INDEPENDENT_VERIFIER.py",b("code/INDEPENDENT_VERIFIER.py"));M=module("build.py",b("code/build.py"))
 TS=module("STRUCTURAL_TESTS.py",b("code/STRUCTURAL_TESTS.py"));AT=module("ALPHA_TRANSFORM.py",b("code/ALPHA_TRANSFORM.py"));AV=module("ALPHA_VERIFIER.py",b("code/ALPHA_VERIFIER.py"))
 PR=module("PROJECT_UNIT.py",raw["code/PROJECT_UNIT.py"]);PR.C=C;PR.T=T;PR.V=V;PR.M=M;PR.pin=pin
 need(functions(b("scan/CONTROLLER.py"))["project_unit"]==functions(raw["code/PROJECT_UNIT.py"])["project_unit"],"original HOLD wrapper")
 need(M.LIMITS==lock["original14limits"]==ct["limits"]and M.COMPILER==lock["compiler"]["sha256"],"compiler/14 limits")
 tests=TS.run(C,T,V);need(enc(tests)==b("owner27/proof/STRUCTURAL_TEST_REPORT.json")and tests["count"]==14,"14 structural cases")
 trees={stage:{field:{rel:b(n)for rel,n in members.items()}for field,members in v.items()}for stage,v in ct["trees"].items()}
 for v in trees.values():need(len(v["source82"])==82 and len(v["client14"])==14,"82/14 membership")
 before=trees["before"]["source82"];projected=trees["projection"]["source82"];final=trees["alpha"]["source82"]
 need(trees["before"]["client14"]==trees["projection"]["client14"]==trees["alpha"]["client14"],"14 exact clients")
 cap=j("scan/ALL64_UNIT_PROJECTION_CAPACITY_AND_ABI.json");need(len(cap["units"])==64,"64 units")
 summaries={};allunits={}
 for stage,v in trees.items():
  sr=out/("logical-input-"+stage);prefix="tools/current_runtime/source/"
  def bind(p,d):
   value=v["source82"][prefix+Path(p).relative_to(sr).as_posix()];need(pin(value)["sha256"]==d,"manifest identity");return value
  _,units,summary=M.check_sources(json.loads(v["source82"][prefix+"manifest.json"]),sr,bind)
  need(summary["functions"]==4415 and summary["units_planned"]==64,"whole counts");summaries[stage]=summary;allunits[stage]={e["name"]:(e,body,p)for e,body,p in units}
 need(all({k:v for k,v in s.items()if k!="source_sha256"}=={k:v for k,v in summaries["before"].items()if k!="source_sha256"}for s in summaries.values()),"ABI/DAG/counts")

 unit_results=[];removed=changed_functions=held=0
 for row in cap["units"]:
  n=row["owner"];rel=row["source_relative"];old=before[rel];new=projected[rel];candidate,plan,effect=PR.project_unit(old)
  need(enc(plan)==bref(row["transform"])and enc(effect)==bref(row["effects"]),"full plan/effects "+n)
  need(T.inverse(candidate,plan)==old and PR.project_unit(candidate)[0]==candidate,"owner inverse/fixed point "+n)
  if row["support_held"]:need(n in M.SUPPORT and new==old and pin(old)["sha256"]==M.SUPPORT[n],"pinned SUPPORT")
  else:need(candidate==new,"projected owner "+n)
  a=allunits["before"][n][2];p=allunits["projection"][n][2];f=allunits["alpha"][n][2]
  for k in("imports","signatures","exports","calls","functions","blocks","instructions"):need(a[k]==p[k]==f[k],"ABI/control counts "+n+"/"+k)
  need({k for k in a["definitions"]if a["definitions"][k]!=p["definitions"][k]}==set(row["changed_functions"]),"changed functions")
  for h in row["held_original_functions"]:need(a["definitions"][h["function"]]==p["definitions"][h["function"]]and pin(a["definitions"][h["function"]])==h["before"]==h["after"],"original HOLD")
  inv=json.loads(bref(row["inverse"]));need(zlib.decompress(base64.b64decode(inv["whole_before_zlib_base64"]))==old and zlib.decompress(base64.b64decode(inv["whole_after_zlib_base64"]))==new,"whole owner endpoints")
  abi=json.loads(bref(row["abi"]));need(abi["signature_order"]==[dict(name=k,signature=repr(v))for k,v in a["signatures"].items()],"all signatures")
  calls=sum(x.decode()in a["imports"]for body in a["definitions"].values()for x in M.CALL.findall(body));need(calls==row["external_calls"]==abi["external_calls"],"external calls")
  if n!="scan3920v1_05":need(final[rel]==new,"only alpha owner05")
  removed+=row["deleted_parameters"];changed_functions+=len(row["changed_functions"]);held+=len(row["held_original_functions"])
  unit_results.append(dict(owner=n,removed_parameters=row["deleted_parameters"],source_bytes_delta=len(new)-len(old),changed_functions=len(row["changed_functions"]),held_functions=len(row["held_original_functions"]),source_before=pin(old),source_projected=pin(new),source_final=pin(final[rel]),external_calls=calls))
 need((removed,changed_functions,held)==(9701,1283,2),"denominators")
 need(sum(r["source_bytes_delta"]!=0 for r in unit_results)==58 and sum(r["external_calls"]for r in unit_results)==24225,"unit/call inventory")
 H=j("alpha/HANDOFF.json");key="tools/current_runtime/source/units/scan3920v1_05.hepta";old05=before[key];proj05=projected[key]
 fixedbefore=b("alpha/owner05.alpha-before.hepta");fixedafter=b("alpha/owner05.alpha-after.hepta");need(fixedafter==final[key],"alpha final source")
 ba=M.parse_source(fixedbefore,unit=True);pa=M.parse_source(fixedafter,unit=True);C.owner(fixedbefore);C.owner(fixedafter)
 aold=M.parse_source(old05,unit=True);aproj=M.parse_source(proj05,unit=True);rebuilt0=old05;rebuilt1=proj05;renamed=0
 for name,e in H["functions"].items():
  old=bref(e["before"]);new=bref(e["after"]);x,p=AT.transform(C,name,old)
  need(x==new and AT.inverse(new,p)==old and enc(p)==bref(e["alpha"]),"alpha transform/inverse")
  proof=AV.verify(C,old,new,ba["signatures"]);need(enc(proof)==bref(e["effects"]),"typed alpha effects");renamed+=proof["renamed_formals"]
  need(aold["definitions"][name]==aproj["definitions"][name]==old and ba["definitions"][name]==pa["definitions"][name]==new,"both alpha endpoints")
  need(rebuilt0.count(old)==rebuilt1.count(old)==1,"unique body");rebuilt0=rebuilt0.replace(old,new);rebuilt1=rebuilt1.replace(old,new)
 need(rebuilt0==fixedbefore and rebuilt1==fixedafter and renamed==11,"whole alpha owner")
 effect=V.verify(C,fixedbefore,fixedafter);need(enc(effect)==b("alpha/COMPLETE169_FUNCTION_PROJECTION_AFTER_ALPHA.json")and effect["deleted_parameters"]==601,"169 functions after alpha")
 r05=next(r for r in cap["units"]if r["owner"]=="scan3920v1_05");need(T.inverse(fixedafter,json.loads(bref(r05["transform"])))==fixedbefore,"alpha commutes with projection")
 for stage,key in(("projection","scan/COMPLETE82_14_WHOLE_FORWARD_INVERSE.json"),("alpha","alpha/COMPLETE82_14_PROJECTED_AND_ALPHA_WHOLE_INVERSE.json")):
  d=j(key);after=trees[stage]["source82"];changes=d["changed_whole_source_files"]
  need(set(d["before82"])==set(d["after82"])==set(before)==set(after),"82 membership")
  need(set(changes)|set(d["unchanged_source_files"])==set(before)and not(set(changes)&set(d["unchanged_source_files"])),"inverse partition")
  for rel in before:
   need(pin(before[rel])=={k:d["before82"][rel][k]for k in("bytes","sha256")}and pin(after[rel])=={k:d["after82"][rel][k]for k in("bytes","sha256")},"82 endpoint pins")
   if rel in changes:
    e=changes[rel];need(zlib.decompress(base64.b64decode(e["whole_before_zlib_base64"]))==before[rel]and zlib.decompress(base64.b64decode(e["whole_after_zlib_base64"]))==after[rel],"82 forward/inverse")
   else:need(before[rel]==after[rel],"unchanged source")
  for rel,x in trees["before"]["client14"].items():need(pin(x)=={k:d["before14"][rel][k]for k in("bytes","sha256")}=={k:d["after14"][rel][k]for k in("bytes","sha256")},"14 inverse")
 need({r for r in final if final[r]!=projected[r]}=={"tools/current_runtime/source/units/scan3920v1_05.hepta","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json"},"alpha exact3 files")
 need(len(final["tools/current_runtime/source/runtime.hepta"])-len(before["tools/current_runtime/source/runtime.hepta"])==-192667,"runtime size delta")

 dg=j("owner27/proof/PUBLIC_GRAPH_AND_ACTUAL_FINAL4415_DISTINCTION.json");gp=M.parse_source(b("owner27/provenance/public_graph_after.hepta"),unit=True);current=allunits["before"]["scan3920v1_27"][2]
 common=set(gp["definitions"])&set(current["definitions"])
 need(sorted(n for n in common if gp["definitions"][n]==current["definitions"][n])==dg["exact_same_functions"],"public graph/final4415 unchanged bodies")
 changes={n:dict(public_graph=pin(gp["definitions"][n]),final4415=pin(current["definitions"][n]))for n in sorted(common)if gp["definitions"][n]!=current["definitions"][n]}
 need(changes==dg["changed_function_identities"]and sorted(set(current["definitions"])-set(gp["definitions"]))==dg["added_to_graph_baseline"],"public graph/final4415 distinct full bodies")
 need(dg["public_graph_source_is_not_this_baseline"]and dg["no_previous_graph_object_used_as_current_baseline"],"graph object not reused as current baseline")

 control_names=("pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols");controls=ct["measurement_controls"];oldf=functions(b(controls["owner27"]["controller"]))
 for label,spec in controls.items():
  f=functions(b(spec["controller"]))
  for n in control_names:need(f[n]==oldf[n],"original11 functions "+label+"/"+n)
  q=j(spec["request"]);launch=j(spec["launch"])
  need(json.loads(launch["stdin"])==q and launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296 and launch.get("cpu_quota_percent")is None,"outer resources")
  need(q["timeout_seconds_per_tool"]==120 and q["limits"]==M.LIMITS and q["compiler"]["sha256"]==M.COMPILER,"compiler/child limits")
  if label!="owner27":
   d=j(spec["inverse"])
   for kind in("controller","request","launch"):
    proj=ct["public_control_offsets"][label][kind];record=d[kind];need(proj["whole_before"]==record["whole_before"]and proj["whole_after"]==record["whole_after"],"public offset endpoints")
    both_inverse(proj);need(record["whole_after"].encode()==b(spec[kind]),"actual control endpoint")
  rq=j("authority/"+spec["authority"]+"/request.json");stdin=b("authority/"+spec["authority"]+"/stdin.bin")
  need(json.loads(stdin)==q and rq["args"]==launch["args"]and rq["executable"]==launch["executable"]and rq["timeout_seconds"]==330 and rq["memory_max_bytes"]==4294967296,"actual runtime request")
 ER=module("ELF_READER.py",raw["code/ELF_READER.py"]);ER.require=need
 need(functions(raw["code/ELF_READER.py"])["elf_section_symbols"]==oldf["elf_section_symbols"],"original ELF parser")
 matrix=j("matrix/REPORT.json");need(matrix["status"]=="FAIL_OBJECT_MATRIX_WITH_ALL_ACTUAL_REQUESTS_PRESERVED"and matrix["total_new_compiler_processes"]==114 and matrix["successful_new_pairs"]==56,"real matrix failure retained")
 need(len(matrix["processes"])==len(matrix["exact_subprocess_stdin_FIFO_write_opens"])==114 and len(matrix["units"])==57,"all114 requests")
 failed=j(ct["failed_owner05_report"]);need(failed["owner"]=="scan3920v1_05"and failed["status"]=="FAIL_ONE_OR_BOTH_COMPILER_REQUESTS"and not failed["products"],"old owner05 failure")
 need(len(failed["processes"])==2 and all(p["exit_code"]==2 and p["stdout_EOF"]and p["stderr_EOF"]and p["stdout_bytes"]==0 and p["stderr_bytes"]==0 for p in failed["processes"]),"original exit2 pair")
 pairs=[];sumtext=sumobj=0
 for row in ct["object_pairs"]:
  name=row["owner"];report=j(row["report"]);source_before=b(row["source_before"]);source_after=b(row["source_after"])
  need(source_after==final[row["source_relative"]],"actual object final source")
  if name!="scan3920v1_05":need(source_before==before[row["source_relative"]],"original baseline")
  else:need(source_before==fixedbefore and report["baseline_for_this_delta_is_explicit_alpha_repair"]is True,"distinct repaired baseline")
  metrics={};relas={};objects={}
  for side,src in(("before",source_before),("after",source_after)):
   obj=b(row["objects"][side]);record=report["products"][side]
   need(pin(obj)=={k:record["object"][k]for k in("bytes","sha256")}and len(obj)<=M.LIMITS["object_bytes"],"ELF identity/limit")
   need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"relocatable ELF64")
   tree=M.parse_source(src,unit=True);metric=ER.elf_section_symbols(obj,sorted(tree["definitions"]));rr=ER.elf_relocation_stream(obj)
   need(metric==record["elf"]and len(rr)==record["external_relocations"],"all ELF symbols/relocations")
   if "relocation_stream"in record:need(rr==record["relocation_stream"],"full relocation stream")
   need(set(tree["definitions"])<={s["name"]for s in metric["symbols"]if s["section"]},"all ELF definitions")
   proc=next(p for p in report["processes"]if p["name"]==(name+"."+side if row["kind"]=="new_matrix_pair"else side))
   need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stdout_sha256"]==pin(obj)["sha256"],"actual child full0")
   metrics[side]=metric;relas[side]=rr;objects[side]=pin(obj)
  need([(r["symbol"],r["type"],r["addend"])for r in relas["before"]]==[(r["symbol"],r["type"],r["addend"])for r in relas["after"]],"ordered targets/types/addends")
  dt=metrics["after"]["text_bytes"]-metrics["before"]["text_bytes"];do=objects["after"]["bytes"]-objects["before"]["bytes"]
  need(dt==report["text_bytes_delta"]and do==report["object_bytes_delta"],"actual deltas")
  need(len(report["processes"])==len(report["exact_subprocess_stdin_FIFO_write_opens"])==2,"two FIFO children")
  sumtext+=dt;sumobj+=do;pairs.append(dict(owner=name,baseline=row["kind"],objects=objects,text_bytes={s:m["text_bytes"]for s,m in metrics.items()},text_delta=dt,object_delta=do,relocations={s:len(v)for s,v in relas.items()},original14_limits=M.LIMITS))
 need(len(pairs)==58 and (sumtext,sumobj)==(-429393,-429400),"object-only totals")
 need({p["owner"]for p in pairs}=={r["owner"]for r in cap["units"]if r["source_bytes_delta"]},"58 membership")
 authorities=[]
 for spec in ct["authorities"]:
  pre="authority/"+spec["label"]+"/";ex=j(pre+"exit.json");st=j(pre+"started.json");w=j(pre+"exit.witness.json")
  need(ex["exit_code"]==spec["exit_code"]and ex["output_complete"]and ex["output_durable"],"complete terminal")
  need(ex["job_id"]==st["job_id"]==w["job_id"]==spec["job_id"]and ex["launch_nonce"]==st["launch_nonce"]==w["launch_nonce"]==spec["nonce"],"nonce/identity")
  need(w["exit_sha256"]==ix["records"][pre+"exit.json"]["original"]["sha256"],"original witness")
  for stream in("stdout","stderr"):
   identity=ix["records"][pre+stream+".log"]["original"];need(identity==spec[stream]and ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==identity["bytes"]and ex["log_synced"][stream]and not ex["log_truncated"][stream],"all original durable stream bytes")
  authorities.append(dict(label=spec["label"],exit_code=ex["exit_code"],original_stdout=spec["stdout"],original_stderr=spec["stderr"]))

 packaging_failures=[]
 for spec in ct["packaging_attempts"]:
  pre="authority/"+spec["label"]+"/";ex=j(pre+"exit.json");st=j(pre+"started.json");w=j(pre+"exit.witness.json")
  need(ex["exit_code"]==spec["exit_code"]==1 and ex["output_complete"]and ex["output_durable"],"packaging failure terminal")
  need(ex["job_id"]==st["job_id"]==w["job_id"]==spec["job_id"]and ex["launch_nonce"]==st["launch_nonce"]==w["launch_nonce"]==spec["nonce"],"packaging failure identity")
  need(w["exit_sha256"]==ix["records"][pre+"exit.json"]["original"]["sha256"],"packaging failure original witness")
  for stream in("stdout","stderr"):need(ix["records"][pre+stream+".log"]["original"]==spec[stream]and ex["log_bytes"][stream]["stored"]==spec[stream]["bytes"],"packaging failure full stream")
  packaging_failures.append(dict(label=spec["label"],exit_code=ex["exit_code"],stdout=spec["stdout"],stderr=spec["stderr"]))
 need(len(packaging_failures)==1,"first package failure preserved")
 need(len(authorities)==11 and sum(x["exit_code"]!=0 for x in authorities)==3,"all failures retained")
 sr=j("scan/REPORT.json");need(sr["total_deleted_parameters"]==removed and sr["changed_core_functions"]==1283 and sr["core_transform_verified_functions"]==4413 and sr["original_support_functions_preserved"]==28 and sr["held_function_count"]==2,"static denominators")
 for stage in ("projection","alpha"):need(sum(before[k]!=trees[stage]["source82"][k]for k in before)==60,"58 units plus runtime/manifest")
 out.mkdir(parents=True)
 for field,key in(("static-source82","source82"),("static-client14","client14")):
  for rel,x in trees["alpha"][key].items():
   p=out/field/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(x)
 result=dict(status="PASS_ALL64_BLOCK_PARAMETER_PROJECTION_AND_OWNER05_ALPHA_PORTABLE_STATIC_ONLY",
  physical_package_files=len(expected),logical_members=len(ix["records"]),unit_count=64,source_files=82,client_files=14,core_functions=4415,external_calls=24225,
  changed_units=58,unchanged_units=6,removed_internal_parameters=9701,stage1_changed_core_functions=1283,stage1_verified_unchanged_core_functions=3130,stage1_raw_HOLD_functions=2,
  original_SUPPORT_functions=28,stage2_alpha_renamed_formals=11,stage2_owner05_independent_functions=169,source_runtime_delta=-192667,
  complete82_14_both_stage_inverses=True,original14_limits=M.LIMITS,structural_cases=tests["count"],unit_projections=unit_results,object_pairs=pairs,original_authorities=authorities,packaging_failures=packaging_failures,
  object_statistics_only=dict(successful_pairs=58,new_matrix_pairs=56,reused_owner27_pairs=1,alpha_repaired_owner05_pairs=1,text_delta=sumtext,object_delta=sumobj,mixed_explicit_baselines=True,original_owner05_failed_both_exit2=True),
  compiler_executed=False,source_admission_executed=False,cold_executed=False,linked_image_executed=False,native_Torch_GC_executed=False,
  actual_linked_image_gain=None,actual_source_qualification=None,actual_behavior_qualification=None)
 with (out/"REPORT.json").open("xb")as f:f.write(enc(result))
 print(json.dumps(dict(status=result["status"],report=str(out/"REPORT.json"),units=64,removed_internal_parameters=9701,successful_recorded_object_pairs=58,recorded_text_delta=sumtext,recorded_object_delta=sumobj,compiler_executed=False,linked_image_gain=None),sort_keys=True),flush=True)
if __name__=="__main__":main()
