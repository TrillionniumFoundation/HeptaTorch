#!/usr/bin/env python3
"""Use the existing full rank/dtype/count/axis equality predicate for F64 clone structure."""
import hashlib,json,types
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];S=R/"build/source-v31-mixed-grad-query-v6-r2"
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b
prior=(P/"PATCH_V6.json").read_bytes();assert pin(prior)["sha256"]=="efc874110a4cf3175e7c450430bb77ccf8584b54230bf497e4e0a41e2ca9ece5";patch=json.loads(prior);name="r43_f64_clone_core_structure";item=patch["functions"][name];old=(P/item["after"]["path"]).read_bytes();assert pin(old)=={"bytes":6558,"sha256":"20633ce2a25b4fe179e59609d3ef5177a06a4d78043d33d6aee791ec4c3aca00"}
a=b'{"function":"typed_autograd217_shape_equal"}';b=b'{"function":"ranknmmad3128_shape_equal"}';assert old.count(a)==1;new=old.replace(a,b);assert new.replace(b,a)==old and pin(new)=={"bytes":6554,"sha256":"ec678dae4c86a0017fa47f0295d05c6e33cb32753624bfa4dfbec847bcff77b6"};path="patch/new-v7/"+name+".hepta";put(P/path,new);item["after"]={"path":path,**pin(new)}
br=(S/"tools/current_runtime/build.py").read_bytes();assert pin(br)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46";B=types.ModuleType("fixed_builder");B.__file__=str(S/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
runtime=(S/"tools/current_runtime/source/runtime.hepta").read_bytes();assert pin(runtime)["sha256"]==patch["basis_runtime_sha256"];bp=B.parse_source(runtime);defs=dict(bp["definitions"])
for name,item in patch["functions"].items():
 raw=(P/item["after"]["path"]).read_bytes();assert pin(raw)=={k:item["after"][k]for k in("bytes","sha256")};defs[name]=raw
first=next(iter(bp["definitions"].values()));header=runtime[:runtime.index(first)];candidate=header+b"".join(defs[n]for n in list(bp["definitions"])+sorted(patch["added_functions"]));patch["expected_target_runtime"]=pin(candidate)
proof={"before":pin(old),"after":pin(new),"original_typed_shape_helpers_unchanged":True,"complete_inverse":True,"from":a.decode(),"to":b.decode(),"scope":"F64-only new clone family now requires the existing dtype-agnostic full rank, dtype, element-count and per-axis shape equality. Original Half functions unchanged.","source_interpretation":{"path":"build/f64-clone-forward-owner-v6-diagnostic/shape-counterfactual/report.json","bytes":2493,"sha256":"843cd67c01526ad9cb788478b26df9737711f16551f833a9d0c2781def3556fa"},"native_qualified":False}
put(P/"PATCH_V7.json",js(patch));put(P/"SHAPE_DERIVATION.json",js(proof))
g=(P/"generate_v6.py").read_bytes();assert g.count(b"PATCH_V6.json")==1;gn=g.replace(b"PATCH_V6.json",b"PATCH_V7.json");assert gn.replace(b"PATCH_V7.json",b"PATCH_V6.json")==g;put(P/"generate_v7.py",gn);put(P/"GENERATOR_V7_BINDING.json",js({"before":pin(g),"after":pin(gn),"full_inverse":True,"only_patch_filename_changed":True}))
print(json.dumps({"status":"PASS_EXACT_SHAPE_PREDICATE_BINDING_ONLY","patch":pin(js(patch)),"runtime":patch["expected_target_runtime"],"helper":pin(new)}))
