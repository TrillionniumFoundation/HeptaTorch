#!/usr/bin/env python3
"""Finite original integral-scalar contracts; no source or Dynamo qualification."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from INT_COMMON import *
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


require(q["phase"] in ("reference","baseline","candidate"),"explicit integral phase")
static=json.loads(read(q["static_report"]));require(static["status"]=="PASS_ISOLATED_INTEGRAL_SCALAR_SLOT_STATIC","whole client proof")
contract=scalar_contracts(read(q["inputs"]["cpp"]),read(q["inputs"]["numbers"]),read(q["inputs"]["typecast"]),read(q["inputs"]["overflows"]))
test_boundary=original_test_boundary(read(q["inputs"]["creation_tests"]),read(q["inputs"]["nb_tests"]))
population=cases();rows=[];owner_checks=[];ranges=[];held=[];session=collector=client=ref=None
report=dict(schema="tensor-integral-scalar-finite-actual-r46-v1",status="RUNNING",phase=q["phase"],
 provenance=oracle["PROVENANCE"],contract=contract,original_tests=test_boundary,population=population,rows=rows,owner_checks=owner_checks,
 actual_argv=sys.orig_argv,python=q["python"],static_report=q["static_report"],native=q["native"],cold_handoff=q["cold_handoff"],
 framework="unchanged original common_utils.TestCase.assertEqual and assertRaisesRegex",
 actual_contract_matrix_not_whole_upstream_tests=True,native_Tensor_numerical_fallback=False,
 source_compiler_cold_executed=False,full_SOURCE_or_17_gate_qualification=False,
 exclusions=["Dynamo compilation","mixed int/float/complex whole original scalar cast test","original slicing offset test",
 "torch_function overrides","tracing","high-rank or geometry domains","autograd backward or general lifetime"])
def setup():
    case=cu.TestCase()
    require(type(case).assertEqual is cu.TestCase.assertEqual and case.precision==0 and case.rel_tol==0,"original exact comparer")
    case.setUp();return case
def cleanup(case):
    case.tearDown();require(case.doCleanups(),"original cleanup")
def snapshot(v):
    return bytes(v.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
def terminal(p):
    t=json.loads(p.read_bytes())
    require(t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and t["cleanup_errors"]==[]
       and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"complete clean native terminal")
    return t
try:
    if q["phase"]!="reference":
        ref=json.loads(read(q["capture_report"]))
        require(ref["status"]=="PASS_INTEGRAL_SCALAR_REFERENCE" and ref["population"]==population and ref["contract"]==contract,"same complete reference population")
        key="before" if q["phase"]=="baseline" else "after"
        client=static["client14_"+key]
        require(q["client_root"]==static["roots"][key],"complete explicit client overlay")
        for rel,e in client.items():
            require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"exact client member");read(e)
        cold=json.loads(read(q["cold_handoff"]))
        require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"same actual image")
        read(q["native"]);sys.path.insert(0,q["client_root"])
        import heptatorch as ht
        from heptatorch import _tensor as HT
        from heptatorch._native import NativeSession,_parse_response
        owner=load_module("integral_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
        session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
        collector=owner.Collector(session.native,out/"native/owners")
        tensor_type=ht.Tensor
        report.update(client14=client,client_root=q["client_root"],capture_report=q["capture_report"])
    else:tensor_type=torch.Tensor
    values={}
    for row in population:
        raw=bytes.fromhex(row["raw"])
        if q["phase"]=="reference":
            dtype=getattr(torch,row["dtype"])
            v=(torch.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(row["shape"]) if raw else torch.empty(row["shape"],dtype=dtype))
            if row["requires_grad"]:v.requires_grad_(True)
            require(v.device.type=="cpu" and v.dtype is dtype and list(v.shape)==row["shape"] and bool(v.requires_grad)==row["requires_grad"],"real reference literal")
            require(snapshot(v)==row["raw"],"complete literal bytes unchanged through Torch")
        else:
            dtype=HT.bool_dtype if row["dtype"]=="bool" else getattr(HT,row["dtype"])
            v=session.from_bytes(raw,row["shape"],dtype=dtype,requires_grad=row["requires_grad"]);held.append(v)
            if collector.root is None:collector.bind_root(v._handle)
        values[row["name"]]=v
    expected={(x["name"],x["style"]):x["actual"] for x in ref["rows"]} if ref else {}
    assertions=0
    for dtype in DTYPES:
        if q["phase"]!="reference":
            before=collector.capture(dtype+"-all-conversions-before")
            first_group=session.native._completed
        for spec in population:
            if spec["dtype"]!=dtype:continue
            for style in STYLES:
                case=setup();rec=dict(name=spec["name"],style=style,dtype=dtype)
                if q["phase"]!="reference":first=session.native._completed
                try:
                    actual=invoke(values[spec["name"]],style,tensor_type);rec["actual"]=actual
                    case.assertEqual(actual["warnings"],[]);assertions+=1
                    if ref is not None:
                        rec["expected"]=expected[(spec["name"],style)]
                        compare(case,actual,rec["expected"]);assertions+=1+int(actual["kind"]=="value" and rec["expected"]["kind"]=="value")
                    else:
                        count=math.prod(spec["shape"])
                        if count!=1:
                            case.assertEqual(actual,dict(kind="error",type="builtins.ValueError",text=contract["numel_error_text"],warnings=[]));assertions+=1
                        elif actual["kind"]=="error":
                            allowed={"builtins.RuntimeError","builtins.ValueError","builtins.OverflowError"}
                            require(actual["type"] in allowed,"original scalar exception class")
                        else:case.assertEqual(actual["type"],"builtins.int");assertions+=1
                    rec["status"]="PASS"
                except Exception as e:rec.update(status="FAIL",assertion_failure=error(e))
                finally:
                    if q["phase"]!="reference":
                        ranges.append(dict(name=spec["name"],style=style,frame_start=first,frame_end=session.native._completed,
                          count=math.prod(spec["shape"])))
                    cleanup(case)
                rows.append(rec)
        if q["phase"]!="reference":
            after=collector.capture(dtype+"-all-conversions-after")
            require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all8 tables unchanged by integral conversions")
            require(all(before["memory"].node(v._handle)==after["memory"].node(v._handle) for v in held),"every literal all84 words unchanged")
            owner_checks.append(dict(dtype=dtype,frame_start=first_group,frame_end=session.native._completed,
              input84_count=len(held),all8_tables_equal=True,all_inputs84_equal=True,
              complete_owner_equal=before["raw"]==after["raw"],before=before["record"],after=after["record"]))
    require(len(rows)==len(population)*3,"all finite protocol forms")
    if q["phase"]!="reference":
        for v in reversed(held):v.release()
        session.audit();report["owner_summary"]=collector.finish_after_release();session.close()
        requests=(out/"native/transport/requests.frames.bin").read_bytes();responses=(out/"native/transport/responses.frames.bin").read_bytes()
        rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01");require(len(rf)==len(sf),"complete paired frames")
        checks=[]
        for row in ranges:
            codes=[c[0] for b in rf[row["frame_start"]:row["frame_end"]] for c in commands(b)]
            want=[] if q["phase"]=="baseline" else ([13,96] if row["count"]!=1 else [13,96,13,96,13,96,98])
            require(codes==want,"exact original metadata/item calls for "+row["name"]+"/"+row["style"])
            checks.append(dict(**row,codes=codes,status="PASS"))
        trace=terminal(out/"native/transport/transport.json")
        Replay=owner.replay_type(NativeSession)
        replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
        try:
            for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"unchanged original response decoder")
        finally:replay.close()
        replaytrace=terminal(out/"replay/transport.json")
        require((out/"replay/requests.frames.bin").read_bytes()==requests and (out/"replay/responses.frames.bin").read_bytes()==responses,"complete raw frame and Owner replay")
        require(len(children)==2,"one actual and one original full replay")
        report.update(frames=len(rf),command_checks=checks,native_terminal=trace,replay_terminal=replaytrace,
          owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()),actual_children=children)
    failed=sum(r["status"]!="PASS" for r in rows)
    report.update(status=("PASS_INTEGRAL_SCALAR_REFERENCE" if q["phase"]=="reference" else
      "PASS_INTEGRAL_SCALAR_FINITE_NATIVE") if failed==0 else "FAIL_INTEGRAL_SCALAR_FINITE_NATIVE",
      failed_contracts=failed,cases=len(population),protocol_forms=len(rows),original_assertions_executed=assertions)
except BaseException as e:report.update(status="FAIL_INTEGRAL_SCALAR_TEST_EXECUTION",failure=error(e))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as e:report.update(status="FAIL_INTEGRAL_SCALAR_TEST_EXECUTION",cleanup_error=error(e))
if client is not None:
    for e in client.values():read(e)
read(q["native"]);report["platform_probes"]=platform_probes
report["framework_files"]={n:dict(path=str(pathlib.Path(m.__file__).resolve()),**pin(pathlib.Path(m.__file__).read_bytes()))
    for n,m in (("common_utils",cu),("expecttest",expecttest))}
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,phase=q["phase"],
 failed=report.get("failed_contracts"),cases=report.get("cases"),forms=report.get("protocol_forms"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
