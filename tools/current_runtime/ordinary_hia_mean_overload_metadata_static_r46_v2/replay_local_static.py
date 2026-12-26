#!/usr/bin/env python3
"""Replay the bounded HIA Mean overload change, recorded objects and Python client contract."""
import argparse,ast,base64,hashlib,json,os,runpy,stat,struct,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def read(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular input");b=f.read();z=os.fstat(f.fileno())
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"input changed")
 return b
def module(name,b):
 m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m
def function_bytes(b,name):
 lines=b.splitlines(keepends=True);nodes=[n for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(nodes)==1,"one function")
 n=nodes[0];return b"".join(lines[n.lineno-1:n.end_lineno])
def forward_inverse(record,endpoints):
 for name,(old,new)in endpoints.items():
  need(record["whole_before"][name].encode()==old and record["whole_after"][name].encode()==new,"whole inverse endpoints")
  s=old.decode()
  for e in record["plan"][name]["edits"]:
   need(s.count(e["before"])==1,"one exact before");s=s.replace(e["before"],e["after"],1)
  need(s.encode()==new,"forward endpoint")
  for e in reversed(record["plan"][name]["edits"]):
   need(s.count(e["after"])==1,"one exact after");s=s.replace(e["after"],e["before"],1)
  need(s.encode()==old,"inverse endpoint")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args()
 root=Path(__file__).resolve().parent;out=Path(args.output).absolute();need(not out.exists(),"absent output required");need(sys.version_info>=(3,12),"CPython3.12+")
 def audit(ev,a):
  if ev.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or ev in("os.system","os.fork","os.forkpty"):raise RuntimeError("offline static replay")
  if ev=="open":
   p,m,f=a;w=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
   if w:need(isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(out),"output-only writes")
 sys.addaudithook(audit)
 lock=json.loads(read(root/"LOCK.json"));mr=read(root/"PACKAGE_MANIFEST.json");need(pin(mr)==lock["manifest"],"manifest")
 manifest=json.loads(mr);members=manifest["files"]
 need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(members)|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package")
 raw={}
 for name,e in members.items():
  need(not Path(name).is_absolute()and".."not in Path(name).parts,"member path")
  x=read(root/name);need(pin(x)=={k:e[k]for k in("bytes","sha256")},"whole member "+name);raw[name]=x
 def b(n):
  x=raw[n]
  if not n.endswith(".zlib.b64"):return x
  need(x.endswith(b"\n")and not x.endswith(b"\n\n"),"one canonical base64 newline")
  return zlib.decompress(base64.b64decode(x[:-1],validate=True))
 def j(n):return json.loads(b(n))
 M=module("build.py",b("code/build.py"));C=module("HIA_CFG.py",b("code/HIA_CFG.py"));T=module("TRANSFORM.py",b("code/TRANSFORM.py"));V=module("INDEPENDENT_VERIFIER.py",b("code/INDEPENDENT_VERIFIER.py"));S=module("CLIENT_TRANSFORM.py",b("client-proof/TRANSFORM.py"))
 need(M.LIMITS==lock["original14limits"],"original14 limits")
 owners={name:b("source/"+file)for name,file in(("frozen","owner.frozen.hepta"),("base","owner.deadparams.hepta"),("mean","owner.mean-v2.hepta"),("final","owner.mean-v2.deadparams.hepta"))}
 for before,after in(("frozen","base"),("mean","final")):
  projected,plan=T.transform(C,owners[before]);effect=V.verify(C,owners[before],projected)
  need(projected==owners[after]and T.inverse(projected,plan)==owners[before],"complete projection inverse")
  need(plan["removed_parameters"]==434 and effect["status"]=="PASS_ALL_BLOCK_PARAMETER_PROJECTIONS","434 parameters")
  if before=="mean":
   need(enc(plan)==b("proof/projection.json.zlib.b64")and enc(effect)==b("proof/projection_effects.json.zlib.b64"),"full independently recorded projection")
 a=M.parse_source(owners["base"],unit=True);z=M.parse_source(owners["final"],unit=True)
 for k in("signatures","imports","exports","functions"):need(a[k]==z[k],"unchanged "+k)
 changed=sorted(n for n in a["definitions"]if a["definitions"][n]!=z["definitions"][n])
 need(changed==["f32_multiaxis_reduce_nograd_r46_v1","native_f32_owned_graph_query_r46_v1"],"only two native functions")
 need((z["functions"],len(z["signatures"]),z["blocks"],z["instructions"])==(116,244,1654,7363),"owner denominator")
 calls=sum(t.decode()in z["imports"]for d in z["definitions"].values()for t in M.CALL.findall(d));need(calls==983,"all native calls")
 cb=b("source/client.before.py");cv2=b("source/client.v2.py");cv3=b("source/client.v3.py");ca=b("client14/heptatorch/_tensor.py")
 forward_inverse(j("proof/unprojected_inverse.json.zlib.b64"),{"owner":(owners["frozen"],owners["mean"]),"client":(cb,cv2)})
 forward_inverse(j("proof/projected_inverse.json.zlib.b64"),{"owner":(owners["base"],owners["final"]),"client":(cb,cv2)})
 ci=j("client-proof/WHOLE_TWO_CLIENT_INVERSE.json");proofs={}
 for name,old,new,fn in(("tensor",cv2,cv3,S.transform),("functional",b("source/functional.before.py"),b("client14/heptatorch/_functional.py"),S.transform_functional)):
  got,steps,proof=fn(old);r=ci[name]
  need(got==new and S.inverse(got,steps)==old,"client transformation inverse")
  need(r["whole_before"].encode()==old and r["whole_after"].encode()==new and r["before"]==pin(old)and r["after"]==pin(new),"client whole endpoints")
  need(r["steps"]==steps and r["AST"]==proof,"all exact client edits/AST");proofs[name]=proof
 lifetime=j("client-proof/lifetime/WHOLE_CLIENT_INVERSE.json");repair=j("client-proof/lifetime/REPAIR.json")
 need(lifetime["whole_before_utf8"].encode()==cv3 and lifetime["whole_after_utf8"].encode()==ca,"whole cached-leaf lifetime endpoints")
 need(pin(cv3)=={k:lifetime["before"][k]for k in("bytes","sha256")}and pin(ca)=={k:lifetime["after"][k]for k in("bytes","sha256")},"lifetime identities")
 x=cv3.decode()
 for e in lifetime["substitutions"]:
  need(x.count(e["before"])==e["count"]==1 and x.index(e["before"])==e["before_offset"],"one lifetime edit");x=x.replace(e["before"],e["after"],1)
 need(x.encode()==ca,"lifetime forward")
 for e in reversed(lifetime["substitutions"]):
  need(x.count(e["after"])==1 and x.index(e["after"])==e["after_offset"],"one lifetime inverse");x=x.replace(e["after"],e["before"],1)
 need(x.encode()==cv3,"lifetime inverse")
 trees=[ast.parse(v)for v in(cv3,ca)]
 for tree in trees:
  cls=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="AccumulateGrad")
  f=next(n for n in cls.body if isinstance(n,ast.FunctionDef)and n.name=="variable");cls.body.remove(f)
 need(ast.dump(trees[0],include_attributes=False)==ast.dump(trees[1],include_attributes=False),"all other client AST unchanged")
 need(lifetime["changed_AST_function"]=="AccumulateGrad.variable"and repair["changed_functions"]==["AccumulateGrad.variable"]and repair["HIA_changed"]is False,"one cached-leaf method")
 proofs["lifetime"]=dict(changed_function="AccumulateGrad.variable",all_other_AST_unchanged=True,whole_forward_inverse=True)
 idx=j("client-proof/COMPLETE14_CLIENT_INDEX.json");frozen=j("provenance/FROZEN_FINAL4415_INDEX.json")
 names={n[len("client14/"):]for n in raw if n.startswith("client14/")}
 need(names==set(idx)==set(frozen["client14"])and len(names)==14,"all14 clients")
 for name in names:
  need({k:repair["client14_before"][name][k]for k in("bytes","sha256")}==idx[name]["after"],"client v3 identity")
  need(pin(b("client14/"+name))=={k:repair["client14_after"][name][k]for k in("bytes","sha256")},"client v4 identity")
  if name!="heptatorch/_tensor.py":need(pin(b("client14/"+name))==idx[name]["after"],"other13 clients unchanged")
  need({k:frozen["client14"][name][k]for k in("bytes","sha256")}==idx[name]["before"],"frozen client")
  if idx[name]["unchanged"]:need(idx[name]["before"]==idx[name]["after"],"unchanged client")
 need({n for n in names if not idx[n]["unchanged"]}=={"heptatorch/_tensor.py","heptatorch/_functional.py"},"only two client changes")
 E=module("ELF_READER.py",b("code/ELF_READER.py"));E.require=need
 need(function_bytes(b("code/ELF_READER.py"),"elf_section_symbols")==function_bytes(b("measurement/CONTROLLER.py"),"elf_section_symbols"),"original ELF parser")
 oldreport=j("measurement/BASELINE_REPORT.json");newreport=j("measurement/REPORT.json");stats={}
 for side,record,src in(("before",oldreport["products"]["after"],owners["base"]),("after",newreport["products"]["after"],owners["final"])):
  obj=b("measurement/"+side+".o.zlib.b64");parsed=M.parse_source(src,unit=True)
  need(pin(obj)=={k:record["object"][k]for k in("bytes","sha256")}and len(obj)<=M.LIMITS["object_bytes"],"actual recorded object")
  need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"ELF64")
  metrics=E.elf_section_symbols(obj,sorted(parsed["definitions"]));relas=E.elf_relocation_stream(obj)
  need(metrics==record["elf"]and len(relas)==record["external_relocations"],"recorded full ELF metrics")
  stats[side]=dict(object=pin(obj),text_bytes=metrics["text_bytes"],relocations=len(relas))
 need(stats["after"]["text_bytes"]-stats["before"]["text_bytes"]==newreport["text_bytes_delta"]==2467,"text delta")
 need(stats["after"]["object"]["bytes"]-stats["before"]["object"]["bytes"]==newreport["object_bytes_delta"]==2520,"object delta")
 need(stats["after"]["relocations"]==983 and newreport["actual_compiler_launches"]==1,"one original compile")
 process=newreport["processes"][0];need(len(newreport["processes"])==1 and process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0 and process["stdout_sha256"]==stats["after"]["object"]["sha256"],"actual child full0")
 pp={r["package_path"]:r for r in j("provenance/PUBLIC_PROJECTION.json")["files"]}
 ex=j("authority/measurement/exit.json");st=j("authority/measurement/started.json");wi=j("authority/measurement/exit.witness.json")
 need(ex["exit_code"]==0 and ex["output_complete"]and ex["output_durable"],"actual terminal")
 need(ex["job_id"]==st["job_id"]==wi["job_id"]and ex["launch_nonce"]==st["launch_nonce"]==wi["launch_nonce"],"actual job binding")
 need(wi["exit_sha256"]==pp["authority/measurement/exit.json"]["original_identity"]["sha256"],"original exit witness")
 for stream in("stdout","stderr"):
  e=pp["authority/measurement/"+stream+".log"]["original_identity"]
  need(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==e["bytes"]and ex["log_synced"][stream]and not ex["log_truncated"][stream],"complete original stream")
 q=j("measurement/REQUEST.json");launch=j("measurement/LAUNCH.json")
 need(q["limits"]==newreport["original14_limits"]==M.LIMITS and q["timeout_seconds_per_tool"]==120,"original compiler limits")
 need(launch["timeout_seconds"]==180 and launch["memory_max_bytes"]==4294967296,"recorded one-object measurement resources")
 actual_request=j("authority/measurement/request.json");need(actual_request["timeout_seconds"]==launch["timeout_seconds"]and actual_request["memory_max_bytes"]==launch["memory_max_bytes"],"actual supervisor resources")
 oldobs=j("reference/OBSERVATIONS.json");obs=j("client-proof/OBSERVATIONS.json")
 need(oldobs["observations"]==obs["observations"]and len(obs["observations"])==44,"same whole44 observations")
 oracle=j("reference/pytorch-oracle-lock.json")
 need(oracle["inventory_commit"]==lock["source_target_git"]and oracle["oracle"]["git_commit"]==lock["observed_wheel_git"]and lock["source_target_git"]!=lock["observed_wheel_git"],"distinct source/wheel commits")
 need(oracle["release_source_equivalence"]["changed_paths"]==["pyproject.toml"]and oracle["release_source_equivalence"]["wheel_build_is_direct_parent_of_inventory_commit"],"limited recorded source equivalence")
 out.mkdir()
 saved=list(sys.argv)
 try:
  sys.argv=[str(root/"client-proof/test_mean_client_boundary.py"),"--client-root",str(root/"client14"),"--candidate",str(root/"client14/heptatorch/_tensor.py"),"--observations",str(root/"client-proof/OBSERVATIONS.json"),"--output",str(out/"client-boundary")]
  runpy.run_path(str(root/"client-proof/test_mean_client_boundary.py"),run_name="__main__")
 finally:sys.argv=saved
 result=json.loads(read(out/"client-boundary/REPORT.json"))
 need(result["status"]=="PASS_CLIENT_BOUNDARY_ONLY"and(result["calls"],result["required_checks"],result["required_failures"],result["interface_text_differences"])==(44,572,0,0),"complete44 client contract")
 need(not result["native_executed"]and not result["torch_executed"]and"torch"not in sys.modules,"static mock scope")
 addmeta=j("provenance/ADDITIONAL_PUBLIC_IDENTITIES.json");added={e["package_path"]:e for e in addmeta["files"]}
 for spec in addmeta["actual_link_authorities"]:
  pre="authority/"+spec["label"]+"/";ex2=j(pre+"exit.json");st2=j(pre+"started.json");wi2=j(pre+"exit.witness.json")
  need(ex2["exit_code"]==0 and ex2["output_complete"]and ex2["output_durable"],"recorded link terminal")
  need(ex2["job_id"]==st2["job_id"]==wi2["job_id"]==spec["job_id"]and ex2["launch_nonce"]==st2["launch_nonce"]==wi2["launch_nonce"]==spec["nonce"],"recorded link identity")
  need(wi2["exit_sha256"]==added[pre+"exit.json"]["original_identity"]["sha256"],"recorded link original witness")
  for stream in("stdout","stderr"):
   e=added[pre+stream+".log"]["original_identity"];need(e==spec[stream]and ex2["log_bytes"][stream]["seen"]==ex2["log_bytes"][stream]["stored"]==e["bytes"]and ex2["log_synced"][stream]and not ex2["log_truncated"][stream],"full recorded link streams")
 need(len(addmeta["actual_link_authorities"])==2,"base and mean link histories")
 link=j("integration/MEAN64_REPORT.json");base=j("integration/BASE64_REPORT.json")
 need(link["status"]=="PASS_COMPLETE64_MEAN_DIAGNOSTIC_BUILD_ONLY"and len(link["units"])==64 and link["reused_objects"]==64 and link["new_compiler_processes"]==0 and link["new_linker_processes"]==1,"recorded complete64 link")
 need(link["original14_limits"]==M.LIMITS and link["native"]["bytes"]<=M.LIMITS["image_bytes"]and link["stack"]["required_stack_bytes"]<=M.LIMITS["stack_bytes"],"recorded original14 limits")
 need(next(x["object"]["sha256"]for x in link["units"]if x["name"]=="scan3920v1_27")==stats["after"]["object"]["sha256"],"mean linked object")
 for x in link["units"]:
  if x["name"]!="scan3920v1_27":need(x["source"]==next(y["source"]for y in base["units"]if y["name"]==x["name"])and x["object"]==next(y["object"]for y in base["units"]if y["name"]==x["name"]),"other63 objects unchanged")
 finalindex=j("integration/FINAL96_SOURCE_INDEX.json");oldindex=j("integration/MEAN64_SOURCE_INDEX.json")
 need(finalindex["source82"]==oldindex["source82"]and finalindex["client14"]==repair["client14_after"],"final same-source client binding")
 need(finalindex["external_calls"]==24227 and finalindex["functions"]==4415 and finalindex["actual_source"]is None and finalindex["actual_cold"]is None,"explicit final96 source scope")
 nr=j("native44/REPORT.json");checks=j("native44/ALL_CHECKS.json");rows=j("native44/NATIVE_OBSERVATIONS.json")
 need(nr["status"]=="PASS_NATIVE44_DIAGNOSTIC_ONLY"and(nr["calls"],nr["checks"],nr["failed_checks"])==(44,709,0),"recorded native44 diagnostic")
 need(len(checks)==709 and all(c["pass_"]is True for c in checks),"all709 recorded checks")
 need(len(rows)==44 and sum(r["status"]=="NATIVE_RESULT"for r in rows)==40 and sum(r["status"]=="NATIVE_API_EXCEPTION"for r in rows)==4,"forty returns four expected errors")
 need(nr["native"]==link["native"]==repair["native"]and nr["client14"]==repair["client14_after"],"native44 source/client/image identity")
 need(nr["native_executed"]is True and nr["mock_transport"]is False and nr["Torch_executed"]is False,"actual native provenance")
 for name,e in nr["raw_transport"].items():
  path="native44/transport/"+name+".zlib.b64";identity=added[path]
  need(identity["original_identity"]=={k:e[k]for k in("bytes","sha256")}and pin(b(path))==identity["decoded_public_identity"],"whole actual protocol bytes or declared metadata projection")
 frames=b("native44/transport/requests.frames.bin.zlib.b64");offset=0;commands=[];framecount=0
 while offset<len(frames):
  need(frames[offset:offset+8]==b"HTOWNR01","actual owner frame")
  length=struct.unpack_from("<Q",frames,offset+8)[0];body=frames[offset+16:offset+16+length]
  need(len(body)==length,"complete frame")
  app,n,end,version=struct.unpack_from("<8s3Q",body);need(app in(b"HTORCH03",b"HTINSP01")and end==length,"actual request header")
  for i in range(n):commands.append(struct.unpack_from("<8Q",body,32+64*i))
  framecount+=1;offset+=16+length
 need(framecount==nr["frames"]==4749 and len(commands)==nr["commands"]==4877 and sum(c[0]==20 and c[1]==1296384334 for c in commands)==nr["mean_commands"]==40,"all actual mean commands")
 dc=j("native44/WHOLE_CONTROLLER_INVERSE.json");need(dc["whole_after_utf8"].encode()==b("native44/DIAGNOSTIC.py"),"diagnostic controller endpoint")
 x=dc["whole_before_utf8"]
 for e in dc["substitutions"]:
  need(x.count(e["before"])==e["count"]==1,"controller exact edit");x=x.replace(e["before"],e["after"],1)
 need(x==dc["whole_after_utf8"],"controller whole forward")
 for e in reversed(dc["substitutions"]):
  need(x.count(e["after"])==1,"controller exact inverse");x=x.replace(e["after"],e["before"],1)
 need(x==dc["whole_before_utf8"],"controller whole inverse")
 aa=j("native44/ACTUAL_AUTHORITIES.json");ai=j("native44/PUBLIC_AUTHORITY_INDEX.json")
 need(len(aa["jobs"])==len(ai["jobs"])==4,"four actual terminal histories")
 for job,ids in zip(aa["jobs"],ai["jobs"]):
  need(job["label"]==ids["label"],"authority label")
  fs={Path(f["path"]).name:f for f in job["files"]}
  need(set(fs)==set(ids["files"]),"all durable job files")
  for name,f in fs.items():need(pin(f["whole_utf8"].encode())==ids["files"][name]["public_identity"]and{k:f[k]for k in("bytes","sha256")}==ids["files"][name]["original_identity"],"whole projected durable artifact")
  ex3=json.loads(fs["exit.json"]["whole_utf8"]);wi3=json.loads(fs["exit.witness.json"]["whole_utf8"]);ps=json.loads(job["raw_process_status_json"])
  need(ex3["job_id"]==wi3["job_id"]==ps["job_id"]==job["job_id"]and ex3["launch_nonce"]==wi3["launch_nonce"]==ps["launch_nonce"]==job["nonce"],"actual job and nonce")
  need(ex3["exit_code"]==ps["exit_code"]==job["exit_code"]and ex3["output_complete"]and ex3["output_durable"]and ps["terminal_publication_confirmed"],"actual durable terminal")
  need(wi3["exit_sha256"]==ids["files"]["exit.json"]["original_identity"]["sha256"],"original exit witness")
  for stream in("stdout","stderr"):
   size=ids["files"][stream+".log"]["original_identity"]["bytes"]
   need(ex3["log_bytes"][stream]["seen"]==ex3["log_bytes"][stream]["stored"]==ps["log_bytes"][stream]["stored"]==size and ex3["log_synced"][stream]and not ex3["log_truncated"][stream],"complete raw native/client stream")
  need(("stdin.bin"in fs)==job["stdin_present"],"no fabricated mock stdin")
 need([x["exit_code"]for x in aa["jobs"]]==[1,0,0,0],"original failure and three successes")
 failure=j("native44/ORIGINAL_FAILURE_REPORT.json");fc=j("native44/ORIGINAL_FAILURE_CHECKS.json")
 need(failure["checks"]==len(fc)==669 and failure["failed_checks"]==sum(not c["pass_"]for c in fc)==41,"all original failure checks retained")
 mock4=j("client-proof/lifetime/ACTUAL_MOCK44_REPORT.json")
 need((mock4["calls"],mock4["required_checks"],mock4["required_failures"],mock4["interface_text_differences"])==(44,572,0,0),"recorded unmodified original mock44")
 report=dict(status="PASS_MEAN_OVERLOAD_METADATA_PORTABLE_STATIC_AND_CLIENT44",changed_HIA_functions=changed,unchanged_owner_functions=114,owner_functions=116,signatures=244,external_calls=983,removed_internal_parameters=434,whole_source_and_client_inverses=True,client_files=14,unchanged_client_files=12,client_AST=proofs,client_calls=44,client_checks=572,client_failures=0,object_statistics=stats,recorded_object_text_delta=2467,recorded_object_bytes_delta=2520,recorded_complete64_image={k:link["native"][k]for k in("bytes","sha256")},recorded_image_headroom=M.LIMITS["image_bytes"]-link["native"]["bytes"],recorded_native44_checks=709,recorded_native44_failures=0,recorded_native44_original_failures=41,client_lifetime_fix="AccumulateGrad.variable",original14_limits=M.LIMITS,compiler_or_linker_executed=False,native_or_Torch_executed=False,full_SOURCE_cold_or_behavior_qualification=None,whole_PyTorch_rewrite_complete=False)
 (out/"REPORT.json").write_bytes(enc(report));print(json.dumps(dict(status=report["status"],report=pin(enc(report)),client_calls=44,client_checks=572),sort_keys=True),flush=True)
if __name__=="__main__":main()
