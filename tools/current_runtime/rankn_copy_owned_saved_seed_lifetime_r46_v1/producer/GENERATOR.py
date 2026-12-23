from pathlib import Path
import re,json,hashlib,stat,importlib.util,ast
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
S=R/"build/source-copy-owned-saved-localized-r46-v1"
D=R/"build/group103-implicit-seed-cumulative4073-r46-v1/candidate-r1"
O=R/"build/source-copy-owned-saved-seed-lifetime-r46-v1"
assert not D.exists() and not O.exists()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {"bytes":len(b),"sha256":sha(b)}
def js(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 b=p.read_bytes();st=p.stat()
 return b,{"bytes":len(b),"sha256":sha(b),"physical9":{k:getattr(st,k) for k in ["st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"]}}
paths=[Path("tools/current_runtime/build.py"),Path("tools/stack_budget/inspect_stack.py"),Path("tools/current_runtime/source/runtime.hepta"),Path("tools/current_runtime/source/manifest.json")]
mraw=(S/paths[-1]).read_bytes();m=json.loads(mraw)
paths += [Path("tools/current_runtime/source")/x["path"] for x in m["units"]]
assert len(paths)==47
old={};inputs={}
for p in paths:old[str(p)],inputs[str(S/p)]=read(S/p)
raw=old["tools/current_runtime/source/runtime.hepta"]
assert sha(raw)=="69a97f67c30f5d0708692b0bc0e97f7c33921f54990ebe82f1928ec4f683b778"
assert sha(mraw)=="75d1332031ca57cbbb2e260d7dcb85b1df669c5ad41f86c619b9a53c9347e233"
rx=rb"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n"
funcs={z.group(1).decode():z.group(0) for z in re.finditer(rx,raw,re.S|re.M)}
name="f64axis_seed_expand_v1";before=funcs[name]
assert sha(before)=="afe3721e1ad336983e30a17890897a259541a9a9700ad9cd5c9d25e10bede3bd"
oldh=b"  branch axv134 done(validate_out) invariant(validate_s)\nblock done(done_out:u64)\n  ret(done_out)\n"
newh=b"""  branch axv134 temporary(validate_s,validate_out) invariant(validate_s)
block temporary(temporary_s:mutbuf,temporary_out:u64)
  temporary_pointer:u64 = call(temporary_s,temporary_out) {"function":"dptr"}
  temporary_public_offset:u64 = const() {"value":200}
  temporary_public_at:u64 = int.add.wrap(temporary_pointer,temporary_public_offset)
  temporary_public_word:u64 = const() {"value":2}
  temporary_marked:u64 = call(temporary_s,temporary_public_at,temporary_public_word) {"function":"putw"}
  ret(temporary_out)
"""
assert before.count(oldh)==1
after=before.replace(oldh,newh);assert after.count(newh)==1 and after.replace(newh,oldh)==before
candidate=raw.replace(before,after);assert raw.count(before)==1 and candidate.replace(after,before)==raw
af={z.group(1).decode():z.group(0) for z in re.finditer(rx,candidate,re.S|re.M)}
assert set(af)==set(funcs) and len(af)==4073
assert [n for n in funcs if af[n]!=funcs[n]]==[name]
spec=importlib.util.spec_from_file_location("pinned_build",S/"tools/current_runtime/build.py")
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
parsed=B.parse_source(candidate)
new=dict(old);new["tools/current_runtime/source/runtime.hepta"]=candidate
changed_units=[]
for e in m["units"]:
 p=str(Path("tools/current_runtime/source")/e["path"]);v=old[p]
 if before in v:
  assert v.count(before)==1
  nv=v.replace(before,after);new[p]=nv;e["sha256"]=sha(nv)
  e.pop("expected_object_sha256",None);changed_units.append(e["name"])
assert len(changed_units)==1
m["name"]="copy-owned-saved-seed-lifetime-r46-v1"
m["runtime"].update({k:parsed[k] for k in ["functions","blocks","instructions"]})
m["runtime"]["sha256"]=sha(candidate)
new["tools/current_runtime/source/manifest.json"]=js(m)
D.mkdir(parents=True);O.mkdir()
for p,v in new.items():
 dst=O/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(v);dst.chmod(stat.S_IMODE((S/p).stat().st_mode))
for where,v in [("before",before),("after",after)]:
 (D/where).mkdir();(D/where/(name+".hepta")).write_bytes(v)
checked=B.check_sources(m,O/"tools/current_runtime/source",lambda p,expected=None:B.read_file(p,expected))
summary=checked[2]
checker=R/"build/copy-review-r46-v1/audit-4066-independent-r2/CHECKER.py"
ct=checker.read_bytes();assert sha(ct)=="09af684953b888c90af40542b13a7634b7524b0da46196459588cb450baa8da5"
tree=ast.parse(ct);defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ("param","sig","check")]
ns={"re":re,"json":json};exec(compile(ast.Module(body=defs,type_ignores=[]),str(checker),"exec"),ns)
global_defs={n:p["definitions"][n] for e,b,p in checked[1] for n in p["exports"]}
typed={}
for e,b,p in checked[1]:
 ns["signatures"]={n:ns["sig"](v) for n,v in {**global_defs,**p["definitions"]}.items()}
 for n,v in p["definitions"].items():typed[e["name"]+"::"+n]=ns["check"](n,v)
assert len(typed)==4101
binding={"schema":"heptatorch.group103.implicit-seed.temporary.whole-function.r46.v1","basis":pin(raw),"candidate":pin(candidate),"function":name,"before":pin(before),"after":pin(after),"hunks":[{"before":oldh.decode(),"after":newh.decode()}],"whole_inverse":True,"other_functions_unchanged":4072,"changed_units":changed_units,"scope":"The newly constructed and fully validated internal F64 axis seed view is temporary public=2; original generic finish/collector owns disposal. No VJP arithmetic or original validator body is changed.","original_failure_preserved":str(R/"build/public-f64-group103-capture-r46-v1"),"native_qualified":False}
(D/"BINDING.json").write_bytes(js(binding))
forward=[];reverse=[]
for p in paths:
 k=str(p);v=(O/p).read_bytes();assert v==new[k]
 inverse=old[k] if k.endswith("manifest.json") else v.replace(after,before) if after in v else v
 assert inverse==old[k]
 forward.append({"path":k,**pin(v),"matched":True});reverse.append({"path":k,**pin(inverse),"matched":True})
after_inputs={str(S/p):read(S/p)[1] for p in paths};assert after_inputs==inputs
(D/"INPUTS_BEFORE.json").write_bytes(js(inputs));(D/"INPUTS_AFTER.json").write_bytes(js(after_inputs))
proof={"status":"PASS_SOURCE_ONLY","schema":"heptatorch.source-roundtrip47.r46.v1","forward":forward,"reverse":reverse,"all_inputs_unchanged":True,"typed":typed,"summary":summary,"runtime":pin(candidate),"manifest":pin(new["tools/current_runtime/source/manifest.json"]),"limits":B.LIMITS}
(D/"SOURCE_PROOF.json").write_bytes(js(proof))
(D/"GENERATOR.py").write_text(GENERATOR_SOURCE)
print(json.dumps({"status":"PASS_SOURCE_ONLY","source":str(O),"changed_units":changed_units,"runtime":pin(candidate),"manifest":pin(new["tools/current_runtime/source/manifest.json"]),"proof":pin((D/"SOURCE_PROOF.json").read_bytes()),"after":pin(after),"summary":summary}))
