import gzip,json
from pathlib import Path
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
P=D/"sealed-v2/repository/tools/current_runtime/complex_scalar_binary_evidence_v1"
m=json.loads(gzip.decompress((P/"originals.json.gz").read_bytes()))
selected=[]
for r in m["files"]:
 p=r["relative_path"];label=r["root_label"]
 isreport=p.endswith("/report.json")or p in ("report.json","successor-assessment.json")
 if isreport and len(p.split("/"))<=4:
  b=Path(r["absolute_path"]).read_bytes()
  try:o=json.loads(b)
  except Exception:continue
  selected.append({"root":label,"path":p,"bytes":len(b),"keys":list(o)if isinstance(o,dict)else [],
  "counts":{k:v for k,v in o.items()if k in ("status","passed","total","cases","frames","sessions","comparisons","failed","failures","controls","selected_count")}if isinstance(o,dict)else {}})
from collections import Counter
extensions=Counter()
traces=[]
for r in m["files"]:
 p=r["relative_path"]
 if any(n in p for n in ("frame","traffic","trace","stdin","responses")):
  extensions[Path(p).name]+=1
  if len(traces)<12:traces.append({"root":r["root_label"],"path":p,"bytes":r["bytes"]})
print(json.dumps({"reports":selected,"trace_filenames":extensions,"trace_examples":traces},sort_keys=True))
