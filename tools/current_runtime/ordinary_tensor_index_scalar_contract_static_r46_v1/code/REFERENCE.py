#!/usr/bin/env python3
"""Actual fixed Torch index-contract observations; original Dynamo tests are not executed."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from INDEX_COMMON import *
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
S,E,cold,manifest=check_bound_context(q)
case_spec,cases=cases_from(q["cases"])
case=cu.TestCase("runTest")
require(case.precision==0 and case.rel_tol==0 and type(case).assertEqual is cu.TestCase.assertEqual,
        "original unchanged comparison method and defaults")
report=dict(schema="finite-index-reference-v1",status="RUNNING",phase=q["phase"],
    provenance=oracle["PROVENANCE"],original_eleven_checks=oracle["CHECKS"],
    source=q["source"],source_completion=q["source_completion"],cold_handoff=q["cold_handoff"],native=q["native"],
    client_manifest=q["client_manifest"],cases=q["cases"],python=q["python"],inputs=q["inputs"],
    actual_argv=sys.orig_argv,original_Dynamo_methods_executed=False,full_suite_qualification=False,
    new_contract_cases=True,native_executed=False,source_compiler_cold_executed=False)
def raw_tensor(x):
    return bytes(x.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
try:
    case.setUp()
    if q["phase"]=="capture":
        records=[]
        for c in cases:
            raw_value=raw_case(c);dtype=getattr(torch,c["dtype"])
            if raw_value:
                x=torch.frombuffer(bytearray(raw_value),dtype=dtype).clone().reshape(c["shape"])
            else:x=torch.empty(c["shape"],dtype=dtype,device="cpu")
            if c["requires_grad"]:x.requires_grad_(True)
            require(x.device.type=="cpu" and x.dtype is dtype and list(x.shape)==c["shape"]
                    and x.requires_grad is c["requires_grad"] and raw_tensor(x)==raw_value,"literal reference input")
            observed=observation(x,c)
            case.assertEqual(raw_tensor(x),raw_value)
            case.assertEqual(observed["warnings"],[])
            if accepted(c):
                scalar=struct.unpack("<"+FORMATS[c["dtype"]],raw_value)[0]
                expected=dict(status="RETURN",result=value_record(invoke(int(scalar),c["operation"])),warnings=[])
            else:expected=dict(status="EXCEPTION",exception=dict(type="builtins.TypeError",text=INDEX_ERROR),warnings=[])
            case.assertEqual(observed,expected)
            records.append(dict(id=c["id"],spec=c,raw_hex=raw_value.hex(),observation=observed))
        report.update(status="PASS_FINITE_INDEX_REFERENCE",records=records,count=len(records),
            accepted=sum(accepted(c) for c in cases),rejected=sum(not accepted(c) for c in cases),
            assertions="original TestCase.assertEqual; defaults retained; exact Python values/types/errors/warnings")
    elif q["phase"]=="compare":
        prior=json.loads(read(q["capture_report"]))
        require(prior["status"]=="PASS_FINITE_INDEX_REFERENCE" and prior["cases"]==q["cases"],"actual complete reference")
        comparisons={}
        for label,e in q["native_reports"].items():
            observed=json.loads(read(e))
            require(observed["test_execution_complete"] is True and observed["cases"]==q["cases"]
                    and observed["capture_report"]==q["capture_report"] and len(observed["records"])==101,
                    "complete native observation and same population")
            entries=[]
            for a,b in zip(prior["records"],observed["records"]):
                require(a["id"]==b["id"] and a["spec"]==b["spec"] and a["raw_hex"]==b["raw_hex"],"same independent sample in order")
                try:
                    case.assertEqual(b["observation"],a["observation"])
                    entry=dict(id=a["id"],status="PASS")
                except AssertionError as exc:
                    entry=dict(id=a["id"],status="FAIL",error=error(exc))
                entries.append(entry)
            comparisons[label]=dict(report=e,passed=sum(x["status"]=="PASS" for x in entries),
                                    failed=sum(x["status"]=="FAIL" for x in entries),entries=entries)
        require(set(comparisons)=={"baseline","candidate"} and comparisons["candidate"]["failed"]==0,
                "all candidate observations equal fixed Torch")
        report.update(status="PASS_FINITE_INDEX_CANDIDATE_COMPARISON",capture_report=q["capture_report"],
            comparisons=comparisons,original_assertEqual_comparisons=202,
            baseline_failures_are_preserved_not_qualified=True)
    else:raise ValueError("explicit phase")
except BaseException as exc:
    report.update(status="FAIL_FINITE_INDEX_REFERENCE",failure=error(exc))
finally:
    case.tearDown();require(case.doCleanups(),"original cleanup")
for e in q["inputs"].values():read(e)
read(q["cases"])
report["original_stdlib_platform_probes"]=platform_probes
report["framework_files"]={n:dict(path=str(pathlib.Path(m.__file__).resolve()),**pin(pathlib.Path(m.__file__).read_bytes())) for n,m in (("common_utils",cu),("opinfo_core",core),("expecttest",expecttest))}
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,phase=q["phase"],count=report.get("count")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
