import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(30)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
started=time.monotonic();cpu=time.process_time();q=json.loads(sys.stdin.buffer.read())
need(q["schema"]=="r53.canonical-source-controls-materialization.v1","fixed stage request")
root=Path(q["root"]);need(root.is_absolute()and ".."not in root.parts,"absolute fresh stage")
files=q["files"];need(len(files)==8,"all eight complete new controls and documents")
for name,r in files.items():
 need(Path(name).name==name and name not in(".",".."),"single normalized control name")
 raw=r["whole_utf8"].encode();need(pin(raw)=={k:r[k]for k in("bytes","sha256")},"whole source control "+name)
 if name.endswith(".py"):ast.parse(raw);compile(raw,name,"exec")
for inverse_name,source_name in(("MAIN_COMPLETE_INVERSE.json","R53_CANONICAL_SOURCE_INPUTS.py"),("CLIENT_COMPLETE_INVERSE.json","R53_CLIENT_INPUT_RELATION.py")):
 inverse=json.loads(files[inverse_name]["whole_utf8"]);before=inverse["before"]["whole_utf8"];value=before
 need(pin(value.encode())=={k:inverse["before"][k]for k in("bytes","sha256")},"full before control")
 for e in inverse["edits"]:
  pos=e["offset_characters"];need(value[pos:pos+len(e["before_utf8"])]==e["before_utf8"],"entire forward slice")
  value=value[:pos]+e["after_utf8"]+value[pos+len(e["before_utf8"]):]
  need(pin(value.encode())==e["after_file"],"each whole intermediate forward identity")
 need(value==inverse["after"]["whole_utf8"]==files[source_name]["whole_utf8"],"entire after control")
 for e in reversed(inverse["edits"]):
  pos=e["offset_characters"];need(value[pos:pos+len(e["after_utf8"])]==e["after_utf8"],"entire inverse slice")
  value=value[:pos]+e["before_utf8"]+value[pos+len(e["after_utf8"]):]
  need(pin(value.encode())==e["before_file"],"each whole intermediate inverse identity")
 need(value==before,"complete original inverse")
request=json.loads(files["REQUEST.json"]["whole_utf8"]);launch=json.loads(files["LAUNCH.json"]["whole_utf8"])
need(launch["stdin"]==files["REQUEST.json"]["whole_utf8"]and launch["timeout_seconds"]==180 and launch["memory_max_bytes"]==2147483648,"exact immutable full-gate invocation")
need(json.loads(files["SELECTED_TARGET.json"]["whole_utf8"])==request["target"],"entire selected target data")
for role,name in(("controller","R53_CANONICAL_SOURCE_INPUTS.py"),("client_relation","R53_CLIENT_INPUT_RELATION.py")):
 need(request[role]==dict(path=str(root/name),**pin(files[name]["whole_utf8"].encode())),"whole request code identity")
need(launch["cwd"]==str(root)and launch["args"]==["-I","-S","-B",str(root/"R53_CANONICAL_SOURCE_INPUTS.py")],"exact original Python invocation")
module=types.ModuleType("_r53_input_metadata_preflight");module.__file__=str(root/"R53_CANONICAL_SOURCE_INPUTS.py")
exec(compile(files["R53_CANONICAL_SOURCE_INPUTS.py"]["whole_utf8"],module.__file__,"exec"),module.__dict__)
R=module.Reader()
loader=module.parse(R.read(request["loader_index"]));composition=module.parse(R.read(request["composition_index"]))
baseline=module.parse(R.read(request["baseline_index"]["local_copy"]))
module.check_package(loader,composition,baseline,request["target"]);R.finish()
root.mkdir(parents=True,exist_ok=False);rows={}
for name,r in sorted(files.items()):
 p=root/name;raw=r["whole_utf8"].encode()
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"complete actual control readback");rows[name]=dict(path=str(p),**pin(raw))
fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
report=dict(schema="r53.canonical-input-control-preflight.v1",status="PASS_COMPLETE_CONTROL_AST_INVERSE_AND_FIXED_METADATA",
 files=rows,python_files=2,whole_main_edits=34,whole_client_edits=12,
 full_source_parsed=False,full64_gate_executed=False,model_executed=False,native_executed=False,
 full_SOURCE_admission=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
 maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
p=root/"MATERIALIZATION.json";raw=enc(report)
with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
need(p.read_bytes()==raw,"complete preflight report")
print(json.dumps(dict(status=report["status"],report=dict(path=str(p),**pin(raw))),sort_keys=True))
