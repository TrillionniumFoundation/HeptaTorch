import hashlib,json
from pathlib import Path
b=Path(__file__).resolve().parent
p=b/"package"
assert not p.exists()
rraw=(b/"assembled/review.json").read_bytes();r=json.loads(rraw)
assert hashlib.sha256(rraw).hexdigest()=="f75924e221f6170a33c15e14795d05a8cdd9db7c333dae9ff5b569eca21b56a5"
def create(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():assert path.read_bytes()==raw;return
    with path.open("xb")as f:f.write(raw)
create(p/"complete-review.json",rraw)
create(p/"publication-manifest.json",(b/"publication-manifest.json").read_bytes())
for role in("complete_inputs","generated_files"):
    for n,v in r[role].items():
        raw=v["text"].encode();assert len(raw)==v["bytes"]and hashlib.sha256(raw).hexdigest()==v["sha256"]
        create(p/"files"/n,raw)
for n,v in r["binary_inputs"].items():
    raw=Path("/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace/evidence/combined2044-native-v1/combined2044-complete.tar.xz").read_bytes()
    assert len(raw)==v["bytes"]and hashlib.sha256(raw).hexdigest()==v["sha256"]
    create(p/"files"/n,raw)
print(json.dumps({"status":"PASS_EXACT_SOURCE_RESTORATION","workflow_inputs":len(r["exact33_input_manifest"]),"published_files":len(r["generated_files"])}))
