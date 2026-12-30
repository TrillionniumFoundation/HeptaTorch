import ast,copy,hashlib,io,json,os,pathlib,resource,signal,stat,sys,types
P=pathlib.Path("/tmp/heptatorch_sgd_agent_client_factory_v1")
def rd(n):return(P/n).read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def en(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
R={"__name__":"_ready_review","__file__":"RUN_CLIENT_FACTORY.py"};exec(compile(rd("candidate_v2/RUN_CLIENT_FACTORY.py"),R["__file__"],"exec"),R)
source=rd("MATERIALIZE_READY.v3.py");ast.parse(source);compile(source,"MATERIALIZE_READY.py","exec")
raw=rd("READY_BUNDLE.json");q=json.loads(raw);files={pathlib.Path(r["path"]).name:r["whole_utf8"].encode()for r in q["files"]}
old={pathlib.Path(r["path"]).name:r["whole_utf8"].encode()for r in json.loads(rd("assembled/PREPARED_CONTROLS_BUNDLE.json"))["files"]}
caller=json.loads(files["CALLER_REQUEST.ready.json"]);budget=R["validate_request"](caller)
need(budget==dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),"actual ready request exact profile")
factory=R["ready_relation"](old["FACTORY_REQUEST.unbound.json"],files["FACTORY_REQUEST.ready.json"],files["FACTORY_REQUEST_READY_WHOLE_INVERSE.json"])
inverses=[]
for name,pref in (("factory","FACTORY_REQUEST"),("caller","CALLER_REQUEST"),("launch","LAUNCH")):
 proof=json.loads(files[pref+"_READY_WHOLE_INVERSE.json"]);candidate=files[pref+".ready.json"]
 need(R["whole"](proof["before"])==old[pref+".unbound.json"],"complete original metadata")
 inverses.append(dict(name=name,result=R["metadata"](proof,candidate,"fields")))
proof=json.loads(rd("READY_MATERIALIZER_WHOLE_INVERSE.v3.json"));source_inverse=R["inverse"](proof,source)
need(R["whole"](proof["before"])==rd("baseline/ORIGINAL_INSTALL.py")and source_inverse["edits"]==4,"entire original materializer inverse")
def spans(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
a,b,c=spans(rd("baseline/ORIGINAL_INSTALL.py")),spans(source),spans(rd("baseline/RUN_GENUINE_COLLECTOR.py"))
need(all(a[n]==b[n]for n in("need","pin","unique","parse","ordinary","fsync_dir","put")),"seven entire original installation helpers")
need(all(c[n]==b[n]for n in("stable_read","tracked_read","enc","ident")),"four entire original read/encoding helpers")
proj=json.loads(rd("EXECUTION_ARGS_WHOLE_INVERSE.v2.json"));before,after=R["whole"](proj["before"]),R["whole"](proj["after"]);full,args=json.loads(before),json.loads(after)
need(before==files["LAUNCH.ready.json"]and after==rd("FACTORY_EXECUTION_ARGS.v2.json")and en({k:full[k]for k in proj["retained_fields"]})==after,"whole tool forward")
back=copy.deepcopy(args)
for k in proj["excluded_metadata_fields"]:back[k]=full[k]
need(en(back)==before and "cpu_quota_percent"not in args and full["cpu_quota_percent"]is None,"whole tool inverse and schema-safe null omission")
need(args["stdin"].encode()==files["CALLER_REQUEST.ready.json"]and args["timeout_seconds"]==1210 and args["memory_max_bytes"]==2147483648,"exact actual execution arguments")
active=False;events=[]
def audit(event,values):
 if active and (event=="open"or event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn","os.fork","socket."))or event in("os.mkdir","os.remove","os.rename","os.chmod")):
  events.append(event);raise RuntimeError("local pre-I/O boundary")
sys.addaudithook(audit)
saved=(sys.stdin,resource.setrlimit,signal.alarm);limits=[];alarms=[]
try:
 resource.setrlimit=lambda k,v:limits.append([int(k),list(v)])
 signal.alarm=lambda n:alarms.append(n)
 sys.stdin=io.TextIOWrapper(io.BytesIO(raw))
 marker=b'root=ordinary(FIXED["root"]);numeric=';need(source.count(marker)==1,"one pre-H boundary")
 prefix=source[:source.index(marker)];I={"__name__":"_local_ready_prefix","__file__":"MATERIALIZE_READY.py"};active=True
 try:exec(compile(prefix,I["__file__"],"exec"),I)
 finally:active=False
 need(len(I["files"])==7 and not events and limits==[[int(resource.RLIMIT_CPU),[15,15]],[int(resource.RLIMIT_AS),[268435456,268435456]]]and alarms==[30],"full seven-file parse plus intercepted original limits")
finally:
 active=False;sys.stdin,resource.setrlimit,signal.alarm=saved
actual_raw=rd("assembled/ACTUAL_ORIGINAL32_REPORT.json");actual=json.loads(actual_raw)
need(pin(actual_raw)==dict(bytes=902295,sha256="800d2865d8d766672020a51926d03ec6e92d7ad5c9a16b857406ffb91aae2468")and actual["controls_executed"]==actual["controls_passed"]==32,"actual complete original32 report")
need(actual["complete_result"]["decoded"]==dict(bytes=42306867,sha256="2a4c1dbd76692f72bb5b8a0c6b9f9193fa6ff3cf6b8ae70e56cf3aed55e7953b"),"recorded aggregate decoded descriptor")
out=dict(schema="r54.c8fd.client-factory-ready-local-verification.v1",status="PASS_REAL_READY_METADATA_AND_COMPLETE_INVERSES_PREFIX_ONLY",source=pin(source),bundle=pin(raw),source_whole_inverse=source_inverse,three_metadata_inverses=inverses,
 actual_report=pin(actual_raw),original32_recorded_complete_result=actual["complete_result"],aggregate_bytes_read_or_decoded=False,ready_caller_validation=True,resource=budget,
 tool_projection_whole_forward_reverse=True,optional_null_cpu_quota_omitted=True,tool_arguments=pin(after),existing_fixed_inputs=len(I["FIXED"]["required_existing_rows"]),
 local_prefix=dict(bytes=len(prefix),sha256=hashlib.sha256(prefix).hexdigest(),files=7,intercepted_limits=limits,intercepted_alarms=alarms,events=events,limits_applied=False),
 original_installer_helpers=7,original_read_encoding_helpers=4,H_process_started=False,H_files_written=False,complete_factory_executed=False,wrapper_executed=False,PREPARE_executed=False,full3043_qualification=None,full_PyTorch_qualification=None)
print(en(out).decode(),end="")
