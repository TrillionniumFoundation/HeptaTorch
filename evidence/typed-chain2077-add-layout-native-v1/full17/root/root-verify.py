#!/usr/bin/env python3
"""ROOT replay of exact2077 full17 records with the unchanged comparison predicates."""
import hashlib,json,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
SOURCE=Path("/tmp/heptatorch_scope_addlayout2077_v4/full17-v1/inputs")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def create(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(b)
expected=json.loads((BASE/"expected.json").read_bytes());inverse=json.loads((BASE/"whole-inverse.json").read_bytes())
before=inverse["before"];after=inverse["after"];got=before
assert pin(before.encode())==dict(bytes=15992,sha256="57d3222ebdbeb08dc4afecf3a5a66446c07066dc5a8ee20a5e0fc13e8bbc9d83",git_blob_sha1="8e259727c5a355c10d6911d84e18c39530f3312e")
assert len(inverse["edits"])==5
for e in inverse["edits"]:
    assert got.count(e["before"])==e["count"]==1;got=got.replace(e["before"],e["after"],1)
assert got==after and after.encode()==(BASE/"compare.py").read_bytes()
for e in reversed(inverse["edits"]):
    assert got.count(e["after"])==1;got=got.replace(e["after"],e["before"],1)
assert got==before
for name,p in expected["inputs"].items():
    b=(SOURCE/name).read_bytes();assert pin(b)=={k:p[k]for k in pin(b)}
    create(BASE/"inputs"/name,b)
argv=[sys.executable,"-I","-S","-B",str(BASE/"compare.py"),"--inputs",str(BASE/"inputs"),"--output",str(BASE/"result")]
actual=subprocess.run(argv,capture_output=True,timeout=180)
create(BASE/"runner.stdout",actual.stdout);create(BASE/"runner.stderr",actual.stderr)
receipt=dict(schema="heptatorch.root-exact2077-full17-replay.v1",argv=argv,exit_code=actual.returncode,stdout=pin(actual.stdout),stderr=pin(actual.stderr),stdout_text=actual.stdout.decode(),stderr_text=actual.stderr.decode(),complete_five_edit_forward_inverse=True,original_comparator=pin(before.encode()),current_comparator=pin(after.encode()),inputs={k:{x:v[x]for x in pin(b"")}for k,v in expected["inputs"].items()},new_Torch_executed=False,new_native_executed=False,full_installed_body_custody_replayed=False,formal_admission=False)
if actual.returncode==0:
    r=(BASE/"result/report.json").read_bytes();d=(BASE/"result/differences.json").read_bytes()
    receipt.update(report=pin(r),differences=pin(d))
    assert pin(r)=={k:expected["report"][k]for k in pin(r)} and pin(d)=={k:expected["differences"][k]for k in pin(d)}
    receipt.update(complete_report_byte_equal_original=True,complete_differences_byte_equal_original=True)
create(BASE/"root-result.json",(json.dumps(receipt,indent=2,sort_keys=True)+"\n").encode())
print(json.dumps({k:v for k,v in receipt.items()if k not in("stdout_text","stderr_text","inputs")},sort_keys=True))
assert actual.returncode==0 and actual.stderr==b"",receipt
