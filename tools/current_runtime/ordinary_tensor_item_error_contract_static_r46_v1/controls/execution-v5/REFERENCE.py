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
methods=read(q["inputs"]["test_ops"]);cmi=read(q["inputs"]["common_methods"])
cls,selection=selected_class(methods,q["inputs"]["test_ops"]["path"],torch,cu.TestCase)
op=original_item_op(cmi,q["inputs"]["common_methods"]["path"],torch,np,core,cu)
method_metadata=dict(name=op.name,method=None,inplace=None,operator=None,inplace_operator=None,aliases=[],
   supported_backward_dtypes=[],test_conjugated_samples=bool(op.test_conjugated_samples),
   device="cpu",dtype="torch.float32",original_errors_partitioned_one_specification_per_method_invocation=True,
   original_positive_method="test_variant_consistency_eager",original_positive_variants=0,
   original_positive_forward_traversals=2,original_positive_numeric_assertions=0)
def snapshot(v):
    require(type(v) is torch.Tensor and v.dtype is torch.float32 and v.device.type=="cpu" and not v.requires_grad,"original CPU F32 sample")
    return dict(shape=list(v.shape),dtype=str(v.dtype),requires_grad=False,
        raw=bytes(v.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex(),args=[],kwargs={})
def setup(method):
    c=cls(method);require(c.precision==0 and c.rel_tol==0 and type(c).assertEqual is cu.TestCase.assertEqual,"original comparer and tolerances")
    require(not hasattr(c,"device_type") and c._ignore_not_implemented_error is False,"exact original selected assertion branch")
    c.setUp();return c
def cleanup(c):
    c.tearDown();require(c.doCleanups(),"original cleanup")
report=dict(schema="tensor-item-original-reference-r46-v1",status="RUNNING",phase=q["phase"],
    provenance=oracle["PROVENANCE"],selection=selection,variant_metadata=method_metadata,assertion_contract=assertion_contract,
    native_executed=False,compiler_source_cold_executed=False,full_suite_qualification=False,all17_closed=False,
    original_test_body_changed=False,actual_argv=sys.orig_argv,python=q["python"],inputs=q["inputs"])
try:
    if q["phase"]=="capture":
        rows=dict(errors=[],positive=[],empty=None);events=[];error_checks=[]
        case=setup("test_errors")
        try:original_errors=list(op.error_inputs("cpu"))
        finally:cleanup(case)
        require(len(original_errors)==4,"all original error samples")
        saved_call=op.op;saved_errors=op.error_inputs;saved_samples=op.sample_inputs
        default_process=original_sample_identity(read(q["inputs"]["opinfo_core"]),q["inputs"]["opinfo_core"]["path"])
        active={}
        def call(v,*args,**kwargs):
            require(args==() and kwargs=={},"exact original item arguments")
            row=dict(kind=active["kind"],sample=active["sample"],phase=inspect.currentframe().f_back.f_code.co_name)
            before=snapshot(v)
            try:
                result=saved_call(v,*args,**kwargs);row.update(status="RETURN",result=atom(result));return result
            except Exception as e:
                row.update(status="EXCEPTION",exception=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e)));raise
            finally:
                require(snapshot(v)==before,"input unchanged by item")
                events.append(row)
        op.op=call
        for i,ei in enumerate(original_errors):
            s=ei.sample_input;require(s.args==() and s.kwargs=={} and ei.error_type is RuntimeError and ei.error_regex=="elements cannot be converted to Scalar","exact original negative contract")
            r=snapshot(s.input);r.update(index=i,error_type="builtins.RuntimeError",error_regex=ei.error_regex);rows["errors"].append(r)
            active.update(kind="error",sample=i);op.error_inputs=lambda device,ei=ei:iter((ei,))
            case=setup("test_errors")
            try:case.test_errors("cpu",op);error_checks.append(dict(index=i,status="PASS_ORIGINAL_ASSERT_RAISES_REGEX"))
            finally:cleanup(case)
        op.error_inputs=saved_errors
        ids={}
        def samples(*args,**kwargs):
            require(args==("cpu",torch.float32) and kwargs==dict(requires_grad=False,include_conjugated_inputs=False),"original positive generator invocation")
            for i,s in enumerate(saved_samples(*args,**kwargs)):
                require(s.args==() and s.kwargs=={} and callable(s.output_process_fn_grad) and s.output_process_fn_grad.__code__.co_code==default_process.__code__.co_code and s.output_process_fn_grad.__code__.co_consts==default_process.__code__.co_consts and s.broadcasts_input is False,"ordinary original positive sample")
                r=snapshot(s.input);r["index"]=i;rows["positive"].append(r);ids[id(s.input)]=i;yield s
        def positive_call(v,*a,**k):
            active.update(kind="positive",sample=ids[id(v)]);return call(v,*a,**k)
        op.sample_inputs=samples;op.op=positive_call
        case=setup("test_variant_consistency_eager")
        try:case.test_variant_consistency_eager("cpu",torch.float32,op)
        finally:cleanup(case)
        op.op=saved_call;op.sample_inputs=saved_samples
        x=torch.empty((0,),device="cpu",dtype=torch.float32)
        rows["empty"]=snapshot(x);rows["empty"]["index"]=0
        case=setup("test_errors")
        try:
            with case.assertRaisesRegex(RuntimeError,"^a Tensor with 0 elements cannot be converted to Scalar$"):
                try:x.item()
                except Exception as e:
                    events.append(dict(kind="empty_contract",sample=0,phase="Scalar.cpp",status="EXCEPTION",
                        exception=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e))));raise
        finally:cleanup(case)
        verify_population(rows)
        positive=[e for e in events if e["kind"]=="positive"]
        require(len(positive)==8 and [e["sample"] for e in positive]==[0,1,2,3,0,1,2,3],"both original positive traversals")
        require(all(e["status"]=="RETURN" for e in positive),"all original positive calls")
        require(len(events)==13 and len(error_checks)==4,"complete original and separate empty population")
        report.update(status="PASS_ORIGINAL_ITEM_REFERENCE",population=rows,events=events,error_checks=error_checks,
            original_error_samples=4,original_positive_samples=4,positive_calls=8,empty_contract_cases=1)
        put(out,"CAPTURE.json",dict(population=rows,events=events,variant_metadata=method_metadata,selection=selection))
    elif q["phase"]=="compare":
        prior=json.loads(read(q["capture_report"]));require(prior["status"]=="PASS_ORIGINAL_ITEM_REFERENCE","actual reference")
        records=[]
        for label,e in q["native_reports"].items():
            native=json.loads(read(e));require(native["capture_report"]==q["capture_report"] and native["variant_metadata"]==method_metadata,"same actual capture/metadata")
            ref=[x for x in prior["events"] if x["kind"]=="positive"];actual=[x for x in native["events"] if x["kind"]=="positive"]
            require(len(ref)==len(actual)==8,"all original positive forward calls")
            case=setup("test_variant_consistency_eager")
            try:
                for j,(a,b) in enumerate(zip(ref,actual)):
                    require(a["sample"]==b["sample"] and b["status"]=="RETURN","same original call")
                    av=float.fromhex(a["result"]["hex"]);bv=float.fromhex(b["result"]["hex"])
                    case.assertEqual(av,bv)
                    require(a["result"]==b["result"],"exact decoded scalar preserved")
                    records.append(dict(client=label,index=j,status="PASS",comparer="original torch.testing._internal.common_utils.TestCase.assertEqual",options="unchanged defaults"))
            finally:cleanup(case)
        report.update(status="PASS_ORIGINAL_ITEM_SCALAR_COMPARISONS",comparisons=records,positive_checks=len(records),
            capture_report=q["capture_report"],native_reports=q["native_reports"])
    else:raise ValueError("explicit phase")
    report["framework_files"]={n:dict(path=str(pathlib.Path(m.__file__).resolve()),**pin(pathlib.Path(m.__file__).read_bytes())) for n,m in (("common_utils",cu),("opinfo_core",core),("expecttest",expecttest))}
except BaseException as e:
    report.update(status="FAIL_ITEM_REFERENCE",error=error(e))
for e in q["inputs"].values():read(e)
report["original_stdlib_platform_probes"]=platform_probes
rp=put(out,"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,phase=q["phase"]),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
