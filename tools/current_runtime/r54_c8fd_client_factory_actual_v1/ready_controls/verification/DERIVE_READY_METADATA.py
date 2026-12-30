"""Local pure metadata derivation after complete real original32 report readback."""
import ast,hashlib,json,pathlib,sys,types
ROOT=pathlib.Path("/tmp/heptatorch_sgd_agent_client_factory_v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
bundle_raw=(ROOT/"assembled/PREPARED_CONTROLS_BUNDLE.json").read_bytes()
need(pin(bundle_raw)==dict(bytes=315862,sha256="fefb2d7218cacb22459e5b715956f53c00e965bea90fe0ebb25cbf0ceefd1e0a"),"whole original frozen controls bundle")
bundle=json.loads(bundle_raw);raws={r["path"]:r["whole_utf8"].encode()for r in bundle["files"]}
C=bundle["runner_controls"];binder=raws[C+"/BIND_READY_REQUESTS.py"];guard_raw=raws[C+"/ORIGINAL_NO_EFFECTS.py"]
need(pin(binder)==dict(bytes=8560,sha256="c31546131865f7890cd0a6049519d241d105c035f78dc8eed1261c6d4d898f21"),"exact pure ready binder")
need(pin(guard_raw)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"),"whole original guard")
report_row=json.loads(sys.argv[2]);report=(pathlib.Path(sys.argv[1])).read_bytes()
need(pin(report)=={k:report_row[k]for k in("bytes","sha256")},"complete actual902295 report bytes")
raws[report_row["path"]]=report
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);exec(compile(b,name,"exec"),m.__dict__);return m
D=module("_local_exact_ready_metadata_binder",binder);G=module("_original_ready_guard",guard_raw)
q=dict(schema="r54.c8fd.client-factory.bind-ready-inputs.v1",ready=True,original32_report=report_row,resource_profile="original32_full_result")
calls=[]
def read(row):
 raw=raws[row["path"]];need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"entire pinned in-memory metadata");calls.append(dict(row));return raw
guard=G.NoEffects()
with guard:result=D.derive(read,q)
need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()==""and not guard.active,"pure derive no writes processes or unbound output")
need(len(result["files"])==7 and len(calls)==8,"seven complete payloads and full double read of four metadata inputs")
for row in result["files"]:need(pin(row["whole_utf8"].encode())=={k:row[k]for k in("bytes","sha256")},"whole resulting metadata bytes")
execution=dict(schema="r54.c8fd.client-factory-ready-metadata-local-execution.v1",status="PASS_REAL_ALL32_REPORT_BOUND_METADATA_ONLY",original_report=report_row,report_full_bytes_checked=True,
 binder=pin(binder),original_guard=pin(guard_raw),complete_read_calls=calls,read_call_count=len(calls),guard_events=guard.events,resource_profile=q["resource_profile"],
 source_factory_executed=False,wrapper_executed=False,root_PREPARE_executed=False,H_process_started=False,H_files_written=False,full3043_qualification=None,full_PyTorch_qualification=None)
out=dict(execution=execution,result=result)
print(enc(out).decode(),end="")
