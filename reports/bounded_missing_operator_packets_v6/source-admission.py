import ast,base64,hashlib,json,os,stat,sys,types
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def literal(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
 need(len(nodes)==1,"one complete exact source assignment");return ast.literal_eval(nodes[0].value)
def packet(raw):
 body=base64.b64decode(literal(raw,"PAYLOAD"),validate=True)
 need(hashlib.sha256(body).hexdigest()==literal(raw,"PAYLOAD_SHA"),"complete wrapper packet")
 return body,json.loads(body)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated source admission")
proof=json.loads(sys.stdin.read());output=Path("/data/heptatorch-root26f138-r43-missing-source-admission-v1")
output.mkdir(parents=True,exist_ok=False)
attempts=dict(process=0,Torch=0,network=0)
def audit(event,args):
 if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
  attempts["process"]+=1;raise RuntimeError("pure publication-source admission forbids children")
 if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
  attempts["Torch"]+=1;raise RuntimeError("pure publication-source admission forbids Torch")
 if event=="socket.connect":
  attempts["network"]+=1;raise RuntimeError("pure publication-source admission forbids network")
sys.addaudithook(audit)
old_path=Path("/data/heptatorch-root26f138-r42-missing-packets-v5.py")
new_path=Path("/data/heptatorch-root26f138-r43-missing-packets-v6.py")
old,new=old_path.read_bytes(),new_path.read_bytes()
need(pin(old)==proof["original"] and pin(new)==proof["derived"],"whole original and successor wrapper")
for raw,path in ((old,old_path),(new,new_path)):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
old_raw,old_files=packet(old);new_raw,files=packet(new)
need(pin(old_raw)==proof["old_payload"] and pin(new_raw)==proof["new_payload"],"complete original/new payloads")
need(list(old_files)==proof["original_payload_keys"] and list(files)==proof["payload_keys"],"whole exact ordered member sets")
recovered=dict(files)
for name in proof["added_payload_keys"]:del recovered[name]
plan_source=recovered["prepared-plan.json"]
for change in reversed(proof["plan_counted_replacements"]):
 need(plan_source.count(change["after"])==change["count"]==1,"one exact budget inverse")
 plan_source=plan_source.replace(change["after"],change["before"])
recovered["prepared-plan.json"]=plan_source
need(recovered==old_files and json.dumps(recovered,ensure_ascii=False,separators=(",",":")).encode()==old_raw,
 "all original payload bytes preserved except exactly one explicit batch-limit field")
text=new.decode()
for change in reversed(proof["wrapper_counted_replacements"]):
 need(text.count(change["after"])==change["count"]==1,"whole exact wrapper inverse replacement")
 text=text.replace(change["after"],change["before"])
text=text.replace("PAYLOAD='"+literal(new,"PAYLOAD")+"'","PAYLOAD='"+literal(old,"PAYLOAD")+"'",1)
text=text.replace("PAYLOAD_SHA='"+literal(new,"PAYLOAD_SHA")+"'","PAYLOAD_SHA='"+literal(old,"PAYLOAD_SHA")+"'",1)
need(text.encode()==old,"every original503928 wrapper byte recovered")
for name in ("git-publisher.py","git-process.py"):
 need(files[name]==old_files[name],"entire original publisher and supervisor untouched")
 compile(files[name],name,"exec",dont_inherit=True,optimize=0)
plan=json.loads(files["prepared-plan.json"]);oldplan=json.loads(old_files["prepared-plan.json"])
expected=dict(oldplan);expected["max_batch_input_bytes"]=524288
need(plan==expected and len(plan["files"])==326,"the only plan change is4194304 to524288")
need(not Path(proof["new_work"]).exists(),"new publisher has not been launched")
namespace=dict(__name__="exact_r43_prefix_source_admission",__file__=str(new_path))
exec(compile(new,str(new_path),"exec",dont_inherit=True,optimize=0),namespace)
main=next(n for n in ast.parse(new).body if isinstance(n,ast.FunctionDef) and n.name=="main")
cuts=[i for i,n in enumerate(main.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
 and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name)
 and n.value.func.value.id=="WORK" and n.value.func.attr=="mkdir"]
need(len(cuts)==1,"one exact publication-creation boundary")
prefix=main.body[:cuts[0]]
fn=ast.FunctionDef(name="admit_original_prefix_only",args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),
 body=prefix+[ast.Return(value=ast.Name(id="files",ctx=ast.Load()))],decorator_list=[],returns=None,type_comment=None,type_params=[])
module=ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[]))
exec(compile(module,str(new_path),"exec",dont_inherit=True,optimize=0),namespace)
need(namespace["admit_original_prefix_only"]()==files,"all actual untouched runtime preconditions execute before any publication")
publisher=types.ModuleType("exact_unchanged_missing_only_publisher")
publisher.__file__=str(output/"never-published-git-publisher.py")
exec(compile(files["git-publisher.py"],publisher.__file__,"exec",dont_inherit=True,optimize=0),publisher.__dict__)
complete=[]
for row in plan["files"]:
 path=Path(row["local_path"]);need(Path("/data") in path.parents,"one exact original local prepared file")
 value=publisher.file_pin(path)
 need(value=={k:row[k] for k in ("bytes","sha256","blob")},"all original complete file bytes and Git identities")
 complete.append(dict(path=row["path"],local_path=str(path),original_mode=stat.S_IMODE(path.stat().st_mode),**value))
need(len(complete)==326 and sum(r["bytes"] for r in complete)==100414219,"entire original100414219 byte packet")
journal=json.loads(files["r42-complete-failed-journal.json"]);streams=[]
for i,command in enumerate(journal["commands"]):
 directory=Path(proof["old_work"])/"actual-publication/commands"/f"{i:05d}"
 receipt_raw=(directory/"runner.json").read_bytes()
 need(json.loads(receipt_raw)==command["receipt"],"every complete original actual Git process receipt")
 row=dict(index=i,receipt=pin(receipt_raw))
 for stream in ("stdout","stderr"):
  raw=(directory/("runner."+stream)).read_bytes()
  need({k:pin(raw)[k] for k in ("bytes","sha256")}==command[stream]
    and len(raw)==command["receipt"][stream+"_bytes"]
    and hashlib.sha256(raw).hexdigest()==command["receipt"][stream+"_sha256"]
    and command["receipt"][stream+"_EOF"] is True,"all original Git command streams complete")
  row[stream]=pin(raw)
 streams.append(row)
batches=[];group=[];size=0
for row in plan["files"]:
 if group and (size+row["bytes"]>524288 or len(group)>=64):batches.append(group);group=[];size=0
 group.append(row);size+=row["bytes"]
if group:batches.append(group)
layout=[dict(files=len(group),bytes=sum(r["bytes"] for r in group),paths=[r["path"] for r in group]) for group in batches]
need(all(r["bytes"]<=524288 or r["files"]==1 for r in layout),"whole indivisible files use the unchanged original batching rule")
result=dict(schema="heptatorch.r43.complete-source-and-fixed-packet-admission.v1",
 status="PASS_COMPLETE_SOURCE_INVERSES_PRIOR_FAILURE_AND_ALL326_ORIGINALS",
 actual_pid=os.getpid(),actual_argv=list(sys.orig_argv),
 original_wrapper=pin(old),derived_wrapper=pin(new),entire_publisher_unchanged=pin(files["git-publisher.py"].encode()),
 whole_original_wrapper_inverse=True,all326_original_paths_and_bytes_unchanged=True,
 prepared_files=complete,complete_prepared_bytes=100414219,original_plan=pin(old_files["prepared-plan.json"].encode()),
 new_plan=pin(files["prepared-plan.json"].encode()),actual_precreation_source_prefix_ast_sha256=hashlib.sha256(ast.dump(module,include_attributes=False).encode()).hexdigest(),
 old_1061_outcome="failed_HTTP408",original_e39_outcome="unknown",prior_complete_Git_streams=streams,
 batch_limit_bytes=524288,all326_before_remote_skips_batch_layout=layout,
 maximum_single_file_bytes=max(r["bytes"] for r in plan["files"]),
 oversized_indivisible_single_file_batches=sum(r["bytes"]>524288 for r in layout),
 audit=attempts,new_publisher_launched=False,old_requests_replayed=False,Git_ref_modified=False,numerical_jobs_rerun=False)
(output/"source-admission.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","complete_prepared_bytes","batch_limit_bytes","maximum_single_file_bytes","oversized_indivisible_single_file_batches","audit","new_publisher_launched")},sort_keys=True))
