"""Independent whole metadata replay; never invoke RUN_PREFIX main or native worker."""
import ast,copy,hashlib,io,json,os,resource,signal,sys,textwrap,time
from pathlib import Path
D=Path(__file__).parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
start=time.monotonic();cpu=time.process_time()
ir=(D/"SOURCE_INPUTS.v3.json").read_bytes();mr=(D/"METADATA.v2.json").read_bytes()
need(pin(ir)=={"bytes":413779,"sha256":"e3415c1867444183f661d0781a64f68565bc463dff5d2c344ded37a2b190c00e"},"entire source bundle")
need(pin(mr)=={"bytes":91730,"sha256":"059d4686a6229d29031e5b5bbe37ac8e41bc835b9d9b74de578dedb1ab939c30"},"entire metadata bundle")
I=json.loads(ir);S={}
for n,r in I["sources"].items():
 b=r["whole_utf8"].encode();need(pin(b)=={k:r[k]for k in("bytes","sha256")}and git(b)==r["sha"],"entire source "+n);S[n]=b
F={n:b.encode()for n,b in json.loads(mr)["files"].items()}
def obj(n):return json.loads(F[n])
old=json.loads(S["old_prefix_launch"]);new=obj("PREFIX_LAUNCH.json");old_d=json.loads(S["old_declaration"]);d=obj("EXECUTION_DECLARATION.json");old_t=json.loads(S["old_prefix_projection"]);t=obj("PREFIX_EXECUTION_ARGS.json")
inverses=[]
for n,b in F.items():
 if "INVERSE"not in n:continue
 v=json.loads(b);a=v["before"]["whole_utf8"].encode();z=v["after"]["whole_utf8"].encode()
 need(pin(a)=={k:v["before"][k]for k in("bytes","sha256")}and pin(z)=={k:v["after"][k]for k in("bytes","sha256")},"whole inverse endpoints")
 aa,zz=json.loads(a),json.loads(z);fields=v["fields"];need(sorted(k for k in set(aa)|set(zz)if aa.get(k)!=zz.get(k)or(k in aa)!=(k in zz))==fields,"closed field inverse")
 x=copy.deepcopy(aa)
 for k in fields:x[k]=copy.deepcopy(zz[k])
 need(enc(x)==z,"entire forward")
 for k in fields:x[k]=copy.deepcopy(aa[k])
 need(enc(x)==a,"entire reverse");inverses.append(dict(name=n,fields=fields,before=pin(a),after=pin(z)))
need(len(inverses)==6,"six complete metadata inverses")
prior=json.loads(S["old_prefix_launch_inverse"]);need(prior["whole_after_utf8"].encode()==S["old_prefix_launch"],"cumulative previous prefix inverse")
a,z=json.loads(prior["whole_before_utf8"]),json.loads(prior["whole_after_utf8"])
for row in prior["field_changes"]:need(a[row["key"]]==row["before"]and z[row["key"]]==row["after"],"prior field values");a[row["key"]]=copy.deepcopy(row["after"])
need(enc(a)==S["old_prefix_launch"],"original cumulative whole forward")
for row in reversed(prior["field_changes"]):a[row["key"]]=copy.deepcopy(row["before"])
need(enc(a)==prior["whole_before_utf8"].encode(),"original cumulative whole reverse")
need({k:v for k,v in new.items()if k not in("output","prefix_output")}=={k:v for k,v in old.items()if k not in("output","prefix_output")},"prefix all other fields unchanged")
need(new["timeout_seconds"]==600 and new["address_space_limit_bytes"]==4294967296 and new["cgroup_limit_claimed"]is False,"original prefix limits")
need(new["output"]==I["actual_root"]and new["prefix_output"]==I["proof_root"]and new["output"]!=old["output"]and new["prefix_output"]!=old["prefix_output"],"fresh requested paths")
need(t["timeout_seconds"]==625 and t["memory_max_bytes"]==4294967296 and t["nice"]==0 and "cpu_quota_percent"not in t,"original outer limits")
need(t["args"]==d["prefix_command"][1:]and t["executable"]==d["prefix_command"][0]and t["idempotency_key"]!=old_t["idempotency_key"],"exact fresh command projection")
q=json.loads(S["current_request"]);need(q["new_execution_contract"]["selected_population"]==q["new_execution_contract"]["reference_population"]==3043,"complete population")
need(d["original_native_resources"]==old_d["original_native_resources"]and d["operator_prepare_command"]==old_d["operator_prepare_command"]and d["operator_execute_command"]==old_d["operator_execute_command"],"native resources and commands unchanged")
failure=obj("FAILURE_AND_RECOVERY_BINDING.json");fr=json.loads(S["failure_report"]);fa=json.loads(S["failure_actual"]);fh=json.loads(S["failure_handoff"])
need(fr["status"]==fh["status"]=="FAIL_COMPLETE_ORIGINAL3043_PREFIX_ONLY"and fr["error"]["type"]=="FileNotFoundError"and I["required_restored_original"]["path"]in fr["error"]["text"],"whole original failure")
need(fa["exit_code"]==1 and not fa["timed_out"]and fa["output_complete"],"whole failed actual")
need(failure["recovery"]["whole_utf8"].encode()==S["recovery_report"],"lossless original recovery report")
rr=json.loads(S["recovery_report"])
need(rr["status"]=="PASS_EXACT_ORIGINAL_REFERENCE_FILE_RESTORED_ONLY"and all(rr["target"][k]==I["required_restored_original"][k]for k in("path","bytes","sha256")),"actual restored exact original")
need(rr["original_oracle_recomputed"]is False and rr["original_prefix_conditions_changed"]is False and rr["new_native_execution"]is False,"recovery no qualification substitution")
gr=(D.parent/"baseline/ORIGINAL_NO_EFFECTS.py").read_bytes();need(pin(gr)=={"bytes":2346,"sha256":"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"},"original NoEffects")
G={};exec(compile(gr,"ORIGINAL_NO_EFFECTS.py","exec"),G)
for n in("run_prefix","check_prefix","worker","operator"):ast.parse(S[n]);compile(S[n],n,"exec")
run=S["run_prefix"].decode();tree=ast.parse(run)
nodes=[next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(k,ast.Name)and k.id==name for k in n.targets))for name in("command","request")]
construct="\n".join(ast.get_source_segment(run,n)for n in nodes);guard=G["NoEffects"]()
with guard:
 for launch,expected in((old,S["failure_request"]),(new,F["EXPECTED_PREFIX_PROCESS_REQUEST.json"])):
  ns={"q":launch};exec(compile(construct,"RUN_PREFIX.py:original_metadata","exec"),ns);need(enc(ns["request"])==expected,"whole original request constructor")
need(not guard.events,"zero constructor effects")
check=S["check_prefix"].decode();start_at=check.index(' q=json.loads(raw);text=read(q["worker"]);boundary=');end_at=check.index(' ns={"__name__":"_complete_original3043_prefix_only"',start_at)
block=check[start_at:end_at];dedented=textwrap.dedent(block)
need(ast.dump(ast.Module(body=ast.parse("if True:\n"+block).body[0].body,type_ignores=[]),include_attributes=False)==ast.dump(ast.parse(dedented),include_attributes=False),"source-owned projection block identical AST")
outputs={};trace=[];memory={q["worker"]["path"]:S["worker"],q["current_request_projection"]["path"]:S["current_request_projection"]}
def read(row):
 b=memory[row["path"]];need(pin(b)=={k:row[k]for k in("bytes","sha256")},"complete exact metadata input");trace.append(row);return b
def put(path,b):
 if not isinstance(b,bytes):b=enc(b)
 need(str(path).startswith(I["proof_root"]+"/")and str(path)not in outputs,"fresh predicted output");outputs[str(path)]=b
 return dict(path=str(path),**pin(b))
ns=dict(ast=ast,copy=copy,json=json,Path=Path,raw=S["current_request"],request_path=Path(old["request"]["path"]),out=Path(I["proof_root"]),read=read,put=put,pin=pin,enc=enc)
guard2=G["NoEffects"]()
with guard2:exec(compile(dedented,"CHECK_COMPLETE_PREFIX.py:original_metadata","exec"),ns)
need(not guard2.events and len(outputs)==5,"five full predictions and zero effects")
worker=S["worker"];boundary=b"batch_size=128;expected_native_sessions="
need(worker.count(boundary)==1 and ns["prefix"]==worker[:worker.index(boundary)],"full unchanged original prefix")
need(set(ns["changed"])=={"output","current_request_projection"}and ns["cq"]["output"]==I["proof_root"]+"/prefix","same original prefix request projection")
predictions=[dict(path=p,**pin(b),git_blob_sha1=git(b))for p,b in sorted(outputs.items())]
need(d["prerequisites"][:len(old_d["prerequisites"])]==old_d["prerequisites"],"all original prerequisites preserved")
gate=obj("OPERATOR_FRESH_PREFIX_GATE.json")
need(gate["ready"]is False and all(gate[k]is None for k in("actual_report","proof_report","proof_handoff")),"actual fresh prefix qualification pending")
need(gate["required_paths"]["actual"]==I["actual_root"]+"/ACTUAL.json"and gate["required_paths"]["report"]==I["proof_root"]+"/REPORT.json","operator gate uses exact fresh retry")
for name,field,old_name in(("OPERATOR_PREPARE","operator_prepare_command","operator_prepare_projection"),("OPERATOR_EXECUTE","operator_execute_command","operator_execute_projection")):
 tool=obj(name+"_EXECUTION_ARGS.json");prior_tool=json.loads(S[old_name])
 need(tool["args"]==d[field][1:]and tool["executable"]==d[field][0]and tool["idempotency_key"]!=prior_tool["idempotency_key"],"exact new operator projection")
 need({k:v for k,v in tool.items()if k!="idempotency_key"}=={k:v for k,v in prior_tool.items()if k!="idempotency_key"},"all original operator argv and resources unchanged")
need(json.loads(S["native_launch"])["stdin"].encode()==S["current_request"],"whole original native launch/stdin unchanged")
unchanged=dict(schema="r54.c8fd.original3043.prefix-retry.no-source-edits.v1",controls=[dict(name=n,before=pin(S[n]),after=pin(S[n]),whole_before_and_after_utf8=S[n].decode(),edits=[])for n in("run_prefix","check_prefix","worker","operator")])
proof=dict(schema="r54.c8fd.original3043.canonical-prefix-retry.local-proof.v1",status="PASS_COMPLETE_METADATA_INVERSES_AND_ORIGINAL_CONSTRUCTORS_ONLY",source_count=len(S),source_bytes=sum(map(len,S.values())),source_rows=[dict(name=n,**pin(b),git_blob_sha1=git(b))for n,b in sorted(S.items())],metadata_rows=[dict(name=n,**pin(b),git_blob_sha1=git(b))for n,b in sorted(F.items())],complete_metadata_inverses=inverses,cumulative_previous_inverse=True,all_four_control_sources_unchanged=True,original_failed_request_fully_reconstructed=True,whole_recovery_report_read_losslessly=True,predictions=predictions,pure_constructor_inputs=trace,noeffects_events=guard.events+guard2.events,original_control_main_executed=False,original_worker_prefix_executed=False,source_owned_projection_helpers_executed=True,prefix_timeout_seconds=600,prefix_address_space_max_bytes=4294967296,outer_timeout_seconds=625,outer_memory_max_bytes=4294967296,native_timeout_seconds=1200,native_memory_max_bytes=4294967296,population=3043,batches=24,batch_size=128,last_batch=99,native_children_per_client=48,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_processes_started=0,H_files_written=0,numerical_qualification=None)
out=D/"checked";need(not out.exists(),"create-only local check artifacts");out.mkdir()
local={}
for p,b in outputs.items():local["expected-prefix-proof/"+Path(p).name]=b
local["ORIGINAL_FOUR_CONTROLS_NO_EDIT_INVERSES.json"]=enc(unchanged);local["LOCAL_RETRY_METADATA_PROOF.json"]=enc(proof)
local["EXPECTED_PREFIX_OUTPUTS.json"]=enc(dict(schema="r54.c8fd.original3043.canonical-prefix-retry.predicted-prefix-metadata.v1",status="PREDICTED_ONLY",expected_outputs=predictions,original_metadata_block=block,worker_prefix_executed=False))
rows=[]
for n,b in local.items():
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete local evidence");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete local readback");rows.append(dict(name=n,**pin(b),git_blob_sha1=git(b),local_path=str(p)))
with (out/"ARTIFACTS.json").open("xb")as f:f.write(enc(rows))
need((D/"SOURCE_INPUTS.v3.json").read_bytes()==ir and(D/"METADATA.v2.json").read_bytes()==mr,"all original local inputs unchanged")
signal.alarm(0)
print(json.dumps(dict(status=proof["status"],sources=len(S),metadata=len(F),predicted=5,inverses=6,zero_effects=True,elapsed_seconds=proof["elapsed_seconds"],cpu_seconds=proof["cpu_seconds"],max_rss_kib=proof["max_rss_kib"],artifact_count=len(rows)),sort_keys=True))
