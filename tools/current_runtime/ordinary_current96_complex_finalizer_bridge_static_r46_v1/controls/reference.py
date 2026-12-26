#!/usr/bin/env python3
"""Actual fixed Torch item population and original assertions; finite scope only."""
import pathlib,sys
sys.path.insert(0,"p008_001/HeptaTorch-work/r46-tensor-float-protocol-root-v1/preparation-v1")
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


report=dict(schema="heptatorch.complex-factory-fixed-reference.r46.v1",status="RUNNING",provenance=oracle["PROVENANCE"],eleven_checks=oracle["CHECKS"],python=q["python"],argv=sys.orig_argv,events=[],native_executed=False,original_upstream_methods_executed=False)
def caught(exc):return dict(type=type(exc).__module__+"."+type(exc).__qualname__,text=str(exc))
try:
    for dtype_name,fmt in (("complex64","ff"),("complex128","dd")):
        dtype=getattr(torch,dtype_name)
        for shape in ((),(2,)):
            count=1 if not shape else 2
            value=complex(1.25,-2.5);data=value if not shape else [value,complex(-3.0,4.25)]
            literal=struct.pack("<"+fmt*count,*([1.25,-2.5] if count==1 else [1.25,-2.5,-3.0,4.25]))
            for mode in ("tensor_requires","bytes_requires","requires_method"):
                label=dtype_name+"-"+str(shape)+"-"+mode
                event=dict(label=label,dtype=dtype_name,shape=list(shape),mode=mode)
                try:
                    if mode=="tensor_requires":tensor=torch.tensor(data,dtype=dtype,requires_grad=True)
                    elif mode=="bytes_requires":tensor=torch.frombuffer(bytearray(literal),dtype=dtype).clone().reshape(shape).requires_grad_(True)
                    else:
                        tensor=torch.tensor(data,dtype=dtype);result=tensor.requires_grad_(True)
                        require(result is tensor,"original requires_grad_ returns the same Tensor")
                    event.update(constructor_status="RETURN",metadata=dict(shape=list(tensor.shape),dtype=str(tensor.dtype).removeprefix("torch."),requires_grad=tensor.requires_grad,is_leaf=tensor.is_leaf))
                    event["readback"]=dict(status="RETURN",raw=bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex())
                    try:
                        v=tensor.item()
                        event["item"]=dict(status="RETURN",type=type(v).__name__,value_binary64_le=struct.pack("<dd",v.real,v.imag).hex() if isinstance(v,complex) else struct.pack("<d",v).hex())
                    except Exception as exc:event["item"]=dict(status="EXCEPTION",exception=caught(exc))
                except Exception as exc:event.update(constructor_status="EXCEPTION",exception=caught(exc))
                report["events"].append(event)
    require(len(report["events"])==12,"complete twelve-case reference")
    report["status"]="PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION"
except BaseException as exc:report.update(status="FAIL_FIXED_REFERENCE",failure=error(exc))
report["platform_probes"]=platform_probes
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,events=report["events"]),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION" else 1)
