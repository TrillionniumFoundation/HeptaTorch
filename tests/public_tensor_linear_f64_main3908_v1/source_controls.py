"""Meaningful finite CPython SOURCE controls; named mocks never execute HIA."""
import ast
import copy
import math
import operator
import struct
import threading
import types
import weakref


def verify(C, runtime_raw, parent_runtime_raw, nn_raw, parent_nn_raw, init_raw):
    checks, observations = [], []
    runtime_raw, parent_runtime_raw, nn_raw, parent_nn_raw, init_raw = (
        value.decode("utf-8") if isinstance(value, bytes) else value
        for value in (runtime_raw, parent_runtime_raw, nn_raw, parent_nn_raw, init_raw))
    def need(ok, label):
        C.need(ok, label)
        checks.append(dict(label=label, passed=True))
    def cls(tree, name):
        rows=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==name]
        need(len(rows)==1,"one complete class "+name)
        return rows[0]
    def methods(tree, name):
        result={}
        for row in cls(tree,name).body:
            if isinstance(row,ast.FunctionDef):
                key=(row.name,tuple(ast.dump(d) for d in row.decorator_list))
                need(key not in result,"unique direct method "+name+"."+row.name)
                result[key]=row
        return result
    actual,parent=ast.parse(runtime_raw),ast.parse(parent_runtime_raw)
    changed={"Runtime":{"_load","linear","_retain_grad","_uniform"},"Tensor":{"__init__"},"NativeError":set()}
    for name in ("Runtime","Tensor","NativeError"):
        before,after=methods(parent,name),methods(actual,name)
        for key,node in before.items():
            need(key in after,"retained original method "+name+"."+key[0])
            if key[0] not in changed[name]:
                need(ast.get_source_segment(parent_runtime_raw,node)==
                     ast.get_source_segment(runtime_raw,after[key]),
                     "complete unchanged original method "+name+"."+key[0])
    before_nn,after_nn=ast.parse(parent_nn_raw),ast.parse(nn_raw)
    for node in before_nn.body:
        if isinstance(node,(ast.ClassDef,ast.FunctionDef)):
            found=[x for x in after_nn.body if type(x) is type(node) and x.name==node.name]
            need(len(found)==1,"one complete retained Module definition "+node.name)
            if node.name == "Linear":
                before_methods=methods(before_nn,"Linear")
                after_methods=methods(after_nn,"Linear")
                need(set(before_methods)==set(after_methods),"complete unchanged Linear method census")
                for key,prior in before_methods.items():
                    if key[0] != "__init__":
                        need(ast.get_source_segment(parent_nn_raw,prior)==ast.get_source_segment(nn_raw,after_methods[key]),
                             "whole original Linear method "+key[0])
            else:
                need(ast.get_source_segment(parent_nn_raw,node)==ast.get_source_segment(nn_raw,found[0]),
                     "complete unchanged Module definition "+node.name)
    need(not any(isinstance(x,(ast.Import,ast.ImportFrom)) and
        any(y.name.split(".")[0] in ("torch","numpy","random") for y in x.names)
        for x in ast.walk(actual)),"production adapter has no alternate numerical or Python RNG engine")
    need("_uniform(value, -bound, bound" in init_raw and
         "std = gain / math.sqrt(fan)" in init_raw and "bound = math.sqrt(3.0) * std" in init_raw,
         "initialization retains native fill and pinned scalar bound operation order")
    selected={"_seed_word","_require_generator","_adopt_generator_locked","_generator_into",
        "_default_generator_locked","manual_seed","initial_seed","get_rng_state_bytes",
        "set_rng_state_bytes","_seed_generator","_generator_initial_seed",
        "_generator_get_state_bytes","_generator_set_state_bytes","_clone_generator",
        "_release_generator_locked","_close_generator","_release_locked",
        "_record_postcondition_failure","_postcondition","_save_failure","_check_open",
        "_uniform","empty"}
    body=[copy.deepcopy(x) for x in cls(actual,"Runtime").body
          if isinstance(x,ast.FunctionDef) and x.name in selected]
    need({x.name for x in body}==selected,"complete selected Runtime SOURCE methods")
    scope=dict(math=math,operator=operator,struct=struct,weakref=weakref,
        os=types.SimpleNamespace(getpid=lambda:7,urandom=lambda n:b"\x07"*n),
        _need=lambda ok,message:C.need(ok,message),_ACTIVE=types.SimpleNamespace(get=lambda:None),
        _queue_release=lambda reference,handle:reference()._pending.append(handle))
    tree=ast.Module(body=[ast.ClassDef(name="Runtime",bases=[],keywords=[],body=body,decorator_list=[]),
                         copy.deepcopy(cls(actual,"Generator"))],type_ignores=[])
    exec(compile(ast.fix_missing_locations(tree),"tensors.py#NON_NATIVE","exec",dont_inherit=True,optimize=0),scope)
    Runtime,Generator=scope["Runtime"],scope["Generator"]
    class NativeRefusal(RuntimeError):
        def __init__(self,status):
            self.status=status
            super().__init__("EXPLICIT_NON_NATIVE_REFUSAL")
    class Payload:
        def __init__(self,value):self.data=bytes(value)
    def runtime():
        r=Runtime();r._closed=False;r._broken=False;r._pid=7;r._lock=threading.RLock()
        r._handles={};r._pending=[];r._default_generator=None;r._errors=[];r.commands=[];r.saved=[]
        r._session=types.SimpleNamespace(frames=0)
        r._wire=types.SimpleNamespace(reference=lambda n:0xFE000000|n,Payload=Payload,
            full=lambda shape,value,requires:(38,tuple(shape),value,requires))
        r._save=lambda status:r.saved.append(status)
        r._drain_locked=lambda:None
        r._shape_words=lambda shape:(tuple(shape),math.prod(shape))
        r._dtype_code=lambda dtype:dtype
        return r
    def exchange(r,callback):
        def run(commands):
            r.commands.append(commands)
            r._session.frames+=1
            return callback(commands)
        r._exchange_locked=run
    handle=(9<<32)|(7<<24)|3
    r=runtime()
    exchange(r,lambda commands:[dict(value=handle,payload=b""),dict(value=(1<<64)-1,payload=b"")])
    g=Generator.__new__(Generator)
    r._generator_into(g,-1)
    need(r.commands==[[(60,(1<<64)-1),(62,0xFE000001)]]
         and r._handles[handle]() is g and g._runtime is r and not g._closed,
         "complete native create/query frame and same Owner kind7 adoption")
    exchange(r,lambda commands:[dict(value=1,payload=b"")])
    r._release_locked(handle)
    need(r.commands[-1]==[(66,handle)] and g._closed and handle not in r._handles
         and not g._finalizer.alive,"kind7 capability uses original66 and detaches exactly one finalizer")
    for seed in (-(1<<63)-1,1<<64):
        try:Runtime._seed_word(seed)
        except RuntimeError:pass
        else:raise ValueError("out-of-range seed accepted")
    need(Runtime._seed_word(-(1<<63))==1<<63 and Runtime._seed_word(0)==0,
         "complete original signed/unsigned seed interval")
    r=runtime();other=runtime()
    fake=Generator.__new__(Generator);fake._runtime=other;fake._handle=handle;fake._closed=False
    caught=None
    try:r._require_generator(fake)
    except ValueError as error:caught=error
    need(caught is not None and not r.commands,"foreign Owner Generator rejected before any request")
    r=runtime();value=types.SimpleNamespace(_handle=17)
    r._require_tensor=lambda value:None
    base=dict(dtype_code=0,dtype_width=4,shape=(0,2),strides=(2,1),numel=0,
        storage_offset=0,storage_numel=0,storage=11,version_handle=12,version=9,
        requires_grad=1,incarnation=5,is_leaf=True)
    rng=types.SimpleNamespace(_handle=handle)
    r._default_generator_locked=lambda:rng;r._require_generator=lambda value:None
    count=[0]
    def metadata(value):
        count[0]+=1
        return dict(base,version=9 if count[0]==1 else 10)
    r._metadata_locked=metadata
    exchange(r,lambda commands:[dict(value=17,payload=b"")])
    need(r._uniform(value,0,1,no_grad=True) is value
         and r.commands==[[(68,17,handle,0,0x3f800000,1)]],
         "empty native uniform still executes68 and requires one shared Version increment")
    observations.append(dict(name="empty-uniform",commands=r.commands,broken=r._broken))
    for mode in ("ordinary-refusal","bad-ack","unchanged-version","changed-storage","readback-refusal"):
        r=runtime();r._require_tensor=lambda value:None
        r._default_generator_locked=lambda:rng;r._require_generator=lambda value:None
        calls=[0];original=NativeRefusal(5 if mode=="ordinary-refusal" else 7)
        def metadata(value):
            calls[0]+=1
            if calls[0]==1:return dict(base)
            if mode=="readback-refusal":raise original
            after=dict(base,version=10)
            if mode=="unchanged-version":after["version"]=9
            if mode=="changed-storage":after["storage"]=99
            return after
        r._metadata_locked=metadata
        def outcome(commands):
            if mode=="ordinary-refusal":raise original
            return [dict(value=19 if mode=="bad-ack" else 17,payload=b"")]
        exchange(r,outcome)
        caught=None
        try:r._uniform(value,0,1,no_grad=True)
        except BaseException as error:caught=error
        need(caught is not None and len(r.commands)==1,"one native frame for "+mode)
        if mode=="ordinary-refusal":
            need(caught is original and not r._broken and not r._errors,
                 "ordinary native uniform refusal keeps original rollback and exception")
        else:
            need(r._broken and r._errors[-1]["native_mutation_committed"] is True
                 and r._errors[-1]["rollback_claimed"] is False
                 and (mode!="readback-refusal" or caught is original),
                 "committed uniform "+mode+" preserves the failure and blocks Runtime reuse")
        observations.append(dict(name=mode,commands=r.commands,errors=r._errors,
            error_type=type(caught).__name__,error=str(caught)))
    r=runtime();created=types.SimpleNamespace(_handle=17,close=lambda:None)
    r._adopt_locked=lambda record:created
    r._metadata_locked=lambda value:dict(base,dtype_code=4,dtype_width=8,
        shape=(2,),numel=2,version=0)
    exchange(r,lambda commands:[dict(value=v,payload=b"") for v in (13,17,17,1)])
    need(r.empty((2,),dtype=4,requires_grad=True) is created and
         r.commands==[[(38,(2,),0,0),(60018,1,1,0xFE000001,4,1),
                      (90,0xFE000002,1),(41,0xFE000001)]],
         "typed empty retains the actual60018 version words, leaf flag and staging release")
    observations.append(dict(name="typed-empty",commands=r.commands))
    r=runtime();g=Generator.__new__(Generator)
    g._runtime=r;g._handle=handle;g._closed=False
    r._handles[handle]=weakref.ref(g)
    g._finalizer=weakref.finalize(g,lambda:None)
    original_state=b"\x00"*5056
    canonical_state=b"\x01"+b"\x00"*5055
    exchange(r,lambda commands:[dict(value=1,payload=b""),
                               dict(value=5056,payload=canonical_state)])
    r._generator_set_state_bytes(g,original_state)
    need(not r._broken and r.commands[0][0][0]==64
         and r.commands[0][0][2].data==original_state
         and r.commands[0][0][3]==5056 and r.commands[0][1]==(63,handle),
         "native restore may canonicalize valid state padding without a false byte-equality failure")
    for malformed in (b"",b"x"*5055,b"x"*5057):
        before=len(r.commands);caught=None
        try:r._generator_set_state_bytes(g,malformed)
        except ValueError as error:caught=error
        need(caught is not None and len(r.commands)==before,"wrong state length rejected before a native request")
    g._finalizer.detach()
    for invalid in ((float("nan"),1),(0,float("inf")),(2,1)):
        r=runtime();r._require_tensor=lambda value:None
        caught=None
        try:r._uniform(value,*invalid,no_grad=True)
        except ValueError as error:caught=error
        need(caught is not None and not r.commands,"nonfinite or reversed bounds are pre-native")
    # Explicit NON_NATIVE word-width checks use the actual extracted method.
    # They do not implement a random number generator or claim numeric results.
    for low,high,expected_low,expected_high in (
            (-0.0,float.fromhex("0x1.0000000001000p+0"),0x8000000000000000,0x3ff0000000001000),
            (-1.0,1.0,0xbff0000000000000,0x3ff0000000000000),
            (7.0,7.0,0x401c000000000000,0x401c000000000000)):
        r=runtime();r._require_tensor=lambda value:None
        r._default_generator_locked=lambda:rng;r._require_generator=lambda value:None
        calls=[0]
        def metadata64(value):
            calls[0]+=1
            return dict(base,dtype_code=4,dtype_width=8,version=9 if calls[0]==1 else 10)
        r._metadata_locked=metadata64
        exchange(r,lambda commands:[dict(value=17,payload=b"")])
        need(r._uniform(value,low,high,no_grad=True) is value and
             r.commands==[[(68,17,handle,expected_low,expected_high,1)]]
             and not r._broken and calls[0]==2,
             "NON_NATIVE binary64 bounds retain all64 bits and actual postcommit Version check")
        observations.append(dict(name="binary64-native-packet",commands=r.commands,metadata_reads=calls[0]))

    # Compile the exact helper to ensure that the new import is a real Python
    # source module; this does not initialize any Runtime, Torch or Tensor.
    init_tree=ast.parse(init_raw)
    need({n.name for n in init_tree.body if isinstance(n,ast.FunctionDef)}==
         {"_tensor","uniform_","calculate_gain","_calculate_fan_in_and_fan_out",
          "_calculate_correct_fan","kaiming_uniform_"},"complete initialization API population")
    compile(init_tree,"_initialization.py#SOURCE","exec",dont_inherit=True,optimize=0)
    return dict(schema="heptatorch.linear.finite-source-controls.v1",
        status="PASS_FINITE_CPYTHON_SOURCE_CONTROLS_ONLY",checks=checks,
        complete_NON_NATIVE_observations=observations,
        actual_native=False,actual_Torch=False,actual_real_Runtime_constructed=False,
        numerical_or_native_random_qualification=False)
