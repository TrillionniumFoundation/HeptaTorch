#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":[],"Torch_import_attempts":[]}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"].append(event);raise RuntimeError("source-only stage prohibits processes")
    if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
        AUDIT["Torch_import_attempts"].append(args[0]);raise RuntimeError("source-only stage prohibits Torch")
sys.addaudithook(audit)
import ast,base64,gzip,hashlib,importlib.util,json,os,pathlib,stat,time,traceback
ROOT=pathlib.Path(__file__).resolve().parent
SOURCE=ROOT/"source-exact"
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"blob":hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()}
def need(v,m):
    if not v:raise AssertionError(m)
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
report={"schema":"heptatorch.half47.complete239-source28-cloud-review.v1","status":"RUNNING","actual_pid":os.getpid(),"argv":sys.argv,"flags":{"isolated":sys.flags.isolated,"no_site":sys.flags.no_site,"dont_write_bytecode":sys.flags.dont_write_bytecode,"optimize":sys.flags.optimize},"native_executed":False,"Torch_executed":False,"original47_qualified":False,"original239_qualified":False,"actual_desktop_full_source_guard_run":False,"whole_desktop_original_paths_read":False}
started=time.monotonic()
try:
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source stage")
    payload_raw=(ROOT/"inputs/source28-materialization.json").read_bytes();payload=json.loads(payload_raw)
    SOURCE.mkdir(exist_ok=False)
    for name,text in payload["files"].items():
        with (SOURCE/name).open("xb") as f:f.write(text.encode())
    for name,row in payload["binary"].items():
        raw=base64.b64decode("".join(row["base64"].split()),validate=True)
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256","blob")},"full original binary Git bytes")
        with (SOURCE/name).open("xb") as f:f.write(raw)
    need(pin((SOURCE/"source-manifest.json").read_bytes())==payload["manifest"],"whole fixed source manifest")
    C=module("half47_source_review_common",SOURCE/"common.py")
    inputs=C.source_manifest(SOURCE,payload["manifest"]["sha256"])
    compiled=[]
    for name in sorted(payload["files"]):
        if name.endswith(".py"):
            raw=C.read(SOURCE/name);compile(raw,str(SOURCE/name),"exec",dont_inherit=True);compiled.append(name)
        elif name.endswith(".json"):json.loads(C.read(SOURCE/name))
    D=module("half47_source_review_derive",SOURCE/"derive.py")
    outputs,proof=D.generate(C,SOURCE)
    for name,raw in outputs.items():need(C.read(SOURCE/name)==raw,"full exact derived current source")
    recovered={}
    for name in sorted(payload["binary"]):
        rows=json.loads(gzip.decompress(C.read(SOURCE/name)));entry={}
        for source,row in rows.items():
            raw=base64.b64decode(row["base64"],validate=True);p=pin(raw)
            need({k:p[k] for k in ("bytes","sha256")}=={k:row[k] for k in ("bytes","sha256")},"all complete decompressed predecessor sources")
            if source.endswith(".py"):compile(raw,source,"exec",dont_inherit=True)
            entry[source]=p
        recovered[name]=entry
    C.unchanged(inputs)
    report.update(status="PASS_SOURCE28_PYTHON_COMPILE_AND_WHOLE_V4_FORWARD_INVERSE",whole_source_inputs=inputs,source_manifest=payload["manifest"],compiled_python=compiled,source_inverse=proof,complete_binary_predecessor_sources=recovered,source_materialization_payload=pin(payload_raw),original47_denominator=47,original239_denominator=239,planned_retained_refusals=141,planned_existing_math_successes=90,planned_alias4_view4_successes=8,whole_input_sources_unchanged=True)
except BaseException as e:
    report.update(status="FAIL_SOURCE_ONLY_REVIEW",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
report.update(audit=AUDIT,elapsed_seconds=time.monotonic()-started,stage_source=pin(pathlib.Path(__file__).read_bytes()))
with (ROOT/"source-review-report.json").open("xb") as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps({k:report.get(k) for k in ("status","actual_pid","error","original47_denominator","original239_denominator","planned_retained_refusals","planned_existing_math_successes","planned_alias4_view4_successes","audit")},sort_keys=True))
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)

