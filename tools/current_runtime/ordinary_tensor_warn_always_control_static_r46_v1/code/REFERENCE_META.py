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

require(q["scenario"] in SCENARIOS+EXTENDED_SCENARIOS,"fixed scenario")
fixed_test=read(q["fixed_test"]);read(q["fixed_implementation"])
class API:
    Tensor=torch.Tensor
    set_warn_always=staticmethod(torch.set_warn_always)
    is_warn_always_enabled=staticmethod(torch.is_warn_always_enabled)
    no_grad=staticmethod(torch.no_grad)
    tensor=staticmethod(torch.tensor)
    @staticmethod
    def tensor_record(x):
        require(x.dtype is torch.float32 and x.device.type=="cpu","CPU F32 literal output")
        return dict(type="Tensor",shape=list(x.shape),dtype="float32",requires_grad=x.requires_grad,
                    raw_hex=bytes(x.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex())
api=API()
original,method=selected_original(fixed_test,q["fixed_test"]["path"],read(q["inputs"]["common_utils"]),q["inputs"]["common_utils"]["path"],api,cu)
case=cu.TestCase("runTest")
require(case.precision==0 and case.rel_tol==0 and type(case).assertEqual is cu.TestCase.assertEqual,"original exact assertion defaults")
report=dict(schema="fixed-warning-reference-extended-meta-v3",status="RUNNING",scenario=q["scenario"],provenance=oracle["PROVENANCE"],original_eleven_checks=oracle["CHECKS"],
 inputs=q["inputs"],fixed_test=q["fixed_test"],fixed_implementation=q["fixed_implementation"],python=q["python"],
 original_method=method,original_method_executed=False,full_suite_qualification=False,new_finite_contract_cases=True,
 native_executed=False,source_compiler_cold_executed=False,actual_argv=sys.orig_argv)
try:
    case.setUp()
    steps=get_steps(q["scenario"]);records=[]
    for step in steps:
        observed=get_observation(step,api,np,original,q["scenario"])
        records.append(dict(spec=step,observation=observed))
        if step["operation"]=="original_math_pow":
            expected=dict(status="RETURN",result=dict(type="NoneType",value=None),warnings=[])
            if q["scenario"] in EXTENDED_SCENARIOS:
                expected["stderr"]=""
                expected["last_warning"]=warning_last_state()
            case.assertEqual(observed,expected)
            report["original_method_executed"]=True
    report.update(status="PASS_WARNING_REFERENCE_EXECUTION",records=records,count=len(records))
except BaseException as exc:report.update(status="FAIL_WARNING_REFERENCE_EXECUTION",failure=error(exc))
finally:case.tearDown();require(case.doCleanups(),"original exact cleanup")
for e in q["inputs"].values():read(e)
read(q["fixed_test"]);read(q["fixed_implementation"])
report["original_stdlib_platform_probes"]=platform_probes
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],scenario=q["scenario"],report=rp,count=report.get("count")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
