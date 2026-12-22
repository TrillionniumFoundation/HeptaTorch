"""Bounded native callback and warning-error controls; no Torch or native mock."""
import importlib,inspect,json,os,struct,sys,threading,traceback,warnings
from pathlib import Path

def write_json(path,obj):
    with Path(path).open("x",encoding="utf-8") as f:
        json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")

def chain(error,seen=None):
    if error is None:return None
    seen=set() if seen is None else set(seen)
    if id(error) in seen:return {"cycle":True,"type":type(error).__name__}
    seen.add(id(error))
    return {"type":type(error).__name__,"message":str(error),
            "suppress_context":error.__suppress_context__,
            "cause":chain(error.__cause__,seen),"context":chain(error.__context__,seen)}

def main():
    config=json.loads(Path(sys.argv[1]).read_text())
    out=Path(config["output"]);out.mkdir(exist_ok=False)
    progress=out/"progress.jsonl"
    def event(stage,**kwargs):
        with progress.open("a",encoding="utf-8") as f:
            f.write(json.dumps({"stage":stage,**kwargs},sort_keys=True)+"\n");f.flush();os.fsync(f.fileno())
    sys.path.insert(0,str(Path(config["bindings"]).parent))
    api=importlib.import_module("heptatorch")
    module=importlib.import_module("heptatorch._tensor")
    held=[];cleanup=[];released=[];call_site={}
    def own(label,t):
        if not any(v is t for _,v in held):held.append((label,t))
        return t
    def invoke(leaf,seed):
        call_site.update(filename=__file__,lineno=inspect.currentframe().f_lineno+1)
        leaf.backward(seed,retain_graph=True)
    result={"schema":"heptatorch.warning-callback-control.worker.r39.v1",
            "kind":config["kind"],"frontend":config["frontend"],"status":"FAIL",
            "Torch_executed":False}
    session=None
    try:
        with api.TensorSession(config["image"]["path"],expected_sha256=config["image"]["sha256"],
                               timeout=10,trace_directory=out/"trace") as session:
            event("native_started",pid=session.native.pid)
            def fixture(label):
                root=own(label+".root",session.from_bytes(bytes.fromhex("0000803f"*24),(24,),dtype=api.float32))
                view=own(label+".view",root.as_strided((1,3),(0,1),0))
                leaf=own(label+".leaf",view.detach().requires_grad_(True))
                seed=own(label+".seed",session.ones((1,3),dtype=api.float32))
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always");invoke(leaf,seed)
                if caught:raise AssertionError("unexpected first-backward warning")
                return leaf,seed
            def grad(label,leaf,value):
                t=own(label+".gradient",leaf.grad);raw=t.to_bytes()
                if raw!=struct.pack("<3f",value,value,value):raise AssertionError("unexpected native gradient")
                return raw.hex()
            if module._GRADIENT_LAYOUT_WARNED:raise AssertionError("fresh process once flag was set")
            if config["kind"]=="callback":
                pairs=[fixture(str(i)) for i in range(3)]
                observations=[];thread_errors=[];calls=[]
                def hook(message,category,filename,lineno,file=None,line=None):
                    calls.append({"category":category.__name__,"message":str(message),
                                  "filename":filename,"lineno":lineno,"expected_callsite":dict(call_site)})
                    observations.append({"once_lock_held":module._GRADIENT_LAYOUT_WARNING_LOCK.locked(),
                                         "session_gate_owned":session._gate._is_owned(),
                                         "once_flag":module._GRADIENT_LAYOUT_WARNED})
                    event("callback_entered",**observations[-1])
                    invoke(*pairs[1]);event("same_thread_backward_completed")
                    def nested():
                        try:invoke(*pairs[2]);event("other_thread_backward_completed")
                        except BaseException as error:thread_errors.append(chain(error))
                    thread=threading.Thread(target=nested,daemon=True)
                    thread.start();thread.join(2.0)
                    event("thread_join_finished",alive=thread.is_alive())
                    if thread.is_alive():raise AssertionError("same-session thread did not finish before bounded join")
                    if thread_errors:raise AssertionError("nested native backward failed: "+repr(thread_errors))
                with warnings.catch_warnings():
                    warnings.simplefilter("always")
                    original_hook=warnings.showwarning;warnings.showwarning=hook
                    try:
                        invoke(*pairs[0])
                        initial=[grad(str(i),pair[0],2.0) for i,pair in enumerate(pairs)]
                        invoke(*pairs[0]);third=grad("0",pairs[0][0],3.0)
                    finally:warnings.showwarning=original_hook
                if len(calls)!=1:raise AssertionError("expected exactly one user callback")
                if observations!=[{"once_lock_held":False,"session_gate_owned":False,"once_flag":True}]:
                    raise AssertionError("callback ran under a protected lock")
                if {k:calls[0][k] for k in ("filename","lineno")}!=calls[0]["expected_callsite"]:
                    raise AssertionError("warning caller location differs")
                result["semantic"]={"callback_calls":calls,"lock_observations":observations,
                                    "after_two_gradients":initial,"outer_after_three_gradient":third,
                                    "thread_errors":thread_errors,"once_flag":module._GRADIENT_LAYOUT_WARNED,
                                    "same_thread_reentry_completed":True,"thread_join_completed":True}
            elif config["kind"] in ("error_filter","native_error_filter"):
                leaf,seed=fixture("0")
                if config["kind"]=="native_error_filter":
                    session.native.command(57,leaf._handle,seed._handle,1)
                    snapshot=session.native.command(60133)
                    if snapshot.value!=1 or len(snapshot.payload)!=144:
                        raise AssertionError("native setup did not preserve a real warning event")
                    bad=own("bad.seed",session.ones((2,),dtype=api.float32))
                    selected_seed=bad
                else:selected_seed=seed
                caught=None;caller=None
                with warnings.catch_warnings():
                    warnings.simplefilter("error",UserWarning)
                    try:invoke(leaf,selected_seed)
                    except UserWarning as error:
                        caught=chain(error)
                        trace=traceback.extract_tb(error.__traceback__)
                        callers=[{"filename":f.filename,"lineno":f.lineno} for f in trace if f.name=="invoke"]
                        if callers!=[dict(call_site)]:raise AssertionError("warning-error caller traceback differs")
                        caller=callers[0]
                    if caught is None:raise AssertionError("warning-as-error did not raise")
                    if config["kind"]=="native_error_filter":
                        if caught["context"] is None or caught["context"]["type"]!="NativeError":
                            raise AssertionError("expected real NativeError context")
                    elif caught["context"] is not None:raise AssertionError("unexpected warning-error context")
                    second=grad("0",leaf,2.0)
                    if not module._GRADIENT_LAYOUT_WARNED:raise AssertionError("once flag not reserved before warning")
                    invoke(leaf,seed);third=grad("0",leaf,3.0)
                    mapped=None
                    if config["kind"]=="native_error_filter":
                        try:invoke(leaf,selected_seed)
                        except (api.NativeError,RuntimeError) as error:mapped=chain(error)
                        if mapped is None:raise AssertionError("invalid seed unexpectedly succeeded")
                result["semantic"]={"raised_warning":caught,"caller":caller,
                                    "after_two_gradient":second,"after_three_gradient":third,
                                    "once_flag":module._GRADIENT_LAYOUT_WARNED,
                                    "third_backward_returned":True,"native_failure_after_once":mapped}
            else:raise ValueError("unknown control")
            result["audit_before_cleanup"]=session.audit()
            for label,t in reversed(held):
                handle=t._handle;t.release()
                released.append((label,handle));cleanup.append({"label":label,"status":"RELEASED"})
            result["audit_after_cleanup"]=session.audit()
            revoked=[]
            for label,handle in released:
                try:session.native.command(96,handle,0)
                except api.NativeError as error:revoked.append({"label":label,"status":error.status})
                else:raise AssertionError("released public tensor handle is still live")
            result["cleanup"]=cleanup;result["revoked"]=revoked
            result["status"]="PASS";event("completed")
        result["native_closed"]=session.native.closed
        result["native_cleanup_errors"]=session.native.cleanup_errors
        if result["native_cleanup_errors"]:raise AssertionError("native stream cleanup failed")
    except BaseException as error:
        result["status"]="FAIL"
        result["error"]={"chain":chain(error),"traceback":traceback.format_exc()}
        event("worker_failed",type=type(error).__name__,message=str(error))
    write_json(out/"result.json",result)
    print(json.dumps({"output":str(out),"status":result["status"],"kind":config["kind"]},sort_keys=True))
    return 0 if result["status"]=="PASS" else 1

if __name__=="__main__":raise SystemExit(main())
