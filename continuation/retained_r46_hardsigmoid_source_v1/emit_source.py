"""Bounded raw-source readback; un-emitted files retain explicit complete local identities."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
P=Path(__file__).absolute().parent
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--scope",required=True);a=ap.parse_args()
scope=Path(a.scope);assert scope.is_absolute()and scope.resolve(strict=True)==scope and not any(p.is_symlink()for p in(scope,*scope.parents))
path=P/"helpers/emit_complete_outputs.py";raw=path.read_bytes()
assert len(raw)==16093 and hashlib.sha256(raw).hexdigest()=="337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"
spec=importlib.util.spec_from_file_location("_retained_source_original_emitter",path);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
priority=("tools/current_runtime/source/units/scan3920v1_01.hepta","tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta","tools/current_runtime/build.py")
roles=[("source-recovery-summary","recovered/summary.json"),("source-readback-index","source-readback-index.json"),("source-scan3920v1-01","recovered/source70/"+priority[0]),("source-fill-extra1","recovered/source70/"+priority[1]),("source-current-builder","recovered/source70/"+priority[2]),("source-stdout","source.stdout"),("source-stderr","source.stderr"),("source-exit","source.exit"),("source-outer-receipt","driver/runner.json"),("source-restore-report","recovered/original-restore/REPORT.json"),("source-restore-receipt","recovered/restore-process/runner.json"),("source-restore-stdout","recovered/restore-process/runner.stdout"),("source-restore-stderr","recovered/restore-process/runner.stderr")]
selected={name for role,name in roles};indexed=[]
for root in("recovered/source70","recovered/hardsigmoid-client14","recovered/toolchain"):
 directory=scope/root
 if directory.exists():
  for p in sorted(directory.rglob("*")):
   if p.is_file()or p.is_symlink():
    name=p.relative_to(scope).as_posix();_,fact=E.read_complete(p)
    indexed.append(dict(relative_path=name,fact=fact,console_body_mode="SEPARATE_ROLE_REQUESTED"if name in selected else"INDEX_ONLY_BY_SELECTION",raw_console_body_is_not_claimed_by_this_index=True))
for name in("recovered/report.json","recovered/complete-current-readback.json","recovered/invocation.json","recovered/original-restore/ORIGINAL_FILES.json","recovered/original-restore/RESTORED_FILES.json","recovered/original-restore/complete-evidence.tar.xz"):
 p=scope/name
 if p.exists():
  _,fact=E.read_complete(p);indexed.append(dict(relative_path=name,fact=fact,console_body_mode="INDEX_ONLY_BY_SELECTION",raw_console_body_is_not_claimed_by_this_index=True))
E.save(scope/"source-readback-index.json",(json.dumps(dict(schema="heptatorch.retained-r46.bounded-source-readback-index.v1",complete_local_identities=indexed,unemitted_raw_files_are_not_claimed_console_whole_reads=True),sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
receipt=E.emit_complete_or_index(scope,tuple(roles),sys.stdout.buffer)
assert receipt["console_bytes_limit"]==2*1024*1024
E.save(scope/"emission-index.json",(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
