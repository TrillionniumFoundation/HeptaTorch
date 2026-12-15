#!/usr/bin/env python3
"""ROOT independent complete-source reconstruction and bridge-only checks."""
import hashlib,json,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
ORIGINAL=Path("/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd_provenance_fix_v1")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def create(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(b)
def run(name,argv):
    p=subprocess.run(argv,capture_output=True,timeout=180)
    create(BASE/(name+".stdout"),p.stdout);create(BASE/(name+".stderr"),p.stderr)
    return dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_text=p.stdout.decode(),stderr_text=p.stderr.decode())
raw=(ORIGINAL/"sealed-reference-fix-review.json").read_bytes()
assert pin(raw)==dict(bytes=3050693,sha256="85c6233cb0e6321f43e7771fadc1e24ce2be4240776d80eb877b942c786d9d46",git_blob_sha1="43029bf29b1197b71730973a906fece206b4ad91")
review=json.loads(raw);expected=json.loads((BASE/"parent-tree-and-source.json").read_bytes())
assert expected["head"]=="6a2a951f3475aad00dce032b02a6b7e35ccd45af"
create(BASE/"complete-reference-fix-review.json",raw)
rows={}
for path,item in review["files"].items():
    old=item["before"];new=item["after"];parent=expected["current_tree_inputs"][path]
    assert pin(old["text"].encode())=={k:old[k]for k in pin(b"")}
    assert parent["sha"]==old["git_blob_sha1"] and parent["size"]==old["bytes"] and parent["mode"]=="100644"
    b=new["text"].encode();p=pin(b)
    assert p=={k:new[k]for k in p}==expected["new_source_manifest"][path]
    create(BASE/"repository"/path,b);rows[path]=p
for path,item in review["repository_inputs"].items():
    b=item["text"].encode();p=pin(b);parent=expected["current_tree_inputs"][path]
    assert p=={k:item[k]for k in p}
    assert parent["sha"]==p["git_blob_sha1"] and parent["size"]==p["bytes"]
    create(BASE/"repository"/path,b);rows[path]=p
assert len(rows)==30
inverse=run("inverse",[sys.executable,"-I","-S","-B",str(BASE/"check-full-inverse.py")])
assert inverse["exit_code"]==0 and inverse["stderr"]["bytes"]==0,inverse
assert (BASE/"sealed-reference-fix-review.json").read_bytes()==raw
ci="tools/ci/successor2044_owned_sgd_reference_v1/verify_ci.py"
contract="tests/successor2044_owned_sgd_reference_v1/source-contract.json"
before=run("before",[sys.executable,"-I","-S","-B",str(BASE/"repository"/ci),"--repository",str(BASE/"repository"),"--root",str(BASE/"before-result"),"--expected-contract-sha256",rows[contract]["sha256"],"--expected-self-sha256",rows[ci]["sha256"],"--phase","before"])
assert before["exit_code"]==0 and before["stderr"]["bytes"]==0,before
mechanic=run("mechanical",[sys.executable,"-I","-S","-B",str(BASE/"mechanical-checker.py"),"--repository",str(BASE/"repository"),"--output",str(BASE/"mechanical-result")])
assert mechanic["exit_code"]==0 and mechanic["stderr"]["bytes"]==0,mechanic
result=dict(schema="heptatorch.root-owned-sgd-return-capture-source-check.v1",status="PASS_SOURCE_AND_MECHANICAL_ONLY",parent_head=expected["head"],source_count=30,source_bytes=sum(p["bytes"]for p in rows.values()),sources=rows,complete_inverse=review["complete_inverse_verification"],whole_inverse_result_equal_original=True,actual_processes=[inverse,before,mechanic],before_report=pin((BASE/"before-result/before.json").read_bytes()),mechanical_report=pin((BASE/"mechanical-result/report.json").read_bytes()),original24_numeric_source_unchanged=True,original5_schedules_unchanged=True,Torch_executed=False,native_executed=False,qualification=False)
create(BASE/"root-result.json",(json.dumps(result,indent=2,sort_keys=True)+"\n").encode())
print(json.dumps({k:v for k,v in result.items()if k not in("sources","actual_processes")},sort_keys=True))
