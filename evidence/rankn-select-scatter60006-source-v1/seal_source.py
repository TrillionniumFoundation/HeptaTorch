#!/usr/bin/env python3
"""Seal the completed source-only unit; no product is executed."""
from pathlib import Path
import base64,hashlib,json,stat
R=Path(__file__).resolve().parent
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def raw(name):
 p=R/name;s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.resolve()==p
 b=p.read_bytes();assert (p.lstat().st_ino,p.lstat().st_mtime_ns,p.lstat().st_size)==(s.st_ino,s.st_mtime_ns,s.st_size)
 return b
def save(name,b):
 if isinstance(b,str):b=b.encode()
 p=R/name
 with p.open("xb") as f:f.write(b)
 assert p.read_bytes()==b
 return pin(b)
def js(v):return json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n"
product=["compose.py","source_gate.py","README.md","generated-v1/aggregate.hepta","generated-v1/whole-inverse.json","generated-v1/source-report.json",
 "review/check_typed.py.v8.js","review/checker-whole-inverse.json","review/typed-result.json"]
product += [str(p.relative_to(R)) for p in sorted((R/"generated-v1/authored").glob("*.hepta"))]
dependencies=["inputs/aggregate2379.hepta","inputs/TensorShape.cpp","inputs/native_functions.yaml","inputs/gen_inplace_or_view_type.py","inputs/gen_variable_type.py"]
dependencies += [str(p.relative_to(R)) for p in sorted((R/"repository").rglob("*")) if p.is_file()]
assert len(dependencies)==10
source_actual=["source-v1/report.json","source-v1/process/runner.json","source-v1/process/runner.stdout","source-v1/process/runner.stderr",
 "source-v1/partition/manifest.json","source-v1/partition/partition.json","sealed-source-v1/archive-manifest.json","materialization-correction.json"]
lock={"schema":"heptatorch.select-scatter60006.source-lock.v1","wire":60006,"parent":pin(raw("inputs/aggregate2379.hepta")),
 "source":pin(raw("generated-v1/aggregate.hepta")),"files":{p:pin(raw(p)) for p in product+dependencies},
 "source_actual_report":pin(raw("source-v1/report.json")),"new_actuals":{"cold":None,"native":None,"pure":None,"official":None},
 "qualified_full_operator":False}
save("source-lock.json",js(lock));product.append("source-lock.json")
status={"schema":"heptatorch.select-scatter60006.execution-boundary.v1",
 "SOURCE":"original pinned Python parser/partitioner exited0, both streams EOF, no forced cleanup; all50 files archived and read back",
 "outer_exec_tool_receipts":{"first":None,"last":None},
 "outer_exec_observation":{"first_chunk":"eb9095","last_chunk":"39a71b","session_id":40904,"observed_outer_exit":0},
 "missing_receipt_reason":"Original V8 stores were cleared after completion before those outer exec SDK objects were made durable. Original child runner.json/stdout/stderr remain complete. No source or product rerun was performed to refill them.",
 "original_child_receipt":pin(raw("source-v1/process/runner.json")),
 "qualification":{"cold":None,"native":None,"pure":None,"official":None},
 "input_materialization_note":"One extra terminal LF introduced by the local patch writer was removed only from ten fresh local copies after verifying the exact immutable source Git identities. Complete before/after identities retained; no product source edit."}
save("execution-boundary.json",js(status));source_actual.append("execution-boundary.json")
blob=raw("sealed-source-v1/complete-source.tar.xz")
carrier=base64.b64encode(blob)
save("sealed-source-v1/complete-source.tar.xz.base64.txt",carrier)
review={"schema":"heptatorch.select-scatter60006.complete-source-review.v1",
 "scope":"HIA implementation and actual SOURCE only; all future qualifications unbound",
 "repository_prefix":"tools/current_runtime/rankn_select_scatter60006_v1",
 "product_paths":product,"dependency_paths":dependencies,
 "files":{p:dict(**pin(raw(p)),text=raw(p).decode()) for p in product+dependencies+source_actual if p not in ["generated-v1/aggregate.hepta","inputs/aggregate2379.hepta"]},
 "aggregate":dict(path="generated-v1/aggregate.hepta",**pin(raw("generated-v1/aggregate.hepta"))),
 "parent":dict(path="inputs/aggregate2379.hepta",**pin(raw("inputs/aggregate2379.hepta"))),
 "archive":{"carrier":dict(path="sealed-source-v1/complete-source.tar.xz.base64.txt",**pin(carrier)),"decoded":pin(blob),
 "manifest":pin(raw("sealed-source-v1/archive-manifest.json"))},
 "local_root":str(R),"original_executions_not_repeated":True}
save("sealed-source-v1/complete-review.json",js(review))
manifest={"product":{p:pin(raw(p)) for p in product},"dependencies":{p:pin(raw(p)) for p in dependencies},
 "evidence":{p:pin(raw(p)) for p in source_actual+["sealed-source-v1/complete-review.json","sealed-source-v1/complete-source.tar.xz.base64.txt"]}}
save("sealed-source-v1/filemap.json",js(manifest))
print(js({"status":"SEALED_SOURCE_ONLY","counts":{k:len(v) for k,v in manifest.items()},"review":pin(raw("sealed-source-v1/complete-review.json")),"filemap":pin(raw("sealed-source-v1/filemap.json")),"archive":pin(blob),"carrier":pin(carrier)}))
