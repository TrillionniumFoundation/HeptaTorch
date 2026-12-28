"""Strict offline reader for preserved repeat failures and lexical diagnostics.
No HIA instruction, Owner model, SOURCE gate, compiler or native is executed.
"""
import argparse,base64,hashlib,json,os,stat,sys,types,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular member")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete member")
 finally:os.close(fd)
 return b
def inverse(x):
 a=x["whole_before"];need(pin(a.encode())==x["before"]and pin(x["whole_after"].encode())==x["after"],"whole exact control endpoints")
 for e in x["exact_edits"]:need(a.count(e["before"])==1,"unique forward control");a=a.replace(e["before"],e["after"],1)
 need(a==x["whole_after"],"complete forward")
 for e in reversed(x["exact_edits"]):need(a.count(e["after"])==1,"unique reverse control");a=a.replace(e["after"],e["before"],1)
 need(a==x["whole_before"],"complete reverse")
 return dict(before=x["before"],after=x["after"],edits=len(x["exact_edits"]))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 need(sys.implementation.name=="cpython"and sys.version_info[:3]==(3,12,3),"CPython 3.12.3 required to reproduce the recorded desktop code-object metadata")
 p=argparse.ArgumentParser();p.add_argument("--repository",default=str(Path(__file__).resolve().parent));p.add_argument("--output");q=p.parse_args();root=Path(q.repository).resolve()
 lock=json.loads(read(root/"PACKAGE_LOCK.json"));mr=read(root/"PACKAGE_MANIFEST.json");need(pin(mr)==lock["manifest"],"complete frozen manifest");M=json.loads(mr)
 need(M["schema"]=="r47.fp8-repeat-v8-v9-diagnostic-manifest.v1","exact manifest schema");members=M["files"];allfiles={}
 for n,d in members.items():
  pp=PurePosixPath(n);need(not pp.is_absolute()and pp.parts and all(x not in("..",".","")for x in pp.parts),"strict relative member")
  raw=read(root/n);need(pin(raw)==d,"whole member "+n);allfiles[n]=raw
 actual=set()
 for f in root.rglob("*"):
  need(not f.is_symlink(),"no symbolic member")
  if f.is_file():actual.add(f.relative_to(root).as_posix())
 need(actual==set(members)|{"PACKAGE_MANIFEST.json","PACKAGE_LOCK.json"},"complete exact membership")
 def J(n):return json.loads(allfiles[n])
 scope=J("READ_SCOPE.json");need(scope["repeat_qualification"]is None and scope["source_qualification"]is None and scope["cold_qualification"]is None and scope["native_qualification"]is None,"no incomplete qualification")
 original_vm=allfiles["controls/VM_ORIGINAL.py"];need(pin(original_vm)==dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"),"original full VM")
 chain=[];prior=allfiles["controls/INSTRUCTION_PLAN_V1.py"]
 for n,target in(("controls/INSTRUCTION_PLAN_V1_TO_V2_INVERSE.json","controls/INSTRUCTION_PLAN_V2.py"),("controls/INSTRUCTION_PLAN_V2_TO_V3_INVERSE.json","controls/INSTRUCTION_PLAN_V3.py"),("controls/INSTRUCTION_PLAN_V3_TO_V4_INVERSE.json","controls/INSTRUCTION_PLAN_V4.py")):
  x=J(n);need(x["whole_before"].encode()==prior and x["whole_after"].encode()==allfiles[target],"exact successive code identity controls")
  chain.append(inverse(x));prior=allfiles[target]
 for n in("controls/REPEAT_V8_TO_V9_INVERSE.json","controls/PROFILE_V1_TO_V4_INVERSE.json","controls/NAMESPACE_PRIMITIVES_V6_TO_V7_INVERSE.json"):chain.append(inverse(J(n)))
 X=J("controls/REPEAT_V8_TO_V9_INVERSE.json");need(X["whole_before"].encode()==allfiles["repeat-v8/child/RUN_MODEL.py"]and X["whole_after"].encode()==allfiles["repeat-v9/child/RUN_MODEL.py"],"exact actual repeat controller endpoints")
 A=types.ModuleType("fixed_lexical_metadata_verifier");exec(compile(allfiles["controls/INSTRUCTION_PLAN_V3.py"],"ARCHIVED_INSTRUCTION_PLAN_V3.py","exec"),A.__dict__)
 S=J("controls/INSTRUCTION_PLAN_SPEC_V1.json");relation=A.verify(original_vm,S);need(relation["edits"]==12,"original twelve lexical control edits")
 expected_budget=dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90);runs=[]
 for tag,exitcode,waitstatus,signal_value,completed in(("v8",1,256,None,[]),("v9",-9,9,9,[1386,1584])):
  pre="repeat-"+tag+"/";W=J(pre+"WAIT4.json");start=J(pre+"observer/STARTED.json");L=J(pre+"observer/LAUNCH.json");B=J(pre+"child/OBSERVED_BUDGET.json");Q=J(pre+"child/INPUTS.json");R=J(pre+"PTY_READ.json")
  need(W["schema"]=="r47.fp8-original-budget-wait4-observation.v1"and W["child_limits"]==expected_budget==L["child_limits"],"unchanged original model budget")
  need(W["child_exit_code"]==exitcode and W["raw_wait_status"]==waitstatus and W["signal"]==signal_value,"actual preserved terminal")
  need(start["child_pid"]==B["pid"]==W["child_pid"]and start["observer_pid"]==W["observer_pid"],"same actual observed process")
  need(type(start["started_ns"])is int and start["started_ns"]==W["started_ns"]and type(W["finished_ns"])is int and W["finished_ns"]>=W["started_ns"],"all integer nanoseconds preserved")
  need(B["cpu_limit"]==[30,30]and B["address_space_limit"]==[1073741824,1073741824],"actual original POSIX CPU/address-space limits")
  need(L["executable"]=="/usr/bin/python3"and L["env"]=={}and L["args"][:4]==["-I","-S","-B","-c"]and len(L["args"])==6,"complete declared child argv")
  need(L["args"][4].encode()==allfiles[pre+"child/RUN_MODEL.py"]and pin(L["args"][4].encode())==L["controller"],"exact actually executed controller")
  need(pin(L["args"][5].encode())==L["model_inputs"]and json.loads(L["args"][5])==Q,"complete unchanged actual declaration")
  need(pin(allfiles[pre+"observer/LAUNCH.json"])=={k:W["launch"][k]for k in("bytes","sha256")},"complete original launch binding")
  need(Q["model"]["whole_utf8"].encode()==allfiles["controls/OWNER_REPEAT_NEGATIVE.py"],"same whole original repeat population")
  for name,d in W["child_artifacts"].items():need(pin(allfiles[pre+"child/"+name])=={k:d[k]for k in("bytes","sha256")},"every actual child artifact")
  need(R["output_complete"]is True and R["status"]["state"]=="exited"and R["status"]["exit_code"]==1 and R["status"]["capture_error"]is None,"complete original observer PTY")
  out=allfiles[pre+"stdout.pty"];need(bytes.fromhex(R["bytes_hex"])==out and pin(out)["sha256"]==R["chunk_sha256"],"exact original PTY bytes")
  jsonlines=[json.loads(x)for x in out.decode().splitlines()if x.startswith("{")];cases=[x["case_id"]for x in jsonlines if x.get("phase")=="complete_original_case"]
  need(cases==completed and jsonlines[-1]["child_exit_code"]==exitcode and jsonlines[-1]["record"]["sha256"]==pin(allfiles[pre+"WAIT4.json"])["sha256"],"actual partial progress and final observation")
  if tag=="v8":need(J(pre+"child/FAILURE.json")["message"]=="all interpreter functions are the original full code","original marshal identity failure retained")
  else:need("FAILURE.json"not in W["child_artifacts"]and "REPORT.json"not in W["child_artifacts"]and jsonlines[1]["negative_controls"]==74 and jsonlines[1]["mutations"]==4,"partial model not promoted")
  runs.append(dict(version=tag,child_exit_code=exitcode,raw_wait_status=waitstatus,completed_cases=completed,user_cpu_seconds=W["ru_utime_seconds"],system_cpu_seconds=W["ru_stime_seconds"],maxrss_linux_kib=W["ru_maxrss_linux_kib"],full_repeat_pass=False))
 archived=J("profiles/ARCHIVE_REPORT.json");profiles=[]
 for row in archived["reports"]:
  name=row["name"];wrapped=allfiles["profiles/"+name+".json.zlib.b64"];need(wrapped.endswith(b"\n")and wrapped.count(b"\n")==1,"strict one-line base64")
  z=base64.b64decode(wrapped[:-1],validate=True);need(pin(z)=={k:row["compressed"][k]for k in("bytes","sha256")},"complete compressed report")
  limit=row["original"]["bytes"];need(0<limit<=16777216,"bounded complete diagnostic report");decoder=zlib.decompressobj();raw=decoder.decompress(z,limit+1)
  need(len(raw)==limit and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)=={k:row["original"][k]for k in("bytes","sha256")},"whole exact original report")
  r=json.loads(raw);need(r["status"]=="PASS_DIAGNOSTIC_ONLY"and r["full_model_executed"]is False and r["source_gate_executed"]is False and r["native_executed"]is False,"diagnostic-only scope")
  b=r["instruction_plan_boundary"];need(len(b["controls"])==42 and len(b["negative_controls"])==6 and all(x["detected"]is True for x in b["negative_controls"]),"all original 42 paths and six lexical mutations")
  plan=r["instruction_plan_proof"];need(plan["whole_control_spec"]==S and plan["full_instruction_execution_preserved"]is True and plan["original_VM_executable_never_replaced"]is True,"exact separate lexical projection")
  if name=="profile_v4":
   guard=b["identity_guard"];need(len(guard["mutation_controls"])==18 and all(x["detected"]is True for x in guard["mutation_controls"])and guard["all_public_co_data_fields_checked"],"every stored code field mutation")
   saved=plan["complete_typed_code_identity"];filename=saved["VM.call"]["fields"]["co_filename"]["value"];V=types.ModuleType("original_metadata_only");exec(compile(original_vm,filename,"exec"),V.__dict__)
   need({n:A.typed_code_value(c)for n,c in A.code_map(V).items()}==saved,"all original full typed code fields and positions reproduced")
  profiles.append(dict(name=name,original=pin(raw),compressed=pin(z),full_helper_result_counts_owner_equal=True,original_paths=42,original_lexical_mutations=6))
 diagnosis=J("diagnostics/identity-diagnostic-v1/PTY_READ.json");d=json.loads(diagnosis["text"])
 need(diagnosis["status"]["exit_code"]==0 and d["all_full_typed_code_fields_equal"]is True and len(d["rows"])==13,"complete original marshal diagnostic")
 need([x["name"]for x in d["rows"]if not x["marshal_equal"]]==["VM.parse","VM.call"]and all(x["python_code_equal"]and x["all_typed_fields_equal"]and not x["differing_fields"]for x in d["rows"]),"precise encoding-only difference observed")
 report=dict(schema="r47.fp8-repeat-v8-v9-offline-readback.v1",status="PASS_PRESERVED_FAILURE_AND_DIAGNOSTIC_RECORDS_ONLY",members=len(members),raw_member_bytes=sum(len(x)for x in allfiles.values()),manifest=pin(mr),control_inverses=chain,original_instruction_projection=relation,runs=runs,profiles=profiles,original_raw_integer_nanoseconds_preserved=True,full_repeat_pass=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
 if q.output:
  out=Path(q.output);out.mkdir(exist_ok=False);data=enc(report)
  with(out/"REPORT.json").open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
  need(read(out/"REPORT.json")==data,"complete reader output")
 print(json.dumps(report,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
