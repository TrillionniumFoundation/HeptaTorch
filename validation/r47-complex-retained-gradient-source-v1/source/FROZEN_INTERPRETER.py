"""Bounded interpreter of the complete original HIA refusal function.
It models named external predicates explicitly. It is not a native test, and
request-shape checks stop before the unchanged query's Owner/lifetime validators.
"""
import hashlib,json,re,struct
MASK=(1<<64)-1
def _pin(text):
    b=text.encode("ascii") if isinstance(text,str) else text
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def _parse(text):
    lines=text.splitlines()
    entry=re.search(r" entry\((\w+)\)$",lines[0]).group(1)
    blocks={}
    current=None
    for line in lines[1:]:
        m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
        if m:
            names=[p.split(":")[0]for p in m.group(2).split(",")if p]
            assert len(names)==len(set(names))
            current={"params":names,"lines":[]}
            assert m.group(1)not in blocks
            blocks[m.group(1)]=current
        elif line=="end":
            current=None
        elif line:
            assert current is not None
            current["lines"].append(line)
    return entry,blocks
def _args(raw,env):
    return [env[x]for x in raw.split(",")if x]
def _destination(raw,env):
    m=re.fullmatch(r"(\w+)\(([^)]*)\)",raw)
    assert m,raw
    return m.group(1),_args(m.group(2),env)
class VM:
    def __init__(self,body,packet,dtype=7,valid=True,rank=1,view=False,graph=False):
        self.entry,self.blocks=_parse(body)
        self.packet=packet
        self.dtype,self.valid,self.rank=dtype,valid,rank
        self.view,self.graph=view,graph
        self.error=0
        self.calls=[]
        self.writes=[]
    def call(self,name,a):
        self.calls.append([name,list(a)])
        if name=="getr":
            assert a[0]=="r" and isinstance(a[1],int)
            assert 0<=a[1]<=len(self.packet)-8
            return struct.unpack_from("<Q",self.packet,a[1])[0]
        if name in ("getw","r43_local_getw_scan3920v1_27"):
            assert a[0]=="s"
            if a[1]==0:return self.error
            if a[1]==8:return 1000
            assert a[1]>=10000 and (a[1]-10000)%672==0
            return self.rank
        if name=="scalar_peek_public":
            return 11 if self.valid and a[1]!=0 else 0
        if name=="rankn_previous_public_node":
            return 11 if self.valid and a[1]!=0 else 0
        if name=="tensor_dtype":return self.dtype
        if name=="dptr":return 10000+672*a[1]
        if name=="complex_same_dtype_view_state_v1":return int(self.view)
        if name=="complex_ad_graph_state_r46_v1":return int(self.graph)
        if name=="terror":
            if self.error==0:self.error=a[1]
            return 0
        if name=="native_softmin_protocol_reply":
            self.writes.append(["refusal_reply",list(a),self.error])
            return 32
        if name=="finish_command":return 1
        if name=="putw":
            self.writes.append(list(a))
            return 0
        raise AssertionError("Unmodelled external call "+name)
    def run(self,args,stop=frozenset()):
        block,args0=self.entry,list(args)
        for step in range(5000):
            if block in stop:
                return {"reached":block,"error":self.error,"calls":self.calls,"writes":self.writes}
            row=self.blocks[block]
            assert len(args0)==len(row["params"]),(block,len(args0),len(row["params"]))
            env=dict(zip(row["params"],args0))
            transferred=False
            for line in row["lines"]:
                m=re.fullmatch(r"  (\w+)(?::(\w+))? = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
                if m:
                    name,typ,op,raw,attrs=m.groups()
                    a=_args(raw,env);attrs=json.loads(attrs)if attrs else {}
                    if op=="const":value=attrs["value"]
                    elif op=="call":value=self.call(attrs["function"],a)
                    elif op.startswith("compare."):
                        assert len(a)==2
                        relation=op.split(".")[1]
                        value={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],
                            "lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],
                            "gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[relation]()
                    elif op=="bool.and":value=a[0]and a[1]
                    elif op=="bool.or":value=a[0]or a[1]
                    elif op=="bit.and":value=a[0]&a[1]
                    elif op=="select":value=a[1]if a[0]else a[2]
                    elif op=="int.add.wrap":value=(a[0]+a[1])&MASK
                    elif op=="int.sub.wrap":value=(a[0]-a[1])&MASK
                    elif op=="int.mul.wrap":value=(a[0]*a[1])&MASK
                    elif op=="int.shl.checked":
                        assert 0<=a[1]<64
                        value=(a[0]<<a[1])&MASK
                    else:raise AssertionError("Unmodelled instruction "+op)
                    if typ=="bool":assert type(value)is bool,(line,value)
                    if typ=="u64":assert type(value)is int and 0<=value<=MASK,(line,value)
                    env[name]=value
                elif line.startswith("  branch "):
                    m=re.fullmatch(r"  branch (\w+) (\w+\([^)]*\)) (\w+\([^)]*\))",line)
                    assert m,line
                    assert type(env[m.group(1)])is bool
                    block,args0=_destination(m.group(2)if env[m.group(1)]else m.group(3),env)
                    transferred=True;break
                elif line.startswith("  jump "):
                    block,args0=_destination(line[7:],env)
                    transferred=True;break
                elif line.startswith("  ret("):
                    values=_args(line[6:-1],env)
                    assert len(values)==1
                    return {"value":values[0],"error":self.error,"calls":self.calls,"writes":self.writes}
                else:raise AssertionError("Unmodelled line "+line)
            assert transferred,block
        raise AssertionError("bounded interpreter exhausted")
def _packet(op,handle,mode,action=0,tail=(0,0,0,0)):
    words=[0,1,96,1,op,handle,mode,action,*tail]
    return struct.pack("<"+"Q"*len(words),*words)
def _outer(body,packet,**kw):
    return VM(body,packet,**kw).run(["r","o","s",32,32])
def verify(spec,evidence,wire_raw):
    before,after=spec["whole_before"],spec["whole_after"]
    assert _pin(before)==spec["before"]and _pin(after)==spec["after"]
    assert _pin(wire_raw)=={"bytes":67952,"sha256":"f531f8fbb230d7a2cec738e41de0e3414b4cfbc1e7763faaa5e18ee673860aa2"}
    actual=json.loads(wire_raw)
    assert [c["case_id"]for c in actual]==[486,504,2833]
    rows=[]
    for c,dtype in zip(actual,(7,8,7)):
        assert len(c["fill_command_candidates"])==1
        frame=c["fill_command_candidates"][0]
        request=bytes.fromhex(frame["request_hex"])
        response=bytes.fromhex(frame["response_hex"])
        assert _pin(request)==frame["frame_record"]["request"]
        assert _pin(response)==frame["frame_record"]["response"]
        assert request[:8]==b"HTOWNR01"and int.from_bytes(request[8:16],"little")==len(request)-16
        body=request[16:]
        words=list(struct.unpack("<12Q",body))
        assert words[4]==96 and words[6:]==[7,3,0,0,0,0]
        assert [str(x)for x in words]==frame["body_words_u64_decimal"]
        assert frame["frame_record"]["status"]==7
        old,new=_outer(before,body,dtype=dtype),_outer(after,body,dtype=dtype)
        assert old["error"]==7 and old["value"]==32
        assert new["error"]==0 and new["value"]==0 and not new["writes"]
        assert all(n=="getr"for n,_ in new["calls"])
        rows.append({"case_id":c["case_id"],"frame":frame["frame_record"]["frame"],
            "dtype":dtype,"before_status":old["error"],"after":"delegate_to_original_owned_query",
            "native_after":None})
    # Finite opcode equality classes exercised through the complete HIA body.
    opcodes=[0,1,2,3,4,6,8,9,17,18,19,20,32,57,90,91,92,93,94,95,96,97,98,
        99,100,101,102,108,109,111,112,113,116,129,147,159,161,193,194,60014,MASK]
    modes=list(range(10))+[MASK]
    dtypes=(0,4,5,6,7,8,13,14,17,18)
    preserved=delegated=0
    for op in opcodes:
        for mode in modes:
            for dtype in dtypes:
                for valid in (False,True):
                    p=_packet(op,123,mode,3)
                    old=_outer(before,p,dtype=dtype,valid=valid)
                    new=_outer(after,p,dtype=dtype,valid=valid)
                    if op==96 and mode==7:
                        assert new["value"]==0 and new["error"]==0 and not new["writes"]
                        assert all(n=="getr"for n,_ in new["calls"])
                        delegated+=1
                    else:
                        assert old==new,(op,mode,dtype,valid)
                        preserved+=1
    q=evidence["functions"]["native_f32_owned_graph_query_r46_v1"]
    query=q["text"]
    assert _pin(query)==q["pin"]
    stops={"life_query_owned","life_query_public","real_graph_query_root_lookup",
        "real_graph_query_holder","sg_lookup"}
    expected={0:"real_graph_query_root_lookup",1:"real_graph_query_holder",
        2:"life_query_owned",3:"life_query_public",4:"sg_lookup",5:"sg_lookup",6:"sg_lookup"}
    guard_cases=[]
    def query_run(mode,action,tail):
        p=_packet(96,123,mode,action,tuple(tail))
        return VM(query,p).run(["r","o","s","w",32,32,len(p)],stops)
    for action in range(7):
        r=query_run(7,action,[0,0,0,0])
        assert r.get("reached")==expected[action]and r["error"]==0 and not r["writes"]
        guard_cases.append({"action":str(action),"request":"well-shaped","reached":r["reached"]})
        for slot in range(4):
            for value in (1,MASK):
                tail=[0,0,0,0];tail[slot]=value
                r=query_run(7,action,tail)
                if action==1 and slot==0:
                    assert r.get("reached")=="real_graph_query_holder"and r["error"]==0
                else:
                    assert r["error"]==7 and "reached"not in r,(action,slot,value,r)
                guard_cases.append({"action":str(action),"slot":slot,"value":str(value),
                    "error":r["error"],"reached":r.get("reached")})
    for action in (7,8,9,MASK):
        r=query_run(7,action,[0,0,0,0])
        assert r["error"]==7 and "reached"not in r
        guard_cases.append({"action":str(action),"request":"unsupported-action","error":7})
    for mode in (0,1,2,3,4,5,6,8,9,MASK):
        for action in range(7):
            r=query_run(mode,action,[0,0,0,0])
            assert r["error"]==7 and "reached"not in r
            guard_cases.append({"mode":str(mode),"action":str(action),"error":7})
    # Mutation: the exact old omission must fail the three recorded requests.
    mutations=[]
    for label,mutant in [
        ("missing-mode7",before),
        ("wrong-mode9",after.replace('owned_graph_mode:u64 = const() {"value":7}',
                                  'owned_graph_mode:u64 = const() {"value":9}',1)),
        ("all-modes",after.replace("v103:bool = bool.and(owned_graph_prior,owned_graph_other)",
                                  'v103:bool = const() {"value":false}',1))]:
        detected=False
        if label=="all-modes":
            r=_outer(mutant,_packet(96,123,1,3),dtype=7)
            detected=(r!=_outer(before,_packet(96,123,1,3),dtype=7))
        else:
            r=_outer(mutant,_packet(96,123,7,3),dtype=7)
            detected=r["error"]!=0 or r["value"]!=0
        assert detected,label
        mutations.append({"name":label,"detected":True})
    return {"status":"PASS_BOUNDED_ORIGINAL_HIA_DISPATCH_AND_QUERY_REQUEST_GUARDS_ONLY",
        "actual_frames":rows,"unchanged_opcode_mode_states":preserved,
        "new_mode7_delegate_states":delegated,"query_request_guard_states":len(guard_cases),
        "query_request_guards":guard_cases,"detected_mutations":mutations,
        "external_predicates":"Explicit bounded named stubs; full Owner/storage/lifetime validation remains the unchanged native query's responsibility.",
        "scope":"No HIA compiler, no source gate, no Torch or native execution; no numerical/backward pass claim.",
        "source_gate":None,"cold":None,"native":None}
