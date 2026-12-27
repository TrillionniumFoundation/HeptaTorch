"""Bounded complete-HIA dispatch controls plus an unchanged graph validator check.
These are source models, not native behavior or a substitute for original318.
"""
import hashlib,json,re,struct,types
MASK=(1<<64)-1
def pin(x):
    b=x.encode("ascii")if isinstance(x,str)else x
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def verify(S,E,original_model_raw,wire_raw):
    assert pin(original_model_raw)=={"bytes":12221,"sha256":"1189a44e5c3ca2df7ebbe56cb1f9b18cc4468cde86a61f32cf538c86ca7165ab"}
    P=types.ModuleType("frozen_mode7_model")
    exec(compile(original_model_raw,"<frozen-mode7-model>","exec"),P.__dict__)
    stage0={"whole_before":S["whole_base"],"whole_after":S["whole_before"],"before":S["base"],"after":S["before"]}
    oldproof=P.verify(stage0,E,wire_raw)
    assert oldproof["unchanged_opcode_mode_states"]==9000 and oldproof["new_mode7_delegate_states"]==20
    class VM(P.VM):
        def __init__(self,*a,cast_state=0,cast_error=0,initial_error=0,chain=None,**kw):
            super().__init__(*a,**kw)
            self.cast_state,self.cast_error=cast_state,cast_error
            self.error=initial_error
            self.chain=dict(chain or {11:(64162,10),10:(0,0)})
            self.error_writes=[]
        def call(self,name,a):
            if name=="getw":
                self.calls.append([name,list(a)])
                assert a[0]=="s"
                if a[1]==0:return self.error
                if a[1]==8:return 1000
                assert a[1]>=10000
                node,off=divmod(a[1]-10000,672)
                if off==0:return self.rank
                assert node in self.chain
                if off==40:return self.chain[node][0]
                if off==48:return self.chain[node][1]
                raise AssertionError(("unmodelled descriptor offset",off))
            if name=="putw" and a[1]==0:
                self.calls.append([name,list(a)])
                assert a[0]=="s" and type(a[2])is int
                self.error_writes.append([self.error,a[2]])
                self.error=a[2]
                return 0
            if name=="complex_ad_query_r46_v1":
                self.calls.append([name,list(a)])
                assert len(a)==3 and a[2]==0
                bridge=P.VM(S["mode0_bridge"]["whole"],self.packet,graph=self.graph)
                answer=bridge.run(a)
                assert answer["error"]==0 and answer["writes"]==[] and answer["value"]==int(self.graph)
                assert answer["calls"]==[["complex_ad_graph_state_r46_v1",a[:2]]]
                self.calls.extend(answer["calls"])
                return answer["value"]
            if name=="normalization_cast_graph_r46_v1":
                self.calls.append([name,list(a)])
                if self.cast_error and not self.error:
                    self.error_writes.append([0,self.cast_error]);self.error=self.cast_error
                return self.cast_state
            return super().call(name,a)
    def run(body,packet,**kw):
        vm=VM(body,packet,**kw);result=vm.run(["r","o","s",32,32])
        result["error_write_trace"]=vm.error_writes
        return result
    def trace(result):
        return [x for x in result["calls"]if x[0]not in("complex_ad_query_r46_v1","normalization_cast_graph_r46_v1","getw","dptr","putw")]
    before,after=S["whole_before"],S["whole_after"]
    opcodes=[0,1,2,3,4,19,57,90,91,92,93,94,96,97,108,111,113,159,60014,MASK]
    rows=[];preserved=admitted=0
    for op in opcodes:
        for mode in(1,7):
            for dtype in(5,7,8,13):
                for valid in(False,True):
                    for view in(False,True):
                        for graph in(0,1,2):
                            for cast in(0,1,2,3):
                                packet=P._packet(op,123,mode,3)
                                kw=dict(dtype=dtype,valid=valid,view=view,graph=graph,cast_state=cast)
                                old,new=run(before,packet,**kw),run(after,packet,**kw)
                                changed=(old["value"],old["error"],old["writes"])!=(new["value"],new["error"],new["writes"])
                                allowed=op in(91,93,94,57)and dtype in(7,8)and valid and not view and graph!=1 and cast==2
                                assert changed==allowed,(op,mode,dtype,valid,view,graph,cast,old,new)
                                if changed:
                                    assert old["value"]==32 and old["error"]==7
                                    assert new["value"]==0 and new["error"]==0 and new["writes"]==[]
                                    admitted+=1
                                else:
                                    assert old["value"]==new["value"]and old["error"]==new["error"]and old["writes"]==new["writes"]
                                    assert trace(old)==trace(new),(op,mode,dtype,valid,view,graph,cast)
                                    preserved+=1
                                if graph==1 or op not in(91,93,94,57):
                                    assert not any(n=="normalization_cast_graph_r46_v1"for n,_ in new["calls"])
                                rows.append([str(op),mode,dtype,int(valid),int(view),graph,cast,new["value"],new["error"],int(changed)])
    atomic=[]
    for op in(91,93,94,57):
        for dtype in(7,8):
            for cast in(0,1,2,3):
                for initial in(0,1,5):
                    for effect in(0,1,9):
                        packet=P._packet(op,123,1,3)
                        kw=dict(dtype=dtype,valid=True,view=False,graph=0,cast_state=cast,cast_error=effect,initial_error=initial)
                        old,new=run(before,packet,**kw),run(after,packet,**kw)
                        admitted_here=cast==2 and initial==effect==0
                        if admitted_here:
                            assert new["value"]==new["error"]==0 and not new["writes"]
                        else:
                            assert (new["value"],new["error"],new["writes"])==(old["value"],old["error"],old["writes"]),(op,dtype,cast,initial,effect)
                        atomic.append([op,dtype,cast,initial,effect,new["value"],new["error"],new["error_write_trace"]])
    chains=[
        ("boundary64",{11:(64,10),10:(0,0)}),
        ("boundary65",{11:(65,10),10:(0,0)}),
        ("parent-boundary64",{11:(64162,10),10:(64,9),9:(0,0)}),
        ("parent-boundary65",{11:(64162,10),10:(65,9),9:(0,0)}),
        ("parent-zero",{11:(64162,0)}),
        ("parent-self",{11:(64162,11)}),
        ("parent-greater",{11:(64162,12)}),
        ("parent-limit",{11:(64162,1000)}),
        ("ordinary-view-chain",{11:(64162,10),10:(44,9),9:(0,0)})]
    preflight=[]
    for label,chain in chains:
        for op in(91,93,94,57):
            packet=P._packet(op,123,1,3)
            kw=dict(dtype=7,valid=True,view=False,graph=0,cast_state=2,chain=chain)
            old,new=run(before,packet,**kw),run(after,packet,**kw)
            accepted=label=="ordinary-view-chain"
            assert (new["value"]==0)==accepted,(label,op,new)
            if not accepted:
                assert (new["value"],new["error"],new["writes"])==(old["value"],old["error"],old["writes"])
                assert not any(n=="normalization_cast_graph_r46_v1"for n,_ in new["calls"])
            preflight.append({"name":label,"opcode":op,"delegated":accepted,"final_error":new["error"]})
    bridges=[]
    for value in(0,1,2,MASK):
        b=P.VM(S["mode0_bridge"]["whole"],b"",graph=value)
        r=b.run(["s",11,0])
        assert r=={"value":value,"error":0,"calls":[["complex_ad_graph_state_r46_v1",["s",11]]],"writes":[]}
        bridges.append({"result":str(value),"one_original_call":True,"writes":0})
    mutants=[
        ("graph-equals-one",after.replace('cg_two:u64 = const() {"value":2}','cg_two:u64 = const() {"value":1}',1),91,1),
        ("unrestricted-opcode",after.replace("cq_allowed:bool = bool.or(cq_first,cq_second)",'cq_allowed:bool = const() {"value":true}',1),90,2),
        ("unchecked-cast-state",after.replace("cg_valid:bool = compare.eq(cg_state,cg_two)",'cg_valid:bool = const() {"value":true}',1),91,0)]
    detected=[]
    for label,body,op,cast in mutants:
        packet=P._packet(op,123,1,3)
        kw=dict(dtype=7,valid=True,view=False,graph=0,cast_state=cast)
        original=run(after,packet,**kw);mutant=run(body,packet,**kw)
        assert (original["value"],original["error"],original["writes"])!=(mutant["value"],mutant["error"],mutant["writes"]),label
        detected.append({"name":label,"detected":True})
    for label,body,extra in[
        ("restore-loses-existing-error",after.replace('cr_restored:u64 = call(cr_s,cr_zero,cr_error)','cr_restored:u64 = call(cr_s,cr_zero,cr_zero)',1),dict(cast_state=0,initial_error=5)),
        ("ignore-validator-error",after.replace('cg_clear:bool = bool.and(cg_clear_before,cg_clear_after)','cg_clear:bool = const() {"value":true}',1),dict(cast_state=2,cast_error=1)),
        ("allow-writing-boundary",after.replace('ck_boundary:bool = bool.or(ck_first,ck_second)','ck_boundary:bool = const() {"value":false}',1),dict(cast_state=2,chain={11:(64,10),10:(0,0)}))]:
        kw=dict(dtype=7,valid=True,view=False,graph=0,**extra)
        original=run(after,P._packet(91,123,1,3),**kw)
        mutant=run(body,P._packet(91,123,1,3),**kw)
        assert (original["value"],original["error"],original["writes"])!=(mutant["value"],mutant["error"],mutant["writes"]),label
        detected.append({"name":label,"detected":True})
    return {"status":"PASS_BOUNDED_TWO_STAGE_REFUSAL_DISPATCH_MODEL_ONLY",
        "frozen_mode7_proof":oldproof,"post_gate_total_states":len(rows),
        "post_gate_preserved_states":preserved,"post_gate_new_delegate_states":admitted,
        "state_columns":["opcode_decimal","mode","dtype","public_lookup","old_view","old_complex_graph","strict_cast_graph","reply_size","error","changed"],
        "states":rows,"mode0_bridge_controls":bridges,"detected_mutations":detected,
        "error_atomicity_controls":atomic,"preflight_controls":preflight,
        "strict_cast_graph_assumption":"The complete unchanged normalization_cast_graph body is called and its result must be exactly2. This finite dispatch matrix supplies named predicate outcomes; no native result is inferred.",
        "source_gate":None,"cold":None,"native":None}
def _blocks(text):
    ms=list(re.finditer(r"(?m)^block (\w+)\([^\n]*\)\n",text))
    return {m[1]:text[m.start():ms[i+1].start()if i+1<len(ms)else text.rindex("end\n")]for i,m in enumerate(ms)}
def _closure(fn,root,cut=frozenset()):
    edges={n:sorted(set(re.findall(r'\{"function":"(\w+)"\}',body)))for n,body in fn.items()}
    seen=set();pending=[root]
    while pending:
        n=pending.pop()
        if n in seen:continue
        assert n in fn,n
        seen.add(n)
        pending.extend(c for c in edges[n]if(n,c)not in cut)
    return seen,edges
def _write_cut_proof(fn,S):
    full,edges=_closure(fn,"normalization_cast_graph_r46_v1")
    cutedge=("normalization_cast_local_r46_v1","normalization_activation_boundary_r46_v1")
    cut,_=_closure(fn,"normalization_cast_graph_r46_v1",frozenset([cutedge]))
    assert len(full)==367 and len(cut)==260
    assert [n for n in sorted(full)if "normalization_cast_local_r46_v1"in edges[n]]==["normalization_cast_graph_r46_v1"]
    assert [n for n in sorted(full)if "normalization_activation_boundary_r46_v1"in edges[n]]==["normalization_cast_local_r46_v1"]
    writers=[n for n in sorted(cut)if re.search(r"= buffer\.(store|fill_range|copy)",fn[n])]
    assert writers==["putw"],writers
    assert [n for n in sorted(cut)if "putw"in edges[n]]==["terror"]
    terror=fn["terror"];constants={}
    for dest,typ,literal in re.findall(r'(?m)^  (\w+):(\w+) = const\(\) (\{[^\n]*\})$',terror):
        constants[dest]=(typ,json.loads(literal)["value"])
    writes=re.findall(r'(?m)^  \w+:\w+ = call\(([^)]*)\) \{"function":"putw"\}$',terror)
    assert len(writes)==1 and constants[writes[0].split(",")[1]]==("u64",0)
    local=_blocks(fn["normalization_cast_local_r46_v1"])
    assert local["interop_select"]==(
        'block interop_select(ils:mutbuf,iln:u64)\n'
        '  ilp:u64 = call(ils,iln) {"function":"dptr"}\n'
        '  ilo:u64 = const() {"value":40}\n'
        '  ila:u64 = int.add.wrap(ilp,ilo)\n'
        '  ilk:u64 = call(ils,ila) {"function":"getw"}\n'
        '  iltag:u64 = const() {"value":64}\n'
        '  ilsigmoid:bool = compare.eq(ilk,iltag)\n'
        '  ilswishtag:u64 = const() {"value":65}\n'
        '  ilswish:bool = compare.eq(ilk,ilswishtag)\n'
        '  ilhard:bool = bool.or(ilsigmoid,ilswish)\n'
        '  branch ilhard interop_boundary(ils,iln) interop_previous(ils,iln)\n')
    assert local["interop_boundary"]==(
        'block interop_boundary(ibs:mutbuf,ibn:u64)\n'
        '  ibvalid:u64 = call(ibs,ibn) {"function":"normalization_activation_boundary_r46_v1"}\n'
        '  ret(ibvalid)\n')
    assert sum(body.count('{"function":"normalization_activation_boundary_r46_v1"}')for body in local.values())==1
    assert fn["normalization_cast_graph_r46_v1"]==S["strict_graph"]["whole"]
    graph=_blocks(fn["normalization_cast_graph_r46_v1"])
    assert 'v10:u64 = call(v4,v5) {"function":"normalization_cast_local_r46_v1"}'in graph["loop"]
    assert 'v35:u64 = const() {"value":48}'in graph["parent"]
    assert 'v37:u64 = call(v30,v36) {"function":"getw"}'in graph["parent"]
    assert graph["parent"].endswith("  jump loop(v30,v37,v32,v39)\n")
    return {"status":"PASS_FULL_TRANSITIVE_WRITE_CUT_SOURCE_ONLY",
        "full_closure":367,"preflight_admitted_closure":260,"removed_edge":list(cutedge),
        "only_buffer_writer":"putw","only_admitted_putw_caller":"terror","only_write_address":0,
        "all_source_pins":{n:pin(fn[n])for n in sorted(full)},
        "cut_source_names":sorted(cut),"terror_whole":terror,"putw_whole":fn["putw"],
        "normalization_local_whole":fn["normalization_cast_local_r46_v1"],
        "graph_whole":fn["normalization_cast_graph_r46_v1"],
        "preflight_contract":"The exact candidate walks bounded strictly decreasing parent48 nodes to kind0 and refuses64/65 before the complete graph validator. Its local helper is called only by that graph on the same nodes. Thus the sole admitted mutation is terror at error word0; candidate restores that word on rejection."}
def _fragment(S):
    A=_blocks(S["whole_after"]);names=[n for n in A if n.startswith("cast_query_")]
    assert names==["cast_query_opcode","cast_query_bound","cast_query_walk","cast_query_kind","cast_query_leaf","cast_query_parent","cast_query_graph","cast_query_restore"]
    params="cqr:readbuf,cqo:mutbuf,cqs:mutbuf,cqc:u64,cqa:u64,cqop:u64,cqm:u64,cqp:u64,cqn:u64"
    prefix="fn bounded_cast_fallback("+params+") -> (u64) effects(read,write,trap) entry(cast_query_opcode)\n"
    nextcut=('block next(nr:readbuf,no:mutbuf,ns:mutbuf,nrec:u64,nat:u64,nop:u64,nmask:u64,npos:u64)\n'
             '  nzero:u64 = const() {"value":0}\n  ret(nzero)\n')
    rejectcut=('block reject(ro:mutbuf,rs:mutbuf,rat:u64,rop:u64)\n'
               '  rseven:u64 = const() {"value":7}\n'
               '  rterror:u64 = call(rs,rseven) {"function":"terror"}\n'
               '  rsize:u64 = const() {"value":32}\n  ret(rsize)\n')
    whole=prefix+"".join(A[n]for n in names)+nextcut+rejectcut+"end\n"
    assert all(whole.count(A[n])==1 for n in names)
    return whole
def verify_actual_graph(S,runtime,vm_raw,owner_records):
    assert pin(vm_raw)=={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"}
    V=types.ModuleType("fixed_actual_owner_vm")
    exec(compile(vm_raw,"<fixed-actual-owner-vm>","exec"),V.__dict__)
    fn={m[1]:m[0]for m in re.finditer(r"(?ms)^fn (\w+)\([^\n]*entry\([^\n]*\n.*?^end\n",runtime)}
    assert len(fn)==4453 and fn[S["name"]]==S["whole_base"]
    writeproof=_write_cut_proof(fn,S)
    fragment=_fragment(S);modeled=dict(fn,bounded_cast_fallback=fragment)
    controls=[];rollback=[];all_calls=set()
    for row in owner_records:
        census=json.loads(row["census_raw"]);raw=row["raw"]
        assert pin(raw)==row["decoded_pin"]and pin(row["census_raw"])==row["census_pin"]
        original=V.VM(fn,raw)
        assert original.end==census["next_node"]and original.slots==census["slots"]
        tables={}
        for kind in range(1,9):
            live={}
            for index in range(1,original.slots+1):
                at=128+((kind-1)*original.slots+index-1)*64
                words=[original.get(at+i*8,True)for i in range(8)]
                if words[1]==1:live[str((words[0]<<32)|(kind<<24)|index)]=words
            tables[str(kind)]=live
        nodes={}
        for node in range(1,original.end):
            p=original.node_pointer(node);words=[original.get(p+i*8)for i in range(84)]
            if words[38]==1:nodes[str(node)]=words
        assert tables==census["all_eight_live_tables"]and nodes==census["all_live_descriptors84"]
        for node,expected in row["targets"]:
            v=V.VM(fn,raw);snapshot=bytes(v.memory)
            answer=v.call("normalization_cast_graph_r46_v1",[1,node])
            assert answer==expected,(row["case_id"],node,expected,answer)
            assert bytes(v.memory)==snapshot
            all_calls.update(v.calls)
            controls.append({"case_id":row["case_id"],"node":node,"actual_graph_state":answer,
                "raw_owner":pin(raw),"census":pin(row["census_raw"]),"all_tables_and_descriptors_match":True,
                "writes":0,"steps":v.steps,"calls":v.calls})
            p=v.node_pointer(node)
            mutations=[("unchanged",None,None)]
            if expected==2:
                mutations.extend([
                    ("requires",32,0),("parent-zero",48,0),("parent-self",48,node),
                    ("parent-greater",48,node+1),("parent-limit",48,original.end),
                    ("dtype-outside",576,18),("rank-outside",0,65),("descriptor-dead",304,0),
                    ("boundary64",40,64),("boundary65",40,65)])
            for label,off,value in mutations:
                for initial_error in(0,1,5):
                    state=V.VM(fn,raw)
                    if off is not None:state.word(p+off,value)
                    state.word(0,initial_error);snapshot=bytes(state.memory)
                    for op in(91,93,94,57,90):
                        old=V.VM(fn,snapshot);old.call("terror",[1,7]);old_memory=bytes(old.memory)
                        new=V.VM(modeled,snapshot)
                        result=new.call("bounded_cast_fallback",[2,3,1,32,32,op,1,1,node])
                        accepted=expected==2 and label=="unchanged"and initial_error==0 and op in(91,93,94,57)
                        assert result==(0 if accepted else 32),(row["case_id"],node,label,initial_error,op,result)
                        assert bytes(new.memory)==(snapshot if accepted else old_memory),(row["case_id"],node,label,initial_error,op,"Owner rollback mismatch")
                        if op==90 or label.startswith("boundary")or label.startswith("parent-"):
                            assert "normalization_cast_graph_r46_v1"not in new.calls
                        all_calls.update(n for n in new.calls if n!="bounded_cast_fallback")
                        rollback.append({"case_id":row["case_id"],"node":node,"mutation":label,
                            "offset":off,"value":None if value is None else str(value),
                            "initial_error":initial_error,"opcode":op,"reply_size":result,
                            "final_error":new.get(0),"accepted":accepted,"whole_owner_before":pin(snapshot),
                            "whole_owner_after":pin(bytes(new.memory)),
                            "whole_owner_equals_original_reject":not accepted,
                            "whole_owner_unchanged":bytes(new.memory)==snapshot,
                            "steps":new.steps,"calls":new.calls})
            if expected==2:
                for label,off,value in[
                    ("requires",32,0),("parent-zero",48,0),("parent-self",48,node),
                    ("dtype-outside",576,18),("rank-outside",0,65),("descriptor-dead",304,0)]:
                    m=V.VM(fn,raw);m.word(p+off,value);snapshot=bytes(m.memory)
                    result=m.call("normalization_cast_graph_r46_v1",[1,node])
                    assert result==0,(label,result)
                    after=bytes(m.memory)
                    assert after[8:]==snapshot[8:]
                    assert (after==snapshot)==(label!="descriptor-dead")
                    if label=="descriptor-dead":assert int.from_bytes(after[:8],"little")==1
                    all_calls.update(m.calls)
                    controls.append({"case_id":row["case_id"],"node":node,"explicit_mutation":label,"offset":off,
                        "value":str(value),"graph_state":result,"changed_bytes":[[i,snapshot[i],after[i]]for i in range(8)if snapshot[i]!=after[i]],
                        "all_other_owner_bytes_unchanged":True,"steps":m.steps,"calls":m.calls})
    return {"status":"PASS_RECORDED_OWNER_CUTPOINT_AND_ERROR_ROLLBACK_SOURCE_MODEL_ONLY",
        "controls":controls,"control_count":len(controls),
        "full_owner_rollback_controls":rollback,"full_owner_rollback_count":len(rollback),
        "transitive_write_cut":writeproof,"cutpoint_model":{"pin":pin(fragment),"whole":fragment,
            "scope":"Exact eight new candidate blocks; existing next/reject replaced only in this model by explicit delegation and real terror/reply-size cutpoints. Complete unchanged refusal response behavior is checked separately by the finite whole-body model."},
        "helper_bodies":{n:{"pin":pin(fn[n]),"whole":fn[n]}for n in sorted(all_calls)},
        "limitations":"Recorded486/504 ToCopy outputs were already released by their retained Owner checkpoints. They do not establish live C64/C128 cast graphs. Existing BF16 ToCopy supplies an actual full-Owner chain for validation/rollback controls. Explicit mutations and cutpoint/finite models are not native execution or additional original318 cases.",
        "source_gate":None,"cold":None,"native":None}
