import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import base64,collections,re,zlib
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);os.umask(0o022)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
S=json.loads(read(q["intake"]["path"],q["intake"]));repo=O/"repository";scope=q["scope"];NS=repo/scope;NS.mkdir(parents=True)
phases=[];public={};projection={};role_index={};origin_index={};raw_by_role={};snapshots=S["records"]
def phase(name,**kw):
 phases.append(dict(stage=name,**kw));print(json.dumps(dict(progress=phases[-1]),sort_keys=True),flush=True)
def publish(rel,b):
 p=NS/rel;z=put(p,b);assert stat.S_IMODE(p.stat().st_mode)==0o644
 public[rel]=z;return z
REPLACEMENTS=[
 ("WORKSPACE/","WORKSPACE/"),
 ("DURABLE_JOBS/","DURABLE_JOBS/"),
 ("OPERATOR_HOME/","OPERATOR_HOME/"),
 ("OPERATOR_HOME","OPERATOR_HOME"),
 ("PRIVATE_HOME_ROOT/","PRIVATE_HOME_ROOT/"),
 ("operator@","operator@"),
 ("public-host-0002","operator-host"),
 ("public-host-0001","operator-host")]
def project_string(s,depth):
 assert depth<20
 out=s
 for a,b in REPLACEMENTS:out=out.replace(a,b)
 # Project nested JSON and transport encodings using exact Python integers.
 st=out.lstrip()
 if st.startswith(("{","[")):
  try:v=json.loads(out)
  except (ValueError,RecursionError):v=None
  if isinstance(v,(dict,list)):
   pv=project_value(v,depth+1)
   if pv!=v:out=enc(pv).decode()
 # Original full log pages contain hex bytes; original request transports may use base64.
 if len(out)>=100 and len(out)%2==0 and re.fullmatch(r"[0-9a-f]+",out):
  try:decoded=bytes.fromhex(out).decode()
  except (ValueError,UnicodeError):decoded=None
  if decoded is not None and all(c.isprintable()or c in"\r\n\t"for c in decoded):
   made=project_blob(decoded.encode(),depth+1)
   if made!=decoded.encode():return made.hex()
 if len(out)>=100 and len(out)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",out):
  try:decoded=base64.b64decode(out,validate=True).decode()
  except (ValueError,UnicodeError):decoded=None
  if decoded is not None and all(c.isprintable()or c in"\r\n\t"for c in decoded):
   made=project_blob(decoded.encode(),depth+1)
   if made!=decoded.encode():return base64.b64encode(made).decode()
 return out
def project_value(v,depth=0):
 assert depth<20
 if isinstance(v,str):return project_string(v,depth)
 if isinstance(v,list):return[project_value(x,depth+1)for x in v]
 if isinstance(v,dict):
  out={project_string(k,depth+1):project_value(x,depth+1)for k,x in v.items()};assert len(out)==len(v);return out
 return v
def project_blob(b,depth=0):
 assert depth<20
 text=b.decode()
 try:v=json.loads(text)
 except (ValueError,RecursionError):return project_string(text,depth+1).encode()
 pv=project_value(v,depth+1)
 return b if pv==v else enc(pv)
def number_leaves(v,loc=()):
 out={}
 if type(v)in(int,float,bool)or v is None:out[loc]=(type(v).__name__,repr(v))
 elif isinstance(v,list):
  for i,x in enumerate(v):out.update(number_leaves(x,loc+(i,)))
 elif isinstance(v,dict):
  for k,x in v.items():out.update(number_leaves(x,loc+(project_string(k,0),)))
 return out
def privacy(b):
 text=b.decode()
 for token in("PRIVATE_HOME_ROOT/","public-host-0001","operator@"):
  assert token not in text,("private text",token)
 try:v=json.loads(text)
 except ValueError:return
 def walk(x,depth=0):
  assert depth<25
  if isinstance(x,dict):
   for k,y in x.items():walk(k,depth+1);walk(y,depth+1)
  elif isinstance(x,list):
   for y in x:walk(y,depth+1)
  elif isinstance(x,str):
   for token in("PRIVATE_HOME_ROOT/","public-host-0001","operator@"):assert token not in x,("private nested text",token)
   if len(x)>=100 and len(x)%2==0 and re.fullmatch(r"[0-9a-f]+",x):
    try:raw=bytes.fromhex(x).decode()
    except (ValueError,UnicodeError):raw=None
    if raw is not None:
     for token in("PRIVATE_HOME_ROOT/","public-host-0001","operator@"):assert token not in raw,("private hex",token)
   if len(x)>=100 and len(x)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",x):
    try:raw=base64.b64decode(x,validate=True).decode()
    except (ValueError,UnicodeError):raw=None
    if raw is not None:
     for token in("PRIVATE_HOME_ROOT/","public-host-0001","operator@"):assert token not in raw,("private base64",token)
 walk(v)
def main():
 repair=q["publication_repair"];old=read(repair["controller"]["path"],repair["controller"]).decode()
 work=old
 for e in repair["edits"]:
  assert work.count(e["before"])==1;work=work.replace(e["before"],e["after"],1)
 assert work==q["program"]
 for e in reversed(repair["edits"]):
  assert work.count(e["after"])==1;work=work.replace(e["after"],e["before"],1)
 assert work==old
 oldq=json.loads(read(repair["request"]["path"],repair["request"]))
 rq={k:v for k,v in q.items()if k not in("program","publication_repair")};rq["output"]=oldq["output"]
 assert rq==oldq
 inv=dict(whole_before=old,whole_after=q["program"],edits=repair["edits"],only_projection_coverage_and_preserved_failure_archive=True)
 invpin=put(O/"PRODUCER_WHOLE_INVERSE.json",enc(inv))
 qinv=put(O/"REQUEST_WHOLE_INVERSE.json",enc(dict(before=oldq,after={k:v for k,v in q.items()if k!="program"},only_output_and_explicit_repair=True)))
 extras={}
 def extra(name,b,original=None):
  saved=put(O/"preserved-publication-v1"/name,b);pb=project_blob(b);privacy(pb);rel="publication-history/"+name
  made=publish(rel,pb)
  projection["publication_failure/"+name]=dict(source=original,snapshot=saved,public=made,whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(pb).decode(),original_numeric_leaves_preserved=True)
  ent=dict(public_path=rel,public=pin(pb),original=pin(b),byte_identical=b==pb,roles=["publication_failure/"+name])
  role_index["publication_failure/"+name]=ent;extras[name]=ent
 for role,e in repair["files"].items():extra(role,read(e["path"],e),e)
 extra("PRODUCER_WHOLE_INVERSE.json",read(invpin["path"],invpin),invpin)
 extra("REQUEST_WHOLE_INVERSE.json",read(qinv["path"],qinv),qinv)
 for name,text in repair["authority_raw"].items():extra(name,text.encode())
 jobroot=Path(repair["job_directory"])
 for name in("request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log"):
  b=read(jobroot/name);extra("durable/"+name,b,dict(path=str(jobroot/name),**pin(b)))
 status=json.loads(repair["authority_raw"]["STATUS_RAW.json"])
 if "structuredContent"in status:status=status["structuredContent"]
 if "content"in status:status=json.loads("".join(x["text"]for x in status["content"]if x["type"]=="text"))
 assert status["exit_code"]==1 and status["output_complete"]and status["output_durable"]and status["log_bytes"]["stdout"]["stored"]==0 and status["log_bytes"]["stderr"]["stored"]==607
 additional=[]
 for row in repair["additional_failed_jobs"]:
  st=json.loads(repair["authority_raw"][row["status_key"]])
  if "structuredContent"in st:st=st["structuredContent"]
  if "content"in st:st=json.loads("".join(x["text"]for x in st["content"]if x["type"]=="text"))
  assert st["exit_code"]==1 and st["output_complete"]and st["output_durable"]
  jr=Path(row["job_directory"])
  for name in("request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log"):
   b=read(jr/name);extra("second-failure/durable/"+name,b,dict(path=str(jr/name),**pin(b)))
  additional.append(dict(job_id=st["job_id"],launch_nonce=st["launch_nonce"],exit_code=1,log_bytes=st["log_bytes"],cause="The archived publication checker contains a literal privacy-test marker. Its explicit metadata projection preserves the original checker and failure in the private whole inverse."))
 publish("PUBLICATION_FAILURE_HISTORY.json",enc(dict(status="PRESERVED_FIRST_PUBLICATION_PRIVACY_FAILURE",job_id=status["job_id"],launch_nonce=status["launch_nonce"],exit_code=1,complete_stdout_bytes=0,complete_stderr_bytes=607,
  cause="The exact operator default_cwd lacked the trailing separator used by the original path projection. The source transform and HIA were unchanged; local replay had not started.",
  correction="Project the exact home root and preserve the diagnostic path-prefix literal as explicit metadata, with complete original byte inverses.",
  files=extras,additional_failed_jobs=additional,source_cold_native_behavior_executed=False)))
 for key,row in snapshots.items():
  b=read(row["snapshot"]["path"],row["snapshot"]);assert pin(b)=={k:row["original"][k]for k in("bytes","sha256")}
  # Verify this snapshot still binds the original complete bytes.
  assert read(row["original"]["path"],row["original"])==b
  rel="evidence/"+key+"_"+Path(row["original"]["path"]).name
  pb=project_blob(b);privacy(pb);p=publish(rel,pb)
  try:
   ov=json.loads(b);pv=json.loads(pb);assert number_leaves(ov)==number_leaves(pv)
  except ValueError:pass
  entry=dict(public_path=rel,public=pin(pb),original=pin(b),byte_identical=pb==b,roles=row["roles"])
  origin_index[row["original"]["path"]]=entry
  for role in row["roles"]:
   assert role not in role_index;role_index[role]=entry;raw_by_role[role]=b
  projection[key]=dict(source=row["original"],snapshot=row["snapshot"],public=p,
   whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(pb).decode(),
   original_numeric_leaves_preserved=True)
  assert base64.b64decode(projection[key]["whole_before_base64"])==b and base64.b64decode(projection[key]["whole_after_base64"])==pb
 phase("complete_raw_records_projected_with_whole_inverse",records=len(snapshots))
 H=json.loads(raw_by_role["creator_handoff"]);IH=json.loads(raw_by_role["independent_handoff"]);R=json.loads(raw_by_role["root_acceptance"])
 D=json.loads(raw_by_role["creator_full_delta"]);DI=json.loads(raw_by_role["creator_complete_double_parent_inverse"])
 for name,role in {
  "code/TRANSFORM.py":"creator_transform","code/INDEPENDENT_VERIFIER.py":"creator_independent_verifier",
  "code/ORIGINAL_CFG_PARSER.py":"dependency_original_transform","code/ORIGINAL_TYPED_PARSER.py":"dependency_original_typed_parser"}.items():
  b=raw_by_role[role];privacy(b);publish(name,b)
 for area,rows in H["whole_functions"].items():
  for n,e in rows.items():
   b=raw_by_role["function_"+area+"_"+n];assert pin(b)=={k:e[k]for k in("bytes","sha256")}
   privacy(b);publish("functions/"+area+"/"+n+".hepta",b)
 for rel,e in S["local_context"].items():
  if rel=="OWNER05_FRAMING.json":continue
  b=read(e["path"],e);privacy(b);publish("context/"+rel,b)
 # Called signatures are extracted from the exact frozen actual owner's source.
 # This reads a source file; it does not call the builder or any admission.
 CS=json.loads(read(H["actual_common4392"]["path"],H["actual_common4392"]))
 ur="tools/current_runtime/source/units/scan3920v1_05.hepta"
 actual_unit=read(Path(CS["candidate"])/ur,DI["actual_common4392"]["source82"][ur])
 rawheaders={}
 for line in actual_unit.decode().splitlines():
  m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (?:entry\(\w+\)|external\(\))",line)
  if m:
   assert m[1]not in rawheaders;rawheaders[m[1]]=line
 before={n:raw_by_role["function_before_"+n].decode()for n in H["whole_functions"]["before"]}
 after={n:raw_by_role["function_after_"+n].decode()for n in H["whole_functions"]["after"]}
 hn=next(iter(H["whole_functions"]["new"]));helper=raw_by_role["function_new_"+hn].decode()
 required=set(re.findall(r'"function":"(\w+)"',"\n".join(list(before.values())+list(after.values())+[helper])))-{hn}
 calls={}
 for name in sorted(required):
  line=rawheaders[name];m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (?:entry\(\w+\)|external\(\))",line)
  aa=[x.split(":")[1]for x in m[2].split(",")]if m[2]else[]
  calls[name]=dict(whole_declaration=line,signature=[aa,[x for x in m[3].split(",")if x],sorted(x for x in m[4].split(",")if x)])
 assert all(calls[n]["whole_declaration"]==before[n].splitlines()[0]for n in required if n in before)
 publish("context/CALLED_ABI.json",enc(dict(status="EXACT_ORIGINAL_DECLARATIONS_ONLY",calls=calls,
  original_owner_unit=pin(actual_unit),original_owner="scan3920v1_05",
  complete_old_ABI_preservation_bound_by=role_index["independent_complete_two_parent_inverse"]["public_path"],
  helper_header=helper.splitlines()[0],no_original_builder_or_admission_called=True)))
 # Check original controller repair and retain full original failure semantics.
 repair=json.loads(raw_by_role["creator_reviewer_whole_inverse"])
 work=repair["whole_before"]
 for e in repair["edits"]:
  assert work.count(e["before"])==1;work=work.replace(e["before"],e["after"],1)
 assert work==repair["whole_after"]
 for e in reversed(repair["edits"]):
  assert work.count(e["after"])==1;work=work.replace(e["after"],e["before"],1)
 assert work==repair["whole_before"]
 assert raw_by_role["creator_v1/TRANSFORM.py"]==raw_by_role["creator_transform"]
 assert raw_by_role["creator_v1/INDEPENDENT_VERIFIER.py"]==raw_by_role["creator_independent_verifier"]
 def unwrap(v):
  if isinstance(v,dict)and v.get("structuredContent")is not None:return unwrap(v["structuredContent"])
  if isinstance(v,dict)and isinstance(v.get("content"),list):
   return unwrap(json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text")))
  return v
 IA=json.loads(raw_by_role["independent_authorities"])
 original=dict(IA["original_four"]);original["independent_review"]=IA["independent_review"]
 seal=R["original_authorities"]["root_live:seal"]
 rootpath="DURABLE_JOBS/"+seal["job_id"]+"/"
 original["independent_seal"]=dict(job_id=seal["job_id"],launch_nonce=seal["nonce"],exit_code=0,
  status=seal["status_raw"],pages=seal["pages_raw"],
  complete_durable_files={n:dict(path=rootpath+n,**origin_index[rootpath+n]["original"])for n in("request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log")})
 jobs={}
 for label,row in original.items():
  st=unwrap(json.loads(read(row["status"]["path"],row["status"])))
  assert st["exit_code"]==row["exit_code"]and st["output_complete"]and st["output_durable"]and not st["timed_out"]
  nonce=row.get("launch_nonce",row.get("nonce"));assert st["launch_nonce"]==nonce
  files=row["complete_durable_files"];assert set(files)=={"request.json","stdin.bin","exit.json","exit.witness.json","stdout.log","stderr.log"}
  for n in("stdout","stderr"):
   b=read(files[n+".log"]["path"],files[n+".log"]);assert len(b)==st["log_bytes"][n]["stored"]==st["log_bytes"][n]["seen"]and not st["log_truncated"][n]
  jobs[label]=dict(job_id=row["job_id"],launch_nonce=nonce,exit_code=row["exit_code"],
   full_terminal=True,original_status=origin_index[row["status"]["path"]],
   original_full_logs={n:origin_index[e["path"]]for n,e in files.items()},
   original_pages=origin_index[row["pages"]["path"]])
 assert len(jobs)==6 and jobs["proof_v1"]["exit_code"]==1
 history=dict(status="PRESERVED_ORIGINAL_STATIC_HISTORY",original_jobs=jobs,
  original_parser_adapter_failure_preserved=True,original_read_timeouts_preserved=True,
  creator_failure_record=role_index["creator_failed_review_history"],independent_failure_record=role_index["independent_original_failure_history"],
  complete_original_controller_repair=role_index["creator_reviewer_whole_inverse"],complete_original_request_repair=role_index["creator_request_whole_inverse"],
  transform_and_verifier_unchanged_during_repair=True,
  private_metadata_projection="Only operator locations and their nested transport encodings are projected. Complete original bytes and inverse remain in the private publication handoff.",
  new_source_cold_native_or_behavior=False,measured_original_common_deficit_bytes=86016)
 publish("HISTORY.json",enc(history));publish("EVIDENCE_INDEX.json",enc(dict(schema="r46-l1-mse-public-evidence-index-v1",roles=role_index,records=len(snapshots),source_originals_retained=True)))
 publish("replay_local_static.py",q["runner"].encode());publish("README.md",q["readme"].encode())
 qualification=dict(status="STATIC_INCREMENT_ONLY",prior_static_functions=4395,prior_static_units=64,prior_static_external_calls=24184,
  local_replay_name="local_l1_mse_whole_function_and_symbolic_effect_replay_v1",
  original_full_source_admission_replaced=False,actual_source_qualification=False,cold_qualification=False,behavior_qualification=False,
  machine_code_savings=None,image_savings=None,current_common_deficit_bytes=86016,
  complete_unchanged_14_limits=H["all_original_14_limits"],root_acceptance=role_index["root_acceptance"],
  independent_full_tree=role_index["independent_complete_two_parent_inverse"],
  independent_all_u64=role_index["independent_complete_arbitrary_mode_effects"],
  stop_domains_preserved=True)
 publish("QUALIFICATION.json",enc(qualification))
 index_files={rel:dict(**pin(read(e["path"],e)),mode=420)for rel,e in public.items()}
 lock=dict(schema="r46-local-static-l1-mse-v1",scope=scope,files=index_files,original_14_limits=H["all_original_14_limits"],
  entry="replay_local_static.py",local_only=True,actual_source_cold_behavior=False)
 lp=publish("LOCK.json",enc(lock))
 for rel,e in public.items():privacy(read(e["path"],e))
 proj=put(O/"PRIVATE_PROJECTION.json",enc(dict(records=projection,all_originals_exact=True,complete_forward_and_reverse=True,no_uint64_rounding=True)))
 phase("public_complete_package_frozen",files=len(public),bytes=sum(e["bytes"]for e in public.values()),lock=lp)
 argv=[sys.executable,"-I","-B","-S",str(NS/"replay_local_static.py"),"--output",str(O/"local-check-v1")]
 start=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
 outp=put(O/"local-check.stdout",p.stdout);errp=put(O/"local-check.stderr",p.stderr)
 execution=put(O/"LOCAL_CHECK_EXECUTION.json",enc(dict(argv=argv,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,stdout=outp,stderr=errp,only_local_static_check=True,no_source_cold_native_Torch=True)))
 assert p.returncode==0,(p.returncode,p.stdout.decode(),p.stderr.decode())
 local_bytes=read(O/"local-check-v1"/"LOCAL_CHECK_REPORT.json");local=json.loads(local_bytes)
 assert local["status"]=="PASS_LOCAL_STATIC_L1_MSE_REPLAY"and local["current_common_deficit_bytes"]==86016
 localpin=dict(path=str(O/"local-check-v1"/"LOCAL_CHECK_REPORT.json"),**pin(local_bytes))
 phase("actual_portable_local_replay_complete",report=localpin)
 # Raw transport preserves every public file byte without JSON-decoding its payload.
 pf={}
 rows=[]
 for rel,e in sorted(public.items()):
  b=read(e["path"],e);gitrel=scope+"/"+rel
  blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
  pf[gitrel]=dict(path=e["path"],**pin(b),physical=watch[e["path"]]["physical"],mode=420,git_mode="100644",git_blob_sha1=blob)
  rows.append(dict(git_path=gitrel,**pin(b),mode=420,git_mode="100644",git_blob_sha1=blob,data_base64=base64.b64encode(b).decode()))
 pfp=put(O/"PUBLISH_FILES.json",enc(dict(repository=str(repo),files=pf)))
 raw=enc(dict(schema="r46-raw-public-file-transport-v1",scope=scope,files=rows))
 rp=put(O/"RAW_TRANSPORT.json",raw);packed=zlib.compress(raw,9);pp=put(O/"RAW_TRANSPORT.zlib",packed)
 encoded=base64.b64encode(packed);parts=[]
 for off in range(0,len(encoded),56000):
  parts.append(put(O/"transport"/("part-"+str(len(parts)).zfill(4)+".b64"),encoded[off:off+56000]+b"\n"))
 joined=b"".join(read(p["path"],p).strip()for p in parts)
 restored=zlib.decompress(base64.b64decode(joined,validate=True));assert restored==raw
 rr=json.loads(restored);assert len(rr["files"])==len(pf)
 for row in rr["files"]:
  b=base64.b64decode(row["data_base64"],validate=True);assert b==read(pf[row["git_path"]]["path"],pf[row["git_path"]])
 tp=put(O/"RAW_TRANSPORT_INDEX.json",enc(dict(encoding="base64(zlib(UTF8 JSON containing complete raw file base64))",uncompressed=rp,compressed=pp,parts=parts,files=len(rows),all_reassembled_raw_bytes_exact=True)))
 finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch));ph=put(O/"PHASES.json",enc(phases))
 report=dict(status="PASS_PORTABLE_LOCAL_STATIC_L1_MSE_CAPSULE",scope=scope,repository=str(repo),namespace=str(NS),
  files=len(public),bytes=sum(e["bytes"]for e in public.values()),lock=lp,publish_files=pfp,raw_transport=tp,
  local_replay=dict(controller=dict(path=str(NS/"replay_local_static.py"),**pin(q["runner"].encode())),execution=execution,report=localpin),
  creator=S["creator"],independent=S["independent"],root_acceptance=S["root"],private_projection=proj,
  original_records=len(snapshots),original_jobs=6,original_failure_and_all_original_full_logs_preserved=True,
  raw_code_HIA_and_local_effects_exact=True,all_original_numeric_values_preserved=True,privacy_full_recursive_scan=True,
  qualification=qualification,no_source_cold_native_or_Torch=True,no_new_machine_or_behavior_qualification=True,
  complete_file_raw_transport_roundtrip=True,controller=cp,request=qp,all_inputs=ap,phases=ph)
 reportp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=reportp,publish_files=pfp,transport=tp,lock=lp,files=report["files"],bytes=report["bytes"],local_replay=localpin),sort_keys=True),flush=True)
try:main()
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(status="FAIL_LOCAL_STATIC_PUBLICATION",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),completed_phases=phases,no_source_cold_native_Torch=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp),sort_keys=True),file=sys.stderr,flush=True);raise
