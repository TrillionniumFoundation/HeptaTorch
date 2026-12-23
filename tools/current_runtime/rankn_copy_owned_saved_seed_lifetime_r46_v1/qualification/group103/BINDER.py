from pathlib import Path
import json,hashlib,stat
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/public_f64_selection_copy_sgd_r46_v1/group103";O=R/"build/copy4073-group103-bindings-r46-v1";assert not O.exists()
A=__import__("types").ModuleType("A");A.__file__=str(R/"build/copy-owned-saved-localized-r46-v1/static7/apply.py");exec(compile(Path(A.__file__).read_bytes(),A.__file__,"exec"),A.__dict__)
watch={}
def read(p):
 b,s=A.read(p)
 if str(p)in watch:assert watch[str(p)]==s
 watch[str(p)]=s;return b
def pin(b):return {"bytes":len(b),"sha256":A.sha(b)}
run=read(P/"run.py");qualify=read(P/"qualify44.py");binding=json.loads(read(P/"QUALIFIER_BINDING.json"))
assert pin(run)=={"bytes":10807,"sha256":"1cef518e40f058ecf95d838746ccf85b447a568666d1ec3502eb923b8a0f9073"}
assert pin(qualify)=={"bytes":6526,"sha256":"0b8d6340be52c1b5e412ae60e75e43aff5ff519c6e2b3ef5f273d31b4734d5b2"}
original=read(P/"frozen-cca78/tests/qualify44.py")
changed={};deltas={}
for name,b,edits in [("run.py",run,[(b'build["functions"]==4066',b'build["functions"]==4073')]),("qualify44.py",qualify,[(b'build["functions"]==4066',b'build["functions"]==4073'),(b'"functions":4066,"units":43',b'"functions":4073,"units":43')])]:
 x=b
 for a,z in edits:assert x.count(a)==1;x=x.replace(a,z,1)
 inverse=x
 for a,z in reversed(edits):assert inverse.count(z)==1;inverse=inverse.replace(z,a,1)
 assert inverse==b
 changed[name]=x;deltas[name]={"before":pin(b),"after":pin(x),"edits":[{"before":a.decode(),"after":z.decode()}for a,z in edits],"whole_previous_inverse":True}
binding["edits"]+=deltas["qualify44.py"]["edits"]
inverse=changed["qualify44.py"]
for e in reversed(binding["edits"]):
 a=e["after"].encode();b=e["before"].encode();assert inverse.count(a)==1;inverse=inverse.replace(a,b,1)
assert inverse==original
binding.update(schema="heptatorch.group44.current4073-product-binding.r46.v1",scope="Only current 4073 function count; original 43 units,44 processes, complete47 source proof and every original numeric/lifetime/query/wire comparison retained.",previous_4066_program_inverse=True)
O.mkdir()
for name,b in changed.items():A.write(O/name,b);A.write(O/"before"/name,read(P/name))
A.write(O/"QUALIFIER_BINDING.json",A.js(binding))
idx=json.loads(read(P/"frozen-cca78/GIT_SOURCE_INDEX.json"));names=list(idx["files"])+["GIT_SOURCE_INDEX.json"]
copies={}
for name in names:
 src=P/"frozen-cca78"/name;raw=read(src)
 if name in idx["files"]:assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==idx["files"][name]["git_blob_sha1"]
 dest=O/"frozen-cca78"/name;A.write(dest,raw);dest.chmod(stat.S_IMODE(src.stat().st_mode));assert A.read(dest)[0]==raw
 copies[name]=pin(raw)
for p,s in watch.items():assert A.read(Path(p))[1]==s
report={"status":"PASS_PRODUCT_METADATA_ONLY_WHOLE_INVERSES","edits":deltas,"whole_original_qualifier_inverse":True,"all_original_comparisons_unchanged":True,"original_frozen_files":copies,"inputs":watch,"all_input_nine_fields_unchanged":True,"native_executions":0}
A.write(O/"PRODUCT_BINDING.json",A.js(report));A.write(O/"BINDER.py",GENERATOR_SOURCE.encode())
print(json.dumps({"status":report["status"],"output":str(O),"run":pin(changed["run.py"]),"qualify":pin(changed["qualify44.py"]),"proof":pin(A.js(report)),"frozen_files":len(copies)},sort_keys=True))
