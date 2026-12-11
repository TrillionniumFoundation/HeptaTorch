#!/usr/bin/env python3
"""Read the completed recorded input map using its exact original Inputs class; no qualification is run."""
import ast,hashlib,json,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";Q=R/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2"
O=B/"logsoftmax1257-publication-recorded-input-identity-diagnosis-v1"
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(Q/"run.py").read_bytes();assert sha(raw)=="67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760"
source=raw.decode();lines=source.splitlines(keepends=True);nodes={n.name:n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
selected={}
for name in("require","Inputs"):
 n=nodes[name];selected[name]="".join(lines[n.lineno-1:n.end_lineno])
env=dict(Path=Path,stat=stat,sha=sha)
exec(compile(selected["require"]+"\n"+selected["Inputs"],str(Q/"run.py"),"exec",dont_inherit=True,optimize=0),env)
im=B/"logsoftmax1257-runtime-scoped-input-source-v2/profile-1/input-manifest.json"
imb=im.read_bytes();assert sha(imb)=="7d7e7efd4ddcceb1ddde757217ecd5cee3eadf6790076bc467d93604af117819"
values=json.loads(imb);assert len(values)==1795
capture=env["Inputs"]();noncanonical=[]
for path,row in values.items():
 p=Path(path);s=p.lstat();b=capture.bind(p,row["sha256"])
 assert len(b)==row["bytes"] and stat.S_IMODE(s.st_mode)==row["mode"]
 if p.resolve(strict=True)!=p or s.st_nlink!=1 or not stat.S_ISREG(s.st_mode):
  noncanonical.append(dict(path=path,canonical_path=str(p.resolve(strict=True)),regular=stat.S_ISREG(s.st_mode),symlink=p.is_symlink(),nlink=s.st_nlink,bytes=len(b),mode=stat.S_IMODE(s.st_mode),sha256=sha(b)))
assert capture.files==values;capture.finish();assert capture.files==values
r=dict(status="PASS_ALL1795_ORIGINAL_INPUTS_CLASS_FULL_BYTES_ONLY",input_manifest_sha256=sha(imb),input_files=len(values),
 original_runner_sha256=sha(raw),whole_original_Inputs_sha256=sha(selected["Inputs"].encode()),whole_original_require_sha256=sha(selected["require"].encode()),
 stricter_packager_identity_exceptions=noncanonical,all_exact_original_predicates_pass=True,original_recorded_complete_map_equal=True,
 source_or_native_qualification_executed=False,Torch_executed=False,compiler_executed=False,source_files_changed=False)
O.mkdir(exist_ok=False)
(O/"original-Inputs.py").write_text(selected["require"]+"\n"+selected["Inputs"])
(O/"report.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps(r,sort_keys=True),flush=True)
