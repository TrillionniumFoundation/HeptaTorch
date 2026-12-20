"""Reexecute the original retained-root projector on restored Primary inputs."""
from pathlib import Path
import hashlib, importlib.util, json, os, sys
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
HERE=Path(__file__).resolve().parent
SUP=ROOT/"projection-package/basis-process.py"
raw=SUP.read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
spec=importlib.util.spec_from_file_location("fixed_original_project_supervisor",SUP)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=HERE/"projector-control-v1";control.mkdir(exist_ok=False)
command=[sys.executable,"-I","-S","-B",str(ROOT/"projection-package/project.py"),
"--source","/tmp/HeptaTorch-scanad3924-common-graph-H-v2/generated/aggregate.hepta",
"--source-sha256","e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69",
"--builder","/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis/package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
"--output",str(ROOT/"reachable"),
"--canonical-source","/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta",
"--expected-source-lock-sha256","9c05f88e47e526cd4e554b66efcd5b4ca88d85ab800fae14b8fe6c2910086b2f"]
(control/"request.json").write_text(json.dumps(dict(argv=command,timeout_seconds=1200,scope="fresh Primary actual source-only projector; no native execution"),indent=2,sort_keys=True)+"\n")
receipt=P.execute(command,control,1200,cwd=ROOT,mirror_stderr=False)
assert receipt.get("exit_code")==0 and receipt.get("stdout_EOF") and receipt.get("stderr_EOF") and not receipt.get("timed_out") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),"original projector actual receipt"
report_raw=(ROOT/"reachable/report.json").read_bytes()
report=json.loads(report_raw)
assert report["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"
assert report["functions"]==3720 and len(report["original_negative_controls"])==5 and len(report["adapter_negative_controls"])==6
actual=dict(bytes=len(report_raw),sha256=hashlib.sha256(report_raw).hexdigest())
assert actual==dict(bytes=167108,sha256="95cdcf442fbd9a5a1a744b334c2d7cc0a124308df578a04a9013d4cbf88beb52"),"entire unchanged original projector report"
proof=dict(status="PASS_ORIGINAL_PROJECTOR_REEXECUTED_WITH_COMPLETE_FIXED_INPUTS",report=actual,original_controls=5,retained_root_controls=6,functions=3720,primary_receipt=receipt,historical_physical_identities_transferred=False,compiler_executed=False,native_executed=False,numerical_qualification=False)
(HERE/"projector-actual-v1.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
print(json.dumps({k:v for k,v in proof.items() if k!="primary_receipt"},sort_keys=True),flush=True)

