#!/usr/bin/env python3
"""Supervise one explicitly new current3070 two-cold build with the unchanged original9586."""
import hashlib, importlib.util, inspect, json, sys
from pathlib import Path
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual isolated source supervisor")
root=Path("/tmp/heptatorch-native-half2990-graft-v1")
source=root/"source3070-v1"
project=Path("/tmp/heptatorch-root-unified3042-v2/repository")
parent=project.parent/"composed/aggregate.hepta"
manifest_raw=(source/"source-manifest.json").read_bytes()
need(pin(manifest_raw)=={"bytes":7943,"sha256":"bc3f6832a571cd822f40e73ab1d0bf5ff5604a0cd8fa50c87212c121fe5da2db"},"whole frozen36-source manifest")
manifest=json.loads(manifest_raw)
actual={p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
need(actual==set(manifest["files"])|{"source-manifest.json"},"all and only full36source inputs")
for name,expected in manifest["files"].items():
    need(pin((source/name).read_bytes())=={k:expected[k] for k in ("bytes","sha256")},"every whole source file")
need(pin(parent.read_bytes())==manifest["parent"],"whole exactcurrent3042 parent")
original=project/"tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
need(pin(original.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original9586")
spec=importlib.util.spec_from_file_location("current3070_original9586",original)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
compiler=Path("/workspace/library-files/HeptaTorch_work_6bd16b57/builds/training2971-unified-v1/native/toolchain/stack-module-compiler")
linker=compiler.with_name("stack-linker-session")
command=[sys.executable,"-I","-S","-B",str(source/"build.py"),"--project",str(project),
         "--parent",str(parent),"--compiler",str(compiler),"--linker-image16",str(linker),
         "--output",str(root/"paired3070-v1")]
authority=root/"cold3070-authority-v1"
inspect.signature(process.execute).bind(command,authority/"process",1800,cwd=root)
authority.mkdir(parents=True,exist_ok=False);(authority/"process").mkdir()
(authority/"request.json").write_text(json.dumps(dict(command=command,manifest=pin(manifest_raw),
    parent=pin(parent.read_bytes()),supervisor=pin(original.read_bytes()),source=manifest["source"],
    timeout_seconds=1800,actual_orig_argv=sys.orig_argv),sort_keys=True,indent=2)+"\n")
receipt=process.execute(command,authority/"process",1800,cwd=root)
result=dict(schema="heptatorch.current3070-paired-cold.supervised.v1",
    status="PASS_CURRENT3070_TWO_COLD_BUILDS" if receipt["exit_code"]==0 else "FAIL_CURRENT3070_TWO_COLD_BUILDS",
    receipt=receipt,prior_runtime_qualification_transferred=False)
report_path=root/"paired3070-v1/report.json"
if report_path.is_file():
    raw=report_path.read_bytes();r=json.loads(raw)
    result.update(report=pin(raw),source=r.get("source"),native_sha256=r.get("native_sha256"),
        units=r.get("builds",{}).get("native-first",{}).get("units"),products=r.get("paired_artifacts"))
(authority/"summary.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k!="receipt"},sort_keys=True),flush=True)
need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
     and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"],
     "complete original9586 child")
