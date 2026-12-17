from pathlib import Path
import ast,base64,hashlib,json,os,shutil,sys
payload=json.load(sys.stdin)
root=Path("/data/heptatorch-zero-overlap2841-c10d-v1")
root.mkdir(parents=True,exist_ok=False)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
for item in payload["files"]:
    raw=base64.b64decode(item["base64"],validate=True)
    actual=identity(raw)
    assert actual["bytes"]==item["bytes"] and actual["sha256"]==item["sha256"]
    path=root/item["target"];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
for name,text in payload["written"].items():
    path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(text.encode())
fixture=root/"fixture/zero-positive-overlap4.py";basis=root/"fixture/basis-double-zero12.py"
inverse=fixture.read_text()
for change in reversed(payload["replacements"]):
    assert inverse.count(change["new"])==change.get("count",1)
    inverse=inverse.replace(change["new"],change["old"])
assert inverse.encode()==basis.read_bytes()
proof=dict(schema="heptatorch.zero-positive-overlap4.source.v1",status="PASS_COMPLETE_ORIGINAL_FIXTURE_SOURCE_INVERSE_ONLY",
    basis={k:v for k,v in identity(basis.read_bytes()).items() if k!="git_blob_sha"},
    candidate={k:v for k,v in identity(fixture.read_bytes()).items() if k!="git_blob_sha"},
    replacements=[dict(**x, count=x.get("count",1)) for x in payload["replacements"] if "count" not in x]
        +[x for x in payload["replacements"] if "count" in x],
    numerical_Owner_Version_retained_and_lifecycle_assertions_relaxed=False,
    native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
proof["replacements"]=[{**x,"count":x.get("count",1)} for x in payload["replacements"]]
(root/"fixture/source-inverse.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
records=[]
for path in sorted(root.rglob("*")):
    if path.is_file():
        if path.suffix==".py":ast.parse(path.read_bytes(),filename=str(path))
        records.append(dict(path=str(path.relative_to(root)),**identity(path.read_bytes())))
(root/"source-preparation.json").write_text(json.dumps(dict(status="PASS_SOURCE_MATERIALIZATION_AND_PYTHON_SYNTAX_ONLY",files=records,
    native_executed=False,Torch_executed=False),sort_keys=True,indent=2)+"\n")
old=Path("/data/heptatorch-view2831-c10d/original-cold/cold-support")
print(json.dumps(dict(root=str(root),files=records,support_files=[str(p.relative_to(old)) for p in old.rglob("*") if p.is_file()],
    free_bytes=shutil.disk_usage("/data").free),sort_keys=True),flush=True)
