"""Semantic/refusal fixtures for the independent total-scalar relation checker."""
import copy
import json
import math

def body(name, params, returns, code):
    return ("fn " + name + "(" + params + ") -> (" + returns +
            ") effects() entry(start)\nblock start(" + params + ")\n" +
            "\n".join("  " + line for line in code) + "\nend\n").encode()

def run(vm, optimizer, checker, graph):
    records = []
    def verify(before, middle, after):
        return checker.verify(before, middle, after,
                              [checker.pin(x) for x in (before, middle, after)], vm, graph)
    def observe(texts, name, arguments):
        values = copy.deepcopy(arguments)
        machine = vm.VM({k:v.decode() for k,v in texts.items()})
        try:
            result = machine.run(name, values)
            return {"kind":"return", "value":result, "arguments_after":values,
                    "stores":machine.stores,"calls":dict(machine.calls)}
        except (vm.SourceTrap, AssertionError) as e:
            return {"kind":type(e).__name__,"message":str(e),"arguments_after":values,
                    "stores":machine.stores,"calls":dict(machine.calls)}
    fixtures = [
        ("wrap", "x:u64", "u64", [
            'a:u64 = const() {"value":18446744073709551615}',
            'b:u64 = const() {"value":1}', 'c:u64 = int.add.wrap(a,b)',
            'z:u64 = int.mul.wrap(x,c)', 'ret(z)'],
         [[0],[1],[(1<<64)-1]], {}),
        ("reflexive", "x:u64", "bool", ['q:bool = compare.eq(x,x)','ret(q)'],
         [[0],[1],[(1<<64)-1]], {}),
        ("bools", "x:bool", "bool", ['f:bool = const() {"value":false}',
           'q:bool = bool.and(x,f)','r:bool = bool.not(q)','ret(r)'],
         [[False],[True]], {}),
        ("bits", "x:u8", "u8", ['all:u8 = const() {"value":255}',
           'r:u8 = bit.or(x,all)','ret(r)'], [[0],[1],[254],[255]], {}),
        ("select", "x:bool,y:u64", "u64", ['a:u64 = const() {"value":19}',
           'r:u64 = select(x,a,a)','ret(r)'], [[False,0],[True,(1<<64)-1]], {}),
        ("cast", "", "u8", ['x:u64 = const() {"value":18446744073709551615}',
           'r:u8 = int.cast(x) {"mode":"wrap"}','ret(r)'], [[]], {}),
        ("shadow", "x:u64", "u64", ['a:u64 = const() {"value":4}',
           'x:u64 = int.add.wrap(x,a)','r:u64 = int.sub.wrap(x,x)','ret(r)'],
         [[0],[(1<<64)-1]], {}),
        ("dead_div", "x:u64", "u64", ['z:u64 = const() {"value":0}',
           'r:u64 = int.div.wrap(x,z)','ret(x)'], [[0],[7]], {}),
        ("dead_load", "p:readbuf,i:usize", "usize", ['x:u8 = buffer.load(p,i)','ret(i)'],
         [[b"",0],[b"A",0],[b"A",1]], {}),
        ("narrow_wrap", "x:u8,y:u8", "u8", ['q:u8 = int.add.wrap(x,y)','ret(q)'],
         [[1,2],[255,1]], {}),
        ("call", "p:mutbuf", "u64", ['unused:u64 = call(p) {"function":"side"}',
           'x:u64 = const() {"value":3}','ret(x)'], [[bytearray(b"A")]],
         {"side":body("side","p:mutbuf","u64",[
             'i:usize = const() {"value":0}','v:u8 = const() {"value":77}',
             '_ = buffer.store(p,i,v)','r:u64 = const() {"value":9}','ret(r)'])}),
    ]
    for name, params, returns, code, inputs, dependencies in fixtures:
        before = body(name, params, returns, code)
        middle, after, folds, removed = optimizer.optimize(before, vm)
        proof = verify(before, middle, after)
        observations = []
        for arguments in inputs:
            a = observe({name:before,**dependencies},name,arguments)
            b = observe({name:after,**dependencies},name,arguments)
            assert a == b, (name,a,b)
            observations.append({"input":repr(arguments),"before":repr(a),"after":repr(b)})
        records.append({"case":name,"status":"PASS","proof":proof,"actual_original_VM":observations})
    refusals = []
    def reject(label, before, middle, after, expected_code):
        pins = [checker.pin(x) for x in (before,middle,after)]
        try: verify(before,middle,after)
        except Exception as e:
            code = getattr(e,"code",None)
            assert code == expected_code, (label,code,expected_code,str(e))
            refusals.append({"case":label,"all_three_actual_pins_updated":pins,
                             "refusal_code":code,"message":str(e)})
        else: raise AssertionError("accepted mutant: "+label)
    good = body("wrong","x:u64","bool",['q:bool = compare.eq(x,x)','ret(q)'])
    wrong = body("wrong","x:u64","bool",['q:bool = const() {"value":false}','ret(q)'])
    reject("wrong-reflexive-value",good,wrong,wrong,"FOLD_VALUE")
    fake_float = body("float","x:f64","bool",['q:bool = compare.eq(x,x)','ret(q)'])
    fake_fold = body("float","x:f64","bool",['q:bool = const() {"value":true}','ret(q)'])
    reject("NaN-reflexivity-excluded",fake_float,fake_fold,fake_fold,"TOTAL_COMPARE")
    for op, attrs, reason in [
        ("int.add.checked","", "TOTAL_OPCODE"),
        ("int.div.wrap","", "TOTAL_OPCODE"),
        ("int.shl.wrap","", "TOTAL_OPCODE")]:
        before=body("trap","x:u64,y:u64","u64",[f"z:u64 = {op}(x,y){attrs}","ret(z)"])
        middle=body("trap","x:u64,y:u64","u64",['z:u64 = const() {"value":0}',"ret(z)"])
        reject("fold-"+op,before,middle,middle,reason)
    before=body("narrow","x:u8,y:u8","u8",["z:u8 = int.add.wrap(x,y)","ret(z)"])
    middle=body("narrow","x:u8,y:u8","u8",['z:u8 = const() {"value":0}',"ret(z)"])
    reject("narrow-VM-overflow-not-total",before,middle,middle,"TOTAL_RING")
    before=body("cast_unknown","x:u64","u8",['z:u8 = int.cast(x) {"mode":"wrap"}',"ret(z)"])
    middle=body("cast_unknown","x:u64","u8",['z:u8 = const() {"value":0}',"ret(z)"])
    reject("unknown-wrap-cast-not-constant",before,middle,middle,"UNPROVED_FOLD")
    before=body("typed","x:u64","bool",["q:bool = compare.eq(x,x)","ret(q)"])
    middle=body("typed","x:u64","bool",['q:bool = const() {"value":1}',"ret(q)"])
    reject("bool-is-not-integer-one",before,middle,middle,"TOTAL_LITERAL")
    before=body("attrs","x:u64","bool",['q:bool = compare.eq(x,x) {"ignored":true}',"ret(q)"])
    middle=body("attrs","x:u64","bool",['q:bool = const() {"value":true}',"ret(q)"])
    reject("unproved-attributes",before,middle,middle,"TOTAL_ATTRIBUTES")
    for name,params,returns,first,last,expected in [
        ("remove_call","p:mutbuf","u64",'u:u64 = call(p) {"function":"side"}',
         'ret(r)',"TOTAL_ATTRIBUTES"),
        ("remove_load","p:readbuf,i:usize","u64",'u:u8 = buffer.load(p,i)',
         'ret(r)',"TOTAL_OPCODE"),
        ("remove_div","x:u64","u64",'u:u64 = int.div.wrap(x,x)',
         'ret(r)',"TOTAL_OPCODE")]:
        before=body(name,params,returns,[first,'r:u64 = const() {"value":1}',last])
        after=body(name,params,returns,['r:u64 = const() {"value":1}',last])
        reject(name,before,before,after,expected)
    before=body("use","x:u64","u64",['q:u64 = const() {"value":0}',
         'z:u64 = int.add.wrap(x,q)','ret(z)'])
    after=body("use","x:u64","u64",['q:u64 = const() {"value":0}','ret(q)'])
    reject("changed-return-operand",before,before,after,"DELETE_TERMINAL")
    before=body("deadchain","x:u64","u64",['q:u64 = const() {"value":2}',
        'a:u64 = int.mul.wrap(x,q)','z:u64 = int.add.wrap(a,q)','ret(z)'])
    after=body("deadchain","x:u64","u64",['q:u64 = const() {"value":2}',
        'a:u64 = int.mul.wrap(x,q)','ret(x)'])
    reject("retained-consumer-cannot-be-discarded-with-return-change",
           before,before,after,"DELETE_TERMINAL")
    # A pure result can be dead even when an earlier independent division traps.
    # The retained division and its exact position relative to all observables stay.
    boundary_evidence = []
    probes = [("int.add.checked",[(1<<64)-1,1]),("int.div.wrap",[1,0]),
              ("int.shl.wrap",[1,64]),("buffer.load",[b"",0])]
    for op,args in probes:
        outputs=[["z","u8" if op=="buffer.load" else "u64"]]
        try:vm.VM({}).op(op,args,{},outputs)
        except vm.SourceTrap as e:
            boundary_evidence.append({"opcode":op,"input":repr(args),"actual_original_VM_trap":str(e)})
        else:raise AssertionError("expected trap: "+op)
    nan = float("nan")
    assert vm.VM({}).op("compare.eq",[nan,nan],{},[["x","bool"]]) is False
    boundary_evidence.append({"opcode":"compare.eq","input":"same NaN",
                              "actual_original_VM_result":False,"floating_domain_excluded":True})
    return {"status":"PASS_INDEPENDENT_TOTAL_CONSTANT_RELATION_FIXTURES",
            "normal_cases":len(records),"actual_VM_observations":sum(len(x["actual_original_VM"]) for x in records),
            "updated_pin_semantic_refusals":len(refusals),"cases":records,"refusals":refusals,
            "actual_trap_and_float_boundary_evidence":boundary_evidence,
            "native_executed":False,"full_SOURCE_admission":False}
