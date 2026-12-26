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

# Float protocol contract observations; original Dynamo methods are retained but not executed.
import math, struct, warnings
MESSAGE = ("Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\n"
           "Consider using tensor.detach() first.")
def observation(v, c):
    record={"id":c["id"],"label":c["label"]}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter(c["warning_filter"])
        try:
            with torch.set_grad_enabled(c["grad_enabled"]):
                if c["call"]=="float": result=float(v)
                elif c["call"]=="dunder": result=v.__float__()
                elif c["call"]=="pow3": result=math.pow(v,3)
                else: raise AssertionError("unknown fixed call")
            require(type(result) is float,"float protocol returns an exact Python float")
            record.update(status="RETURN",result={"type":"builtins.float","binary64_le":struct.pack("<d",result).hex()})
        except Exception as exc:
            record.update(status="EXCEPTION",exception={"type":type(exc).__module__+"."+type(exc).__qualname__,"text":str(exc)})
        record["warnings"]=[{"type":w.category.__module__+"."+w.category.__qualname__,"text":str(w.message)} for w in caught]
    return record
def logical_bytes(v):
    return bytes(v.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
report={"schema":"heptatorch.float-protocol-fixed-reference.r46.v1","status":"RUNNING",
        "native_executed":False,"contract_derived_population":True,"Dynamo_executed":False,
        "original_full_test_methods_executed":False,"provenance":oracle["PROVENANCE"],"eleven_checks":oracle["CHECKS"],
        "python":q["python"],"case_group":q["case_group"],"cases_pin":q["cases"],"events":[],
        "source_contracts":q["source_contracts"],"actual_argv":sys.orig_argv}
try:
    for pin_record in q["source_contracts"].values():read(pin_record)
    catalog=json.loads(read(q["cases"]));rows=catalog["groups"][q["case_group"]]
    require(len(rows)==(106 if q["case_group"]=="normal" else 3),"complete predefined population")
    initial_warn_always=torch.is_warn_always_enabled();torch.set_warn_always(False)
    report["initial_warn_always"]=initial_warn_always
    require(torch.is_warn_always_enabled() is False,"explicit default warn-once scope")
    for c in rows:
        raw=bytes.fromhex(c["raw"]);dtype=getattr(torch,c["dtype"])
        if raw:v=torch.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(c["shape"])
        else:v=torch.empty(c["shape"],dtype=dtype,device="cpu")
        v.requires_grad_(c["requires_grad"])
        if "view" in c:
            view=c["view"];v=v.as_strided(view["size"],view["stride"],view["storage_offset"])
        before=logical_bytes(v)
        e=observation(v,c);e["input_logical_bytes_before"]=before.hex()
        e["input_logical_bytes_after"]=logical_bytes(v).hex()
        require(e["input_logical_bytes_before"]==e["input_logical_bytes_after"],"reference input unchanged")
        e["shape"]=list(v.shape);e["dtype"]=str(v.dtype);e["requires_grad"]=v.requires_grad
        report["events"].append(e)
    torch.set_warn_always(initial_warn_always)
    report.update(status="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE",cases=len(rows),
                  reference_torch_version=torch.__version__,reference_torch_git=torch.version.git_version,
                  all_inputs_unchanged=True,full_PyTorch_qualification=False)
except BaseException as exc:
    report.update(status="FAIL_FLOAT_PROTOCOL_REFERENCE_CAPTURE",failure=error(exc))
rp=put(out,"REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"cases":report.get("cases"),"failure":report.get("failure")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE" else 1)
