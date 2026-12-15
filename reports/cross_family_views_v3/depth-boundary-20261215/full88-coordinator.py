import hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4");root.mkdir(exist_ok=False);os.umask(0o077)
raw=sys.stdin.buffer.read();payload=json.loads(raw);(root/"payload.json").write_bytes(raw);(root/"producer.py").write_text(sys.argv[1])
a=(root/"quiet.stdout").open("xb");b=(root/"quiet.stderr").open("xb");os.dup2(a.fileno(),1);os.dup2(b.fileno(),2)
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
report=dict(status="STAGING",schema="heptatorch.cross-family88.full-native-and-raw-supervision.v3",runtime_qualified=False)
disk=os.statvfs(root);report["initial_available_bytes"]=disk.f_bavail*disk.f_frsize
assert report["initial_available_bytes"]>=12<<30,"12GiB independent-root capacity before staging"
try:
 source=root/"tests/cross_family_views_v3";source.mkdir(parents=True)
 for name,text in payload["files"].items():
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);p.chmod(0o400);compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
 frozen=Path("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v2/tests/cross_family_views_v1")
 for name in payload["files"]:
  original_name={"frozen/build_binding_v2.py":"build_binding.py","frozen/execution_support_v2.py":"execution_support.py"}.get(name,name)
  if name not in("build_binding.py","execution_support.py"):assert (source/name).read_bytes()==(frozen/original_name).read_bytes(),name
 sys.path.insert(0,str(source));import cases,support,custody,build_binding,reference_binding,execution_support as X,gate,execution_adapter
 report["entire_original88_numerical_owner_release_and_reference_producers_unchanged"]=True
 report["complete_build_reader_inverse"]=build_binding.derive()[2];report["complete_execution_support_inverse"]=X.DERIVATION
 recipes=b"".join(cases.canonical(x)+b"\n"for x in cases.rows())
 assert len(recipes)==196274 and sha(recipes)=="010ae0d7b908d8a43ef42e1146768e08f2ad88f39001722b52d225e38156e969"
 (source/"recipes.jsonl").write_bytes(recipes);(source/"recipes.jsonl").chmod(0o400)
 report["producer_files"]=X.producer_inventory();report["source_derivation"]=gate.ADMISSION
 report["execution_derivations"]={role:execution_adapter.derive(role)[1]for role in execution_adapter.PINS}
 prior=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source")
 original=prior/"tests/typed_view_vjp_common_v1";gate.framework(original)
 supervisor=prior/"tests/current_runtime_process.py";assert sha(supervisor.read_bytes())=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
 process=support.load(supervisor,"cross88_original_supervisor")
 binary=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch")
 build=binary.parent/"build.json";reference=Path("/data/heptatorch-1b03-cross217220-reference88-v1")
 report["status"]="FULL_BEFORE_BINDING";save(root/"report.json",report)
 bindings=build_binding.bind_current(build,binary);save(root/"complete-cold-pair-and-build-before.json",bindings)
 refs=reference_binding.bind(reference);save(root/"complete-reference-before.json",refs)
 report["before_build"]=custody.identity(root/"complete-cold-pair-and-build-before.json");report["before_reference"]=custody.identity(root/"complete-reference-before.json")
 output=Path("/home/qian-qi/heptatorch-1b03-cross217220-qualification2230-v4")
 argv=["/usr/bin/python3.12","-I","-S","-B",str(source/"run.py"),"--binary",str(binary),"--build-report",str(build),"--reference",str(reference),"--original-package",str(original),"--supervisor",str(supervisor),"--output",str(output)]
 folder=root/"processes/full88";folder.mkdir(parents=True);report["status"]="RUNNING_FULL88";save(root/"report.json",report)
 result=process.execute(argv,folder,7200,cwd=prior,mirror_stderr=False);report["process"]=result
 assert result["started"]and result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]and not result.get("timed_out")and not result.get("execution_error")and not result["forced_cleanup"]and not result["cleanup_errors"]and not result["running_descendants_after_cleanup"],result
 for ch in("stdout","stderr"):assert custody.identity(folder/("runner."+ch))==dict(bytes=result[ch+"_bytes"],sha256=result[ch+"_sha256"])
 actual=json.loads((output/"report.json").read_bytes());assert actual["status"]=="PASS_SUPERVISED_TYPED_BACKWARD88_WITH_COMPLETE_RAW_REPLAY",actual["status"]
 assert report["producer_files"]==X.producer_inventory()
 report.update(status="PASS_COMPLETE_MIXED88_NATIVE_AND_RAW_REPLAY",qualification=custody.identity(output/"report.json"),actual_counts=actual["actual_counts"],runtime_qualified=True,full_pytorch_rewrite_complete=False)
except BaseException as e:report.update(status="FAIL",error=str(e),traceback=traceback.format_exc());raise
finally:save(root/"report.json",report)
