"""Bounded source-level execution of actual query and hold-reader instructions.

Entry is sg_fields/ax_fields AFTER the unchanged public holder, generation, edge,
and parent checks. Owner primitives are explicit model premises, not replacements
for native validation. No HIA compiler, native process, Torch, or original test
population is run or altered.
"""
import copy
import hashlib
import json
import math

MASK = (1 << 64) - 1
P = 65536
DATA = 131072
SLOT = 196608
HOLD = 4660
NODE = 23

class VM:
    def __init__(self, V, query, helper, dtype, descriptor, *, hold=None, private_live=True, role_words=None, out_size=4096):
        self.V = V
        self.funcs = {query["name"]:query,helper["name"]:helper,dtype["name"]:dtype}
        self.query = query["name"]
        self.mem = {P+8*i:int(x) for i,x in enumerate(descriptor)}
        if hold is not None:
            self.mem.update({DATA+8*i:int(x) for i,x in enumerate(hold)})
        self.owner = {SLOT+i:0 for i in range(32,64,8)}
        if role_words:
            self.owner.update({SLOT+k:v for k,v in role_words.items()})
        self.private_live = private_live
        self.has_hold = hold is not None
        self.out = {}
        self.out_size = out_size
        self.status = 0
        self.trace = []
        self.steps = 0
        self.initial_mem = dict(self.mem)

    def primitive(self, name, args):
        self.trace.append([name,list(args)])
        if name == "dptr":
            assert args == ["S",NODE]
            return P
        if name == "getw" or name.startswith("r43_local_getw_"):
            assert args[0] == "S"
            return self.mem.get(args[1],0)
        if name == "putw":
            assert args[0] == "O", "model rejects writes to source state"
            assert 0 <= args[1] <= self.out_size-8
            self.out[args[1]] = args[2]
            return args[2]
        if name == "terror":
            assert args[0] == "S"
            if self.status == 0:
                self.status = args[1]
            return self.status
        if name == "private_hold":
            assert args[0] == "S"
            return DATA if self.private_live and self.has_hold and args[1:] == [HOLD,128] else 0
        if name == "so_slot_lookup":
            assert args[0] == "S"
            return SLOT if self.private_live and self.has_hold and args[1:] == [6,HOLD] else 0
        if name == "so_uget":
            assert args[0] == "S"
            return self.owner.get(args[1],0)
        raise AssertionError("unmodeled primitive " + name)

    def run(self, name, entry, values, stop=None):
        f = self.funcs[name]
        block = entry
        while True:
            self.steps += 1
            assert self.steps < 100000, "bounded steps"
            if stop and block in stop:
                return {"stop":block,"args":list(values)}
            b = f["blocks"][block]
            assert len(values) == len(b["params"])
            env = {n:x for (n,t),x in zip(b["params"],values)}
            for i in b["instructions"]:
                a = [env[n] for n in i["args"]]
                op,attrs = i["op"],i["attrs"]
                result_type = i["lhs"][0][1]
                if op == "const":
                    value = attrs["value"]
                elif op == "call":
                    callee = attrs["function"]
                    if callee in self.funcs:
                        value = self.run(callee,self.funcs[callee]["entry"],a)
                    else:
                        value = self.primitive(callee,a)
                elif op == "compare.eq": value = a[0] == a[1]
                elif op == "compare.ne": value = a[0] != a[1]
                elif op == "compare.lt": value = a[0] < a[1]
                elif op == "compare.le": value = a[0] <= a[1]
                elif op == "compare.gt": value = a[0] > a[1]
                elif op == "compare.ge": value = a[0] >= a[1]
                elif op == "bool.and": value = a[0] and a[1]
                elif op == "bool.or": value = a[0] or a[1]
                elif op == "select": value = a[1] if a[0] else a[2]
                elif op == "int.add.wrap": value = (a[0]+a[1]) & MASK
                elif op == "int.sub.wrap": value = (a[0]-a[1]) & MASK
                elif op == "int.mul.wrap": value = (a[0]*a[1]) & MASK
                elif op == "int.div.checked":
                    assert a[1] != 0
                    value = a[0]//a[1]
                elif op == "int.rem.checked":
                    assert a[1] != 0
                    value = a[0]%a[1]
                elif op == "bit.and": value = a[0]&a[1]
                elif op == "bit.or": value = a[0]|a[1]
                elif op == "int.shr.checked":
                    assert 0 <= a[1] < 64
                    value = a[0] >> a[1]
                elif op == "int.shl.checked":
                    assert 0 <= a[1] < 64
                    value = (a[0] << a[1]) & MASK
                elif op == "int.cast":
                    assert attrs == {"mode":"wrap"}
                    value = int(a[0]) & ((1 << (8 if result_type == "u8" else 64))-1)
                elif op == "buffer.len":
                    assert a == ["O"]
                    value = self.out_size
                else:
                    raise AssertionError("unmodeled executed opcode " + op)
                if len(i["lhs"]) == 1:
                    n,t = i["lhs"][0]
                    assert type(value) is (bool if t == "bool" else int)
                    env[n] = value
                else:
                    assert isinstance(value,tuple) and len(value) == len(i["lhs"])
                    env.update((n,v) for (n,_),v in zip(i["lhs"],value))
            if b["returns"] is not None:
                out = tuple(env[x] for x in b["returns"])
                return out[0] if len(out) == 1 else out
            index = (0 if env[b["condition"]] else 1) if b["condition"] is not None else 0
            block, args = b["targets"][index]
            values = [env[n] for n in args]

    def query_result(self, action):
        if action == 4:
            start, args = "sg_fields",["O","S",0,96,0,NODE]
        else:
            start, args = "ax_fields",["O","S",0,96,0,P,self.mem[P+40],action]
        stop = self.run(self.query,start,args,{"b84","sg_extended"})
        assert self.mem == self.initial_mem, "source bytes unchanged"
        if stop["stop"] == "sg_extended":
            return {"status":self.status,"extended":stop["args"],"writes":dict(self.out)}
        a = stop["args"]
        assert a[:4] == ["O","S",0,96]
        return {"status":self.status,"value":a[4],"payload_bytes":a[5],"payload":[self.out[32+i] for i in range(0,a[5],8)],"writes":dict(self.out)}

def descriptor(dtype, rank=1, offset=0, origin=111, axes_hold=False):
    d = [0]*84
    d[0]=rank
    d[1]=2**rank if rank else 1
    d[4]=1
    d[5]=44
    d[38]=1
    d[40]=23
    d[72]=dtype
    d[22]=origin
    d[23]=HOLD if axes_hold else 0
    d[29]=offset
    d[83]=1
    if rank <= 4:
        for i in range(rank):
            d[12+i]=2
            d[16+i]=2**(rank-i)
    return d

def hold_words(d, axes):
    raw = bytearray(64)
    for i,a in enumerate(axes):
        assert -128 <= a <= 127
        raw[i] = a & 255
    count = 2 if d[22] == 112 else d[0] if d[22] == 113 else 0
    return [3544424464039105608,1,d[0],P,d[40],d[22],count,0] + [int.from_bytes(raw[i:i+8],"little") for i in range(0,64,8)]

def verify(V, spec_raw, evidence_raw, census_raw):
    s,e,c = (json.loads(x) for x in (spec_raw,evidence_raw,census_raw))
    assert len(census_raw) == 14761 and hashlib.sha256(census_raw).hexdigest() == "3d5037a4ae0a6f78bdb078914cdb89d861d6d782b538213b71cb265f3faeb467"
    old,new = V.parse(s["whole_before"]["text"]),V.parse(s["whole_after"]["text"])
    helper=V.parse(e["functions"]["rankn_saved_axes_hold_pointer_r47_v1"]["text"])
    dtype=V.parse(e["functions"]["dtype_width"]["text"])
    rows=[]
    def run(d, action=4, *, before=False, **kw):
        vm=VM(V,old if before else new,helper,dtype,d,**kw)
        r=vm.query_result(action)
        return r,vm
    def add(name,d,action,expect_status,expected=None,**kw):
        r,v=run(d,action,**kw)
        assert r["status"] == expect_status, (name,r)
        if expected is not None:
            assert r.get("payload") == expected,(name,r,expected)
            assert r["value"] == 1
        if expect_status:
            assert r["writes"] == {},(name,"error wrote output payload")
        rows.append({"name":name,"dtype":d[72],"rank":d[0],"action":action,"status":r["status"],"payload":r.get("payload"),"modeled_only":True})
        return r,v
    actual = list(c["all_live_descriptors84"]["23"])
    assert actual[0] == 1 and actual[72] == 5 and actual[22] == 111 and actual[23] == 0
    actual_expected = [1,1,0,6,2]
    a,vm=add("original397-descriptor23-after-only",actual,4,0,actual_expected)
    before,_=run(actual,before=True)
    assert before["status"] == 7 and before["payload"] == []
    widths={}
    for dt in (0,4,5,6):
        v=VM(V,new,helper,dtype,descriptor(dt))
        widths[dt]=v.run("dtype_width",dtype["entry"],[dt])
    assert widths == {0:4,4:8,5:2,6:2}
    for dt in (5,6):
        for rank in range(5):
            for byte_offset in (0,2,6):
                d=descriptor(dt,rank,byte_offset)
                pairs=sum(([d[12+i],d[16+i]] for i in range(rank)),[])
                add("half-inline-d%d-r%d-byte%d"%(dt,rank,byte_offset),d,4,0,[1,rank,byte_offset//2]+pairs)
        for offset in (1,3,7,1<<63,(1<<64)-2):
            add("half-invalid-byte-offset-d%d-%d"%(dt,offset),descriptor(dt,1,offset),4,7)
        for word,value,label in ((0,5,"rank5"),(0,64,"rank64"),(4,0,"requires0"),(5,0,"kind0"),(38,0,"live0"),(40,0,"birth0"),(22,0,"origin0"),(22,112,"transpose-action4"),(22,113,"permute-action4"),(83,0,"flags0"),(83,2,"flags2")):
            d=descriptor(dt);d[word]=value
            add("half-reject-d%d-%s"%(dt,label),d,4,7)
        d=descriptor(dt,1,0,111,True)
        add("half-none-marker-not-expanded-d%d"%dt,d,4,7,hold=hold_words(d,[]))
        add("half-capacity-d%d"%dt,descriptor(dt),4,3,out_size=16)
    for dt in (1,2,3,7,8,9,10,11,12,13,14,15,16,17,18,19,64):
        add("other-dtype-%d"%dt,descriptor(dt),4,7)
    original_equivalences=0
    for dt in (0,4):
        for rank in (0,1,2,3,4,5,64,65):
            for byte_offset in (0,2,6,8,24,(1<<63)-8,1<<63):
                d=descriptor(dt,rank,byte_offset)
                a,va=run(d)
                b,vb=run(d,before=True)
                assert a == b and va.trace == vb.trace,(dt,rank,byte_offset)
                original_equivalences += 1
        for origin in (0,111):
            d=descriptor(dt,2,8,origin,True)
            kw={"hold":hold_words(d,[])}
            a,va=run(d,**kw);b,vb=run(d,before=True,**kw)
            assert a == b and va.trace == vb.trace
            original_equivalences+=1
    named_positive=0
    named_negative=0
    for dt in (5,6):
        for rank in range(5):
            permutations=[list(range(rank)),[i-rank for i in range(rank)],list(reversed(range(rank)))]
            for n,axes in enumerate(permutations):
                d=descriptor(dt,rank,0,113,True)
                h=hold_words(d,axes)
                add("permute-d%d-r%d-%d"%(dt,rank,n),d,5,0,[1,rank]+[x&MASK for x in axes],hold=h)
                named_positive+=1
            effective=rank or 1
            for n,axes in enumerate(((0,0),(-1,-effective),(0,-1))):
                d=descriptor(dt,rank,0,112,True)
                h=hold_words(d,axes)
                add("transpose-d%d-r%d-%d"%(dt,rank,n),d,6,0,[1,2]+[x&MASK for x in axes],hold=h)
                named_positive+=1
        for origin,action,axes in ((113,6,[1,0]),(112,5,[1,0]),(113,5,[0,0]),(113,5,[-1,1]),(113,5,[2,0]),(112,6,[-3,0])):
            d=descriptor(dt,2,0,origin,True)
            add("named-origin-or-axes-negative-d%d-%d-%d-%s"%(dt,origin,action,str(axes)),d,action,7,hold=hold_words(d,axes))
            named_negative+=1
        for word,value,label in ((0,5,"rank5"),(4,0,"requires0"),(5,0,"kind0"),(38,0,"live0"),(40,0,"birth0"),(83,0,"flags0"),(83,2,"flags2"),(23,0,"no-hold")):
            d=descriptor(dt,2,0,113,True);h=hold_words(d,[1,0]);d[word]=value
            add("named-field-negative-d%d-%s"%(dt,label),d,5,7,hold=h)
            named_negative+=1
        for word,label in ((0,"magic"),(1,"schema"),(2,"rank"),(3,"owner"),(4,"birth"),(5,"origin"),(6,"count"),(7,"reserved"),(15,"tail")):
            d=descriptor(dt,2,0,113,True);h=hold_words(d,[1,0]);h[word]^=1
            add("named-hold-negative-d%d-%s"%(dt,label),d,5,7,hold=h)
            named_negative+=1
        d=descriptor(dt,2,0,113,True);h=hold_words(d,[1,0])
        add("named-private-hold-not-live-d%d"%dt,d,5,7,hold=h,private_live=False);named_negative+=1
        for role in (32,40,48,56):
            add("named-private-role-d%d-%d"%(dt,role),d,5,7,hold=h,role_words={role:1});named_negative+=1
        add("named-capacity-d%d"%dt,d,5,3,hold=h,out_size=16)
    for dt in (0,4):
        for origin,action in ((112,6),(113,5)):
            for axes in ([1,0],[-1,0],[0,0],[2,0]):
                d=descriptor(dt,2,0,origin,True);h=hold_words(d,axes)
                a,va=run(d,action,hold=h);b,vb=run(d,action,before=True,hold=h)
                assert a == b and va.trace == vb.trace
                original_equivalences+=1
    return {
        "status":"PASS_BOUNDED_QUERY_AND_UNCHANGED_HOLD_READER_SOURCE_MODEL_ONLY",
        "rows":rows,"constructed_control_count":len(rows)-1,"original_census_descriptors_executed":1,
        "original397_before_status":before["status"],"original397_after_modeled_payload":actual_expected,
        "dtype_widths":widths,"old_f32_f64_complete_result_and_primitive_trace_equal":original_equivalences,
        "named_positive":named_positive,"named_negative":named_negative,
        "scope":"Actual complete HIA functions; query starts after unchanged holder validation. private_hold/so_slot_lookup/so_uget are fixed explicit model premises. This is not native execution, an Owner replay, or new coverage of the frozen reference.",
        "native_executed":False,"source_gate_executed":False
    }
