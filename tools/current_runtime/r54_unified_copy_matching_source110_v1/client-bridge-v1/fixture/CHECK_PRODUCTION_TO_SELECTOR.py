"""Run the unchanged production Tensor.to body and wire encoder using explicit I/O spies."""
import hashlib,importlib,json,pathlib,sys,threading,types
ROOT=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    candidate=(ROOT/"matching_candidate_v2/heptatorch/_tensor.py").read_bytes()
    assert pin(candidate)==dict(bytes=199374,sha256="05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd")
    raw=(ROOT/"ORIGINAL_NO_EFFECTS.py").read_bytes()
    assert pin(raw)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
    scope={};exec(compile(raw,"ORIGINAL_NO_EFFECTS.py","exec"),scope);effects=scope["NoEffects"]()
    assert "heptatorch"not in sys.modules
    sys.path.insert(0,str(ROOT/"matching_candidate_v2"));checks=[]
    try:
        with effects:
            tensor=importlib.import_module("heptatorch._tensor");native=importlib.import_module("heptatorch._native")
            class Gate:
                def __init__(self):self.lock=threading.RLock();self.depth=0
                def __enter__(self):self.lock.acquire();self.depth+=1
                def __exit__(self,*unused):self.depth-=1;self.lock.release()
            def fixture(dtype,tracked,rankn,shape):
                calls=[];wrap=[];result=object();gate=Gate();state=types.SimpleNamespace(error=None)
                meta=types.SimpleNamespace(dtype=dtype,requires_grad=tracked,shape=shape);obj=types.SimpleNamespace(_rankn=rankn)
                def metadata():assert gate.depth==1;return meta
                def handle(x):assert x is obj and gate.depth==1;return 23
                def command(*args):
                    assert gate.depth==1 and all(type(v)is int for v in args);calls.append(args)
                    assert len(native.encode_packet([args]))==96
                    if state.error is not None:raise state.error
                    return native.Response(args[0],29,b"")
                def wrapped(row,*,rankn):
                    assert gate.depth==1 and rankn is obj._rankn and row.value==29
                    wrap.append((row,rankn));return result
                obj._session=types.SimpleNamespace(_gate=gate,_handle=handle,_wrap=wrapped,native=types.SimpleNamespace(command=command));obj.metadata=metadata
                return obj,calls,wrap,result,state,gate
            for dtype,target in ((tensor.float32,tensor.float64),(tensor.float64,tensor.float32)):
                for tracked in(False,True):
                    for rankn in(False,True):
                        obj,calls,wrap,result,state,gate=fixture(dtype,tracked,rankn,(2,3,4,5,6)if rankn else())
                        got=tensor.Tensor.to(obj,dtype=target,copy=True,non_blocking=True,device="cpu")
                        expected=(60018,2 if tracked else 1,1,23,target.value,0)if rankn or tracked else(108,23,target.value,1,0)
                        assert got is result and calls==[expected]and len(wrap)==1 and gate.depth==0
                        checks.append(dict(kind="production_selector",dtype=dtype.name,tracked=tracked,rankn=rankn,command=list(expected)))
                        obj,calls,wrap,result,state,gate=fixture(dtype,tracked,rankn,(2,3))
                        assert tensor.Tensor.to(obj,dtype=dtype,copy=False)is obj and not calls and not wrap and gate.depth==0
                        checks.append(dict(kind="unchanged_identity_return",dtype=dtype.name,tracked=tracked,rankn=rankn))
            for tracked in(False,True):
                obj,calls,wrap,result,state,gate=fixture(tensor.float32,tracked,True,(2,3,4,5))
                assert tensor.Tensor.to(obj,dtype=tensor.float64,copy=True,memory_format=tensor.channels_last)is result
                assert calls==[(60018,2 if tracked else 1,1,23,tensor.float64.value,2)]and len(wrap)==1
                checks.append(dict(kind="unchanged_memory_format",tracked=tracked,command=list(calls[0])))
                obj,calls,wrap,result,state,gate=fixture(tensor.float32,tracked,True,(2,3));failure=native.NativeError(7);state.error=failure
                try:tensor.Tensor.to(obj,dtype=tensor.float64,copy=True)
                except native.NativeError as error:assert error is failure
                else:raise AssertionError("native refusal swallowed")
                assert len(calls)==1 and calls[0][1]==(2 if tracked else 1)and not wrap and gate.depth==0
                checks.append(dict(kind="unchanged_native_refusal",tracked=tracked,status=7))
            for kwargs,error_type in ((dict(device="cuda"),ValueError),(dict(unknown=True),TypeError),(dict(copy=1),TypeError)):
                obj,calls,wrap,result,state,gate=fixture(tensor.float32,True,True,(2,3))
                try:tensor.Tensor.to(obj,**kwargs)
                except error_type:pass
                else:raise AssertionError("invalid argument accepted")
                assert not calls and not wrap and gate.depth==0
                checks.append(dict(kind="unchanged_argument_refusal",keywords=sorted(kwargs),error_type=error_type.__name__))
        assert effects.events==[]and effects.stdout.getvalue()==""and effects.stderr.getvalue()==""
    finally:sys.path.pop(0)
    result=dict(schema="r54.unified-client.production-to-selector-checks.v1",
        status="PASS_PRODUCTION_TO_METHOD_AND_NATIVE_ENCODER_WITH_EXPLICIT_IO_SPIES",
        candidate=pin(candidate),checks=checks,checks_count=len(checks),NoEffects_events=effects.events,
        original_graph_lifetime_suite_is_separate=True,native_processes_started=0,HIA_executed=False,
        full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,original3043_qualification=None)
    data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();p=ROOT/"PRODUCTION_TO_SELECTOR_CHECKS.json"
    if p.exists():assert p.read_bytes()==data
    else:p.write_bytes(data)
    print(json.dumps(dict(report=dict(path=str(p),**pin(data)),checks=len(checks),status=result["status"]),sort_keys=True))
if __name__=="__main__":main()

