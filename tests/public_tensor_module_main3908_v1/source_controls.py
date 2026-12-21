"""Finite SOURCE controls. Named fakes never run a native image or Torch."""
import ast
from collections import OrderedDict
from contextlib import ExitStack
import copy
import threading
import struct
import tempfile
import types


def verify(C, inputs, spec):
    checks, scenarios = [], []
    def need(ok, label):
        C.need(ok, label)
        checks.append(dict(label=label, passed=True))
    root = C.PACKAGE / "heptatorch"
    runtime_raw = inputs.read(root / "tensors.py", spec["installed_package"]["heptatorch/tensors.py"])
    nn_raw = inputs.read(root / "nn.py", spec["installed_package"]["heptatorch/nn.py"])
    parent = spec["basis"]["runtime"]
    old_raw = inputs.read(C.relative(C.ROOT,parent["path"]),parent)
    rt,old = ast.parse(runtime_raw),ast.parse(old_raw)
    def methods(tree,name):
        classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==name]
        need(len(classes)==1,"one whole class "+name)
        rows={}
        for n in classes[0].body:
            if isinstance(n,ast.FunctionDef):
                key=(n.name,tuple(ast.dump(x) for x in n.decorator_list))
                need(key not in rows,"unique direct method/property setter "+n.name)
                rows[key]=n
        return rows
    current,original=methods(rt,"Runtime"),methods(old,"Runtime")
    tensor,old_tensor=methods(rt,"Tensor"),methods(old,"Tensor")
    native_errors,old_native_errors=methods(rt,"NativeError"),methods(old,"NativeError")
    need(len(original)+len(old_tensor)==82 and len(old_native_errors)==len(native_errors)==1,
         "83 original direct class methods: Tensor37, Runtime45, NativeError1; nested pairs excluded")
    need(ast.get_source_segment(runtime_raw.decode(),native_errors[("__init__",())])==
         ast.get_source_segment(old_raw.decode(),old_native_errors[("__init__",())]),
         "whole original NativeError constructor retained")
    preserved=("_exchange_locked","_release_locked","_drain_locked","_require_tensor",
        "_grad","_clear_grad","_close_tensor","_terminate_after_failure","close","__enter__","__exit__","__del__")
    for name in preserved:
        need(ast.get_source_segment(runtime_raw.decode(),current[(name,())])==
             ast.get_source_segment(old_raw.decode(),original[(name,())]),
             "entire original Owner method "+name)
    need(ast.get_source_segment(old_raw.decode(),original[("tensor",())]).replace(
         "def tensor(","def _tensor_f32(",1)==
         ast.get_source_segment(runtime_raw.decode(),current[("_tensor_f32",())]),
         "whole original F32 constructor retained under private name")
    class NativeError(RuntimeError):
        def __init__(self,status,opcodes):
            self.status,self.opcodes=status,opcodes
            super().__init__("NON_NATIVE refusal")
    class Tensor:
        def __init__(self,runtime,handle):
            self._runtime,self._handle=runtime,handle
        def _live(self): return self._runtime
    names=("_record_postcondition_failure","_postcondition","_save_failure","_check_open",
           "_copy_same_owner_locked","_copy_other_owner_locked","_copy_state")
    body=[]
    for name in names:
        n=copy.deepcopy(current[(name,())]);n.decorator_list=[];body.append(n)
    scope=dict(ExitStack=ExitStack,Tensor=Tensor,NativeError=NativeError,
        os=types.SimpleNamespace(getpid=lambda:7),_need=lambda ok,message:C.need(ok,message))
    exec(compile(ast.fix_missing_locations(ast.Module(body=body,type_ignores=[])),
         str(root/"tensors.py"),"exec",dont_inherit=True,optimize=0),scope)
    class MockRuntime: pass
    for name in names: setattr(MockRuntime,name,scope[name])
    def runtime():
        r=MockRuntime();r._closed=False;r._broken=False;r._pid=7
        r._errors=[];r.events=[];r.commands=[];r._lock=threading.RLock()
        r._journal="NON_NATIVE/source-control-journal"
        r._session=types.SimpleNamespace(frames=3)
        r._wire=types.SimpleNamespace(reference=lambda n:0xFE000000|n,MIB=1<<20)
        r._save=lambda status:r.events.append(("save",status))
        r._drain_locked=lambda:r.events.append(("drain",))
        r._require_tensor=lambda t:C.need(isinstance(t,Tensor) and t._runtime is r,"same fake Owner")
        def exchange(commands):
            r.commands.append(commands)
            return [dict(value=17,payload=b"") for unused in commands]
        r._exchange_locked=exchange
        return r
    r=runtime();error=None
    try: r._postcondition(False,"bad reply",stage="control-ack",committed=True)
    except RuntimeError as caught: error=caught
    need(error is not None and r._broken and r._errors[-1]["native_mutation_committed"] is True
         and r._errors[-1]["rollback_claimed"] is False
         and r.events==[("save","FAIL_NATIVE_REPLY_OR_COMMIT_POSTCONDITION")],
         "successful-frame postcondition is recorded and blocks Runtime")
    stopped=False
    try:r._check_open()
    except BaseException:stopped=True
    need(stopped and not r.commands,"broken Runtime cannot enter another native request")
    scenarios.append(dict(name="postcondition",errors=r._errors,events=r.events))
    r=runtime();secondary=RuntimeError("NON_NATIVE checkpoint error")
    def failed_save(status):raise secondary
    r._save=failed_save
    try:r._postcondition(False,"original reply failure",committed=True)
    except RuntimeError as caught:error=caught
    need(error is not secondary and r._broken and
         any("NON_NATIVE checkpoint error" in n for n in error.__notes__),
         "original reply error survives secondary capture failure")
    scenarios.append(dict(name="capture-error",error=str(error),notes=error.__notes__,errors=r._errors))
    r=runtime();original_error=NativeError(7,(60200,))
    def refused(commands):
        r.commands.append(commands);raise original_error
    r._exchange_locked=refused;caught=None
    try:r._copy_same_owner_locked(Tensor(r,17),Tensor(r,23),{"dtype_code":0},{"dtype_code":0})
    except BaseException as e:caught=e
    need(caught is original_error and not r._broken and not r._errors
         and r.commands==[[(60200,1,1,17,23,1)]],
         "ordinary NativeError refusal does not poison or change original exception")
    r=runtime()
    def converted(commands):
        r.commands.append(commands)
        return [dict(value=x,payload=b"") for x in (31,37,17,1,1)]
    r._exchange_locked=converted
    r._copy_same_owner_locked(Tensor(r,17),Tensor(r,23),{"dtype_code":0},{"dtype_code":4})
    need(r.commands==[[(19,23),(60018,1,1,0xFE000001,0,1),
        (60200,1,1,17,0xFE000002,1),(41,0xFE000002),(41,0xFE000001)]],
        "one exact original Owner frame includes detach/cast/copy/release/release")
    base=dict(dtype_code=0,dtype_width=4,shape=(2,),strides=(1,),numel=2,
        storage_offset=0,storage_numel=2,storage=11,version_handle=12,version=9,
        requires_grad=1,incarnation=5,is_leaf=True)
    for mode in ("version","storage","flags","read-refusal"):
        r=runtime();d,s=Tensor(r,17),Tensor(r,23);count=[0];refusal=NativeError(7,(13,96))
        def metadata(value):
            count[0]+=1
            if count[0]<=2:return dict(base)
            if mode=="read-refusal":raise refusal
            after=dict(base,version=10)
            if mode=="version":after["version"]=9
            if mode=="storage":after["storage"]=99
            if mode=="flags":after["requires_grad"]=0
            return after
        r._metadata_locked=metadata;caught=None
        try:r._copy_state(d,s,no_grad=True)
        except BaseException as e:caught=e
        need(caught is not None and (mode!="read-refusal" or caught is refusal)
             and r._broken and r._errors[-1]["stage"]=="state-copy-readback-after-commit"
             and r._errors[-1]["native_mutation_committed"] is True and len(r.commands)==1,
             "copy committed readback failure "+mode+" preserves error and prevents reuse")
        scenarios.append(dict(name="committed-"+mode,errors=r._errors,commands=r.commands))

    for mode in ("raw-reply","source-stability"):
        dest,origin=runtime(),runtime()
        d,s=Tensor(dest,17),Tensor(origin,23)
        closed=[]
        stage=types.SimpleNamespace(close=lambda:closed.append("stage"))
        dest._allocate_stage_locked=lambda shape,code:stage
        dest._write_stage_chunk_locked=lambda *args:dest.events.append(("stage-write",))
        dest._metadata_locked=lambda value:dict(base)
        def source_read(commands):
            origin.commands.append(commands)
            return [dict(value=2,payload=b"x"*(7 if mode=="raw-reply" else 8))]
        origin._exchange_locked=source_read
        origin._metadata_locked=lambda value:dict(base,version=10)
        caught=None
        try:dest._copy_other_owner_locked(d,s,dict(base),dict(base))
        except BaseException as error:caught=error
        need(caught is not None and origin._broken and not dest._broken
             and closed==["stage"] and not dest.commands
             and origin._errors[-1]["stage"]==("cross-owner-source-read-reply"
                if mode=="raw-reply" else "cross-owner-source-stability"),
             "source "+mode+" poisons origin; destination only cleans private staging")
        scenarios.append(dict(name="origin-"+mode,source_errors=origin._errors,
                              destination_events=dest.events,closed=closed))
    r=runtime();d,s=Tensor(r,17),Tensor(r,23)
    for value in (False,None,0,1,"true"):
        caught=None
        try:r._copy_state(d,s,no_grad=value)
        except RuntimeError as e:caught=e
        need(caught is not None and not r.commands and not r._broken,
             "explicit no-grad argument rejection is pre-native "+repr(value))

    # Host state sentinels exercise registration and ordered callbacks only.
    # They are never used by the production Runtime or as numerical evidence.
    events=[]
    class HostTensor:
        def __init__(self,marker,shape=(1,),requires_grad=False,owner=None):
            self.marker,self._shape,self._requires=marker,tuple(shape),requires_grad
            self._runtime=host_owner if owner is None else owner
            self._handle,self._closed=id(self),False
        def _live(self):return self._runtime
        @property
        def shape(self):return self._shape
        @property
        def requires_grad(self):return self._requires
        @property
        def is_leaf(self):return True
        @property
        def grad(self):return None
        def requires_grad_(self,flag):
            self._requires=flag;events.append(("flag",self.marker,flag));return self
        def detach(self):
            events.append(("detach",self.marker))
            return HostTensor(self.marker,self.shape,False,self._runtime)
        def copy_(self,incoming,*,no_grad=False):
            events.append(("copy",self.marker,incoming.marker,no_grad))
            if incoming.marker=="refused":raise RuntimeError("NON_NATIVE per-key refusal")
            self.marker=incoming.marker
            return self
        def view(self,shape):
            events.append(("view",self.marker,tuple(shape)))
            return HostTensor(self.marker,shape,self.requires_grad,self._runtime)
        def close(self):events.append(("close",self.marker))
    class HostOwner:
        closed=False
        _lock=threading.RLock()
        def _require_tensor(self,value):C.need(isinstance(value,HostTensor),"host sentinel only")
        def _parameter_into(self,result,data,flag):
            if type(flag) is not bool:raise TypeError("requires_grad must be bool")
            HostTensor.__init__(result,data.marker,data.shape,flag,data._runtime)
            events.append(("parameter",data.marker,flag))
    host_owner=HostOwner()
    fake=nn_raw.decode().replace("from .tensors import Tensor\n","",1)
    need(fake!=nn_raw.decode(),"only relative Tensor import injected for named NON_NATIVE sentinel")
    host_scope=dict(Tensor=HostTensor,__name__="module_host_controls")
    exec(compile(fake,str(root/"nn.py")+"#NON_NATIVE","exec",dont_inherit=True,optimize=0),host_scope)
    Module,Parameter=host_scope["Module"],host_scope["Parameter"]
    m=Module();m.a=Parameter(HostTensor("old-a"));m.tied=m.a
    m.b=Parameter(HostTensor("old-b"),False)
    m.register_buffer("run",HostTensor("old-buffer"))
    m.register_buffer("scratch",HostTensor("scratch"),persistent=False)
    m.register_parameter("absent",None)
    child=Module();child.c=Parameter(HostTensor("old-c"));m.child=child;m.shared=child
    need([n for n,p in m.named_parameters()]==["a","b","child.c"] and
         [n for n,p in m.named_parameters(remove_duplicate=False)]==
         ["a","tied","b","child.c","shared.c"],"registration and repeated tied paths")
    events.clear();state=m.state_dict()
    need(list(state)==["a","tied","b","run","child.c","shared.c"] and
         list(state._metadata)==["","child","shared"],"persistent and None state census with repeated-child metadata")
    oldp=m.a;events.clear()
    got=m.load_state_dict(OrderedDict((("a",HostTensor("first")),("tied",HostTensor("last")),
        ("b",HostTensor("new-b")),("run",HostTensor("new-buffer")),
        ("child.c",HostTensor("child-first")),("shared.c",HostTensor("child-last")))))
    need(not got.missing_keys and not got.unexpected_keys and m.a is oldp and m.tied is oldp
         and m.a.marker=="last" and m.child.c.marker=="child-last" and
         [x[2] for x in events if x[0]=="copy"]==
         ["first","last","new-b","new-buffer","child-first","child-last"],
         "registered order determines each repeated tied write")
    events.clear();caught=None
    try:m.load_state_dict({"a":HostTensor("kept"),"tied":HostTensor("refused")},strict=False)
    except RuntimeError as e:caught=e
    need(caught is not None and m.a.marker=="kept" and [x[0] for x in events]==["copy","copy"],
         "later per-key refusal keeps earlier successful state even strictFalse")
    oldp=m.b;incoming=HostTensor("assigned",requires_grad=True)
    m.load_state_dict({"b":incoming},strict=False,assign=True)
    need(m.b is not oldp and isinstance(m.b,Parameter) and not m.b.requires_grad
         and m.b.marker=="assigned" and m.b._runtime is incoming._runtime,
         "assignTrue uses checkpoint state and preserves destination Parameter requires-grad")
    hooks=[]
    pre=m.register_load_state_dict_pre_hook(
        lambda module,state,prefix,metadata,strict,missing,unexpected,errors:hooks.append(("pre",prefix,strict)))
    def post(module,incompatible):
        hooks.append(("post",tuple(incompatible.missing_keys),tuple(incompatible.unexpected_keys)))
        incompatible.missing_keys.clear();incompatible.unexpected_keys.clear()
    handle=m.register_load_state_dict_post_hook(post)
    got=m.load_state_dict({},strict=True)
    need(not got.missing_keys and not got.unexpected_keys and hooks[0]==("pre","",True)
         and hooks[-1][0]=="post","pre/post hooks see and may clear full incompatibility lists")
    pre.remove();handle.remove()
    need(not m._load_state_dict_pre_hooks and not m._load_state_dict_post_hooks,
         "removable weak hook handles")
    class Extra(Module):
        def __init__(self):
            super().__init__();self.extra="before"
        def get_extra_state(self):return {"marker":self.extra}
        def set_extra_state(self,state):self.extra=state["marker"]
    extra=Extra()
    need(extra.state_dict()["_extra_state"]=={"marker":"before"},"extra state export")
    extra.load_state_dict({"_extra_state":{"marker":"after"}})
    need(extra.extra=="after","extra state load through real subclass callback")

    # Read complete named NON_NATIVE Owner fixtures with the actual saved-frame reader.
    # No Runtime or Owner process is constructed, and no arithmetic is simulated.
    reader_pin = spec["production_files"]["tests/public_tensor_module_main3908_v1/readback.py"]
    reader = inputs.module(C.relative(C.ROOT,
        "tests/public_tensor_module_main3908_v1/readback.py"), reader_pin,
        "module_source_saved_owner_reader")
    wire_name = "heptatorch/_module_sources/tensor_objects/protocol.py"
    wire = inputs.module(C.PACKAGE / wire_name, spec["installed_package"][wire_name],
                         "module_source_original_wire")
    need(any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
        and node.func.attr == "_exchange_locked" and len(node.args) == 1
        and isinstance(node.args[0], ast.List) and not node.args[0].elts
        for node in ast.walk(current[("__init__", ())])),
        "actual Runtime constructor contains the original empty Owner bootstrap")
    empty_request = wire.packet([])
    empty_response = struct.pack("<8s3Q", b"HTORSP03", 3, 0, 0)
    positive_request = wire.packet([(41, 17)])
    positive_response = struct.pack("<8s3Q4Q", b"HTORSP03", 3, 1, 0, 41, 0, 1, 0)
    refusal_response = struct.pack("<8s3Q", b"HTORSP03", 3, 0, 7)
    normal = (positive_request, positive_response)
    bootstrap = (empty_request, empty_response)
    readback_cases = [
        ("bootstrap-then-positive", [bootstrap, normal], True, None),
        ("positive-first-preserved", [normal], True, None),
        ("positive-refusal-preserved", [(positive_request, refusal_response)], True, None),
        ("later-empty-refused", [normal, bootstrap], False, None),
        ("repeated-empty-refused", [bootstrap, bootstrap], False, None),
        ("bootstrap-extra-request-data", [(struct.pack("<8s3Q", b"HTORCH03", 0, 40, 0)
            + b"extra123", empty_response)], False, None),
        ("bootstrap-reserved-word", [(struct.pack("<8s3Q", b"HTORCH03", 0, 32, 1),
            empty_response)], False, None),
        ("bootstrap-wrong-magic", [(b"BADMAGIC" + empty_request[8:], empty_response)], False, None),
        ("bootstrap-refusal-response", [(empty_request, refusal_response)], False, None),
        ("bootstrap-extra-response-record", [(empty_request, positive_response)], False, None),
        ("bootstrap-response-trailing-data", [(empty_request, empty_response + b"x")], False, None),
        ("bootstrap-response-version", [(empty_request,
            struct.pack("<8s3Q", b"HTORSP03", 4, 0, 0))], False, None),
        ("bootstrap-event-mismatch", [bootstrap, normal], False, "event"),
        ("bootstrap-transport-mismatch", [bootstrap, normal], False, "transport"),
    ]
    bootstrap_controls = []
    for label, pairs, accepted, corruption in readback_cases:
        with tempfile.TemporaryDirectory(prefix="heptatorch-module-NON_NATIVE-") as temporary:
            fixture_root = C.Path(temporary).resolve(strict=True)
            expected_native = C.identity(b"NON_NATIVE image marker")
            expected_source = C.identity(b"NON_NATIVE source marker")
            event_log = b"NON_NATIVE fixture event history\n"
            event_rows, transport_rows = [], []
            for index, (request, response) in enumerate(pairs):
                count = struct.unpack_from("<Q", request, 8)[0]
                response_count, status = struct.unpack_from("<2Q", response, 16)
                opcodes = [struct.unpack_from("<Q", request, 32 + 64 * i)[0]
                           for i in range(count)]
                event_rows.append(dict(opcodes=opcodes, ordinal=index, native_frame=index + 1,
                    response=C.identity(response), native_status=status,
                    response_records=response_count, status="NATIVE_REFUSAL" if status else "SUCCESS"))
                transport_rows.append(dict(frame=index + 1, pid=7,
                    response_bytes=len(response), stdin_open=True))
            if corruption == "event":
                event_rows[0]["opcodes"] = [41]
            if corruption == "transport":
                transport_rows[0]["response_bytes"] += 1
            saved = dict(identity=C.identity(event_log), started=len(pairs), finished=len(pairs),
                         complete_request_events=event_rows)
            closed_status = "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
            native = dict(status=closed_status, complete_request_events=event_rows,
                native_exit_code=0, closed=True, broken_transport=False, errors=[],
                native=expected_native, source=expected_source, native_frames=len(pairs))
            transport = dict(exit_code=0, executable_sha256=expected_native["sha256"],
                responses_before_stdin_eof=True, frames=len(pairs), rows=transport_rows, pid=7)
            request_stream = b"".join(struct.pack("<8sQ", b"HTOWNR01", len(a)) + a for a,b in pairs)
            response_stream = b"".join(struct.pack("<8sQ", b"HTOWNS01", len(b)) + b for a,b in pairs)
            fixture_files = {
                "runtime.json": C.encode(native),
                "runtime-state.json": C.encode(dict(status=closed_status)),
                "session/transport.json": C.encode(transport),
                "request-events-readback.json": C.encode(saved),
                "request-events.jsonl": event_log,
                "session/requests.frames.bin": request_stream,
                "session/responses.frames.bin": response_stream,
            }
            class NamedNonNativeInputs:
                def read(self, path, expected=None):
                    raw = fixture_files[C.Path(path).relative_to(fixture_root).as_posix()]
                    if expected is not None:
                        C.need(C.identity(raw) == {key: expected[key] for key in ("bytes","sha256")},
                               "complete NON_NATIVE fixture input")
                    return raw
            journal = types.SimpleNamespace(read_event_log=lambda *args, **kwargs:saved)
            caught = None
            result = None
            try:
                result = reader.read_owner(C, NamedNonNativeInputs(), journal, wire,
                    fixture_root, expected_native, expected_source)
            except BaseException as error:
                caught = error
            need((caught is None and len(result["rows"]) == len(pairs)) if accepted
                 else type(caught) is ValueError,
                 "complete original frame reader " + label)
            bootstrap_controls.append(dict(name=label, expected_acceptance=accepted,
                observed_acceptance=caught is None, corruption=corruption,
                complete_requests=[a.hex() for a,b in pairs],
                complete_responses=[b.hex() for a,b in pairs],
                request_stream=C.identity(request_stream), response_stream=C.identity(response_stream),
                error_type=None if caught is None else type(caught).__name__,
                error_message=None if caught is None else str(caught),
                actual_native=False))

    return dict(schema="heptatorch.module-state.public-source-controls.v1",
        status="PASS_FINITE_CPYTHON_SOURCE_CONTROLS_ONLY",checks=checks,scenarios=scenarios,
        complete_bootstrap_readback_controls=bootstrap_controls,
        current_direct_methods=len(current)+len(tensor)+len(native_errors),original_direct_methods=83,
        original_Tensor_Runtime_methods=82,original_NativeError_methods=1,
        original_Owner_methods_retained=list(preserved),native_executed=False,Torch_executed=False,
        numerical_values_or_gradients_compared=False,real_Runtime_constructed=False,
        full_Module_qualified=False)
