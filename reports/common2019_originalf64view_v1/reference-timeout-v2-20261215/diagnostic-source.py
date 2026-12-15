import hashlib,json,os
from pathlib import Path
r=Path("/data/heptatorch-1b03-originalf64view-run-v2")
answer={"files":{},"reference_files":[]}
for rel in ("processes/original.process.json","original/reference-execution/process.json","original/reference-execution/runner.json","original/reference-execution/runner.stdout","original/reference-execution/runner.stderr"):
 p=r/rel
 if not p.exists():continue
 raw=p.read_bytes()
 answer["files"][rel]={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"text":raw.decode()}
for p in sorted((r/"original/reference").rglob("*")):
 if p.is_file():
  st=p.stat();item={"path":str(p.relative_to(r)),"bytes":st.st_size,"mtime_ns":st.st_mtime_ns}
  if st.st_size<100000 and p.suffix in (".json",".log",".txt"):
   item["text"]=p.read_text()
  answer["reference_files"].append(item)
p=r/"original/report.json"
if p.exists():
 value=json.loads(p.read_bytes())
 answer["original_report_summary"]={k:v for k,v in value.items() if k in ("schema","status","failures","cases","native_sessions","frames","checks","error","Torch_executed","native_executed","physical")}
print(json.dumps(answer,sort_keys=True))
