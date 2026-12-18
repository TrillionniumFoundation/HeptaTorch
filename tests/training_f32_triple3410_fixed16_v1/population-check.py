"""Admit the independent triple16 plan while retaining the complete original observer."""
import ast,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
BASIS_INDEX={"bytes":5405,"sha256":"98f32701304c36bf3462dbef062537fd772cae8d88d1036a36cc4961cd462ac8"}
PLAN_ID={"bytes":63100,"sha256":"0e5ed387b6b411c7aea2a01b127f9a2e26738e3f391e8e48d44216a98ce3c6d1"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link source")
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source")
 return b
def population(plan):
 need(plan["schema"]=="heptatorch.rankn-triple-f32.literal-probes.v1" and plan["expected_numeric_outputs_computed"] is False and plan["reference_values_embedded"] is False,"independent literal source scope")
 cases=plan["cases"];need(len(cases)==16,"all sixteen triple cases")
 need({(c["rank"],c["topology"],c["backward_opcode"]) for c in cases}=={(r,t,b) for r in (5,64) for t in ("left","right","shared","two") for b in (57,58)},"exact ranks topologies backward population")
 values={"a":[.125,-.25,.5,.75],"b":[.25,-.5,.125,.75],"c":[-.375,.625,.5,-.25],"d":[.5,.125,-.25,.375],"e":[.375,.125,-.5,.25]}
 topologies={"left":[("m","a","b"),("n","m","c"),("y","n","d")],"right":[("m","c","d"),("n","b","m"),("y","a","n")],"shared":[("m","a","b"),("n","m","m"),("y","n","n")],"two":[("m","a","b"),("n","c","d"),("p","m","n"),("y","p","e")]}
 leaf_names={"left":["a","b","c","d"],"right":["a","b","c","d"],"shared":["a","b"],"two":["a","b","c","d","e"]}
 counts={}
 for c in cases:
  r,t,b=c["rank"],c["topology"],c["backward_opcode"];shape=[1]*(r-2)+[2,2]
  need(c["name"]=="rank%d_f32_triple_%s_backward%d"%(r,t,b),"unique literal name")
  need(c["inputs"]=={name:dict(dtype=0,requires=1,shape=shape,values=values[name]) for name in leaf_names[t]},"complete literal leaf geometry dtype values requires")
  need(c["seed"]==dict(dtype=0,requires=0,shape=shape,values=[.5,-.25,.75,-1]),"complete literal gradient seed")
  need(c["operations"]==[dict(kind="matmul",name=name,a=a,b=z) for name,a,z in topologies[t]],"complete three-level graph")
  depths={name:0 for name in leaf_names[t]}
  for op in c["operations"]:
   need(op["name"] not in depths and op["a"] in depths and op["b"] in depths,"ordered acyclic actual graph")
   depths[op["name"]]=1+max(depths[op["a"]],depths[op["b"]])
  need(depths["y"]==3,"three actual matmul levels")
  counts[c["name"]]=dict(nodes=len(depths),leaves=len(leaf_names[t]),matmul_depth=depths["y"])
 return counts
def original_function(raw,name):
 text=raw.decode();nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==name]
 need(len(nodes)==1,"one entire original observer function")
 return ast.get_source_segment(text,nodes[0])
def verify(root):
 root=Path(root);index_raw=read(root/"source-index.json");index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.rankn-triple-f32.complete-native-source.v1","source index scope")
 actual={x.relative_to(root).as_posix() for x in root.rglob("*") if x.is_file()}
 need(actual==set(index["files"])|{"source-index.json"} and not any(x.is_symlink() for x in root.rglob("*")),"entire ordinary source inventory")
 for name,wanted in index["files"].items():
  raw=read(root/name);need(pin(raw)==wanted,"every whole source file "+name)
  if name.endswith(".py"):ast.parse(raw,filename=name)
 basis_raw=read(root/"basis-index.json");need(pin(basis_raw)==BASIS_INDEX,"entire original38 index")
 basis=json.loads(basis_raw);need(len(basis)==38,"complete original double16 source")
 for name,wanted in basis.items():need(pin(read(root/"basis-double16"/name))==wanted,"every entire original38 file "+name)
 sp=importlib.util.spec_from_file_location("triple16_original_double16_source",root/"basis-double16/source-proof.py")
 old=importlib.util.module_from_spec(sp);sys.modules[sp.name]=old;sp.loader.exec_module(old)
 prior=old.verify(root/"basis-double16")
 need(prior["status"]=="PASS_SOURCE_ONLY" and prior["cases"]==16 and prior["all_original_observer_and_tensor_fields_unchanged"] and prior["all_original_lifecycle_and_Owner_assertions_unchanged"],"complete unchanged original source gate")
 runtime={name for name in basis if name in ("owner.py","observer-basis-pins.json") or name.startswith("observer-basis/")}
 for name in runtime:need(read(root/name)==read(root/"basis-double16"/name),"all original runtime observer bytes "+name)
 inverse=json.loads(read(root/"probe-inverse.json"));raw=read(root/"probe.py");restored=raw.decode();original=read(root/"basis-double16/probe.py")
 need(pin(raw)==inverse["derived"] and pin(original)==inverse["original"] and len(inverse["edits"])==5,"exact complete native producer identities")
 for e in reversed(inverse["edits"]):
  at=e["offset"];need(restored[at:at+len(e["after"])]==e["after"],"whole metadata inverse position")
  restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
 need(restored.encode()==original and original_function(raw,"observe")==original_function(original,"observe"),"entire original numerical and lifecycle observer preserved")
 plan_raw=read(root/"cases.json");need(pin(plan_raw)==PLAN_ID,"whole literal triple plan")
 counts=population(json.loads(plan_raw))
 for name,wanted in index["files"].items():need(pin(read(root/name))==wanted,"unchanged complete source after gate")
 need(read(root/"source-index.json")==index_raw,"unchanged complete index")
 return dict(schema="heptatorch.rankn-triple-f32.source-admission.v1",status="PASS_SOURCE_ONLY",cases=16,source_index=pin(index_raw),literal_plan=pin(plan_raw),original38_source=prior,source_files=len(actual),unchanged_runtime_files=len(runtime),whole_original_probe_inverse=True,entire_original_observe_unchanged=True,literal_graph_counts=counts,all_source_inputs_unchanged=True,expected_numeric_outputs_computed=False,native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
