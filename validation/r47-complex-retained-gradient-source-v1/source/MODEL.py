"""Bounded caller-contract models for the retained-gradient source delta.
The memory is synthetic. Public/Owner validation and scalar arithmetic are
explicit unchanged callee contracts. This is not an Owner dump or native test.
"""
import hashlib,json,struct,types
MASK=(1<<64)-1
def pin(x):
    if isinstance(x,str):x=x.encode("ascii")
    return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def verify(S,E,original_model_raw):
    assert pin(original_model_raw)=={"bytes":12221,"sha256":"1189a44e5c3ca2df7ebbe56cb1f9b18cc4468cde86a61f32cf538c86ca7165ab"}
    P=types.ModuleType("frozen_refusal_model")
    exec(compile(original_model_raw,"<frozen-refusal-model>","exec"),P.__dict__)
    rows={r["name"]:r for r in S["functions"]}
    donors=E["donors"]
    def ptr(node):return 10000+672*node
    def word(mem,at):assert 0<=at<=len(mem)-8;return struct.unpack_from("<Q",mem,at)[0]
    def put(mem,at,value):assert 0<=at<=len(mem)-8 and 0<=value<=MASK;struct.pack_into("<Q",mem,at,value)
    def state(dtype=7,kind=64162,flags=0,initial=0,graph=2,effect=0,chain=None,**options):
        mem=bytearray(65536)
        put(mem,0,initial);put(mem,8,1000)
        chain=dict(chain or {11:(kind,10),10:(0,0)})
        for node,(k,parent) in chain.items():
            put(mem,ptr(node)+40,k);put(mem,ptr(node)+48,parent)
        for node in (11,20,21,22):
            put(mem,ptr(node),1);put(mem,ptr(node)+8,2);put(mem,ptr(node)+576,dtype)
            put(mem,ptr(node)+320,node+17);put(mem,ptr(node)+304,1);put(mem,ptr(node)+240,1)
        put(mem,ptr(11)+32,1);put(mem,60000+56,flags)
        put(mem,ptr(11)+216,1234567);put(mem,ptr(11)+224,7654321)
        for i in range(64):mem[61000+i]=(17*i+43)%256
        return {"memory":mem,"options":{"dtype":dtype,"kind":kind,"graph":graph,"effect":effect,"valid":True,"row":True,"legacy":int(kind in (0,6,17)),**options},"calls":[],"writes":[]}
    class VM(P.VM):
        def __init__(self,body,st):
            self.entry,self.blocks=P._parse(body);self.packet=b""
            self.st=st;self.calls=st["calls"];self.writes=st["writes"]
        @property
        def error(self):return word(self.st["memory"],0)
        @error.setter
        def error(self,value):put(self.st["memory"],0,value)
        def call(self,name,a):
            self.calls.append([name,list(a)])
            mem=self.st["memory"];o=self.st["options"]
            if name in ("getw","so_uget"):assert a[0]=="s";return word(mem,a[1])
            if name in ("putw","so_uput"):
                assert a[0]=="s";prior=word(mem,a[1]);put(mem,a[1],a[2])
                self.writes.append([name,a[1],prior,a[2]]);return 0
            if name=="dptr":return ptr(a[1])
            if name=="tensor_dtype":return word(mem,ptr(a[1])+576)
            if name in ("rankn_previous_public_node","public_node"):return 11 if o["valid"] and a[1]==123 else 0
            if name=="retained_row":return 60000 if o["row"] else 0
            if name=="complex_ad_graph_state_r46_v1":return o["legacy"]
            if name=="normalization_cast_graph_r46_v1":
                if o["effect"] and self.error==0:
                    before=self.error;self.error=o["effect"];self.writes.append(["graph_error",0,before,self.error])
                return o["graph"]
            if name=="terror":
                if self.error==0:
                    self.error=a[1];self.writes.append(["terror",0,0,a[1]])
                return 0
            if name in ("complex_ad_query_r46_v1","softmin_output_previous_retained_enable","retained_enabled"):
                return VM(donors[name]["whole"],self.st).run(a)["value"]
            if name=="scanad3845_leaf":return int(o["kind"]==0)
            if name in ("r41_selfmul_valid","stridedretain60025_view_valid"):return 0
            if name=="to_view_refresh":return 1
            if name=="valid":return int(not ((a[1]==11 and o.get("invalid_root")) or (a[1]==20 and o.get("invalid_gradient"))))
            if name=="gradient_shape_matches":return int(not o.get("shape_fail"))
            if name=="gradient_binding":return 20 if o.get("same_binding") else 0
            if name=="gradient_cycle_check":return int(not o.get("cycle_fail"))
            if name=="gradient_reference_retain":
                if o.get("retain_fail"):return 0
                at=ptr(a[1])+400;prior=word(mem,at);put(mem,at,prior+1);self.writes.append(["reference",at,prior,prior+1]);return 1
            if name=="gradient_unbind":
                if o.get("unbind_fail"):return 0
                for off in (384,392,360):
                    at=ptr(a[1])+off;prior=word(mem,at);put(mem,at,0);self.writes.append(["unbind",at,prior,0])
                return 1
            if name=="dtype_width":return {0:4,4:8,5:2,6:2,7:8,8:16,13:4}.get(a[0],1)
            if name=="halfclone2806_add_into":return o.get("delegate_result",1)
            if name=="complex_ad_add_into_r46_v1":
                assert a==["s",11,20,21]
                return o.get("delegate_result",1)
            if name=="tget":return (a[1]*257+a[2])&MASK
            if name=="normalization_cast_add_word_r46_v1":
                # An uninterpreted deterministic scalar result. Both old and new
                # callers use the same oracle; no floating result is asserted.
                return (a[1]^a[2])&MASK
            if name=="taddr":return 50000+16*a[2]
            if name=="typed_store":
                assert a[2]<=8
                for i in range(a[2]):mem[a[1]+i]=(a[3]>>(8*i))&255
                self.writes.append(["scalar_store",a[1],a[2],a[3]]);return 1
            raise AssertionError(("unmodelled external",name,a))
    def run(body,st,args):
        result=VM(body,st).run(args)
        return {**result,"memory":bytes(st["memory"])}
    def equivalent(a,b):
        assert (a["value"],a["error"],a["memory"])==(b["value"],b["error"],b["memory"])
    R=[];admitted=preserved=0
    for dtype in (7,8):
        for kind in (0,6,17,43,64162):
            for graph in (0,1,2,3):
                for initial in (0,1,5):
                    for effect in (0,1,9):
                        for flags in (0,1,2,3):
                            kw=dict(dtype=dtype,kind=kind,flags=flags,initial=initial,graph=graph,effect=effect)
                            a=run(rows["retained_enable"]["whole_before"],state(**kw),["s",123])
                            bstate=state(**kw);initial_memory=bytes(bstate["memory"])
                            b=run(rows["retained_enable"]["whole_after"],bstate,["s",123])
                            allow=kind==64162 and graph==2 and initial==effect==0 and flags<=1
                            if allow:
                                expect=bytearray(initial_memory);put(expect,60056,1)
                                assert a["value"]==0 and a["error"]==9
                                assert b["value"]==1 and b["error"]==0 and b["memory"]==bytes(expect)
                                assert not any(n=="bump_version" for n,_ in b["calls"])
                                admitted+=1
                            else:
                                equivalent(a,b);preserved+=1
                            if kind!=64162:
                                assert not any(n=="normalization_cast_graph_r46_v1" for n,_ in b["calls"])
                                assert b["calls"][:2]==a["calls"][:2]
                                assert b["calls"][2:4]==[["dptr",["s",11]],["getw",["s",ptr(11)+40]]]
                                assert b["calls"][4:]==a["calls"][2:]
                                assert a["writes"]==b["writes"]
                            R.append([dtype,kind,graph,initial,effect,flags,b["value"],b["error"],allow])
    chains=[
        ("self",{11:(64162,11)}),("greater",{11:(64162,12),12:(0,0)}),
        ("zero",{11:(64162,0)}),("limit",{11:(64162,1000)}),
        ("ancestor64",{11:(64162,10),10:(64,9),9:(0,0)}),
        ("ancestor65",{11:(64162,10),10:(65,9),9:(0,0)}),
        ("view",{11:(64162,10),10:(44,9),9:(0,0)}),
        ("multiple_casts",{11:(64162,10),10:(64162,9),9:(0,0)})]
    chain_rows=[]
    for label,chain in chains:
        for dtype in (7,8):
            a=run(rows["retained_enable"]["whole_before"],state(dtype=dtype,chain=chain),["s",123])
            b=run(rows["retained_enable"]["whole_after"],state(dtype=dtype,chain=chain),["s",123])
            accept=label in ("view","multiple_casts")
            if accept:assert b["value"]==1 and b["error"]==0
            else:
                equivalent(a,b)
                assert not any(n=="normalization_cast_graph_r46_v1" for n,_ in b["calls"])
            chain_rows.append({"name":label,"dtype":dtype,"accepted":accept})
    boundaries=[]
    for name,kw in [("invalid_public",{"valid":False}),("invalid_row",{"row":False}),("requires_false",{"graph":0}),("nonzero_status",{"initial":5}),("flag2",{"flags":2}),("flag3",{"flags":3})]:
        astate,bstate=state(**kw),state(**kw)
        if name=="requires_false":put(astate["memory"],ptr(11)+32,0);put(bstate["memory"],ptr(11)+32,0)
        a=run(rows["retained_enable"]["whole_before"],astate,["s",123]);b=run(rows["retained_enable"]["whole_after"],bstate,["s",123])
        equivalent(a,b);boundaries.append({"name":name,"return":b["value"],"status":b["error"],"whole_model_bytes_equal":True})
    assignments=[]
    variants=[("valid",{}),("invalid-root",{"invalid_root":True}),("invalid-gradient",{"invalid_gradient":True}),("shape",{"shape_fail":True}),("same-binding",{"same_binding":True}),("cycle",{"cycle_fail":True}),("reference",{"retain_fail":True}),("unbind",{"unbind_fail":True}),("empty",{}),("self",{})]
    for dtype in list(range(20))+[MASK]:
        for label,kw in variants:
            gradient=0 if label=="empty" else 11 if label=="self" else 20
            args=["s",11,gradient]
            reference=donors["complex_ad_assign_r46_v1"]["whole"] if dtype in (7,8) else rows["normalization_cast_assign_r46_v1"]["whole_before"]
            a=run(reference,state(dtype=dtype,**kw),args);b=run(rows["normalization_cast_assign_r46_v1"]["whole_after"],state(dtype=dtype,**kw),args)
            equivalent(a,b);assert a["calls"]==b["calls"] and a["writes"]==b["writes"]
            assignments.append([str(dtype),label,b["value"],b["error"]])
    additions=[]
    for dtype in list(range(20))+[MASK]:
        for count in (0,1,2):
            for delegated in (0,1):
                astate,bstate=state(dtype=dtype,delegate_result=delegated),state(dtype=dtype,delegate_result=delegated)
                put(astate["memory"],ptr(11)+8,count);put(bstate["memory"],ptr(11)+8,count)
                b=run(rows["normalization_cast_add_into_r46_v1"]["whole_after"],bstate,["s",11,20,21])
                selected=[c for c in b["calls"] if c[0]=="complex_ad_add_into_r46_v1"]
                if dtype in (7,8):
                    assert selected==[["complex_ad_add_into_r46_v1",["s",11,20,21]]]
                    assert b["value"]==delegated and b["memory"]==bytes(astate["memory"])
                    assert not any(n in ("typed_store","tget","normalization_cast_add_word_r46_v1","bump_version") for n,_ in b["calls"])
                else:
                    a=run(rows["normalization_cast_add_into_r46_v1"]["whole_before"],astate,["s",11,20,21])
                    equivalent(a,b);assert a["calls"]==b["calls"] and a["writes"]==b["writes"] and not selected
                additions.append([str(dtype),count,delegated,bool(selected),b["value"]])
    mutants=[]
    def must_differ(label,body,reference,kw,args):
        expected=run(reference,state(**kw),args)
        detected=False
        try:
            actual=run(body,state(**kw),args)
            detected=(actual["value"],actual["error"],actual["memory"])!=(expected["value"],expected["error"],expected["memory"])
        except AssertionError:
            detected=True
        assert detected,label
        mutants.append({"name":label,"detected":True,"body":pin(body)})
    ret=rows["retained_enable"]["whole_after"]
    changes=[
        ("wrong-graph-state",'cr93_two:u64 = const() {"value":2}','cr93_two:u64 = const() {"value":1}',{"graph":1}),
        ("parent-not-decreasing",'cr93_prior:bool = compare.lt(cr93_parent,cr93_pitem)','cr93_prior:bool = const() {"value":true}',{"chain":{11:(64162,12),12:(0,0)}}),
        ("allow-boundary64",'cr93_boundary:bool = bool.or(cr93_first,cr93_second)','cr93_boundary:bool = const() {"value":false}',{"chain":{11:(64162,10),10:(64,9),9:(0,0)}}),
        ("missing-error-restore",'cr93_restored:u64 = call(cr93_rs,cr93_rzero,cr93_error) {"function":"putw"}','cr93_restored:u64 = call(cr93_rs,cr93_rzero) {"function":"getw"}',{"graph":0,"effect":1})]
    for label,before,after,kw in changes:
        assert ret.count(before)==1
        must_differ(label,ret.replace(before,after,1),ret,kw,["s",123])
    ass=rows["normalization_cast_assign_r46_v1"]["whole_after"]
    old='complex_assign_eight:u64 = const() {"value":8}'
    assert ass.count(old)==1
    must_differ("allow-C32-without-implementation",ass.replace(old,'complex_assign_eight:u64 = const() {"value":13}',1),ass,{"dtype":13},["s",11,20])
    add=rows["normalization_cast_add_into_r46_v1"]["whole_after"]
    old='call(ca_s,ca_y,ca_a,ca_b) {"function":"complex_ad_add_into_r46_v1"}'
    assert add.count(old)==1
    must_differ("reversed-complex-operands",add.replace(old,'call(ca_s,ca_y,ca_b,ca_a) {"function":"complex_ad_add_into_r46_v1"}',1),add,{"dtype":7},["s",11,20,21])
    old='cas_c128:bool = compare.eq(cas_dtype,cas_eight)'
    assert add.count(old)==1
    must_differ("C128-single-word-store",add.replace(old,'cas_c128:bool = const() {"value":false}',1),add,{"dtype":8},["s",11,20,21])
    return {"schema":"r47.complex-tocopy-retained-gradient.bounded-model.v1","status":"PASS_BOUNDED_CALLER_CONTRACT_MODEL_ONLY","scope":{"memory":"synthetic complete 65536-byte caller model; not a native Owner record","normalization_graph":"unchanged full graph validation is an explicit callee contract","private_validation":"unchanged public/row validity primitives are explicit contracts","numeric_results":"none; original dual-lane callee receives exact four arguments","source_gate":None,"cold":None,"native":None},"retained_rows":R,"retained_admitted":admitted,"retained_preserved":preserved,"strict_parent_chains":chain_rows,"rejection_boundaries":boundaries,"assignment_donor_equivalence":assignments,"add_into_dispatch":additions,"guard_mutations":mutants}
