import ast,hashlib,json,stat,tempfile
from pathlib import Path
raw=Path("/tmp/hepta-sgd-stream-audit/stream_store.py").read_bytes()
support=Path("/tmp/hepta-sgd-stream-audit/gate_support.py").read_bytes()
def need(ok,message):
    if not ok: raise ValueError(message)
namespace=dict(json=json,hashlib=hashlib,Path=Path,stat=stat,need=need)
original=ast.parse(support)
selected=[x for x in original.body if isinstance(x,ast.ClassDef) and x.name=="Inputs" or isinstance(x,ast.FunctionDef) and x.name=="identity"]
exec(compile(ast.Module(body=selected,type_ignores=[]),"original-gate-support-exact","exec"),namespace)
selected=[x for x in ast.parse(raw).body if isinstance(x,ast.ClassDef) and x.name in {"DiskList","Tokens","StreamInputs"}]
exec(compile(ast.Module(body=selected,type_ignores=[]),"stream-store-exact-classes","exec"),namespace)
DiskList=namespace["DiskList"];StreamInputs=namespace["StreamInputs"]
out=Path("/tmp/hepta-sgd-stream-audit/recheck");out.mkdir(exist_ok=False)
rows=[]
for label,text in [("valid",'{"structural":[{"frame":1}]}'),("array_trailing_comma",'{"structural":[{"frame":1},]}'),("object_trailing_comma",'{"structural":[],}')]:
    case=out/label;case.mkdir();p=case/"observations.json";p.write_text(text)
    original_ok=True
    try:json.loads(text)
    except json.JSONDecodeError:original_ok=False
    candidate_ok=True
    try:
        inputs=StreamInputs(case,case/"spools");value=inputs.json(p)
        materialized={k:list(v) if isinstance(v,DiskList) else v for k,v in value.items()}
    except BaseException as error:
        candidate_ok=False;materialized=repr(error)
    rows.append(dict(case=label,original_json_loads_accepted=original_ok,candidate_accepted=candidate_ok,value=materialized))
a=DiskList(out/"extra-row.jsonl");a.append({"frame":1})
with a.path.open("a") as f:f.write('{"frame":2}\n')
comparison=a==[{"frame":1}]
fully_iterated_rejected=False
try:list(a)
except ValueError:fully_iterated_rejected=True
report=dict(scope="read-only exact-source parser and list comparison controls, no native or Torch",source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),json_controls=rows,trailing_physical_spool_row=dict(logical_len=len(a),physical_lines=len(a.path.read_text().splitlines()),equality_accepted=comparison,full_iteration_rejected=fully_iterated_rejected))
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
