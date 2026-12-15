import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
out=Path("/home/qian-qi/heptatorch-1b03-add-ci-builder-gc-source-v1");out.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();(out/"inputs.json").write_bytes(raw);payload=json.loads(raw)
adapter=out/"build.py";adapter.write_text(payload["adapter"]);ast.parse(adapter.read_bytes())
repo=Path("/home/qian-qi/heptatorch-1b03-cross-add224-gc-source-v1/source")
inventory=Path("/data/heptatorch-1b03-unified2191-build-v1/fresh-build-inventory.json")
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"mode":stat.S_IMODE(a.st_mode)}
before={str(p):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
assert pin(inventory)["sha256"]=="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
spec=importlib.util.spec_from_file_location("root_actual_add_ci_build_source",adapter)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
path,derived,namespace,proof=m.derive(repo,inventory);ast.parse(derived)
assert proof["whole_original_builder_inverse"]and proof["complete527_parent_bytes_modes_physical_census_preserved"]and proof["complete_source_tool_compile_link_and_129_artifact_predicates_preserved"]
assert proof["original_derived_sha256"]=="6957b2d65b35e5faa14447d46a2bf9200406d4d2654aca55e492e57f5706bad6"
after={str(p):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()};assert before==after
report={"status":"PASS_COMPLETE_ADD_CI_BUILDER_SOURCE_INVERSE_ONLY","native_compiled":False,"native_executed":False,"Torch_executed":False,
"numerical_cases_qualified":0,"source_files":len(before),"all_original_sources_unchanged":True,"adapter":pin(adapter),"parent_inventory":pin(inventory),"proof":proof,
"original2280_release_failure_is_retained":True,"corrected2281_source_pinned":True,"full_runtime_qualification_pending":True}
(out/"source-inventory.json").write_text(json.dumps(before,sort_keys=True,indent=2)+"\n")
(out/"source-validation.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
(out/"validate.py").write_text(sys.argv[1]);print(json.dumps(report,sort_keys=True))
