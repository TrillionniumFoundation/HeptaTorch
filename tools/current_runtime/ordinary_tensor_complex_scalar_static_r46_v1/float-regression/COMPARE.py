#!/usr/bin/env python3
"""Actual fixed Torch item population and original assertions; finite scope only."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from ITEM_COMMON import *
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

# Differential scalar protocol records; invoke the unchanged original comparison.
import copy
warning_message="Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\nConsider using tensor.detach() first."
suffix=" (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:820.)"
def expected_record(event):
    value=copy.deepcopy(event)
    for warning in value["warnings"]:
        if warning["type"]=="builtins.UserWarning":
            require(warning["text"]==warning_message+suffix,"exact original warning origin")
            warning["text"]=warning_message
    if value.get("exception",{}).get("type")=="builtins.UserWarning":
        require(value["exception"]["text"]==warning_message+suffix,"exact original warning exception origin")
        value["exception"]["text"]=warning_message
    return value
case=cu.TestCase()
events=[];totals={};native_reports={};failure=None
report=dict(schema="heptatorch.scalar-float-original-comparison.r46.v1",status="RUNNING",
  actual_argv=sys.orig_argv,python=q["python"],provenance=oracle["PROVENANCE"],events=events,
  comparison="unchanged torch.testing._internal.common_utils.TestCase.assertEqual; full event dictionaries",
  warnings_normalization="remove only the complete pinned C++ internal-origin suffix from reference UserWarning records",
  native_executed=False,SOURCE_COLD_executed=False,Torch_executed=True,full_PyTorch_qualification=False,
  original_Dynamo_test_methods_executed=False,contract_derived_population=True)
try:
    cases=json.loads(read(q["cases"]))
    for group in ("normal","warning_error_first"):
        reference=json.loads(read(q["reference_reports"][group]))
        require(reference["status"]=="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE"
            and reference["case_group"]==group and reference["cases_pin"]==q["cases"],"complete actual reference")
        rows=cases["groups"][group];require(len(reference["events"])==reference["cases"]==len(rows),"whole reference population")
        for version in ("after",):
            key=version+"_"+group;r=json.loads(read(q["native_reports"][key]));native_reports[key]=q["native_reports"][key]
            require(r["client_version"]==version and r["case_group"]==group and r["case_count"]==len(rows)
                and r["capture_report"]==q["reference_reports"][group] and len(r["events"])==len(rows),"whole actual native population")
            require(r["status"]==("FAIL_SCALAR_FLOAT_FINITE_NATIVE" if version=="before" else "PASS_SCALAR_FLOAT_FINITE_NATIVE"),"actual native status")
            passed=failed=0
            for spec,expected,actual in zip(rows,reference["events"],r["events"]):
                require(spec["id"]==expected["id"]==actual["id"] and spec["label"]==expected["label"]==actual["label"],"original case order")
                event=dict(group=group,client_version=version,id=spec["id"],label=spec["label"])
                try:
                    case.assertEqual(actual,expected_record(expected))
                    event["status"]="PASS";passed+=1
                except AssertionError as exc:
                    event.update(status="FAIL_ORIGINAL_ASSERT_EQUAL",exception=dict(type=type(exc).__module__+"."+type(exc).__qualname__,text=str(exc)));failed+=1
                events.append(event)
            totals[key]=dict(cases=len(rows),original_assertions=passed+failed,passed=passed,failed=failed)
            require(passed==0 and failed==len(rows) if version=="before" else passed==len(rows) and failed==0,"expected baseline/candidate distinction")
    require(len(events)==109,"all109 candidate original comparisons; original baseline retained without rerun")
    report.update(status="PASS_DIFFERENTIAL_SCALAR_FLOAT_ORIGINAL_COMPARISON",totals=totals,
        original_comparison_calls=109,native_reports=native_reports,reference_reports=q["reference_reports"],cases=q["cases"],
        framework=dict(common_utils=q["inputs"]["common_utils"],expecttest=q["inputs"]["expecttest"]))
except BaseException as exc:
    report.update(status="FAIL_SCALAR_FLOAT_ORIGINAL_COMPARISON_EXECUTION",failure=error(exc))
for e in q["inputs"].values():read(e)
for e in q["native_reports"].values():read(e)
for e in q["reference_reports"].values():read(e)
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,comparison_calls=len(events),totals=report.get("totals"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_DIFFERENTIAL_SCALAR_FLOAT_ORIGINAL_COMPARISON" else 1)
