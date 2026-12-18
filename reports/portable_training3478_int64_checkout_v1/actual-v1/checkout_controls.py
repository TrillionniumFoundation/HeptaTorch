"""Finite admission controls for the new checkout entry; no numerical claims."""
import hashlib,importlib.util,json,os,shutil,stat
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-checkout-entry-c10d-v38")
REPO=ROOT/"repository"
MODULE=REPO/"tools/current_runtime/portable_training3478_int64_checkout_v1"
OUT=ROOT/"controls"
OUT.mkdir(exist_ok=False)
spec=importlib.util.spec_from_file_location("checkout_entry_controls",MODULE/"source.py")
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
manifest,original=M.inputs(REPO)
copy=OUT/"private-checkout"
for row in manifest["files"]:
 p=copy/row["path"];p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:os.fchmod(f.fileno(),0o644);f.write((REPO/row["path"]).read_bytes())
_,private_before=M.inputs(copy)
records=[]
def reject(name,fn):
 caught=None
 try:fn()
 except (AssertionError,FileNotFoundError,ValueError) as exc:caught={"type":type(exc).__name__,"message":str(exc)}
 if caught is None:raise AssertionError("admission control accepted: "+name)
 records.append(dict(name=name,rejected=caught,native_or_Torch_executed=False))
target=copy/manifest["files"][0]["path"]
old=target.read_bytes()
target.write_bytes(old+b"\n")
reject("complete_changed_source_bytes",lambda:M.inputs(copy))
target.write_bytes(old)
target.chmod(0o600)
reject("source_creation_mode_drift",lambda:M.inputs(copy))
target.chmod(0o644)
link=OUT/"second-link.py";os.link(target,link)
reject("multiple_physical_links",lambda:M.inputs(copy));link.unlink()
target.unlink();target.symlink_to(REPO/manifest["files"][0]["path"])
reject("source_symlink_even_with_same_bytes",lambda:M.inputs(copy));target.unlink()
reject("complete_source_role_missing",lambda:M.inputs(copy))
with target.open("xb") as f:os.fchmod(f.fileno(),0o644);f.write(old)
_,private_after=M.inputs(copy)
existing=OUT/"existing-output";existing.mkdir();(existing/"original").write_bytes(b"preserve failed or successful original\n")
reject("existing_output_never_reused",lambda:M.output_path(existing,[MODULE]))
if (existing/"original").read_bytes()!=b"preserve failed or successful original\n":raise AssertionError("original output changed")
root=OUT/"fixed-input-root";root.mkdir()
reject("output_inside_input_package",lambda:M.output_path(root/"new-child",[root]))
if (root/"new-child").exists():raise AssertionError("input-root refusal created output")
slink=OUT/"output-parent-link";slink.symlink_to(root,target_is_directory=True)
reject("symlink_output_parent",lambda:M.output_path(slink/"new-child",[MODULE]))
if (root/"new-child").exists():raise AssertionError("symlink refusal created output")
_,after=M.inputs(REPO)
if after!=original:raise AssertionError("any original fixed source physical identity changed")
report=dict(schema="heptatorch.checkout-e891.admission-controls.v1",
 status="PASS_FINITE_SOURCE_ENTRY_ADMISSION_CONTROLS_ONLY",
 complete_source_files=44,positives=3,rejections=len(records),
 positive_controls=["complete_original44_inputs","complete_private44_copy","restored_private44_inputs"],
 all_rejections=records,original_inputs_before=original,original_inputs_after=after,
 native_or_Torch_executed=False,whole_PyTorch_qualification=False,
 scope="Input/output admission only; complete source execution has separate original process evidence.")
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k]for k in ("status","complete_source_files","positives","rejections","native_or_Torch_executed")},sort_keys=True),flush=True)
