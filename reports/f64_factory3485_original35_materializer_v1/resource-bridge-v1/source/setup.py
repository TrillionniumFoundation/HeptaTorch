from pathlib import Path
import hashlib,json,shutil,importlib.util,sys,stat
ROOT=Path("/dev/shm/heptatorch-materializer-resource-bridge-c10d-v2")
PARENT=Path("/dev/shm/heptatorch-materializer-generator-bridge-c10d-v4/repository")
RES=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def main():
 assert not ROOT.exists();ROOT.mkdir()
 repo=ROOT/"repository";shutil.copytree(PARENT,repo)
 (ROOT/"basis").mkdir()
 p=repo/"tools/current_runtime/successor_admission/command_routes.py"
 shutil.copy2(p,ROOT/"basis/parent-generated-command-routes.py");p.unlink()
 pack=repo/"tools/current_runtime/f64_factory3485_original35_materializer_v1"
 for name in ("derive.py","prepare_execution.py","README.md"):
  shutil.copy2(pack/name,ROOT/"basis"/("parent-"+name))
 shutil.copy2(repo/"tests/f64_factory3485_original35_materializer_v1/controls.py",ROOT/"basis/parent-materializer-controls.py")
 p=RES/"repository/tools/current_runtime/f64_factory3485_resource37_v1/resource37.py"
 s=importlib.util.spec_from_file_location("_resource37_complete_locked_basis",p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
 rows=[]
 for origin in m.source_paths():
  original=origin.relative_to(RES/"repository").as_posix()
  relative="tools/current_runtime/f64_factory3485_original35_materializer_v1/resource-basis/repository/"+original
  raw=origin.read_bytes();dest=repo/relative
  assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(origin,dest)
  st=dest.lstat();assert st.st_nlink==1 and stat.S_ISREG(st.st_mode)
  rows.append(dict(path=relative,original_path=original,**pin(raw),mode=stat.S_IMODE(st.st_mode)))
 rows.sort(key=lambda x:x["path"])
 value=dict(schema="heptatorch.final3485.materializer-resource-source-inputs.v1",
  source=dict(bytes=11582508,sha256=m.SOURCE),canonical=dict(bytes=2664217,sha256=m.CANONICAL),
  resource37_commit="3e2dc10080b1a630577c97329498131269f23d48",
  audit_commit="0cba3cc04d06636cc7b7b67121959d557da27352",
  resource_basis_relative="tools/current_runtime/f64_factory3485_original35_materializer_v1/resource-basis/repository",
  files=rows,complete_resource37_and_actual_audit_sources=True,
  every_basis_file_copied_byte_exact=True,source_only=True,numerical_qualification_transferred=False)
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode();(pack/"resource-inputs.json").write_bytes(raw)
 for name in ("prepare_execution.py","runtime.py","transition.py","actual-source-partition.json"):
  dest=ROOT/"source-join-inputs"/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(RES/"source-join-inputs"/name,dest)
 (ROOT/"source-inputs").mkdir()
 for name in ("actual3485.hepta","canonical800.hepta"):shutil.copy2(RES/"source-inputs"/name,ROOT/"source-inputs"/name)
 for name in ("full_join.py","run_full_join.py","controls.py"):
  shutil.copy2(RES/name,ROOT/"basis"/("resource37-"+name))
 shutil.copy2(Path(__file__),ROOT/"setup.py")
 receipt=dict(status="PASS_EXACT_FIXED_RESOURCE37_SOURCE_CLOSURE_COPY_ONLY",root=str(ROOT),
  files=len(rows),file_bytes=sum(x["bytes"] for x in rows),lock=pin(raw),
  no_original_dependencies_overwritten=True,
  relocated_full_source_closure=True,resource_source_proof_executed=False,
  native_executed=False,Torch_executed=False)
 (ROOT/"setup.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
 print(json.dumps(receipt,sort_keys=True))
if __name__=="__main__":main()
