import hashlib,json,sys,traceback,types,time
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
request_raw=sys.stdin.buffer.read();request=json.loads(request_raw)
root=Path(request["root"]);root.mkdir(parents=True,exist_ok=False)
(root/"request-package.json").write_bytes(request_raw)
repo=root/"repository";records={}
def bind(path,expected=None):
 path=Path(path);assert path.is_absolute() and path.resolve()==path and path.stat().st_nlink==1
 before=path.stat();raw=path.read_bytes();after=path.stat()
 fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(before,k)==getattr(after,k) for k in fields)
 digest=sha(raw);assert expected is None or expected==digest,(str(path),digest,expected)
 value=dict(bytes=len(raw),sha256=digest)
 assert str(path) not in records or records[str(path)]==value
 records[str(path)]=value;return raw
for rel,text in request["files"].items():
 p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(text.encode())
 assert p.read_bytes()==text.encode()
 if rel in request["pins"]:assert sha(p.read_bytes())==request["pins"][rel]
inspector=bind(Path(request["inspector_source"]),request["inspector_sha256"])
dest=repo/"tools/stack_budget/inspect_stack.py";dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(inspector)
inverse=json.loads((repo/"tools/current_runtime/successor_admission/qualification-a38-inverse.json").read_bytes())
actual=(repo/"tools/current_runtime/qualification.py").read_bytes()
old=(repo/"tools/current_runtime/successor_admission/qualification-basis3335.py").read_bytes()
assert dict(bytes=len(actual),sha256=sha(actual))==inverse["derived"]
assert dict(bytes=len(old),sha256=sha(old))==inverse["original"]
restored=actual
for edit in reversed(inverse["edits"]):
 a,b=edit["after"].encode(),edit["before"].encode()
 assert restored.count(a)==1 and edit["count"]==1
 restored=restored.replace(a,b,1)
assert restored==old
report=dict(schema="heptatorch.original35.a38-actual-cold-reader-execution.r151.v1",status="RUNNING",
 native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
started=time.monotonic()
try:
 path=repo/"tools/current_runtime/qualification.py"
 module=types.ModuleType("original35_a38_complete_cold_reader");module.__file__=str(path)
 exec(compile(bind(path,request["pins"]["tools/current_runtime/qualification.py"]),str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 built=module.admit_build(Path(request["build_directory"]),bind,request["build_sha256"])
 assert (built["source_sha256"],built["native_sha256"],built["functions"],len(built["units"]))==(
  "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569",
  "37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3",3397,29)
 for p,pin in list(records.items()):
  raw=bind(Path(p),pin["sha256"]);assert len(raw)==pin["bytes"]
 report.update(status="PASS_COMPLETE_ACTUAL_COLD_READER_SOURCE_ONLY",source_sha256=built["source_sha256"],
  native_sha256=built["native_sha256"],build_sha256=request["build_sha256"],
  functions=built["functions"],units=len(built["units"]),processes=len(built["processes"]),
  all_original_build_reader_assertions_executed=True,whole_reader_inverse_exact=True,
  all_bound_inputs_unchanged=True,inputs=records)
except BaseException:
 report.update(status="FAIL_RETAINED",traceback=traceback.format_exc(),inputs=records)
report["seconds"]=time.monotonic()-started
(root/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps({k:report[k] for k in ("status","seconds","native_executed")}),flush=True)
if "traceback" in report:print(report["traceback"],file=sys.stderr)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
