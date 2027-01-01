"""Original-VM observations and updated-pin semantic refusals for common total values."""
import copy

def fn(name,params,returns,code):
    return ("fn "+name+"("+params+") -> ("+returns+") effects() entry(start)\nblock start("+params+")\n"+
            "\n".join("  "+x for x in code)+"\nend\n").encode()

def observe(vm,texts,name,args):
    values=copy.deepcopy(args);machine=vm.VM({n:b.decode() for n,b in texts.items()})
    try:value=machine.run(name,values);outcome=("return",repr(value))
    except (vm.SourceTrap,AssertionError) as e:outcome=(type(e).__name__,str(e))
    return {"outcome":outcome,"values":repr(values),"stores":machine.stores,"calls":dict(machine.calls)}

def normal_cases(vm,optimizer,checker,graph):
    side=fn("side","p:mutbuf","u64",['i:usize = const() {"value":0}','v:u8 = const() {"value":77}',
      '_ = buffer.store(p,i,v)','r:u64 = const() {"value":9}','ret(r)'])
    identity=fn("identity","x:u64","u64",["ret(x)"])
    cases=[
      ("nested","x:u64","u64",['a:u64 = const() {"value":5}','b:u64 = const() {"value":5}',
        'u:u64 = int.add.wrap(x,a)','v:u64 = int.add.wrap(x,b)','z:u64 = int.mul.wrap(u,v)','ret(z)'],
        [[0],[1],[(1<<64)-1]],{}),
      ("ring","x:u64,y:u64","u64",['a:u64 = int.add.wrap(x,y)','b:u64 = int.add.wrap(x,y)',
        'r:u64 = int.add.wrap(a,b)','ret(r)'],[[0,0],[1,2],[(1<<64)-1,1]],{}),
      ("shadow","x:u64","u64",['a:u64 = const() {"value":7}','b:u64 = const() {"value":7}',
        'a:u64 = int.add.wrap(x,x)','r:u64 = int.add.wrap(b,a)','ret(r)'],[[0],[4],[(1<<64)-1]],{}),
      ("call_between","p:mutbuf,x:u64","u64",['a:u64 = int.add.wrap(x,x)',
        'unused:u64 = call(p) {"function":"side"}','b:u64 = int.add.wrap(x,x)',
        'r:u64 = int.add.wrap(a,b)','ret(r)'],[[bytearray(b"A"),3]],{"side":side}),
      ("call_shadow","x:u64","u64",['a:u64 = const() {"value":7}','b:u64 = const() {"value":7}',
        'a:u64 = call(x) {"function":"identity"}','ret(b)'],[[1],[99]],{"identity":identity}),
      ("loads","p:mutbuf,i:usize,x:u8","u8",['a:u8 = buffer.load(p,i)','_ = buffer.store(p,i,x)',
        'b:u8 = buffer.load(p,i)','ret(b)'],[[bytearray(b"A"),0,77],[bytearray(),0,77]],{}),
      ("division","x:u64,y:u64","u64",['a:u64 = int.div.wrap(x,y)','b:u64 = int.div.wrap(x,y)','ret(b)'],
        [[7,2],[7,0]],{}),
      ("checked","x:u64,y:u64","u64",['a:u64 = int.add.checked(x,y)','b:u64 = int.add.checked(x,y)','ret(b)'],
        [[1,2],[(1<<64)-1,1]],{}),
      ("casts","x:u64","u8",['a:u8 = int.cast(x) {"mode":"wrap"}','b:u8 = int.cast(x) {"mode":"wrap"}','ret(b)'],
        [[0],[257],[(1<<64)-1]],{}),
      ("bools","x:bool,y:bool","bool",['a:bool = bool.and(x,y)','b:bool = bool.and(x,y)','r:bool = bool.or(a,b)','ret(r)'],
        [[False,False],[False,True],[True,False],[True,True]],{}),
      ("different_defs","x:u64,y:u64","u64",['a:u64 = int.add.wrap(x,y)','x:u64 = call(y) {"function":"identity"}',
        'b:u64 = int.add.wrap(x,y)','ret(b)'],[[1,9],[9,1]],{"identity":identity}),
      ("fresh_collision","_cs0:u64","u64",['a:u64 = const() {"value":19}','b:u64 = const() {"value":19}',
        'r:u64 = int.add.wrap(_cs0,b)','ret(r)'],[[0],[(1<<64)-1]],{}),
    ]
    records=[];raws={}
    for name,params,returns,code,args,deps in cases:
        before=fn(name,params,returns,code);middle,after,folds,removed=optimizer.optimize(before,vm)
        assert middle==before and not folds
        checked=checker.verify(before,before,after,[checker.pin(x) for x in (before,before,after)],vm,graph)
        assert checked["deletion"]["ordinals"]==removed
        observations=[]
        for values in args:
            a=observe(vm,{name:before,**deps},name,values);b=observe(vm,{name:after,**deps},name,values)
            assert a==b,(name,a,b);observations.append({"input":repr(values),"before":a,"after":b})
        records.append({"case":name,"proof":checked,"actual_original_VM":observations});raws[name]=(before,after)
    branch=b"""fn branchcase(x:u64) -> (u64) effects() entry(start)
block start(x:u64)
  z:u64 = const() {"value":0}
  q:u64 = const() {"value":0}
  c:bool = compare.eq(x,z)
  branch c yes(z) no(q)
block yes(v:u64)
  ret(v)
block no(v:u64)
  ret(v)
end
"""
    middle,after,_,removed=optimizer.optimize(branch,vm)
    checked=checker.verify(branch,branch,after,[checker.pin(x) for x in (branch,branch,after)],vm,graph)
    observations=[]
    for values in ([0],[1],[(1<<64)-1]):
        a=observe(vm,{"branchcase":branch},"branchcase",values);b=observe(vm,{"branchcase":after},"branchcase",values)
        assert a==b;observations.append({"input":repr(values),"before":a,"after":b})
    records.append({"case":"branch-argument-alias","proof":checked,"actual_original_VM":observations})
    return records,raws,branch,after

def semantic_mutants(vm,checker,graph,raws,branch,branch_after):
    refusals=[]
    def reject(label,b,a,expected):
        try:checker.verify(b,b,a,[checker.pin(x) for x in (b,b,a)],vm,graph)
        except Exception as e:
            actual=getattr(e,"code",None);assert actual==expected,(label,actual,expected,str(e))
            refusals.append({"case":label,"complete_before_and_after_pins":[checker.pin(b),checker.pin(a)],
                             "semantic_refusal":actual,"message":str(e)})
        else:raise AssertionError("accepted mutant "+label)
    for name,params,returns,code in [
      ("calls","x:u64","u64",['a:u64 = call(x) {"function":"identity"}','b:u64 = call(x) {"function":"identity"}','ret(b)']),
      ("loads2","p:readbuf,i:usize","u8",['a:u8 = buffer.load(p,i)','b:u8 = buffer.load(p,i)','ret(b)']),
      ("check2","x:u64,y:u64","u64",['a:u64 = int.add.checked(x,y)','b:u64 = int.add.checked(x,y)','ret(b)']),
      ("div2","x:u64,y:u64","u64",['a:u64 = int.div.wrap(x,y)','b:u64 = int.div.wrap(x,y)','ret(b)']),
      ("shift2","x:u64,y:u64","u64",['a:u64 = int.shl.wrap(x,y)','b:u64 = int.shl.wrap(x,y)','ret(b)']),
      ("float2","x:f64","bool",['a:bool = compare.eq(x,x)','b:bool = compare.eq(x,x)','ret(b)']),
    ]:
        b=fn(name,params,returns,code);a=fn(name,params,returns,[code[0],"ret(a)"])
        reject("forbidden-merge-"+name,b,a,"NON_TOTAL_CHANGE")
    b=fn("unequal","","u64",['a:u64 = const() {"value":0}','b:u64 = const() {"value":1}','ret(b)'])
    a=fn("unequal","","u64",['a:u64 = const() {"value":0}','ret(a)'])
    reject("different-constant-values",b,a,"TERMINAL_VALUE")
    b,a=raws["call_shadow"];wrong=a.replace(b"  ret(_cs0)",b"  ret(a)");assert wrong!=a
    reject("canonical-original-name-shadowed",b,wrong,"TERMINAL_VALUE")
    b,a=raws["different_defs"]
    wrong=fn("different_defs","x:u64,y:u64","u64",['a:u64 = int.add.wrap(x,y)',
             'x:u64 = call(y) {"function":"identity"}','ret(a)'])
    reject("different-original-definition-identity",b,wrong,"TERMINAL_VALUE")
    b=fn("arg","x:u64","u64",['a:u64 = const() {"value":0}','b:u64 = const() {"value":1}',
         'r:u64 = call(b) {"function":"identity"}','ret(r)'])
    a=b.replace(b" = call(b)",b" = call(a)")
    reject("observable-call-argument-changed",b,a,"NON_TOTAL_CHANGE")
    reject("entry-ABI-changed",raws["ring"][0],raws["ring"][1].replace(
        b"fn ring(x:u64,y:u64)",b"fn ring(x:u64,z:u64)"),"FRAME")
    wrong=branch_after.replace(b" yes(_cs0) no(_cs0)",b" no(_cs0) yes(_cs0)");assert wrong!=branch_after
    reject("branch-target-order-changed",branch,wrong,"TERMINAL_VALUE")
    b=fn("stores","p:mutbuf,i:usize,a:u8,b:u8","u8",['_ = buffer.store(p,i,a)','_ = buffer.store(p,i,b)','ret(b)'])
    a=fn("stores","p:mutbuf,i:usize,a:u8,b:u8","u8",['_ = buffer.store(p,i,b)','_ = buffer.store(p,i,a)','ret(b)'])
    reject("memory-write-order-changed",b,a,"NON_TOTAL_CHANGE")
    return refusals

def run(vm,optimizer,checker,graph):
    records,raws,branch,after=normal_cases(vm,optimizer,checker,graph)
    refusals=semantic_mutants(vm,checker,graph,raws,branch,after)
    return {"status":"PASS_INDEPENDENT_COMMON_TOTAL_VALUES_FIXTURES","normal_cases":len(records),
      "actual_VM_observations":sum(len(x["actual_original_VM"]) for x in records),
      "updated_pin_semantic_refusals":len(refusals),"cases":records,"refusals":refusals,
      "native_executed":False,"full_SOURCE_admission":False}
