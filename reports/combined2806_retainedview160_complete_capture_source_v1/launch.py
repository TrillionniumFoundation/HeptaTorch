import ast,hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-combined2806-retained160-complete-capture-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();request=json.loads(raw);files=request["files"]
need(pin(files["source-manifest.json"].encode())==request["manifest"],"whole immutable source manifest")
manifest=json.loads(files["source-manifest.json"])
need(set(files)==set(manifest["files"])|{"source-manifest.json"},"all and only source inputs")
for name,row in manifest["files"].items():
 need("/" not in name and pin(files[name].encode())==row,"whole complete source")
 if name.endswith(".py"):ast.parse(files[name],filename=name)
proof=json.loads(files["capture-inverse.json"]);basis=files["basis-capture160.py"];derived=basis
need(pin(basis.encode())==proof["basis"] and pin(files["capture.py"].encode())==proof["derived"],"whole capture source endpoints")
for edit in proof["edits"]:
 need(derived.count(edit["before"])==edit["count"],"complete capture forward cardinality");derived=derived.replace(edit["before"],edit["after"])
need(derived==files["capture.py"],"complete capture forward")
for edit in reversed(proof["edits"]):
 need(derived.count(edit["after"])==edit["count"],"complete capture inverse cardinality");derived=derived.replace(edit["after"],edit["before"])
need(derived==basis,"entire original streaming capture recovered")
need(set(request["authorities"])==set(request["authority_manifest"]),"complete actual authority population")
for name,body in request["authorities"].items():need("/" not in name and pin(body.encode())==request["authority_manifest"][name],"whole recorded actual authority")
R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir();A=R/"authority";A.mkdir()
for name,body in files.items():
 (S/name).write_bytes(body.encode());(S/name).chmod(0o644)
for name,body in request["authorities"].items():
 (A/name).write_bytes(body.encode());(A/name).chmod(0o644)
(R/"request.json").write_bytes(raw)
spec=importlib.util.spec_from_file_location("original_capture_supervisor",S/"process.py");process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
need(pin((S/"process.py").read_bytes())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original9586")
directory=R/"capture-process";directory.mkdir()
command=[sys.executable,"-I","-S","-B",str(S/"capture.py"),"--source-manifest-sha256",request["manifest"]["sha256"],"--output",str(R/"run")]
inspect.signature(process.execute).bind(command,directory,3600,cwd=R)
receipt=None;error=None
try:
 receipt=process.execute(command,directory,3600,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),"whole complete capture terminal")
 report=json.loads((R/"run/report.json").read_bytes())
 need(report["status"]=="PASS_COMPLETE_COMBINED2806_NATIVE160_PURE160_AND_PAIRED_COLD_ALL_ORIGINALS_ARCHIVED","actual complete capture")
 print(json.dumps(dict(status=report["status"],files=report["complete_original_files"],bytes=report["complete_original_bytes"],prepared_map=str(R/"run/prepared-map.json"),archive=report["archive"]),sort_keys=True),flush=True)
except BaseException as exc:
 error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:
 (R/"outcome.json").write_text(json.dumps(dict(receipt=receipt,error=error,status="PASS" if receipt and receipt["exit_code"]==0 and not error else "FAIL"),sort_keys=True,indent=2)+"\n")
