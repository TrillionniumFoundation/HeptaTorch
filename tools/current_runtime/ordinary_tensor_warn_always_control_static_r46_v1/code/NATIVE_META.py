#!/usr/bin/env python3
"""Native warning control with fixed original TestCase and full native Owner/frame replay."""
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
platform_probes=[];children=[];native_armed=False
def audit(event,args):
    if event=="subprocess.Popen" and args[0]=="uname" and list(args[1])==["uname","-p"] and args[2] is None and args[3] is None and not platform_probes:
        import shutil
        executable=pathlib.Path(shutil.which("uname")).resolve()
        require(dict(path=str(executable),**pin(executable.read_bytes()))==q["platform_probe"],"exact original standard-library platform executable")
        platform_probes.append(dict(executable=str(executable),argv=list(args[1]),file=pin(executable.read_bytes()),caller="standard-library platform._Processor.from_subprocess"))
        return
    if event=="subprocess.Popen" and native_armed:
        require(len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],"one native plus one replay")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]));return
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("no extra child or network")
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
def check_warning_bound_context(q):
    S=json.loads(read(q["source"]));E=json.loads(read(q["source_completion"]))
    require(S["status"]=="PASS_SOURCE_ONLY" and S["functions"]==4415 and S["external_calls_after"]==24227,
            "actual current SOURCE identity/count")
    require(E["source"]==q["source"] and E["source_authority"]==S["source_authority"],"actual completed SOURCE")
    original=E["authority"];require(set(original["six"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"actual six")
    six={n:read(p) for n,p in original["six"].items()}
    r=json.loads(six["request.json"]);x=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
    require(all(z["job_id"]==original["job_id"] and z["launch_nonce"]==original["nonce"] for z in (r,x,w)),"actual source job")
    require(x["exit_code"]==0 and not x["cancelled"] and not x["timed_out"] and x["output_complete"] and x["output_durable"] and w["exit_sha256"]==pin(six["exit.json"])["sha256"],"real source success")
    require(six["stderr.log"]==b"" and json.loads(six["stdout.log"].splitlines()[-1])==E["terminal_record"],"complete source stream")
    for stream in ("stdout","stderr"):
        require(x["log_bytes"][stream]["seen"]==x["log_bytes"][stream]["stored"]==len(six[stream+".log"]) and not x["log_truncated"][stream] and x["log_errors"][stream] is None and x["log_synced"][stream],"complete durable source log")
    cold=json.loads(read(q["cold_handoff"]))
    require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"actual same 5a image")
    read(q["native"])
    manifest=json.loads(read(q["client_manifest"]))
    require(manifest["schema"]=="global-warning-client14-before-after-v1" and manifest["only_changed_clients"]==["heptatorch/__init__.py","heptatorch/_tensor.py"],"explicit two-client warning overlay")
    require(len(manifest["before"])==len(manifest["after"])==14 and manifest["client_is_explicit_overlay_not_SOURCE_client"] is True,"complete explicit overlay")
    for side in ("before","after"):
        for p in manifest[side].values():read(p)
    return S,E,cold,manifest

S,E,cold,manifest=check_warning_bound_context(q)
require(q["scenario"] in SCENARIOS+EXTENDED_SCENARIOS and q["client_version"] in ("baseline","candidate"),"fixed complete scenario/version")
capture=json.loads(read(q["capture_report"]))
require(capture["status"]=="PASS_WARNING_REFERENCE_EXECUTION" and capture["scenario"]==q["scenario"],"actual fixed reference")
side="before" if q["client_version"]=="baseline" else "after";client=manifest[side]
for rel,e in client.items():
    require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"complete client root");read(e)
sys.path.insert(0,q["client_root"])
import heptatorch as ht
from heptatorch._native import NativeSession,_parse_response
from torch.utils._python_dispatch import TorchDispatchMode
class NoReferenceProductKernels(TorchDispatchMode):
    def __torch_dispatch__(self,func,types,args=(),kwargs=None):
        raise RuntimeError("native warning test must not execute a Torch product kernel: "+str(func))
owner=load_module("warning_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
session=None;collector=None;held=[];records=[];ownership=[]
class API:
    Tensor=ht.Tensor
    no_grad=staticmethod(ht.no_grad)
    def __getattr__(self,name):
        require(name in ("set_warn_always","is_warn_always_enabled"),"explicit public warning lookup")
        return getattr(ht,name)
    def tensor(self,*args,**kwargs):
        x=session.tensor(*args,**kwargs);held.append(x)
        if collector.root is None:collector.bind_root(x._handle)
        return x
    def tensor_record(self,x):
        if not any(x is y for y in held):held.append(x)
        m,raw=x._values()
        require(m.dtype is ht.float32 and len(m.shape)<=4,"actual CPU F32 scope")
        require(type(raw) is bytes and len(raw)==m.numel*m.dtype.itemsize,"complete native logical bytes")
        return dict(type="Tensor",shape=list(m.shape),dtype="float32",requires_grad=m.requires_grad,
                    raw_hex=raw.hex())
api=API()
original,method=selected_original(read(q["fixed_test"]),q["fixed_test"]["path"],read(q["inputs"]["common_utils"]),q["inputs"]["common_utils"]["path"],api,cu)
report=dict(schema="fixed-warning-native-v1",status="RUNNING",scenario=q["scenario"],client_version=q["client_version"],
    provenance=oracle["PROVENANCE"],original_eleven_checks=oracle["CHECKS"],source=q["source"],source_completion=q["source_completion"],
    cold_handoff=q["cold_handoff"],native=q["native"],client_manifest=q["client_manifest"],client14=client,client_root=q["client_root"],
    capture_report=q["capture_report"],python=q["python"],actual_argv=sys.orig_argv,records=records,original_method=method,
    original_method_executed=False,test_execution_complete=False,full_suite_qualification=False,
    Torch_framework_loaded=True,Torch_product_kernels_permitted=False,source_compiler_cold_executed=False)
from WARNING_PROJECT_META import project_observation
try:
    native_armed=True
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
    collector=owner.Collector(session.native,out/"native/owners")
    steps=get_steps(q["scenario"])
    require([r["spec"] for r in capture["records"]]==steps,"all reference actions in original order")
    for step,reference in zip(steps,capture["records"]):
        before=collector.capture(step["id"]+"-before") if collector.root is not None else None
        first=session.native._completed
        with NoReferenceProductKernels():observed=get_observation(step,api,np,original,q["scenario"])
        last=session.native._completed
        after=collector.capture(step["id"]+"-after") if collector.root is not None else None
        ownership.append(dict(id=step["id"],before=None if before is None else before["record"],after=None if after is None else after["record"],
                              full84_and_all8_tables_captured=after is not None,frame_start=first,frame_end=last))
        records.append(dict(spec=step,observation=observed,projected_observation=project_observation(observed),
                            matches_reference=project_observation(observed)==project_observation(reference["observation"]),
                            frame_start=first,frame_end=last))
        if step["operation"]=="original_math_pow":report["original_method_executed"]=True
    require(len(records)==len(steps),"no omitted observation")
    for x in reversed(held):x.release()
    session.audit();summary=collector.finish_after_release();session.close()
    requests=(out/"native/transport/requests.frames.bin").read_bytes()
    responses=(out/"native/transport/responses.frames.bin").read_bytes()
    rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01")
    require(len(rf)==len(sf),"complete paired frames")
    command_checks=[]
    for r in records:
        cs=[c for body in rf[r["frame_start"]:r["frame_end"]] for c in commands(body)]
        if r["spec"]["operation"] in ("get","set","arity","thread_set_get","thread_get") or (r["spec"]["operation"]=="invalid" and r["spec"]["label"]!="tensor"):
            require(cs==[],"global flag and validation are client-only")
        command_checks.append(dict(id=r["spec"]["id"],codes=[c[0] for c in cs]))
    trace=json.loads((out/"native/transport/transport.json").read_bytes())
    require(trace["exit_code"]==0 and trace["clean_eof"] and trace["process_stopped"] and trace["cleanup_errors"]==[]
        and trace["stderr"]["bytes"]==trace["stdout_after_responses"]["bytes"]==0,"native clean terminal")
    Replay=owner.replay_type(NativeSession)
    replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
    try:
        for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"every complete parsed response")
    finally:replay.close()
    replaytrace=json.loads((out/"replay/transport.json").read_bytes())
    require(replaytrace["exit_code"]==0 and replaytrace["clean_eof"] and replaytrace["process_stopped"]
        and replaytrace["cleanup_errors"]==[] and replaytrace["stderr"]["bytes"]==replaytrace["stdout_after_responses"]["bytes"]==0,"fresh replay clean terminal")
    require((out/"replay/requests.frames.bin").read_bytes()==requests and (out/"replay/responses.frames.bin").read_bytes()==responses,"entire raw frame streams identical")
    require(len(children)==2,"exact two native processes")
    mismatches=[r["spec"]["id"] for r in records if not r["matches_reference"]]
    report.update(status="PASS_WARNING_NATIVE" if not mismatches else "FAIL_WARNING_CONTRACT",
        test_execution_complete=True,count=len(records),matched=len(records)-len(mismatches),failed=len(mismatches),mismatches=mismatches,
        owner_checks=ownership,owner_summary=summary,command_checks=command_checks,frames=len(rf),
        actual_children=children,native_terminal=trace,replay_terminal=replaytrace,owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
except BaseException as exc:report.update(status="FAIL_WARNING_EXECUTION",failure=error(exc))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as exc:report.update(status="FAIL_WARNING_EXECUTION",cleanup_error=error(exc))
for e in client.values():read(e)
for e in q["inputs"].values():read(e)
read(q["native"])
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],scenario=q["scenario"],report=rp,client=q["client_version"],failed=report.get("failed"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_WARNING_NATIVE" else 1)
