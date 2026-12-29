import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated flags")
request=sys.stdin.buffer.read(1048577);need(len(request)<=1048576,"bounded complete request");q=parse(request)
need(type(q)is dict and set(q)=={"schema","root","controls","output","files","binding","resource"}and q["schema"]=="r47.original32-source-v5-create-only.v1","closed original32 materialization")
need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912),"original finite materialization budget")
root=Path(q["root"]);controls=Path(q["controls"]);out=Path(q["output"])
need(str(root)=="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"and controls==root/"original32-source-v5-archive-reference-controls-v1"and out==root/"original32-source-v5-archive-reference-materialization-v1","exact new isolated roots")
need(root.is_dir()and all(not p.is_symlink()for p in(root,*root.parents))and not os.path.lexists(controls)and not os.path.lexists(out),"ordinary root and fresh isolated directories")
expected={
  "CALLER_HELPER_WHOLE_INVERSE.json": {
    "bytes": 33037,
    "sha256": "ae4a3935a1fd892dbaefde08a1462f3ccdf0741a440d1a9356ee5ae86c93628a"
  },
  "CALLER_UNBOUND_REQUEST.json": {
    "bytes": 662,
    "sha256": "aaf09237cfa1b7831aa2e88febeea3028b50b4d4073a6d0a0f16cee797da18df"
  },
  "EXECUTOR.source-v5.WHOLE_INVERSE.json": {
    "bytes": 67296,
    "sha256": "30a3829466bfbeacbbbfc15b4286fa7cf116bc969961bbbe4044f8f7b52246d4"
  },
  "EXECUTOR.source-v5.py": {
    "bytes": 31382,
    "sha256": "8bb91589d2f0534cfb3078551d10d55291944c4605a196f15ff101c8a9856d68"
  },
  "ORIGINAL_PLAN.json": {
    "bytes": 9232,
    "sha256": "996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"
  },
  "RUN_ORIGINAL32.py": {
    "bytes": 9678,
    "sha256": "d5d430f6c39ac6cd1df169855838697ddbcd6901180b5076dc39075626c616c9"
  },
  "UNBOUND_REQUEST.source-v5.WHOLE_INVERSE.json": {
    "bytes": 2531,
    "sha256": "c078cb2cd2d6373f4fe191e0a7f5fd8abadf731bcbb43dbe54bec21644ba89bf"
  },
  "UNBOUND_REQUEST.source-v5.json": {
    "bytes": 680,
    "sha256": "3e27c62f2f0f2f14173bdba30654e5b01f1595d72d8e0a86fd5b1996112be8a1"
  }
}
need(type(q["files"])is dict and set(q["files"])==set(expected),"all eight original32 files")
files={}
for n,r in q["files"].items():
 need(type(r)is dict and set(r)=={"bytes","sha256","utf8"}and type(r["utf8"])is str,"complete inline original32 file")
 b=r["utf8"].encode();need(pin(b)==ident(r)==expected[n],"whole fixed original32 file")
 if n.endswith(".py"):ast.parse(b)
 else:parse(b)
 files[n]=b
ex=files["EXECUTOR.source-v5.py"];run=files["RUN_ORIGINAL32.py"]
ir=inverse(parse(files["EXECUTOR.source-v5.WHOLE_INVERSE.json"]),ex)
cr=inverse(parse(files["CALLER_HELPER_WHOLE_INVERSE.json"]),run)
need(ir["edits"]==1 and ir["before"]==dict(bytes=31382,sha256="233a516526759ef07279c1e2ddf94bf203a3e64a66b644de693541faa4bba1e6"),"whole published v4 executor origin")
need(cr["edits"]==2 and cr["before"]==dict(bytes=7443,sha256="be74745476dd123f319970fcdbb66d04a52f8cadebd083bf7337433517d7aa3d"),"whole original v4 materializer helper origin")
old_materializer=whole(parse(files["CALLER_HELPER_WHOLE_INVERSE.json"])["before"])
controller_raw=sys.orig_argv[-1].encode()
need(old_materializer[:2131]==run[:2131]==controller_raw[:2131],"whole original helper prefix unchanged")
qr=metadata(parse(files["UNBOUND_REQUEST.source-v5.WHOLE_INVERSE.json"]),files["UNBOUND_REQUEST.source-v5.json"],"allowed_changes")
need(qr["fields"]==["binding"],"only binder identity in original request")
X=module("_original32_prepared_executor",ex);D=module("_original32_prepared_caller",run)
plan=parse(files["ORIGINAL_PLAN.json"]);executor_request=parse(files["UNBOUND_REQUEST.source-v5.json"]);caller_request=parse(files["CALLER_UNBOUND_REQUEST.json"])
need(X.PLAN==pin(files["ORIGINAL_PLAN.json"])==dict(bytes=9232,sha256="996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"),"unchanged whole original plan")
need(plan["control_count"]==32 and len(plan["controls"])==32 and [r["id"]for r in plan["controls"]]==list(range(1,33))and plan["positive_control_requires_genuine_full_SOURCE_and_existing_actual65"]is True and plan["complete_population_checks_not_sampling"]is True and plan["no_resource_limit_changes"]is True,"complete original32 population and scope")
need(executor_request["ready"]is False and executor_request["actual_request"]is None and executor_request["historical_source_receipt"]is None,"executor remains genuinely unbound")
need(caller_request["ready"]is False and caller_request["executor_request"]is None and caller_request["resource"]==D.BUDGET,"caller remains genuinely unbound")
need(D.EXECUTOR==dict(path=str(controls/"EXECUTOR.source-v5.py"),**pin(ex))and caller_request["driver"]==dict(path=str(controls/"RUN_ORIGINAL32.py"),**pin(run)),"exact installed caller and executor identity")
binding=dict(path=str(root/"PAGE_CURSOR_SOURCE_COLD_BINDING.ai-v5-archive-reference-v1.py"),**X.BINDING)
canonical_plan=dict(path=str(root/"PAGE_CURSOR_SOURCE_COLD_BINDING_NEGATIVE_PLAN.v1.json"),**X.PLAN)
need(q["binding"]==binding==executor_request["binding"]and executor_request["plan"]==canonical_plan,"exact existing v5 binder and canonical original plan")
D.stable_read(binding)
external_reads=[]
def denied(*args):external_reads.append(args);raise RuntimeError("unexpected external read")
try:X.execute(denied,executor_request)
except X.PreparationError as error:need(str(error)=="genuine SOURCE binding request is required before any control runs","exact original unbound executor precondition")
else:raise AssertionError("unbound executor unexpectedly returned")
try:D.validate_request(caller_request)
except ValueError as error:need(str(error)=="genuine bound original32 caller required before any read","exact new caller unbound precondition")
else:raise AssertionError("unbound caller unexpectedly returned")
need(not external_reads,"unbound refuses before any verifier read")
plan_path=Path(canonical_plan["path"]);plan_created=not os.path.lexists(plan_path)
if not plan_created:need(D.stable_read(canonical_plan)==files["ORIGINAL_PLAN.json"],"existing canonical plan exact bytes")
out.mkdir(mode=0o700);controls.mkdir(mode=0o700)
controller=put(out/"MATERIALIZE.py",controller_raw);inputs=put(out/"INPUTS.json",request)
if plan_created:put(plan_path,files["ORIGINAL_PLAN.json"])
written={n:put(controls/n,b)for n,b in files.items()}
need(sorted(p.name for p in controls.iterdir())==sorted(files),"complete closed controls directory")
for n,b in files.items():need(D.stable_read(written[n])==b,"all eight final whole reads")
D.stable_read(binding);D.stable_read(canonical_plan)
report=dict(schema="r47.original32-source-v5-create-only-result.v1",status="PASS_ORIGINAL32_CALLER_PREPARATION_ONLY",controller=controller,request=inputs,controls_root=str(controls),files=written,all8_final_reads_complete=True,closed_controls_inventory=sorted(files),AST_python_controls=2,complete_JSON_documents=6,executor_whole_inverse=ir,caller_helper_derivation=cr,executor_request_complete_relation=qr,original_plan=canonical_plan,canonical_plan_created=plan_created,existing_canonical_plan_reused_readonly=not plan_created,binding=binding,original32_ids=list(range(1,33)),unbound_entry_controls=2,unbound_verifier_read_calls=0,materialization_input_read_calls=D.READ_CALLS,helper_prefix_whole_bytes_unchanged=2131,actual_caller_resource=D.BUDGET,SOURCE_executed=False,original32_negative_controls_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,full3043_qualification=None,resource=q["resource"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
row=put(out/"REPORT.json",enc(report));signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=row,files=len(written)),sort_keys=True),flush=True)
