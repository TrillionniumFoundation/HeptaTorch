#!/usr/bin/env python3
"""Create new113 and tool entities; preserve every old source and original build bound."""
from pathlib import Path
import hashlib,json,time,types
R=Path(__file__).resolve().parent.parent
O=R/"local-compiler-binding-v1"
def p(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
raw=(R/"controls/ORIGINAL_88F4_LOCAL65.py").read_bytes()
assert p(raw)=={"bytes":12301,"sha256":"0dbc1af4af151bf832d75076356007135f03a6936b3fdbde842f3196bc89341f"}
E=types.ModuleType("_fixed_original65");E.__file__=str(R/"controls/ORIGINAL_88F4_LOCAL65.py");exec(compile(raw,E.__file__,"exec"),E.__dict__)
start=time.monotonic();assert not O.exists()
parent,watched=E.inspect_inputs();pr=E.read(E.PACKAGE/"PROFILE.json",E.EXPECTED_PROFILE)[0]
old=E.read(E.PACKAGE/parent["builder"]["path"])[0]
new=E.read(R/"controls/MOV32_BUILD.py",{"bytes":18797,"sha256":"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251"})[0]
profile=E.read(R/"controls/MOV32_PROFILE.json",{"bytes":107174,"sha256":"49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"})[0]
a=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
z=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
assert old.count(a)==new.count(z)==1 and old.replace(a,z)==new and new.replace(z,a)==old
compiler,cp=E.read(R/"native-bootstrap-v1/products/mov32-generation-2-compiler",{"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"})
candidate=json.loads(pr);candidate["toolchain"]["compiler"]=p(compiler);candidate["builder"]["sha256"]=p(new)["sha256"]
assert E.enc(candidate)==E.enc(json.loads(profile))
wanted={**parent["files"],parent["builder"]["path"]:parent["builder"],parent["stack_inspector"]["path"]:parent["stack_inspector"]}
assert len(wanted)==112
O.mkdir();rows={}
for name,w in wanted.items():
 body=E.read(E.PACKAGE/name,w)[0]
 rows[name]=E.put(O/"package"/name,new if name==parent["builder"]["path"]else body)
rows["PROFILE.json"]=E.put(O/"package/PROFILE.json",profile)
assert len(rows)==113 and sum(rows[n]["sha256"]!=w["sha256"]for n,w in wanted.items())==1
tools={}
for name,body in(("stack-module-compiler",compiler),("stack-linker-session",E.read(E.TOOLS/"stack-linker-session",parent["toolchain"]["linker"])[0])):
 path=O/"toolchain"/name;E.put(path,body);path.chmod(0o700);tools[name]=E.read(path)[1]
M=types.ModuleType("_new_bound_original_builder");M.__file__=str(O/"package/tools/current_runtime/build.py");exec(compile(new,M.__file__,"exec"),M.__dict__)
assert M.LIMITS==parent["original14_limits"] and M.COMPILER==p(compiler)["sha256"]
source=O/"package/source82/tools/current_runtime/source"
runtime,units,summary=M.check_sources(json.loads((source/"manifest.json").read_bytes()),source,lambda path,sha:E.read(Path(path),{"bytes":Path(path).stat().st_size,"sha256":sha})[0])
assert len(units)==64 and summary["complete_core_bodies_matched"]==4540 and all(summary[k]==v for k,v in parent["source_counts"].items())
assert p(runtime)==E.SOURCE
relation=E.put(O/"COMPLETE_RELATION.json",{"before_profile_complete_utf8":pr.decode(),"after_profile_complete_utf8":profile.decode(),"before_builder_complete_utf8":old.decode(),"after_builder_complete_utf8":new.decode(),"profile_fields_changed":["toolchain.compiler","builder.sha256"],"builder_literal_before":a.decode(),"builder_literal_after":z.decode(),"whole_forward_and_inverse":True,"all111_other_bodies_equal":True})
for n,w in watched.items():assert E.read(Path(n),w)[1]==w
assert E.read(Path(cp["path"]),cp)[1]==cp
for w in rows.values():assert E.read(Path(w["path"]),w)[1]==w
report={"schema":"heptatorch.mov32.local-complete113-preparation.v1","status":"PASS_COMPLETE113_COMPILER_BINDING_ONLY","original_inputs":watched,"new113":rows,"compiler_original":cp,"tools":tools,"source_check":summary,"complete_relation":relation,"native_executed":False,"runtime_qualified":False,"full_SOURCE_admission":None,"elapsed_seconds":time.monotonic()-start}
row=E.put(O/"REPORT.json",report);print(json.dumps({"status":report["status"],"report":row,"profile":rows["PROFILE.json"]},sort_keys=True),flush=True)
