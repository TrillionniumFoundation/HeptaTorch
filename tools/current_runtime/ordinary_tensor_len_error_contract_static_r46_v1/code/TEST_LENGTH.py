#!/usr/bin/env python3
"""Finite eager length bodies and exact scalar contract; no source or Dynamo qualification."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from LEN_COMMON import *
import importlib,inspect,os,runpy,traceback,unittest
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit Python flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed new uv Python")
for e in q["inputs"].values():read(e)
require(pathlib.Path.cwd()==pathlib.Path(q["reference_repository"]),"original reference repository cwd")
sys.path.insert(0,q["site_packages"]);sys.path.insert(0,q["expecttest_root"])
platform_probes=[];children=[]
def audit(event,args):
    if event=="subprocess.Popen":
        if args[0]=="uname" and list(args[1])==["uname","-p"] and args[2] is None and args[3] is None and not platform_probes:
            import shutil
            executable=pathlib.Path(shutil.which("uname")).resolve()
            require(dict(path=str(executable),**pin(executable.read_bytes()))==q["platform_probe"],"exact original platform executable")
            platform_probes.append(dict(executable=str(executable),argv=list(args[1]),file=pin(executable.read_bytes())))
            return
        require(q["phase"]!="reference" and len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],"only native and complete replay")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]));return
    if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("no additional process or network")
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

import re

require(q["phase"] in ("reference","baseline-v5","candidate-v6"),"explicit length phase")
static=json.loads(read(q["static_report"]));require(static["status"]=="PASS_ISOLATED_LENGTH_ERROR_TEXT_ONLY","whole client proof")
contract=length_contract(read(q["inputs"]["upstream_tensor"]),q["inputs"]["upstream_tensor"]["path"])
actual_contract=ast.parse(textwrap.dedent(inspect.getsource(torch.Tensor.__len__))).body[0]
require(hashlib.sha256(dump(actual_contract).encode()).hexdigest()==contract["method_ast_sha256"],"actual whole upstream length contract")
population={};positive=[];scalar=[];owner_checks=[];ranges=[];held=[];active={};session=collector=None;client=None;ref=None
report=dict(schema="tensor-length-finite-actual-r46-v1",status="RUNNING",phase=q["phase"],
 provenance=oracle["PROVENANCE"],contract=contract,positive=positive,scalar_contract=scalar,owner_checks=owner_checks,
 actual_argv=sys.orig_argv,python=q["python"],static_report=q["static_report"],native=q["native"],cold_handoff=q["cold_handoff"],
 framework="whole original common_utils.TestCase.assertEqual/assertRaisesRegex",framework_Torch_imported=True,
 native_Tensor_numerical_fallback=False,original_eager_method_bodies_unchanged=True,
 original_compiled_decorators_executed=False,Dynamo_setUp_tearDown_executed=False,
 source_compiler_cold_executed=False,full_Dynamo_or_SOURCE_qualification=False,all17_closed=False,
 scalar_cases_are_contract_derived_not_frozen_original_test_cases=True,
 exclusions=["two original default-int64 length methods","Dynamo compiled passes","Torch-function overrides",
 "tracing warnings","non-F32 dtypes","high-rank domains","autograd and general lifetime"])
def setup(cls,name):
    case=cls(name);require(type(case).assertEqual is cu.TestCase.assertEqual and case.precision==0 and case.rel_tol==0,"original comparer")
    case.setUp();return case
def cleanup(case):
    case.tearDown();require(case.doCleanups(),"original cleanup")
def snapshot(v):
    require(type(v) is torch.Tensor and v.dtype is torch.float32 and v.device.type=="cpu" and not v.requires_grad,"actual CPU F32 factory")
    require(len(v.shape)<=3,"ordinary original rank")
    return dict(shape=list(v.shape),dtype="torch.float32",requires_grad=False,
     raw=bytes(v.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex())
def owner_begin(v,label):
    before=collector.capture(label+"-before")
    return before,session.native._completed
def owner_end(v,label,before,first):
    last=session.native._completed;after=collector.capture(label+"-after")
    require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all8 tables unchanged")
    require(before["memory"].node(v._handle)==after["memory"].node(v._handle),"all84 input words unchanged")
    owner_checks.append(dict(label=label,all8_tables_equal=True,input84_equal=True,complete_owner_equal=before["raw"]==after["raw"],
     before=before["record"],after=after["record"]))
    ranges.append(dict(label=label,frame_start=first,frame_end=last,calls=3 if label in METHODS else 1))
def factory(kind,*args,**kwargs):
    signature=normalized_factory(kind,args,kwargs,torch.float32 if q["phase"]=="reference" else ht.float32)
    name=active["name"];require(name not in population,"one factory per whole original eager method")
    if q["phase"]=="reference":
        v=getattr(torch,kind)(*args,**kwargs);row=snapshot(v);row["factory"]=signature
    else:
        row=ref["population"][name];require(row["factory"]==signature,"exact original factory arguments")
        v=session.from_bytes(bytes.fromhex(row["raw"]),row["shape"],dtype=ht.float32,requires_grad=False);held.append(v)
        if collector.root is None:collector.bind_root(v._handle)
        active["owner"]=owner_begin(v,name)
    population[name]=row;active["tensor"]=v;return v

try:
    if q["phase"]!="reference":
        ref=json.loads(read(q["capture_report"]));require(ref["status"]=="PASS_LENGTH_REFERENCE_EAGER_AND_SCALAR_CONTRACT","actual reference")
        require(ref["contract"]==contract,"same complete upstream length contract")
        version="v5" if q["phase"]=="baseline-v5" else "v6"
        client=static["client14_before"] if version=="v5" else static["client14_after"]
        require(q["client_root"]==static["roots"][version],"exact complete client root")
        for rel,e in client.items():
            require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"exact client role");read(e)
        cold=json.loads(read(q["cold_handoff"]))
        require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"same actual cold image")
        read(q["native"]);sys.path.insert(0,q["client_root"])
        import heptatorch as ht
        from heptatorch._native import NativeSession,_parse_response
        owner=load_module("length_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
        session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
        collector=owner.Collector(session.native,out/"native/owners")
        tensor_type=ht.Tensor;dtype=ht.float32
        report.update(client14=client,client_version=version,client_root=q["client_root"],capture_report=q["capture_report"])
    else:tensor_type=torch.Tensor;dtype=torch.float32
    proxy=types.SimpleNamespace(Tensor=tensor_type,float32=dtype,
        tensor=lambda *a,**k:factory("tensor",*a,**k),randn=lambda *a,**k:factory("randn",*a,**k))
    cls,selection=selected_length_class(read(q["inputs"]["upstream_tests"]),q["inputs"]["upstream_tests"]["path"],proxy,cu.TestCase)
    report["selection"]=selection
    if ref is not None:require(selection==ref["selection"],"same whole original eager-body ASTs")
    for name in METHODS:
        active.clear();active["name"]=name;case=setup(cls,name)
        try:
            getattr(case,name)()
            positive.append(dict(method=name,status="PASS_ORIGINAL_EAGER_BODY",original_assertions=3))
        except Exception as e:positive.append(dict(method=name,status="FAIL_ORIGINAL_EAGER_BODY",error=error(e)))
        finally:
            if q["phase"]!="reference" and "tensor" in active:owner_end(active["tensor"],name,*active["owner"])
            cleanup(case)
    require(set(population)==set(METHODS),"all four F32 factory observations")
    active.clear();active["name"]="scalar_contract";v=factory("tensor",3.0,dtype=dtype)
    if q["phase"]!="reference":report["scalar_creation_owner"]=active["owner"][0]["record"]
    for style in ("builtin","bound","unbound"):
        case=setup(cls,METHODS[0]);rec=dict(style=style,scope="fixed upstream whole-method contract")
        if q["phase"]!="reference":before,first=owner_begin(v,"scalar-"+style)
        try:
            with case.assertRaisesRegex(TypeError,"^"+re.escape(contract["error_text"])+"$"):
                try:
                    value=len(v) if style=="builtin" else v.__len__() if style=="bound" else tensor_type.__len__(v)
                    rec["actual_return"]=dict(type=type(value).__name__,value=value)
                except Exception as e:
                    rec["actual_exception"]=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e));raise
            rec["status"]="PASS_COMPLETE_SCALAR_TYPE_AND_TEXT"
        except Exception as e:rec.update(status="FAIL_COMPLETE_SCALAR_TYPE_AND_TEXT",assertion_failure=error(e))
        finally:
            if q["phase"]!="reference":owner_end(v,"scalar-"+style,before,first)
            cleanup(case)
        scalar.append(rec)
    require(len(positive)==4 and len(scalar)==3,"complete finite population")
    if q["phase"]!="reference":
        for x in reversed(held):x.release()
        session.audit();report["owner_summary"]=collector.finish_after_release();session.close()
        requests=(out/"native/transport/requests.frames.bin").read_bytes();responses=(out/"native/transport/responses.frames.bin").read_bytes()
        rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01");require(len(rf)==len(sf),"complete paired frames")
        checks=[]
        for e in ranges:
            cs=[c for b in rf[e["frame_start"]:e["frame_end"]] for c in commands(b)];codes=[c[0] for c in cs]
            require(codes==[13,96]*e["calls"],"one unchanged metadata observation per length call")
            require(all(c[2]==6 for c in cs if c[0]==96),"ordinary physical F32 metadata")
            checks.append(dict(**e,codes=codes,status="PASS"))

        trace=json.loads((out/"native/transport/transport.json").read_bytes())
        require(trace["exit_code"]==0 and trace["clean_eof"] and trace["process_stopped"] and trace["cleanup_errors"]==[]
          and trace["stderr"]["bytes"]==trace["stdout_after_responses"]["bytes"]==0,"clean native terminal")
        Replay=owner.replay_type(NativeSession)
        replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
        try:
            for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"original parsed responses equal")
        finally:replay.close()
        replaytrace=json.loads((out/"replay/transport.json").read_bytes())
        require(replaytrace["exit_code"]==0 and replaytrace["clean_eof"] and replaytrace["process_stopped"] and replaytrace["cleanup_errors"]==[]
          and replaytrace["stderr"]["bytes"]==replaytrace["stdout_after_responses"]["bytes"]==0,"clean replay terminal")
        require((out/"replay/requests.frames.bin").read_bytes()==requests and (out/"replay/responses.frames.bin").read_bytes()==responses,
          "complete raw frames and all original owners identical")
        require(len(children)==2,"one native and one complete replay")
        report.update(frames=len(rf),command_checks=checks,native_terminal=trace,replay_terminal=replaytrace,
          owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()),actual_children=children)
    failed=sum(not p["status"].startswith("PASS_") for p in positive+scalar)
    report.update(status=("PASS_LENGTH_REFERENCE_EAGER_AND_SCALAR_CONTRACT" if q["phase"]=="reference" else
       "PASS_LENGTH_CONTRACT_FINITE_NATIVE") if failed==0 else "FAIL_LENGTH_CONTRACT_FINITE_NATIVE",
       failed_contracts=failed,population=population,original_positive_methods=4,original_positive_assertions=12,scalar_contract_forms=3)
except BaseException as e:report.update(status="FAIL_LENGTH_TEST_EXECUTION",failure=error(e))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as e:report.update(status="FAIL_LENGTH_TEST_EXECUTION",cleanup_error=error(e))
if client is not None:
    for e in client.values():read(e)
read(q["native"]);report["platform_probes"]=platform_probes
report["framework_files"]={n:dict(path=str(pathlib.Path(m.__file__).resolve()),**pin(pathlib.Path(m.__file__).read_bytes()))
    for n,m in (("common_utils",cu),("expecttest",expecttest))}
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,phase=q["phase"],
 failed=report.get("failed_contracts"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
