from pathlib import Path
import json,hashlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
p=B/"HeptaTorch/tools/current_runtime/tensor_typed_detach_qualification_v1/input-contract.json"
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="72873ef4f1a9dc83b14c8464e17f087701b5b2498b1f14dda647c87bfcb51eeb"
c=json.loads(raw);out=[]
for d,wanted in c["frozen_directory_census"].items():
 actual=sorted(str(p.relative_to(d))for p in Path(d).rglob("*")if p.is_file())
 if actual!=wanted:out.append(dict(directory=d,actual=actual,wanted=wanted,missing=sorted(set(wanted)-set(actual)),extra=sorted(set(actual)-set(wanted)),same_set=set(actual)==set(wanted)))
O=B/"typed-detach1300-draft-v1/census-order-diagnostic-v1";O.mkdir(exist_ok=False);r=dict(contract_sha256=hashlib.sha256(raw).hexdigest(),differences=out,native_executed=False)
(O/"report.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps(r,sort_keys=True))
