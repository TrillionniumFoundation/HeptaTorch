from pathlib import Path
import json,shutil,hashlib
R=Path("/run/heptatorch-scalar67-legacy-regressions-v1");R.mkdir(exist_ok=False)
P=R/"package";P.mkdir()
B=Path("/run/heptatorch-scalar66-joint3815-regression-v1/package")
T=Path("/run/heptatorch-optimizer-step64-workbench-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for n in ("public48","wide8","beta27","boundary88"):
 shutil.copytree(B/"basis"/n,P/"basis"/n)
 shutil.copytree(B/"basis"/n,P/n)
shutil.copy2(B/"basis-process.py",P/"basis-process.py")
(P/"preparation").mkdir()
for n in ("run_all.py","admission.py"):
 shutil.copy2(B/n,P/"preparation"/("basis-joint3815-"+n))
shutil.copy2(B/"boundary88/run_native.py",P/"preparation/basis-joint3815-boundary-run_native.py")
old=json.loads((B/"candidate.json").read_bytes())
c=dict(schema="heptatorch.scalar67.legacy-regression-admission.v1",
 source=pin((T/"source-v3/aggregate.hepta").read_bytes()),
 parent=old["parent"],
 native=pin((T/"native-v2/build/native-first/heptatorch").read_bytes()),
 pair=pin((T/"native-v2/build/paired.json").read_bytes()),
 build_report=pin((T/"native-v2/report.json").read_bytes()),
 cold_index=pin((T/"complete-native-archive-v1/archive-index.json").read_bytes()),
 supervisor=old["supervisor"],references=old["references"],original_limits=old["original_limits"],
 original_root=str(T),original_build_basis="/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base",
 original_parent_root="/run/heptatorch-scalar66-powcompat3811-v1",
 cold_file_count=1225,cold_materialized_bytes=319770636,
 protocols=["HTOPT065","HTOPT066"],existing_build_recompiled=False)
(P/"candidate.json").write_text(json.dumps(c,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(root=str(R),files=sum(p.is_file()for p in P.rglob("*")),source=c["source"],native=c["native"]),sort_keys=True))
