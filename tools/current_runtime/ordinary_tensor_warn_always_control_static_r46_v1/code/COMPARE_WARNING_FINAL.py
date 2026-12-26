#!/usr/bin/env python3
"""Actual fixed Torch warning-control observations and original warning method."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from WARNING_EXTENDED_META import *
import importlib,inspect,os,runpy,traceback,unittest
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit Python flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed new uv Python")
for e in q["inputs"].values():read(e)
require(pathlib.Path.cwd()==pathlib.Path(q["reference_repository"]),"original reference repository cwd")
sys.path.insert(0,q["site_packages"]);sys.path.insert(0,q["expecttest_root"])
platform_probes=[]
def audit(event,args):
    if event=="subprocess.Popen" and args[0]=="uname" and list(args[1])==["uname","-p"] and args[2] is None and args[3] is None and not platform_probes:
        import shutil
        executable=pathlib.Path(shutil.which("uname")).resolve()
        require(dict(path=str(executable),**pin(executable.read_bytes()))==q["platform_probe"],"exact original standard-library platform executable")
        platform_probes.append(dict(executable=str(executable),argv=list(args[1]),file=pin(executable.read_bytes()),caller="standard-library platform._Processor.from_subprocess"))
        return
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("reference/comparison has no native child or network")
sys.addaudithook(audit)
oldargv=sys.argv
try:
    sys.argv=[q["inputs"]["oracle"]["path"],q["native"]["path"],str(out/"oracle-refusal.json"),q["inputs"]["oracle_lock"]["path"]]
    oracle=runpy.run_path(q["inputs"]["oracle"]["path"],run_name="item_original_provenance_only")
finally:sys.argv=oldargv
require(oracle["PROVENANCE"]["status"]=="PASS" and len(oracle["CHECKS"])==11 and all(oracle["CHECKS"].values()) and oracle["ROWS"]==[],"all eleven original predicates")
torch=oracle["torch"]
import numpy as np
import expecttest
from torch.testing._internal import common_utils as cu
from torch.testing._internal.opinfo import core
require(cu.SEED==1234 and cu.TestCase.__bases__==(expecttest.TestCase,) and expecttest.ACCEPT is None,"original test seed and real expecttest")
require(pin(pathlib.Path(cu.__file__).read_bytes())=={k:q["inputs"]["common_utils"][k] for k in ("bytes","sha256")},"whole original common_utils")
require(pin(pathlib.Path(expecttest.__file__).read_bytes())=={k:q["inputs"]["expecttest"][k] for k in ("bytes","sha256")},"whole real expecttest")
selected_assertions,assertion_contract=original_error_assertion_base(read(q["inputs"]["common_utils"]),q["inputs"]["common_utils"]["path"],expecttest,cu.NATIVE_DEVICES)
import textwrap
original_assertion=ast.parse(textwrap.dedent(inspect.getsource(cu.TestCase.assertRaisesRegex))).body[0]
require(hashlib.sha256(ast.dump(original_assertion,include_attributes=False).encode()).hexdigest()==assertion_contract["method_ast_sha256"],"actual original assertion method unchanged")
require(cu.TestCase.assertFalse is unittest.TestCase.assertFalse and cu.TestCase._ignore_not_implemented_error is False,"actual original assertion policy")
require(torch.get_num_threads()==1 and torch.backends.cpu.get_cpu_capability()=="AVX2","original CPU scope")
require(torch.__version__=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed original wheel")

from WARNING_PROJECT_META import project_observation
require(q["scenarios"]==list(SCENARIOS)+list(EXTENDED_SCENARIOS),"all eight fixed scenarios in original order")
read(q["fixed_test"]);read(q["fixed_implementation"]);read(q["client_manifest"])
case=cu.TestCase("runTest")
require(case.precision==0 and case.rel_tol==0 and type(case).assertEqual is cu.TestCase.assertEqual,"unaltered original comparer and tolerance")
comparisons={};total=0
report=dict(schema="global-warning-original-comparison-v1",status="RUNNING",
    provenance=oracle["PROVENANCE"],original_eleven_checks=oracle["CHECKS"],python=q["python"],
    inputs=q["inputs"],actual_argv=sys.orig_argv,native_executed=False,source_compiler_cold_executed=False,
    raw_records_retained=True,reference_projection="four exact fixed C++ source-location suffixes only",
    client_manifest=q["client_manifest"],comparisons=comparisons,full_suite_qualification=False)
try:
    case.setUp()
    for sc in q["scenarios"]:
        prior=json.loads(read(q["references"][sc]))
        require(prior["status"]=="PASS_WARNING_REFERENCE_EXECUTION" and prior["scenario"]==sc,"actual fresh reference")
        steps=get_steps(sc)
        require([r["spec"] for r in prior["records"]]==steps,"complete fixed reference order")
        rows={}
        for version in ("baseline","candidate"):
            observed=json.loads(read(q["native_reports"][sc][version]))
            require(observed["test_execution_complete"] is True and observed["scenario"]==sc and observed["client_version"]==version,
                    "native scenario/version completed")
            require(observed["capture_report"]==q["references"][sc] and observed["client_manifest"]==q["client_manifest"],
                    "exact capture and explicit two-client overlay")
            require(observed["native"]==q["native"] and observed["source"]==q["source"] and observed["source_completion"]==q["source_completion"]
                    and observed["cold_handoff"]==q["cold_handoff"],"same complete native image and actual source/cold context")
            require([r["spec"] for r in observed["records"]]==steps,"all native observations in original order")
            require(observed["owner_summary"]["only_descriptor_pages_remain"] is True and observed["owner_replay"]["status"]=="PASS",
                    "complete native owner release and exact fresh replay")
            entries=[]
            for a,b in zip(prior["records"],observed["records"]):
                left=project_observation(a["observation"]);right=project_observation(b["observation"])
                try:
                    case.assertEqual(right,left)
                    entry=dict(id=a["spec"]["id"],status="PASS")
                except AssertionError as exc:
                    entry=dict(id=a["spec"]["id"],status="FAIL",error=error(exc))
                entries.append(entry);total+=1
            rows[version]=dict(report=q["native_reports"][sc][version],
                              passed=sum(x["status"]=="PASS" for x in entries),failed=sum(x["status"]=="FAIL" for x in entries),entries=entries)
        comparisons[sc]=dict(reference=q["references"][sc],comparisons=rows)
    require(total==484 and all(r["comparisons"]["candidate"]["failed"]==0 for r in comparisons.values()),"every original candidate comparison")
    report.update(status="PASS_GLOBAL_WARNING_ORIGINAL_COMPARISON",original_assertEqual_comparisons=total,
        reference_observations=242,baseline_failures_preserved=sum(r["comparisons"]["baseline"]["failed"] for r in comparisons.values()),
        candidate_failed=0,unchanged_original_math_pow_executions=7,unchanged_original_math_pow_assertions=21)
except BaseException as exc:report.update(status="FAIL_GLOBAL_WARNING_ORIGINAL_COMPARISON",failure=error(exc))
finally:case.tearDown();require(case.doCleanups(),"original comparer cleanup")
for e in q["inputs"].values():read(e)
for p in q["references"].values():read(p)
for rows in q["native_reports"].values():
    for p in rows.values():read(p)
report["original_stdlib_platform_probes"]=platform_probes
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,comparisons=report.get("original_assertEqual_comparisons"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
