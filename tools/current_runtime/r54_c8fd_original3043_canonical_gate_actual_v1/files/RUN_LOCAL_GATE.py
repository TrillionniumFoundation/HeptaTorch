import ast,collections,copy,hashlib,json,os,pathlib,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
started=time.monotonic();cpu=time.process_time()
root=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def key(r):return r.get("path","git:"+r.get("git_blob_sha1",""))
def same(b,r):return pin(b)=={k:r[k]for k in("bytes","sha256")}
def put(name,b):
 p=root/name
 if p.exists():assert p.is_file()and not p.is_symlink()and p.read_bytes()==b
 else:
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(name=name,**pin(b),git_blob_sha1=git(b))
source=(root/"BIND_ACTUAL_PREFIX_GATE.py").read_bytes()
assert pin(source)==dict(bytes=29500,sha256="d9be4cf65367a76cae100a6b61f79e7e099790fc60a3a8b089cc31b4a5700d65")and git(source)=="80ddf8ea8df57befe0a40bdddc515f52b8ddd653"
guard_source=(root/"ORIGINAL_NO_EFFECTS.py").read_bytes()
assert pin(guard_source)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
ast.parse(source);compiled=compile(source,"<exact-prefix-gate-factory>","exec")
guard_ns={};exec(compile(guard_source,"<original-no-effects>","exec"),guard_ns)
guard=guard_ns["NoEffects"]()
catalog=json.loads((root/"INPUT_CATALOG.json").read_bytes())
assert catalog["all44_complete_inputs"]is True and len(catalog["inputs"])==44
originals={};identities={}
for r in catalog["inputs"]:
 d=r["descriptor"];b=(root/r["local_relative_path"]).read_bytes();k=key(d)
 assert same(b,d)and git(b)==r["git_blob_sha1"]and k not in originals
 originals[k]=b;identities[k]=d
q_raw=(root/"BIND_REQUEST.ready.json").read_bytes();q=json.loads(q_raw)
q_unbound=json.loads((root/"BIND_REQUEST.unbound.json").read_bytes())
tests=[];read_trace=[];payload=None;ns={}
with guard:
 exec(compiled,ns)
 assert ns["enc"](ns["FIXED"])==(root/"FIXED.json").read_bytes()
 F=ns["FIXED"]
 def refuse_early(label,mutate):
  bad=copy.deepcopy(q);mutate(bad);calls=[]
  def fail_read(row):calls.append(row);raise AssertionError("unbound input read")
  try:ns["derive"](fail_read,bad)
  except ns["GateError"]as e:message=str(e)
  else:raise AssertionError(label+" accepted")
  assert not calls
  tests.append(dict(name=label,refused=True,reads=0,message=message))
 refuse_early("unbound",lambda x:x.update(ready=False))
 refuse_early("missing_report",lambda x:x.update(report=None))
 refuse_early("missing_terminal",lambda x:x.update(terminal=None))
 refuse_early("old_failed_actual",lambda x:x.update(actual=F["old_failure"]["failure_actual"]))
 refuse_early("old_failed_report",lambda x:x.update(report=F["old_failure"]["failure_report"]))
 refuse_early("wrong_terminal_identity",lambda x:x["terminal"]["status"].update(sha256="0"*64))
 actual=ns["parse"](originals[key(F["actual"])])
 outer={n:ns["parse"](originals[key(r)])for n,r in F["outer"].items()}
 actual_outer=ns["outer_check"](outer["start"],outer["status"],outer["streams"],outer["launch"],actual,F["actual"])
 for label,mutate in(
  ("non_durable",lambda x:x["status"].update(output_durable=False)),
  ("missing_EOF",lambda x:x["streams"]["stdout"].update(eof=False)),
  ("different_job",lambda x:x["status"].update(job_id="wrong"))):
  bad=copy.deepcopy(outer);mutate(bad)
  try:ns["outer_check"](bad["start"],bad["status"],bad["streams"],bad["launch"],actual,F["actual"])
  except ns["GateError"]as e:message=str(e)
  else:raise AssertionError(label+" accepted")
  tests.append(dict(name=label,refused=True,message=message))
 def read(row):
  k=key(row);assert k in originals and row==identities[k]
  read_trace.append(copy.deepcopy(row));return originals[k]
 payload=ns["derive"](read,q)
 assert len(read_trace)==88 and collections.Counter(key(r)for r in read_trace)=={k:2 for k in originals}
 assert payload["proof"]["complete_input_rows"]==read_trace[:44]and payload["proof"]["ordered_reads"]==read_trace
 for label,late in(("truncated_complete_report",False),("changed_second_read",True)):
  counts=collections.Counter()
  def changed_read(row):
   k=key(row);assert row==identities[k];counts[k]+=1;b=originals[k]
   if late and counts[k]>1:return b+b" "
   if not late and k==key(F["report"]):return b[:-1]
   return b
  try:ns["derive"](changed_read,q)
  except ns["GateError"]as e:message=str(e)
  else:raise AssertionError(label+" accepted")
  if late:assert sum(counts.values())==45
  tests.append(dict(name=label,refused=True,reads=sum(counts.values()),message=message))
 assert not guard.events
assert not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue()
files={r["name"]:r["whole_utf8"].encode()for r in payload["files"]}
assert len(files)==3
for r in payload["files"]:assert same(files[r["name"]],r)and git(files[r["name"]])==r["git_blob_sha1"]
gate_raw=files["OPERATOR_FRESH_PREFIX_GATE.ready.json"];gate=json.loads(gate_raw)
inverse=json.loads(files["COMPLETE_OPERATOR_GATE_FORWARD_INVERSE.json"])
proof=json.loads(files["OPERATOR_GATE_VERIFICATION_PROOF.json"])
old_raw=originals[key(ns["FIXED"]["metadata"]["OPERATOR_FRESH_PREFIX_GATE.json"])]
assert inverse["before"]["whole_utf8"].encode()==old_raw and same(old_raw,inverse["before"])
assert inverse["after"]["whole_utf8"].encode()==gate_raw and same(gate_raw,inverse["after"])
assert set(inverse["fields"])=={"ready","status","actual_report","proof_report","proof_handoff","verified_prefix"}
restored=copy.deepcopy(gate);old=json.loads(old_raw)
for k in inverse["fields"]:
 if k in old:restored[k]=copy.deepcopy(old[k])
 else:del restored[k]
assert enc(restored)==old_raw and old["ready"]is False and gate["ready"]is True
assert proof["full3043_numerical_qualification"]is None and proof["native_executed"]is False
assert proof["verification"]["prefix_watched_input_count"]==2456 and proof["verification"]["watched_files_physically_reread_by_gate"]is False
assert proof["verification"]["all3043_ordered_ids_verified"]is True
assert proof["verification"]["all13_original_definitions_verified"]is True
assert proof["verification"]["whole_numerical_owner_tail"]==ns["FIXED"]["tail"]
for name in("prepare","execute"):
 args=proof["verification"]["operator_execution_args"][name]["execution_args"]
 original_args=originals[key(ns["FIXED"]["metadata"]["OPERATOR_"+name.upper()+"_EXECUTION_ARGS.json"])]
 assert enc(args)==original_args
output_rows=[put(n,b)for n,b in files.items()]
result=dict(schema="r54.c8fd.original3043.canonical-prefix-gate.local-actual-execution.v1",status="PASS_COMPLETE_ACTUAL_FRESH_PREFIX_GATE_ONLY",factory=dict(**pin(source),git_blob_sha1=git(source)),request=dict(**pin(q_raw),git_blob_sha1=git(q_raw)),input_catalog=pin((root/"INPUT_CATALOG.json").read_bytes()),original_NoEffects=dict(**pin(guard_source),git_blob_sha1=git(guard_source)),resources=dict(cpu_seconds=15,alarm_seconds=30,address_space_limit_bytes=268435456,scope="local pure factory and its negative checks only"),complete_inputs=44,complete_input_bytes=sum(len(b)for b in originals.values()),ordered_reads=88,all_inputs_whole_read_twice=True,refusal_checks=tests,refusals=len(tests),actual_outer_verified=actual_outer,whole_ready_gate_inverse_independently_replayed=True,unchanged_operator_execution_projections_independently_replayed=True,NoEffects_events=guard.events,NoEffects_stdout_bytes=0,NoEffects_stderr_bytes=0,outputs=output_rows,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_processes_started=0,H_files_written=0,main_ref_modified=False,native_executed=False,full3043_numerical_qualification=None)
report=put("LOCAL_GATE_CHECK_REPORT.json",enc(result));signal.alarm(0)
print(json.dumps(dict(status=result["status"],inputs=44,ordered_reads=88,refusals=len(tests),output_files=len(output_rows),report=report),sort_keys=True))
