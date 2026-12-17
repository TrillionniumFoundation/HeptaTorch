#!/usr/bin/env python3
import ast,hashlib,json,zlib,base64
from pathlib import Path
R=Path("/tmp/heptatorch-sgd32-reference-r58-source")
q=json.loads(Path("/tmp/heptatorch-sgd32-reference-r58-source.json").read_text());R.mkdir()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
docs={}
for x in q["files"]:
    b=x["raw"].encode();assert pin(b)=={k:x[k] for k in ("bytes","sha256")}
    if x["path"].endswith(".py"):compile(b.decode(),x["path"],"exec")
    with (R/x["path"]).open("xb") as f:f.write(b)
    docs[x["path"]]=b.decode()
idx=json.loads(docs["source-index.json"])
assert set(idx["files"])==set(docs)-{"source-index.json"}
for n,v in idx["files"].items():assert pin(docs[n].encode())==v
proof=json.loads(docs["source-inverse.json"])
for label in ("run","worker"):
    old=docs["basis-"+label+"344.py"];current=docs[label+".py"]
    assert pin(old.encode())=={k:proof["basis"][label][k] for k in ("bytes","sha256")}
    assert pin(current.encode())=={k:proof["current"][label][k] for k in ("bytes","sha256")}
    recovered=current
    for e in reversed(proof["edits"][label]):
        assert recovered.count(e["after"])==e["count"]
        recovered=recovered.replace(e["after"],e["before"])
    assert recovered==old
tree=ast.parse(docs["worker.py"])
calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)]
assert sum(isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="observe" and n.func.attr=="main" for n in calls)==1
assert sum(isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="original_driver" and n.func.attr=="reference_case" for n in calls)==1
assert not any(isinstance(n,ast.Attribute) and isinstance(n.ctx,ast.Store) and isinstance(n.value,ast.Name) and n.value.id=="sys" and n.attr in ("argv","orig_argv","flags") for n in ast.walk(tree))
assert pin(docs["basis-application32.py"].encode())=={"bytes":16520,"sha256":"1103b0c9c4bf4cd2cbb7765c98553f2dd62f54f5ae08b98988def5c5a286267e"}
plan=json.loads(docs["cases.json"]);assert len(plan["cases"])==32 and plan["steps"]==3
raw=Path("/tmp/heptatorch-sgd32-reference-r58-source.json").read_bytes()
packet=base64.b64encode(zlib.compress(raw,9)).decode()
report={"status":"PASS_COMPLETE_SOURCE_INVERSES_AND_ACTUAL_ENTRY_FORMAT_ONLY","files":len(docs),"original_cases":32,"steps":3,"same_PID_original_observe_main_and_unchanged_reference_case":True,"new_worker_assigns_argv_or_flags":False,"source_index":pin(docs["source-index.json"].encode()),"transport":pin(raw),"packet":packet,"Torch_executed":False,"native_executed":False}
Path("/tmp/heptatorch-sgd32-reference-r58-format-report.json").write_text(json.dumps({k:v for k,v in report.items() if k!="packet"},sort_keys=True,indent=2)+"\n")
print(json.dumps(report))
