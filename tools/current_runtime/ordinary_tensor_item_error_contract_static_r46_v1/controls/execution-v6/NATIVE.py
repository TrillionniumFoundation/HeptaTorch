#!/usr/bin/env python3
"""Actual native item baseline or candidate; original methods and owned frames."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from ITEM_COMMON import *
import inspect,os,traceback,unittest
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit native Python flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed Python")
for e in q["inputs"].values():read(e)
static=json.loads(read(q["static_report"]));capture=json.loads(read(q["capture_report"]))
require(static["status"]=="PASS_ISOLATED_ITEM_V5_CLIENT_ONLY" and capture["status"]=="PASS_ORIGINAL_ITEM_REFERENCE","actual static and reference")
require(q["client_version"] in ("v4","v5"),"explicit client selection")
client=static["client14_before"] if q["client_version"]=="v4" else static["client14_after"]
require(q["client_root"]==static["roots"][q["client_version"]],"explicit whole client root")
for rel,e in client.items():
    require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"exact client role")
    read(e)
cold=json.loads(read(q["cold_handoff"]));require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"same actual original cold image")
read(q["native"])
rows=capture["population"];verify_population(rows)
require(capture["variant_metadata"]["original_positive_variants"]==0,"original item has no variants")
children=[]
def audit(event,args):
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("native phase has no Torch numerical implementation")
    if event=="subprocess.Popen":
        require(len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],"only native execution and exact frame replay")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
    if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("no additional process or network")
sys.addaudithook(audit)
sys.path.insert(0,q["client_root"])
import heptatorch as ht
from heptatorch._native import NativeSession, _parse_response
require("torch" not in sys.modules,"real native client only")
owner=load_module("item_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
torch_metadata=types.SimpleNamespace(Tensor=ht.Tensor,device=lambda d:types.SimpleNamespace(type=d))
dtype_metadata=types.SimpleNamespace(is_complex=False,native=ht.float32)
sys.path.insert(0,q["expecttest_root"])
import expecttest
require(pin(pathlib.Path(expecttest.__file__).read_bytes())=={k:q["inputs"]["expecttest"][k] for k in ("bytes","sha256")},"whole real expecttest")
assertion_base,assertion_contract=original_error_assertion_base(read(q["inputs"]["common_utils"]),q["inputs"]["common_utils"]["path"],expecttest,capture["assertion_contract"]["native_devices"])
require(assertion_contract==capture["assertion_contract"],"actual original assertion branch and complete method")
cls,selection=selected_class(read(q["inputs"]["test_ops"]),q["inputs"]["test_ops"]["path"],torch_metadata,assertion_base)
require(selection==capture["selection"],"all original method ASTs and decorators")
default_process=original_sample_identity(read(q["inputs"]["opinfo_core"]),q["inputs"]["opinfo_core"]["path"])
events=[];error_checks=[];positive_checks=[];owner_checks=[];held=[];session=None;collector=None;fatal=None;owner_summary=None
active={}
def original_phase():
    frame=inspect.currentframe()
    for _ in range(24):
        if frame is None:break
        if frame.f_code.co_filename==q["inputs"]["test_ops"]["path"]:return frame.f_code.co_name
        frame=frame.f_back
    return "Scalar.cpp"
class ItemOp:
    method_variant=inplace_variant=operator_variant=inplace_operator_variant=None
    aliases=()
    test_conjugated_samples=capture["variant_metadata"]["test_conjugated_samples"]
    supports_inplace_autograd=False
    def supported_backward_dtypes(self,device):
        require(device=="cpu","fixed device");return ()
    def error_inputs(self,device):
        require(device=="cpu","fixed original error device");return iter((self.error_input,))
    def sample_inputs(self,*args,**kwargs):
        require(args==("cpu",dtype_metadata) and kwargs==dict(requires_grad=False,include_conjugated_inputs=False),"unchanged original positive sample invocation")
        return iter(self.positive)
    def __call__(self,v,*args,**kwargs):
        require(args==() and kwargs=={},"exact original item arguments")
        kind,index=identities[id(v)];active.update(kind=kind,sample=index)
        return actual_item(v)
def actual_item(v):
    kind,index=active["kind"],active["sample"]
    first=session.native._completed
    before=collector.capture("%s-%s-before-item-%s"%(kind,index,len(events)))
    record=dict(kind=kind,sample=index,phase=original_phase(),frame_start=first)
    try:
        value=ht.Tensor.item(v);record.update(status="RETURN",result=atom(value));return value
    except Exception as e:
        record.update(status="EXCEPTION",exception=dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e)));raise
    finally:
        last=session.native._completed
        after=collector.capture("%s-%s-after-item-%s"%(kind,index,len(events)))
        require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all eight tables unchanged by item")
        require(before["memory"].node(v._handle)==after["memory"].node(v._handle),"all84 original input words unchanged")
        owner_checks.append(dict(kind=kind,sample=index,all8_tables_equal=True,input84_equal=True,
            complete_owner_equal=before["raw"]==after["raw"],before=before["record"],after=after["record"]))
        record["frame_end"]=last;events.append(record)
def make_input(r,kind):
    x=session.from_bytes(bytes.fromhex(r["raw"]),r["shape"],dtype=ht.float32,requires_grad=False)
    held.append(x);identities[id(x)]=(kind,r["index"])
    if collector.root is None:collector.bind_root(x._handle)
    sample=types.SimpleNamespace(input=x,args=(),kwargs={},output_process_fn_grad=default_process,broadcasts_input=False)
    return sample
report=dict(schema="tensor-item-actual-native-r46-v1",status="RUNNING",client_version=q["client_version"],client_root=q["client_root"],
    native=q["native"],cold_handoff=q["cold_handoff"],static_report=q["static_report"],capture_report=q["capture_report"],
    client14=client,selection=selection,variant_metadata=capture["variant_metadata"],events=events,error_checks=error_checks,
    positive_checks=positive_checks,owner_checks=owner_checks,actual_argv=sys.orig_argv,python=q["python"],
    Torch_executed=False,native_executed=False,source_compiler_cold_executed=False,full_suite_qualification=False,all17_closed=False,
    original_method_bodies_unchanged=True,original_error_assertions=assertion_contract,
    positive_assertions="original two traversals; cross-backend original TestCase.assertEqual runs separately")
try:
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
    report["native_executed"]=True
    collector=owner.Collector(session.native,out/"native/owners");identities={};op=ItemOp()
    errors=[make_input(r,"error") for r in rows["errors"]]
    positives=[make_input(r,"positive") for r in rows["positive"]]
    empty=make_input(rows["empty"],"empty_contract")
    for i,s in enumerate(errors):
        op.error_input=types.SimpleNamespace(sample_input=s,error_type=RuntimeError,error_regex=rows["errors"][i]["error_regex"])
        case=cls("test_errors");case.setUp()
        try:case.test_errors("cpu",op);error_checks.append(dict(index=i,status="PASS_ORIGINAL_ASSERT_RAISES_REGEX"))
        except Exception as e:error_checks.append(dict(index=i,status="FAIL_ORIGINAL_ASSERT_RAISES_REGEX",error=error(e)))
        finally:case.tearDown();require(case.doCleanups(),"original stdlib cleanup")
    op.positive=positives;case=cls("test_variant_consistency_eager");case.setUp()
    try:case.test_variant_consistency_eager("cpu",dtype_metadata,op)
    finally:case.tearDown();require(case.doCleanups(),"original positive cleanup")
    case=cls("test_errors");case.setUp();active.update(kind="empty_contract",sample=0)
    try:
        with case.assertRaisesRegex(RuntimeError,"^a Tensor with 0 elements cannot be converted to Scalar$"):actual_item(empty.input)
        empty_check=dict(status="PASS_SCALAR_CPP_EMPTY_CONTRACT")
    except Exception as e:empty_check=dict(status="FAIL_SCALAR_CPP_EMPTY_CONTRACT",error=error(e))
    finally:case.tearDown();require(case.doCleanups(),"empty contract cleanup")
    report["empty_contract"]=empty_check
    positive=[e for e in events if e["kind"]=="positive"];ref=[e for e in capture["events"] if e["kind"]=="positive"]
    require(len(positive)==len(ref)==8,"all positive calls in both original traversals")
    for i,(a,b) in enumerate(zip(ref,positive)):
        require(a["sample"]==b["sample"],"same original positive order")
        positive_checks.append(dict(index=i,status="PASS" if a["result"]==b.get("result") and b["status"]=="RETURN" else "FAIL",
            actual=b.get("result"),expected=a["result"]))
    require(len(events)==13 and len(error_checks)==4 and len(owner_checks)==13,"four errors, four samples twice, separate empty")
    for x in reversed(held):x.release()
    session.audit();owner_summary=collector.finish_after_release();session.close()
    requests=(out/"native/transport/requests.frames.bin").read_bytes();responses=(out/"native/transport/responses.frames.bin").read_bytes()
    rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01");require(len(rf)==len(sf),"complete paired frames")
    command_checks=[]
    for e in events:
        cs=[c for b in rf[e["frame_start"]:e["frame_end"]] for c in commands(b)]
        codes=[c[0] for c in cs]
        expected=[13,96,13,96,98] if e["kind"]=="positive" else [13,96]
        require(codes==expected,"exact single numel observation and unchanged values decoding path")
        require(all(c[2]==6 for c in cs if c[0]==96),"physical F32 metadata")
        if e["kind"]=="positive":require(cs[-1][2:4]==[0,1],"one original logical element")
        command_checks.append(dict(kind=e["kind"],sample=e["sample"],codes=codes,status="PASS"))
    trace=json.loads((out/"native/transport/transport.json").read_bytes())
    require(trace["exit_code"]==0 and trace["clean_eof"] and trace["process_stopped"] and trace["cleanup_errors"]==[]
        and trace["stderr"]["bytes"]==trace["stdout_after_responses"]["bytes"]==0,"actual native clean terminal")
    Replay=owner.replay_type(NativeSession)
    replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
    try:
        for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"all original parsed responses equal; complete raw wire is compared below")
    finally:replay.close()
    replaytrace=json.loads((out/"replay/transport.json").read_bytes())
    require(replaytrace["exit_code"]==0 and replaytrace["clean_eof"] and replaytrace["process_stopped"]
        and replaytrace["cleanup_errors"]==[] and replaytrace["stderr"]["bytes"]==replaytrace["stdout_after_responses"]["bytes"]==0,"actual fresh replay clean terminal")
    require((out/"replay/requests.frames.bin").read_bytes()==requests and (out/"replay/responses.frames.bin").read_bytes()==responses,"entire original wire streams identical")
    require(len(children)==2,"one original native and one deterministic complete replay")
    report.update(owner_summary=owner_summary,command_checks=command_checks,frames=len(rf),actual_children=children,
       native_terminal=trace,replay_terminal=replaytrace,owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
    failed=sum(x["status"].startswith("FAIL") for x in error_checks)+sum(x["status"]!="PASS" for x in positive_checks)+(empty_check["status"].startswith("FAIL"))
    report.update(status="PASS_ITEM_CONTRACT_FINITE_NATIVE" if failed==0 else "FAIL_ITEM_CONTRACT_FINITE_NATIVE",
        failed_contracts=failed,original_error_samples=4,original_positive_samples=4,positive_calls=8,empty_contract_cases=1)
except BaseException as e:
    report.update(status="FAIL_ITEM_TEST_EXECUTION",failure=error(e))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as e:report["cleanup_error"]=error(e);report["status"]="FAIL_ITEM_TEST_EXECUTION"
for e in client.values():read(e)
read(q["native"]);require("torch" not in sys.modules,"no Python numerical fallback")
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,client=q["client_version"],failed=report.get("failed_contracts"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_ITEM_CONTRACT_FINITE_NATIVE" else 1)
