"""Full current2019 source admission plus every unchanged unary-control route."""
import hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
PARENT="1cec9880101d17601755131f22891fa7e5c3e365a7f0710ae173935b9e8dae0b"
SUM="650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35"
ROUTER="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,pin,name,bind):
    raw=bind(path,pin);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(bind(path,pin)==raw,"whole proof source remains unchanged");return value
def restore(source,bind):
    bind(Path(__file__).resolve())
    parent=load(ROOT/"tests/common2019_half_unary_v1/source_binding.py",PARENT,"unary_complete_parent_source_binding",bind)
    baseline,proof=parent.restore(source,bind)
    m=load(ROOT/"tests/common2019_sum_f32_v1/source_binding.py",SUM,"unary_control_source_parser",bind)
    path=ROOT/"tests/common2019_same_f64_5088_v1/command_routes.py"
    h=load(path,ROUTER,"unary_control_readonly_trace",bind);original=bind(path,ROUTER)
    marker=b"            elif op == 'int.add.wrap':\n"
    addition=b"""            elif op == 'bit.and':
                need(len(operands) == 2 and not extra and all(type(v) is int and 0 <= v <= U64_MAX for v in operands), 'read-only exact u64 bit mask')
                value = operands[0] & operands[1]
"""
    need(original.count(marker)==1,"one frozen readonly u64 mask extension")
    adapted=original.replace(marker,addition+marker,1)
    need(adapted.replace(addition,b"",1)==original,"whole parser inverse")
    exec(compile(adapted,str(path),"exec",dont_inherit=True,optimize=0),h.__dict__)
    _,actual=m.functions(source,2019);routes=[];kernels={}
    mapping={11:"sqrt",12:"exp",13:"log",14:"sigmoid",15:"tanh"}
    for operation in(0,1,2,3,4,7,11,12,13,14,15,(1<<64)-1):
        for dtype in(2,4,5,6):
            state=("state",);node=("node",);args=(("request",),state,("record",),operation,node)
            name="native_parameterized_elu_unary";parameter=[]
            while name!="unary":
                need(name in actual and name not in[r["name"]for r in parameter]and len(parameter)<64,"finite complete parameterized unary prefix")
                target,operands,trace=h.trace(actual[name],args,lambda t,x:(False,None))
                need(operands==(args if target!="unary"else(state,operation,node)),"all original parameterized request arguments")
                parameter.append(dict(name=name,sha256=sha(actual[name]),target=target,path=trace))
                name=target;args=operands
            need(len(parameter)==14,"all14 parameterized wrappers")
            expected=("native_f64_sqrt"if dtype==4 and operation==11 else
                "native_half_"+mapping[operation]if dtype in(5,6)and operation in mapping else"terror")
            calls=[]
            def readonly(target,operands):
                if target=="valid":
                    need(operands==(state,node),"unchanged valid control input");return True,1
                if target=="tensor_dtype":
                    need(operands==(state,node),"unchanged control dtype");return True,dtype
                return False,None
            while name!=expected:
                need(name in actual and name not in[r["name"]for r in calls]and len(calls)<64,"finite exact control route")
                target,operands,trace=h.trace(actual[name],args,readonly)
                calls.append(dict(name=name,sha256=sha(actual[name]),target=target,arguments=repr(operands),path=trace))
                name=target;args=operands
            need(args==((state,7)if expected=="terror"else(state,node)),"exact failure status or original source operand")
            kernels[expected]=sha(actual[expected])
            routes.append(dict(operation=operation,dtype=dtype,parameterized=parameter,unary=calls,
                terminal=expected,terminal_sha256=sha(actual[expected]),
                original_expected_status=7,declared_current_status=7 if expected=="terror"else 0,
                exact_request_state_and_source_unchanged=True))
    need(len(routes)==48 and sum(r["declared_current_status"]==0 for r in routes)==11,
        "all48 old control dtype routes and exactly11 new numeric input-operation pairs")
    need(bind(path,ROUTER)==original,"frozen original route parser not modified")
    return baseline,dict(schema="heptatorch.unary22.current2019.complete-source-relation.v2",
        source_sha256=SOURCE,complete_parent_main_unary_and_full800_inverse=proof,
        old_control_routes=routes,newly_supported_input_operation_pairs=11,actual_native_control_positions=22,
        current_terminal_functions=kernels,original_expected7_retained_for_all_other_routes=True,
        all22_declared_new_outcomes_require_fresh_Torch_numeric_and_complete_Owner_replay=True,
        original4066_main_reference_unchanged=True,no_universal_numeric_equivalence_claim=True,
        native_executed=False,Torch_executed=False)
