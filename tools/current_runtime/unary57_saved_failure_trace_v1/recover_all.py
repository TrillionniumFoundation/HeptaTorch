"""Restore every captured source byte and replay the conditional failure-prefix check."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
NAMESPACE="tools/current_runtime/unary57_saved_failure_trace_v1"
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def mcp(p):
 x=json.loads(p.read_bytes());assert not x.get("isError")
 if x.get("structuredContent") is not None:return x["structuredContent"]
 texts=[v["text"] for v in x["content"] if v["type"]=="text"];assert len(texts)==1
 return json.loads(texts[0])
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def verify_manifest(root):
 manifest=json.loads((root/"publication-manifest.json").read_bytes())
 assert manifest["namespace"]==NAMESPACE
 rows=manifest["files"];actual=[]
 for r in rows:
  assert r["path"].startswith(NAMESPACE+"/")
  rel=r["path"][len(NAMESPACE)+1:];assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
  p=root/rel;assert p.is_file() and not p.is_symlink()
  b=p.read_bytes();assert len(b)==r["bytes"] and sha(b)==r["sha256"]
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_blob_sha1"]
  assert stat.S_IMODE(p.stat().st_mode)==int(r["mode"],8)&0o777
  actual.append(rel)
 found={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name!="publication-manifest.json"}
 assert len(actual)==len(set(actual)) and set(actual)==found
 return len(actual)+1
def run(root,output):
 manifest_files=verify_manifest(root);output.mkdir(parents=True,exist_ok=False)
 captures=module("unary57_capture_recovery",root/"recover_captures.py").recover(root,output/"recovered")
 controls=[]
 for v in (1,2,3,4):
  base=root/"controller";prefix="capture-v"+str(v)
  request=json.loads((base/(prefix+".request.json")).read_bytes())
  start=mcp(base/(prefix+".start.json"));status=mcp(base/(prefix+".status.json"));streams=mcp(base/(prefix+".streams.json"))
  index=json.loads((output/"recovered"/prefix/"index.json").read_bytes())
  exp=json.loads((root/"transport"/prefix/"manifest.json").read_bytes())
  executed=(base/(prefix+".executed.py")).read_bytes()
  assert (output/"recovered"/prefix/"capture.executed.py").read_bytes()==executed
  assert request["args"][-1].encode()==executed and request["stdin"].encode()==executed
  assert start["job"]["id"]==status["job_id"]==streams["job_id"]
  assert status["state"]=="succeeded" and status["exit_code"]==0 and status["output_complete"] and status["output_durable"]
  assert status["log_errors"]==dict(stderr=None,stdout=None) and not any(status["log_truncated"].values())
  assert streams["stderr"]["eof"] and streams["stdout"]["eof"]
  assert bytes.fromhex(streams["stderr"]["bytes_hex"])==b""
  stdout=bytes.fromhex(streams["stdout"]["bytes_hex"]);assert stdout.decode()==streams["stdout"]["text"]
  assert len(stdout)==streams["stdout"]["size"]==streams["stdout"]["next_offset"]==status["log_bytes"]["stdout"]["seen"]==status["log_bytes"]["stdout"]["stored"]
  producer=json.loads(stdout);assert producer["status"]=="PASS_SOURCE_CAPTURE_ONLY"
  assert producer["index"]==exp["index"] and producer["selected"]==len(index["selected"])
  assert index["source_inputs_before"]==index["source_inputs_after"]
  controls.append(dict(capture=v,job_id=status["job_id"],exit_code=0,stdout_bytes=len(stdout),stderr_bytes=0,both_eof=True,original_input_physical_stability_record_verified=True))
 trace=module("unary57_source_trace",root/"analyze.py").run(root,output/"recovered",output/"replay")
 expected=root/"evidence/source-analysis-v1"
 for name in ("report.json","negative-controls.json"):
  assert (output/"replay"/name).read_bytes()==(expected/name).read_bytes(),("full-byte-replay",name)
 assert (output/"recovered/recovery.json").read_bytes()==(root/"evidence/capture-recovery-v2.json").read_bytes()
 report=dict(schema="heptatorch.unary57-saved-failure.complete-reader.v1",status="PASS_COMPLETE_RESTORE_AND_CONDITIONAL_TRACE_REPLAY",
  namespace_files=manifest_files,logical_files=captures["logical_files"],logical_bytes=captures["logical_bytes"],unique_source_bodies=captures["unique_function_bodies"],
  capture_jobs=controls,trace=trace,whole_report_replay=True,whole_controls_replay=True,
  semantic_parity_status="FAIL_TORCH_FAILURE_PREFIX_PARITY_6_OF_8",original_native_reexecuted=False,torch_reexecuted=False,
  source33_qualified=False,original35_qualified=False,global_ownership_qualified=False,default_promoted=False)
 (output/"report.json").write_bytes(enc(report));return report
if __name__=="__main__":
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 print(json.dumps(run(Path(__file__).resolve().parent,a.output),sort_keys=True))
