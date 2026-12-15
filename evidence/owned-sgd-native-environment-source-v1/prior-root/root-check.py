#!/usr/bin/env python3
"""ROOT full native45 synchronization and fresh99 source-only verification."""
import hashlib,json,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
ORIGINAL=Path("/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd_provenance_fix_v1/native-sync/sealed-review.json")
STAGE=Path("/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd_native99_recovered_v1")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def create(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(b)
def run(name,argv):
    p=subprocess.run(argv,capture_output=True,timeout=180)
    create(BASE/(name+".stdout"),p.stdout);create(BASE/(name+".stderr"),p.stderr)
    return dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_text=p.stdout.decode(),stderr_text=p.stderr.decode())
raw=ORIGINAL.read_bytes()
assert pin(raw)==dict(bytes=1397093,sha256="f89482f817fee60108cb2bb80afd09fdbac49494d51523862263a1ed3781fb68",git_blob_sha1="84c839d8c85366339e8ed209fd463fdce2946431")
value=json.loads(raw);expected=json.loads((BASE/"expected.json").read_bytes())
create(BASE/"native-sync/complete-review.json",raw)
rows={}
for path,row in value["files"].items():
    before,after=row["before"],row["after"]
    assert pin(before["text"].encode())=={k:expected["original45"][path][k]for k in pin(b"")}
    b=after["text"].encode();p=pin(b)
    assert p=={k:after[k]for k in p}=={k:expected["source45"][path][k]for k in p}
    create(BASE/"native-sync/repository"/path,b);rows[path]=p
for path,row in value["reference_complete_sources"].items():
    b=row["text"].encode();p=pin(b)
    assert p=={k:row[k]for k in p}==expected["reference19"][path]
    create(BASE/"repository"/path,b)
table=json.loads((BASE/"native-sync/repository/tests/successor2044_owned_sgd_v1/source-contract.json").read_bytes())
for path,row in table["repository_inputs"].items():
    b=(STAGE/path).read_bytes();p=pin(b)
    assert p=={k:row[k]for k in p}
    e=expected["current54"][path];assert p["git_blob_sha1"]==e["sha"] and p["bytes"]==e["size"]
    create(BASE/"native-sync/repository"/path,b);rows[path]=p
assert len(rows)==99
inverse=run("inverse",[sys.executable,"-I","-B",str(BASE/"check-native-sync.py")])
assert inverse["exit_code"]==0 and inverse["stderr"]["bytes"]==0,inverse
assert (BASE/"native-sync/sealed-review.json").read_bytes()==raw
helper="tools/ci/successor2044_owned_sgd_v1/verify_ci.py"
before=run("before",[sys.executable,"-I","-S","-B",str(BASE/"native-sync/repository"/helper),"--repository",str(BASE/"native-sync/repository"),"--root",str(BASE/"before-result"),"--expected-contract-sha256","5f2e641defe836002a9cf55d7a3ffabbb2a6c442adb156f18f59f7ad7f2a1abe","--expected-self-sha256","68be873878c48eb768120f7c7c63e326d199cbe8199f363e8a85e142c2d0bd0e","--phase","before"])
assert before["exit_code"]==0 and before["stderr"]["bytes"]==0,before
actual=(BASE/"before-result/source-inputs-before.json").read_bytes();j=json.loads(actual)
assert len(j["complete_records"])==99 and len(j["Python_AST_and_compile_only"])==69
assert {k:{x:v[x]for x in pin(b"")}for k,v in j["complete_records"].items()}==rows
report=dict(schema="heptatorch.root-owned-sgd-native45-source-verification.v1",status="PASS_COMPLETE45_AND_FRESH99_SOURCE_ONLY",parent_head=expected["parent_head"],full_review=pin(raw),full_review_byte_equal_original=True,complete_source_count=99,complete_source_bytes=sum(p["bytes"]for p in rows.values()),source_pins=rows,actual_processes=[inverse,before],before_report=pin(actual),local_static_result=value["local_static_result"],original_reference19_bound_current=True,all54_ancestors_bound_current=True,Torch_executed=False,native_executed=False,actual_native16=None,actual_long5=None,Version_exceptions_allowed=0)
create(BASE/"root-result.json",(json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
print(json.dumps({k:v for k,v in report.items()if k not in("source_pins","actual_processes")},sort_keys=True))
