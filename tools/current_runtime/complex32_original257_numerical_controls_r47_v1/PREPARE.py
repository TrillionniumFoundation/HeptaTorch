#!/usr/bin/env python3
"""Whole controls, unchanged numerical custody, all257 members, full prefix; no native."""
import ast,hashlib,io,json,os,pathlib,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
started=time.monotonic()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 b=pathlib.Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
def deny(event,args):
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no external numerical implementation")
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("prefix forbids child/network")
sys.addaudithook(deny)
raw=pathlib.Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",raw)
M=json.loads(read(q["manifest"]));assert M["schema"]=="r47.complex32.original257.native-control-manifest.v1"
all_files={name:read(dict(path=str(pathlib.Path(q["controls"])/name),**p))for name,p in M["files"].items()}
for name,b in all_files.items():
 if name.endswith(".py"):ast.parse(b.decode(),filename=name)
old=all_files["ORIGINAL3043_WORKER.py"].decode();new=all_files["NATIVE_ORIGINAL257.py"].decode();inverse=json.loads(all_files["WHOLE_WORKER_INVERSE.json"])
assert old.encode()==inverse["before_utf8"].encode()and new.encode()==inverse["after_utf8"].encode()
v=old
for e in inverse["edits"]:
 assert v.count(e["before"])==1 and len(v[:v.index(e["before"])].encode())==e["offset"]
 v=v.replace(e["before"],e["after"],1)
assert v==new
for e in reversed(inverse["edits"]):
 assert v.count(e["after"])==1;v=v.replace(e["after"],e["before"],1)
assert v==old
def definitions(text):
 lines=text.splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
od=definitions(old);nd=definitions(new);assert set(od)==set(nd)and len(od)==13
unchanged=sorted(set(od)-{"audit","NativeAPI","open_batch","close_batch"})
assert all(od[n]==nd[n]for n in unchanged)
def methods(text):
 cls=next(n for n in ast.parse(text).body if isinstance(n,ast.ClassDef)and n.name=="NativeAPI");lines=text.splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in cls.body if isinstance(n,ast.FunctionDef)}
om=methods(old);nm=methods(new);assert set(om)==set(nm)and set(om)=={"dtype","memory_format","no_grad","is_tensor","option_text","source","seed","snapshot","shared_storage","checkpoint"}
assert all(om[n]==nm[n]for n in om if n!="checkpoint")
assert 'api=NativeAPI();L.set_warn_always(True);assert L.is_warn_always_enabled() is True' in new
prefix=all_files["FULL_PREFIX.py"].decode()
assert prefix==new[:new.index("# BEGIN_ORIGINAL257_NATIVE_DIAGNOSTIC")]
assert all_files["COMMON.original.py"]==read(q["common"])and all_files["REFERENCE.original.py"]==read(q["reference"])and all_files["STRICT_COMPARER.original.py"]==read(q["comparer"])
roles={};projections={}
for role in("canonical","matching"):
 original_raw=all_files[role+".REQUEST.json"];original=json.loads(original_raw);launch=json.loads(all_files[role+".LAUNCH.json"])
 assert launch["stdin"].encode()==original_raw and launch["args"]==["-I","-S","-B",original["worker"]["path"]]
 assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={"PYTHONHASHSEED":"0"}and launch["nice"]==0
 assert launch["executable"]==original["python_execution_mapping"]["physical"]["path"]==str(pathlib.Path(sys.executable).absolute())
 adapted=dict(original,output=str(O/role));adapted_raw=enc(adapted)
 assert {k:v for k,v in adapted.items()if k!="output"}=={k:v for k,v in original.items()if k!="output"}
 projections[role]={"before":pin(original_raw),"after":pin(adapted_raw),"before_utf8":original_raw.decode(),"after_utf8":adapted_raw.decode(),"field_changes":[{"key":"output","before":original["output"],"after":adapted["output"]}]}
 old_stdin=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(adapted_raw),encoding="utf-8")
 ns={"__name__":"complex32_original257_prefix_only","__file__":original["worker"]["path"]}
 try:exec(compile(prefix,original["worker"]["path"],"exec"),ns)
 finally:sys.stdin=old_stdin
 roles[role]={"status":"PASS_COMPLETE_ORIGINAL257_PREFIX_ONLY","selected_ids":ns["ids"],"watched_inputs":ns["watched"],"input_binding":{"path":str(O/role/"INPUT_BINDING.json"),**pin((O/role/"INPUT_BINDING.json").read_bytes())},"request":pin(adapted_raw),"native_executed":False}
assert roles["canonical"]["selected_ids"]==roles["matching"]["selected_ids"]and len(roles["canonical"]["selected_ids"])==257
proof=put(O/"COMPLETE_REQUEST_OUTPUT_PROJECTIONS.json",{"schema":"r47.complex32.original257.prefix-request-projections.v1","roles":projections})
r={"schema":"r47.complex32.original257.complete-prefix-report.v1","status":"PASS_COMPLETE_CONTROL_INVERSE_ORIGINAL_NUMERICAL_CUSTODY_AND_TWO257_PREFIXES_ONLY","controller":q["controller"],"control_manifest":q["manifest"],"controls":{name:pin(b)for name,b in all_files.items()},"whole_controller_edits":len(inverse["edits"]),"unchanged_whole_top_level_definitions":{n:pin(od[n].encode())for n in unchanged},"unchanged_NativeAPI_numerical_methods":{n:pin(om[n].encode())for n in om if n!="checkpoint"},"original_checkpoint_observer_change_explicit":True,"original_COMMON_whole_bytes_preserved":True,"original_strict_diff_whole_bytes_preserved":True,"original_warn_always_setting_preserved":True,"roles":roles,"request_output_projections":proof,"native_executed":False,"Torch_executed":False,"Owner_capture_replay_executed":False,"budget":{"cpu_seconds":60,"wall_alarm_seconds":120,"address_space_bytes":2147483648,"cgroup_limit_claimed":False},"elapsed_seconds":time.monotonic()-started}
rp=put(O/"REPORT.json",r);print(json.dumps({"status":r["status"],"report":rp,"elapsed_seconds":r["elapsed_seconds"],"roles":{k:{"selected":len(v["selected_ids"]),"inputs":len(v["watched_inputs"])}for k,v in roles.items()}},sort_keys=True),flush=True)
