#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,json,shutil,stat
B=Path("/tmp/heptatorch-root-unified3124-r116-restored")
R=Path("/tmp/heptatorch-root-unified3128-r117-v1");R.mkdir(exist_ok=False)
P=R/"repository";shutil.copytree(B/"repository",P)
A=Path("/workspace/scratch/26f138161a0c/unified3128-r117-inputs");A.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
packet=json.loads(Path("/workspace/scratch/26f138161a0c/unified3124-r116-results/mixed3122-source-packet.json").read_bytes())
for row in packet["files"]:
 raw=row["content"].encode();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole immutable mixed source")
 p=P/row["path"];need(not p.exists(),"new scoped mixed source");p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
D=P/"tools/current_runtime/unified3128_v1";D.mkdir()
comp=Path("/workspace/scratch/26f138161a0c/unified3124-r116-results/compose3128.py").read_bytes();ast.parse(comp);(D/"compose.py").write_bytes(comp)
basis=B/"repository/tools/current_runtime/unified3124_v2"
for name in ["build.py","basis-paired2806.py","build-dependencies.json"]:(D/name).write_bytes((basis/name).read_bytes())
proof=json.loads((basis/"paired-build-inverse.json").read_bytes())
for e in proof["edits"]:e["after"]=e["after"].replace("3124","3128").replace("unified3128-v2","unified3128-v1").replace("unified3128.paired-build.v2","unified3128.paired-build.v1")
proof["schema"]="heptatorch.unified3128.paired-whole-inverse.v1"
original=(D/"basis-paired2806.py").read_text();derived=original
for e in proof["edits"]:
 need(derived.count(e["before"])==e["count"] and e["after"] not in derived,"exact original builder scope edits");derived=derived.replace(e["before"],e["after"])
inverse=derived
for e in reversed(proof["edits"]):need(inverse.count(e["after"])==e["count"],"exact builder inverse");inverse=inverse.replace(e["after"],e["before"])
need(inverse==original,"complete original paired builder unchanged predicates");ast.parse(derived)
(D/"paired-build-derived.py").write_text(derived);proof["derived"]=pin(derived.encode());dump(D/"paired-build-inverse.json",proof)
files={str(p.relative_to(P)):pin(p.read_bytes()) for p in sorted(P.rglob("*")) if p.is_file()}
dump(D/"inputs-lock.json",dict(schema="heptatorch.unified3128.complete-inputs.v1",files=files))
shutil.copy2(B/"parent3112.hepta",R/"parent3112.hepta");shutil.copy2(B/"original-process.py",R/"original-process.py")
source_files=[dict(path=str(p.relative_to(P)),content=p.read_text(),**pin(p.read_bytes())) for p in sorted(D.iterdir()) if p.is_file()]
dump(A/"source-inputs.json",source_files)
dump(A/"source-setup.json",dict(schema="heptatorch.unified3128.source-setup.v1",all_source_inputs=len(files),all_mixed_sources_whole_SHA_verified=True,whole_original_paired_builder_inverse=True,changed_only_original_paired_scope=len(proof["edits"]),parent=pin((R/"parent3112.hepta").read_bytes()),all_predecessor142_source_bytes_unchanged=all((P/p.relative_to(B/"repository")).read_bytes()==p.read_bytes() for p in (B/"repository").rglob("*") if p.is_file()),source_files=[{k:r[k] for k in ("path","bytes","sha256")} for r in source_files],actual_source_gate_executed=False))
print(json.dumps(dict(root=str(R),source_setup=pin((A/"source-setup.json").read_bytes()),new_source_files=len(source_files),whole_input_files=len(files)),sort_keys=True),flush=True)
