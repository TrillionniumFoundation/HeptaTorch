from pathlib import Path
import collections,hashlib,json
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");D=B/"tensor-contiguous-memory-format-draft-v1";p=D/"reference-v1/observations.jsonl"
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604"
rows=[json.loads(x)for x in raw.splitlines()];out={}
for r in rows:
 s=r["spec"];k=str(s["memory_format"]);o=out.setdefault(k,dict(total=0,success=0,rejected=0,identity=0,copies=0,backward=0,errors={},success_families=[]))
 o["total"]+=1;o["success"if r["status"]=="SUCCESS"else "rejected"]+=1
 if r["status"]=="SUCCESS":
  o["identity"]+=int(r["same_tensor"]);o["copies"]+=int(not r["same_tensor"]);o["backward"]+=2*int("gradient_second"in r)
  if s["family"]not in o["success_families"]:o["success_families"].append(s["family"])
 else:o["errors"][r["error_type"]+":"+r["message"]]=o["errors"].get(r["error_type"]+":"+r["message"],0)+1
report=dict(status="PASS_FIXED1428_OBSERVATION_CLASSIFICATION_ONLY",reference_path=str(p),reference_sha256=hashlib.sha256(raw).hexdigest(),cases=len(rows),formats=out,Torch_executed=False,native_executed=False)
target=D/"reference-observation-review-v1.json"
with target.open("x")as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
F=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
result=dict(report=report,report_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),source_files=[x.name for x in sorted(F.iterdir())],candidate_generators=[x.name for x in sorted((B/"continuation-inputs").iterdir())if "retaintrue" in x.name and ("derive" in x.name or "compile" in x.name)])
print(json.dumps(result,sort_keys=True))
