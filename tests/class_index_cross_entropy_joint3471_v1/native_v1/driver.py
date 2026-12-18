"""Execute frozen class-index cases through the original public transport and complete Owner observer."""
import importlib.util,json,math,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def module(name):
    p=HERE/(name+".py");s=importlib.util.spec_from_file_location("class_ce_native_"+name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def command(spec,fixture,x,target):
    if spec.get("entry")=="default27":return (27,x,target)
    return (63270 if spec["kernel"]=="nll" else 63271,1,x,target,spec["reduction"],int(fixture["ignore_index"])&((1<<64)-1),0,0)
def observe(binary,out,spec,fixture,wire_override=None):
    O=module("observer");wire=wire_override or module("protocol");memory=module("memory");lifetime=module("lifetime")
    n=O.Observer(binary,out,wire,memory,lifetime)
    row=dict(name=spec["name"],spec=spec,status="FAIL",forward={},cycles=[],held={},snapshot_count=0,
             forward_exception=None,after_free_exception=None,error=None,contract_failures=[])
    tensors={};watched=set();owned=[];previous={};held={}
    def keep(token):
        need(type(token) is int and token>0,"real public owned Tensor handle")
        if token in owned:
            need(memory.Memory(n.after["bytes"]).node(token)[25]==1,"repeated publication keeps exactly one original public ownership flag")
        else:owned.append(token)
        return token
    def drop(token):
        at=next((i for i in range(len(owned)-1,-1,-1) if owned[i]==token),None)
        need(at is not None,"release an actual outstanding public reference")
        n.one((41,token));owned[at]=None
    def make(source,name):
        token,handles=n.create(source)
        for h in handles:keep(h)
        if len(handles)>1:
            need(len(handles)==2 and handles[0]==token,"complete original view/base handles")
            tensors[name+"_base"]=handles[1]
            if source["requires"]:watched.add(name+"_base")
        tensors[name]=token
        if source["requires"]:
            watched.add(name)
            if "strides" in source:need(n.one((93,token))["value"]==1,"retain original nonleaf view gradient")
        return token
    def snap(token):
        if token is None:return None
        value=n.tensor(token)
        need(set(value)==set(("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
             "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex","node_words")) and len(value["node_words"])==84,
             "all fourteen original fields and all eighty-four descriptor words")
        row["snapshot_count"]+=1;return value
    def gradients():
        result={}
        for name,token in tensors.items():
            if name not in watched:result[name]=None;continue
            rec=n.one((91,token));need(rec["payload"]==b"","original owned public gradient getter")
            g=rec["value"]
            if not g:result[name]=None;continue
            keep(g)
            result[name]=dict(snapshot=snap(g),same_as_previous=None if name not in previous else previous[name]==g)
            previous[name]=g
        return result
    def full_inputs():return {name:snap(token) for name,token in tensors.items()}
    def failure(status,records,label):
        return None if status==0 else dict(type="HIAError",code=status,message=label,records=records)
    lifetime_before=None
    try:
        need(n.one((53,))["value"]==1,"complete original Owner audit before construction")
        x=make(fixture["input"],"input");target=make(fixture["target"],"target")
        if spec["grad_mode"]=="prezero":
            zero=dict(shape=fixture["input"]["shape"],raw_hex="00"*(math.prod(fixture["input"]["shape"])*4),dtype=0,requires=0)
            z,hs=n.create(zero);need(hs==[z],"ordinary contiguous zero-gradient fixture")
            keep(z);need(n.one((92,x,z))["value"]==1,"explicit original public gradient assignment");drop(z)
        row["inputs_before_forward"]=full_inputs()
        lifetime_before=lifetime.capture(memory,n.after["bytes"])
        row["lifetime_before_forward"]=lifetime_before
        cmd=command(spec,fixture,x,target)
        status,records=n.issue(wire.packet([cmd]),"class-index-forward")
        row["forward_exception"]=failure(status,records,"class-index-forward")
        need(bool(status)==spec["expect_forward_error"],"declared original forward accept/refuse domain")
        if status:
            need(status==7 and not records,"original invalid-label forward refusal")
            row["gradients_before_backward"]=gradients();row["inputs_after"]=full_inputs()
        else:
            need(len(records)==1 and records[0]["opcode"]==cmd[0] and records[0]["payload"]==b"","one actual class-index Tensor result")
            y=keep(records[0]["value"]);tensors["output"]=y;seed=make(spec["seed"],"seed")
            row["forward"]=full_inputs()
            if not spec["expect_backward_error"]:
                row["after_free_source_prediction"]=module("protocol_contract").predict(n.after["bytes"],y,fixture,memory)
            if spec["lifecycle"]=="release_target":
                drop(target);del tensors["target"]
            elif spec["lifecycle"]=="mutate_target":
                need(n.one((100,target,0,1))["value"]==1,"original typed I64 mutation and version bump")
            elif spec["lifecycle"]=="mutate_input":
                need(n.one((100,x,0x3e800000,1))["value"]==1,"original typed F32 mutation and version bump")
            row["gradients_before_backward"]=gradients()
            for cycle in range(spec["cycles"]):
                retain=int(cycle+1<spec["cycles"]);op=57 if cycle==0 else 58
                status,records=n.issue(wire.packet([(op,y,seed,retain)]),"ordinary-backward" if op==57 else "partial-backward")
                observed=None;partial=None
                if op==57:
                    if status:observed=failure(status,records,"ordinary-backward")
                    else:need(len(records)==1 and records[0]["opcode"]==57 and records[0]["value"]==1 and records[0]["payload"]==b"","original ordinary backward ABI")
                elif status:observed=failure(status,records,"partial-backward-outer")
                else:
                    need(len(records)==1 and records[0]["opcode"]==58 and len(records[0]["payload"])==32,"whole original partial ABI")
                    partial=list(struct.unpack("<4Q",records[0]["payload"]))
                    need(records[0]["value"]==partial[0],"partial outer record and inner status agree")
                    if partial[0]:observed=dict(type="HIAPartialError",code=partial[0],message="partial-backward",partial=partial)
                group=dict(index=cycle,exception=observed,gradients=gradients(),protocol_opcode=op,partial=partial)
                row["cycles"].append(group)
                need(bool(observed)==spec["expect_backward_error"],"declared original Saved-version backward semantics")
                if observed:
                    need(op==57 and status==6,"complete original graph_saved_check version error")
                    break
                if cycle==0:
                    for name in sorted(watched):
                        if name in previous:held[name]=previous[name]
                    if spec["grad_mode"]=="clear_after_first":
                        for name in sorted(watched):need(n.one((92,tensors[name],0))["value"]==1,"clear original public gradient binding")
            row["held"]={name:snap(token) for name,token in held.items()}
            if not spec["expect_backward_error"]:
                status,records=n.issue(wire.packet([(57,y,seed,0)]),"ordinary-after-free")
                row["after_free_exception"]=failure(status,records,"ordinary-after-free")
                if status!=10 or records:row["contract_failures"].append(dict(gate="whole original ordinary after-free error",actual=status,expected=10))
                status,records=n.issue(wire.packet([(58,y,seed,0)]),"partial-after-free")
                partial=None
                if status==0 and len(records)==1 and records[0]["opcode"]==58 and len(records[0]["payload"])==32:
                    partial=list(struct.unpack("<4Q",records[0]["payload"]))
                row["after_free_partial"]=dict(outer_status=status,records=[dict(opcode=r["opcode"],value=r["value"],payload_hex=r["payload"].hex()) for r in records],partial=partial)
                expected=row["after_free_source_prediction"]["expected_partial"]
                if partial!=expected or records[0]["value"]!=10:
                    row["contract_failures"].append(dict(gate="whole original partial after-free error",actual=row["after_free_partial"],expected=expected))
            row["after_error_gradients"]=gradients()
            row["inputs_after"]={name:snap(token) for name,token in tensors.items() if name not in ("output","seed")}
            row["seed_after"]=snap(seed)
            need(len(row["cycles"])==(1 if spec["expect_backward_error"] else spec["cycles"]),"all declared original backward cycles")
        for name in sorted(watched):need(n.one((92,tensors[name],0))["value"]==1,"clear remaining original public gradient bindings")
        for token in list(reversed(owned)):
            if token is not None:drop(token)
        need(n.one((53,))["value"]==1,"complete native Owner audit after every original public release")
        final=lifetime.finish(memory,n.after["bytes"],lifetime_before)
        row["final_complete_lifetime"]=final;row["final_all_eight_live_object_counts"]=final["counts"]
        need(not row["contract_failures"],"all original ordinary and partial error contracts")
        row["status"]="PASS_COMPLETE_OBSERVATION_ONLY"
    except BaseException:row["error"]=traceback.format_exc()
    finally:
        for token in list(reversed(owned)):
            if token is not None:
                try:drop(token)
                except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        row["frames"]=len(n.frames);row["complete_Owner_endpoints"]=2*len(n.frames)
        row["actual_pid"]=n.s.pid;row["native_exit_code"]=n.s.exit_code
        row["native_executed"]=wire_override is None;row["Torch_executed"]=False
        save(out/"report.json",row)
    return row

def rejection(binary,out,spec,fixture,wire_override=None):
    O=module("observer");wire=wire_override or module("protocol");memory=module("memory");lifetime=module("lifetime")
    n=O.Observer(binary,out,wire,memory,lifetime);row=dict(name=spec["name"],spec=spec,status="FAIL",error=None);owned=[]
    try:
        need(n.one((53,))["value"]==1,"original full Owner audit before rejection")
        x,ah=n.create(fixture["input"]);target,bh=n.create(fixture["target"]);owned=ah+bh
        before={str(h):n.tensor(h) for h in owned};lifetime_before=lifetime.capture(memory,n.after["bytes"])
        words=list(command(dict(kernel=spec["kernel"],reduction=1,entry="extended"),fixture,x,target))
        for key,value in spec["override"].items():words[dict(version=1,reduction=4,reserved6=6,reserved7=7)[key]]=value
        status,records=n.issue(wire.packet([words]),"malformed-class-index-request")
        row["outer_status"]=status;row["complete_before"]=before
        need(status==spec["expected_outer_status"]==7 and not records and spec["all_Owner_bytes_unchanged"] is True,"complete malformed class wire refusal")
        after={str(h):n.tensor(h) for h in owned};row["complete_after"]=after
        need(before==after,"all descriptor words and whole physical Storage unchanged after refused request")
        while owned:n.one((41,owned[-1]));owned.pop()
        need(n.one((53,))["value"]==1,"complete original Owner audit after rejection cleanup")
        row["final_complete_lifetime"]=lifetime.finish(memory,n.after["bytes"],lifetime_before)
        row["status"]="PASS_COMPLETE_REJECTION_AND_OWNER_ROLLBACK"
    except BaseException:row["error"]=traceback.format_exc()
    finally:
        while owned:
            try:n.one((41,owned[-1]));owned.pop()
            except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        row["frames"]=len(n.frames);row["complete_Owner_endpoints"]=2*len(n.frames)
        row["actual_pid"]=n.s.pid;row["native_exit_code"]=n.s.exit_code
        row["native_executed"]=wire_override is None;row["Torch_executed"]=False;save(out/"report.json",row)
    return row
