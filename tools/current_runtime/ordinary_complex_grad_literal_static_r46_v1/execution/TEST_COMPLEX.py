#!/usr/bin/env python3
"""Actual finite complex conversion, shared warning and unchanged original mixed test."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from COMPLEX_COMMON import *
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



repair=json.loads(read(q["execution_repair"]))
require(repair["status"]=="EXPLICIT_DEFERRED_WARNING_CONTRACT_OBSERVER" and
  repair["new_worker"]==q["inputs"]["worker"] and repair["new_common"]==q["inputs"]["complex_common"],"explicit exact worker adaptation")
require(q["phase"] in ("reference","baseline","candidate"),"explicit complex phase")
require(q["case_mode"] in ("matrix","warning","deferred_warning"),"finite actual mode")
require(q["case_mode"]!="warning" or q["phase"]!="baseline","warning comparison uses established parent and new explicit complex slot")
require(torch.is_warn_always_enabled() is False,"original default warnAlways=False")
static=json.loads(read(q["static_report"]));require(static["status"]=="PASS_CANONICAL_COMPLEX_GRAD_LITERAL_STATIC","whole client proof")
contract=scalar_contracts(read(q["inputs"]["cpp"]))
test_contract=original_test_contract(read(q["inputs"]["creation_tests"]))
population=cases() if q["case_mode"]=="matrix" else (deferred_population() if q["case_mode"]=="deferred_warning" else warning_population())
rows=[];owner_checks=[];ranges=[];held=[];session=collector=client=ref=None
report=dict(schema="tensor-complex-scalar-finite-actual-r46-v1",status="RUNNING",phase=q["phase"],case_mode=q["case_mode"],
 scenario=q.get("scenario"),provenance=oracle["PROVENANCE"],contract=contract,original_test_contract=test_contract,
 population=population,rows=rows,owner_checks=owner_checks,actual_argv=sys.orig_argv,
 python=q["python"],static_report=q["static_report"],native=q["native"],cold_handoff=q["cold_handoff"],
 framework="unchanged original common_utils.TestCase assertions and whole original mixed scalar method",
 numerical_Tensor_fallback=False,source_compiler_cold_executed=False,full_SOURCE_or_17_gate_qualification=False,
 shared_warning_scope="fresh process; default warnAlways=False; same existing float/complex helper",
 reference_warning_origin_projection=q["execution_repair"],
 exclusions=["Dynamo","offset slicing scalar test","torch_function overrides","tracing",
 "high-rank or geometry","autograd backward","general GC","warnAlways=True control"])
def setup(kind=None):
    case=(kind or cu.TestCase)()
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
def owner_equal(label,before,after,values):
    require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all8 tables unchanged")
    require(all(before["memory"].node(v._handle)==after["memory"].node(v._handle) for v in values),"all84 words unchanged")
    owner_checks.append(dict(label=label,input84_count=len(values),all8_tables_equal=True,all_inputs84_equal=True,
      complete_owner_equal=before["raw"]==after["raw"],before=before["record"],after=after["record"]))
def run_original_mixed():
    records=[];created=[];initial={};captures=[];assertions=[]
    expected=ref["original_mixed"]["factory_inputs"] if ref else None
    def factory(kind,*args,**kwargs):
        i=len(records);meta=dict(factory=kind,args=literal_arguments(args),kwargs=literal_arguments(kwargs))
        if ref:
            require(i<len(expected) and {k:expected[i][k] for k in meta}==meta,"same original factory call and order")
            p=expected[i];dtype=HT.bool_dtype if p["dtype"]=="bool" else getattr(HT,p["dtype"])
            v=session.from_bytes(bytes.fromhex(p["raw"]),p["shape"],dtype=dtype,requires_grad=p["requires_grad"])
            held.append(v);created.append(v)
            capture=collector.capture("original-mixed-factory-"+str(i))
            initial[v._handle]=capture["memory"].node(v._handle);captures.append(capture)
            rec=dict(meta,dtype=p["dtype"],shape=p["shape"],raw=p["raw"],requires_grad=p["requires_grad"])
        else:
            v=getattr(torch,kind)(*args,**kwargs)
            require(v.device.type=="cpu" and v.dtype in (torch.float32,torch.complex64),"original default input dtype and CPU")
            rec=dict(meta,dtype=str(v.dtype).split(".")[-1],shape=list(v.shape),raw=snapshot(v),requires_grad=bool(v.requires_grad))
        records.append(rec);return v
    proxy=types.SimpleNamespace(**{n:(lambda *a,_n=n,**kw:factory(_n,*a,**kw)) for n in ("tensor","zeros","Tensor")})
    klass,node=mixed_class(read(q["inputs"]["creation_tests"]),q["inputs"]["creation_tests"]["path"],proxy,cu.TestCase)
    case=setup(klass);method=case.test_simple_scalar_cast;code=method.__func__.__code__
    known={cu.TestCase.assertEqual.__code__:"assertEqual",cu.TestCase.assertRaises.__code__:"assertRaises"}
    def profile(frame,event,arg):
        if event=="call" and frame.f_back is not None and frame.f_back.f_code is code and frame.f_code in known:
            assertions.append(dict(method=known[frame.f_code],source_file=frame.f_code.co_filename,
              original_test_line=frame.f_back.f_lineno))
    result=dict(status="RUNNING",method=test_contract["method"],ast312_sha256=test_contract["ast312_sha256"],
      factory_inputs=records,assertion_calls=assertions,whole_original_method_unchanged=True,
      input_factories_only_bridge=True,original_numerical_assertions_unmodified=True)
    require(sys.getprofile() is None,"no previous execution profiler")
    try:
        sys.setprofile(profile)
        method("cpu")
        result["status"]="PASS_COMPLETE_ORIGINAL_MIXED_SCALAR_TEST"
    except Exception as e:result.update(status="FAIL_COMPLETE_ORIGINAL_MIXED_SCALAR_TEST",failure=error(e))
    finally:
        sys.setprofile(None);cleanup(case)
    counts={n:sum(x["method"]==n for x in assertions) for n in ("assertEqual","assertRaises")}
    result["counts"]=counts;result["factory_calls"]=len(records)
    if result["status"].startswith("PASS_"):
        require(counts==dict(assertEqual=7,assertRaises=11) and len(records)==8,"all eighteen original assertions and eight input factory calls")
        if ref:require(records==expected,"all original captured inputs exact")
    if ref and created:
        final=collector.capture("original-mixed-completed")
        require(all(final["memory"].node(v._handle)==initial[v._handle] for v in created),"all new original-test literal descriptors unchanged")
        owner_equal("original-mixed-final-read-only-tail",captures[-1],final,held)
        result["owner_inputs84_equal"]=True
        result["factory_owner_records"]=[x["record"] for x in captures]
        result["final_owner_record"]=final["record"]
    return result
try:
    if q["phase"]!="reference":
        ref=json.loads(read(q["capture_report"]))
        require(ref["status"]=="PASS_COMPLEX_SCALAR_REFERENCE" and ref["population"]==population and ref["contract"]==contract
          and ref["case_mode"]==q["case_mode"] and ref["scenario"]==q.get("scenario"),"same complete original reference")
        key="before" if q["phase"]=="baseline" else "after";client=static["client14_"+key]
        require(q["client_root"]==static["roots"][key],"complete explicit composed client")
        for rel,e in client.items():
            require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"exact client member");read(e)
        cold=json.loads(read(q["cold_handoff"]))
        require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_MEAN_MARKER_REPAIR" and cold["schema"]=="heptatorch.omitted-mean-marker-full64-cold-handoff.r46.v1" and cold["native"]==q["native"] and cold["all64_cold_objects_and_one_link_actual"] is True and cold["original_14_limits"]==q["original_14_limits"],"exact new actual cold image and unchanged original limits")
        read(q["native"]);sys.path.insert(0,q["client_root"])
        import heptatorch as ht
        from heptatorch import _tensor as HT
        from heptatorch._native import NativeSession,_parse_response
        require(HT._SCALAR_REQUIRES_GRAD_WARNED is False,"fresh original shared once state")
        owner=load_module("complex_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
        session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
        collector=owner.Collector(session.native,out/"native/owners");tensor_type=ht.Tensor
        report.update(client14=client,client_root=q["client_root"],capture_report=q["capture_report"])
    else:tensor_type=torch.Tensor
    values={}
    required_inputs=({x["name"] for x in deferred_scenarios()[q["scenario"]]} if q["case_mode"]=="deferred_warning" else {x["name"] for x in population})
    report["literal_input_selection"]=dict(catalog_population=len(population),required_names=sorted(required_inputs),
      reason="only actual scenario inputs; unused catalog entries are not constructed")
    for row in population:
        if row["name"] not in required_inputs:continue
        rawvalue=bytes.fromhex(row["raw"])
        if q["phase"]=="reference":
            dtype=getattr(torch,row["dtype"])
            v=(torch.frombuffer(bytearray(rawvalue),dtype=dtype).clone().reshape(row["shape"]) if rawvalue else torch.empty(row["shape"],dtype=dtype))
            if row["requires_grad"]:v.requires_grad_(True)
            require(v.device.type=="cpu" and v.dtype is dtype and list(v.shape)==row["shape"] and bool(v.requires_grad)==row["requires_grad"],"real reference literal")
            require(snapshot(v)==row["raw"],"all literal bytes unchanged")
        else:
            dtype=HT.bool_dtype if row["dtype"]=="bool" else getattr(HT,row["dtype"])
            v=session.from_bytes(rawvalue,row["shape"],dtype=dtype,requires_grad=row["requires_grad"]);held.append(v)
            if collector.root is None:collector.bind_root(v._handle)
        values[row["name"]]=v
    assertions=0
    if q["case_mode"]=="matrix":
        expected={(x["name"],x["style"]):reference_record(x["actual"]) for x in ref["rows"]} if ref else {}
        for dtype in DTYPES:
            if ref:before=collector.capture(dtype+"-conversions-before")
            for spec in population:
                if spec["dtype"]!=dtype:continue
                for style in STYLES:
                    case=setup();rec=dict(name=spec["name"],style=style,dtype=dtype)
                    if ref:first=session.native._completed
                    try:
                        actual=invoke(values[spec["name"]],style,tensor_type);rec["actual"]=actual
                        if ref:
                            rec["expected"]=expected[(spec["name"],style)]
                            compare(case,actual,rec["expected"]);assertions+=1+int(actual["kind"]==rec["expected"]["kind"]=="value")
                        else:
                            warns=[dict(type="builtins.UserWarning",text=WARNING)] if spec["requires_grad"] and style=="builtin" else []
                            case.assertEqual(reference_record(actual)["warnings"],warns);assertions+=1
                            if math.prod(spec["shape"])!=1:
                                case.assertEqual(reference_record(actual),dict(kind="error",type="builtins.ValueError",text=COUNT_ERROR,warnings=warns));assertions+=1
                            else:case.assertEqual(actual["type"],"builtins.complex");assertions+=1
                        rec["status"]="PASS"
                    except Exception as e:rec.update(status="FAIL",assertion_failure=error(e))
                    finally:
                        if ref:ranges.append(dict(name=spec["name"],style=style,count=math.prod(spec["shape"]),
                          frame_start=first,frame_end=session.native._completed,no_grad=False,protocol="complex",warning_error=False))
                        cleanup(case)
                    rows.append(rec)
            if ref:
                after=collector.capture(dtype+"-conversions-after");owner_equal(dtype,before,after,held)
        require(len(rows)==len(population)*3,"complete matrix")
        report["original_mixed"]=run_original_mixed()
        assertions+=len(report["original_mixed"]["assertion_calls"])
    elif q["case_mode"]=="deferred_warning":
        specs=deferred_scenarios()[q["scenario"]]
        expected=[deferred_reference_record(r["actual"]) for r in ref["rows"]] if ref else None
        if ref:before=collector.capture("deferred-warning-before")
        for i,spec in enumerate(specs):
            case=setup();rec=dict(index=i,**spec)
            if ref:first=session.native._completed
            try:
                context=(ht.no_grad() if ref else torch.no_grad()) if spec["no_grad"] else contextlib.nullcontext()
                with context:actual=invoke_deferred(values[spec["name"]],spec,tensor_type)
                rec["actual"]=actual
                if ref:
                    rec["expected"]=expected[i]
                    compare(case,actual,expected[i]);assertions+=1+int(actual["kind"]==expected[i]["kind"]=="value")
                else:
                    observed=deferred_reference_record(actual)
                    # The original body failure remains primary even under warnings-as-error.
                    if spec["name"]=="tracked_many":
                        case.assertEqual((observed["kind"],observed["type"],observed["text"]),("error","builtins.ValueError",COUNT_ERROR));assertions+=1
                    elif spec["name"]=="tracked_imaginary":
                        case.assertEqual((observed["kind"],observed["type"],observed["text"]),("error","builtins.RuntimeError","value cannot be converted to type double without overflow"));assertions+=1
                    elif spec["mode"]=="error" and i==0:
                        case.assertEqual((observed["kind"],observed["type"],observed["text"]),("error","builtins.UserWarning",WARNING));assertions+=1
                    else:
                        case.assertEqual(observed["type"],"builtins."+spec["protocol"]);assertions+=1
                rec["status"]="PASS"
            except Exception as e:rec.update(status="FAIL",assertion_failure=error(e))
            finally:
                if ref:ranges.append(dict(name=spec["name"],style="builtin",count=2 if spec["name"]=="tracked_many" else 1,
                  frame_start=first,frame_end=session.native._completed,no_grad=spec["no_grad"],protocol=spec["protocol"],
                  warning_error=actual.get("type")=="builtins.UserWarning",deferred=True))
                cleanup(case)
            rows.append(rec)
        if ref:
            after=collector.capture("deferred-warning-after");owner_equal("deferred-warning",before,after,held)
        report["deferred_body_error_priority_contract"]=True
    else:
        scenario=q["scenario"];specs=warning_scenarios()[scenario];contract_rows=expected_warning_rows(scenario)
        expected=[reference_record(r["actual"]) for r in ref["rows"]] if ref else contract_rows
        if ref:before=collector.capture("shared-warning-before")
        for i,spec in enumerate(specs):
            case=setup();rec=dict(index=i,**spec)
            if ref:first=session.native._completed
            try:
                context=(ht.no_grad() if ref else torch.no_grad()) if spec["no_grad"] else contextlib.nullcontext()
                with context:actual=invoke(values[spec["name"]],spec["style"],tensor_type,spec["protocol"],spec["filter"])
                rec.update(actual=actual,expected=expected[i])
                compare(case,actual if ref else reference_record(actual),expected[i]);assertions+=1+int(actual["kind"]==expected[i]["kind"]=="value")
                if not ref:compare(case,reference_record(actual),contract_rows[i])
                rec["status"]="PASS"
            except Exception as e:rec.update(status="FAIL",assertion_failure=error(e))
            finally:
                if ref:ranges.append(dict(name=spec["name"],style=spec["style"],count=1 if spec["name"]=="tracked_scalar" else 2,
                  frame_start=first,frame_end=session.native._completed,no_grad=spec["no_grad"],protocol=spec["protocol"],
                  warning_error=actual.get("type")=="builtins.UserWarning"))
                cleanup(case)
            rows.append(rec)
        if ref:
            after=collector.capture("shared-warning-after");owner_equal("shared-warning",before,after,held)
        report["warning_expected_contract"]=contract_rows
    if ref:
        for v in reversed(held):v.release()
        session.audit();report["owner_summary"]=collector.finish_after_release();session.close()
        requests=(out/"native/transport/requests.frames.bin").read_bytes();responses=(out/"native/transport/responses.frames.bin").read_bytes()
        rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01");require(len(rf)==len(sf),"complete paired frames")
        checks=[]
        for row in ranges:
            groups=[commands(b) for b in rf[row["frame_start"]:row["frame_end"]]]
            codes=[c[0] for g in groups for c in g]
            core_groups=([[13,96]] if row["count"]!=1 or (row["warning_error"] and not row.get("deferred")) else [[13,96],[13,96],[13,96],[98]])
            if q["phase"]=="baseline" and row["style"]!="builtin":core_groups=[]
            want=([x for g in core_groups for x in ([60130]+g+[60130])] if row["no_grad"] else [x for g in core_groups for x in g])
            require(codes==want,"exact original metadata/item and no_grad requests "+row["name"]+"/"+row["style"])
            if row["no_grad"]:
                toggles=[c for g in groups for c in g if c[0]==60130]
                require([c[1] for c in toggles]==[0,1]*len(core_groups),"exact native no_grad reset pairs")
            checks.append(dict(**row,codes=codes,status="PASS"))
        trace=terminal(out/"native/transport/transport.json")
        Replay=owner.replay_type(NativeSession)
        replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
        try:
            for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"original full response decoder")
        finally:replay.close()
        replaytrace=terminal(out/"replay/transport.json")
        require((out/"replay/requests.frames.bin").read_bytes()==requests and (out/"replay/responses.frames.bin").read_bytes()==responses,"all raw frames and Owner replay")
        require(len(children)==2,"one actual plus exact replay")
        report.update(frames=len(rf),command_checks=checks,native_terminal=trace,replay_terminal=replaytrace,
          owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()),actual_children=children)
    failed=sum(r["status"]!="PASS" for r in rows)
    mixed_failed=q["case_mode"]=="matrix" and not report["original_mixed"]["status"].startswith("PASS_")
    report.update(status=("PASS_COMPLEX_SCALAR_REFERENCE" if q["phase"]=="reference" else "PASS_COMPLEX_SCALAR_FINITE_NATIVE") if failed==0 and not mixed_failed else "FAIL_COMPLEX_SCALAR_FINITE_NATIVE",
      failed_contracts=failed,original_mixed_failed=bool(mixed_failed),cases=len(population),protocol_forms=len(rows),
      original_assertions_executed=assertions)
except BaseException as e:report.update(status="FAIL_COMPLEX_SCALAR_TEST_EXECUTION",failure=error(e))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as e:report.update(status="FAIL_COMPLEX_SCALAR_TEST_EXECUTION",cleanup_error=error(e))
if client is not None:
    for e in client.values():read(e)
read(q["native"]);report["platform_probes"]=platform_probes
report["framework_files"]={n:dict(path=str(pathlib.Path(m.__file__).resolve()),**pin(pathlib.Path(m.__file__).read_bytes()))
 for n,m in (("common_utils",cu),("expecttest",expecttest))}
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,phase=q["phase"],mode=q["case_mode"],
 scenario=q.get("scenario"),failed=report.get("failed_contracts"),mixed_failed=report.get("original_mixed_failed"),
 cases=report.get("cases"),forms=report.get("protocol_forms"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
