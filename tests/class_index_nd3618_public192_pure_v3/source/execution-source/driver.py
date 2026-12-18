"""Execute the frozen normal spatial192 mathematics with public twelve-field observation."""
import importlib.util,json,math,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def module(name):
    p=HERE/(name+".py");s=importlib.util.spec_from_file_location("class_ce_native_"+name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def command(spec,fixture,x,target,weight):
    need(type(spec["weighted"]) is bool and spec["entry"]==("weighted_version2" if spec["weighted"] else "unweighted_version1") and (weight>0 if spec["weighted"] else weight==0),"declared public optional-weight entry")
    return (63270 if spec["kernel"]=="nll" else 63271,2 if spec["weighted"] else 1,x,target,spec["reduction"],int(fixture["ignore_index"])&((1<<64)-1),weight,0)
WIRE=module("public_wire")
class NormalSession(WIRE.Session):
    """Use only normal public frames, preserving original literal/view commands."""
    def issue(self,body,label_or_opcodes):
        if isinstance(label_or_opcodes,str):
            count=struct.unpack_from("<Q",body,8)[0]
            opcodes=[struct.unpack_from("<Q",body,32+64*i)[0] for i in range(count)]
            return 0,super().issue(body,opcodes)
        return super().issue(body,label_or_opcodes)
    def create(self,spec):
        dtype=spec["dtype"];raw=bytes.fromhex(spec["raw_hex"])
        need(dtype in (0,2) and spec["requires"] in (0,1) and (dtype!=2 or not spec["requires"]),"original public literal roles")
        shape=spec["shape"] if "strides" not in spec else [spec["storage_count"]]
        need(len(shape)<=4 and all(type(x) is int and x>=0 for x in shape) and len(raw)==math.prod(shape)*(4 if dtype==0 else 8),"all original literal bytes")
        cfg=struct.pack("<8Q",len(shape),spec["requires"],*shape,*([0]*(4-len(shape))),160,len(raw))
        packet=b"HTORCH03"+struct.pack("<3Q",1,160+len(raw),0)+struct.pack("<8Q",97,dtype,96,0,0,0,0,0)+cfg+raw
        status,rows=self.issue(packet,"literal-typed-create")
        need(status==0 and len(rows)==1 and rows[0]["opcode"]==97,"actual original typed factory")
        token=rows[0]["value"];handles=[token]
        if "strides" in spec:
            shape=spec["shape"];strides=spec["strides"]
            need(len(shape)==len(strides)<=4 and all(type(x) is int and x>=0 for x in shape+strides) and type(spec["offset"]) is int and spec["offset"]>=0,"declared normal public view geometry")
            cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(shape))),spec["offset"])
            token=self.one((111,token,WIRE.Payload(cfg),80))["value"];handles.insert(0,token)
        return token,handles

def observe(binary,out,spec,fixture,session_factory=None):
    W=WIRE
    n=(session_factory or NormalSession)(binary,out)
    row=dict(name=spec["name"],spec=spec,status="FAIL",forward={},cycles=[],held={},snapshot_count=0,
             forward_exception=None,after_free_exception=None,error=None,contract_failures=[])
    tensors={};watched=set();owned=[];previous={};held={}
    def keep(token):
        need(type(token) is int and token>0,"real public owned Tensor handle")
        if token not in owned:owned.append(token)
        # Repeated public publication is one outstanding handle; no private ownership claim is made.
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
        need(set(value)==set(W.FIELDS) and len(W.FIELDS)==12,"all twelve exposed public Tensor fields")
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
    # The original private lifetime qualification remains separate and open.
    try:
        need(n.one((53,))["value"]==1,"complete original Owner audit before construction")
        need(spec["lifecycle"]=="normal" and not spec["expect_forward_error"] and not spec["expect_backward_error"] and spec["cycles"]==2,"only frozen normal forward and successful backward cases")
        x=make(fixture["input"],"input");target=make(fixture["target"],"target");weight=make(fixture["weight"],"weight") if spec["weighted"] else 0
        if spec["grad_mode"]=="prezero":
            zero=dict(shape=fixture["input"]["shape"],raw_hex="00"*(math.prod(fixture["input"]["shape"])*4),dtype=0,requires=0)
            z,hs=n.create(zero);need(hs==[z],"ordinary contiguous zero-gradient fixture")
            keep(z);need(n.one((92,x,z))["value"]==1,"explicit original public gradient assignment");drop(z)
        row["inputs_before_forward"]=full_inputs()
        row["original_fourteen_field_Owner_qualification"]=False
        cmd=command(spec,fixture,x,target,weight)
        status,records=n.issue(W.packet([cmd]),"class-index-forward")
        row["forward_exception"]=failure(status,records,"class-index-forward")
        need(bool(status)==spec["expect_forward_error"],"declared original forward accept/refuse domain")
        if status:
            need(status==7 and not records,"original invalid-label forward refusal")
            row["gradients_before_backward"]=gradients();row["inputs_after"]=full_inputs()
        else:
            need(len(records)==1 and records[0]["opcode"]==cmd[0] and records[0]["payload"]==b"","one actual class-index Tensor result")
            y=keep(records[0]["value"]);tensors["output"]=y;seed=make(spec["seed"],"seed")
            row["forward"]=full_inputs()
            # The separate weighted matrix contains normal mathematical calls only.
            # All input, target and weight handles retain their normal public lifetime here.
            row["gradients_before_backward"]=gradients()
            for cycle in range(spec["cycles"]):
                retain=int(cycle+1<spec["cycles"]);op=57 if cycle==0 else 58
                status,records=n.issue(W.packet([(op,y,seed,retain)]),"ordinary-backward" if op==57 else "partial-backward")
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
            # No extra failed backward call is added to the new normal-math matrix.
            row["after_error_gradients"]=gradients()
            row["inputs_after"]={name:snap(token) for name,token in tensors.items() if name not in ("output","seed")}
            row["seed_after"]=snap(seed)
            need(len(row["cycles"])==(1 if spec["expect_backward_error"] else spec["cycles"]),"all declared original backward cycles")
        for name in sorted(watched):need(n.one((92,tensors[name],0))["value"]==1,"clear remaining original public gradient bindings")
        for token in list(reversed(owned)):
            if token is not None:drop(token)
        need(n.one((53,))["value"]==1,"complete native Owner audit after every original public release")
        row["normal_public_releases_complete"]=True
        need(not row["contract_failures"],"all original ordinary and partial error contracts")
        need(row["snapshot_count"]==spec["expected_snapshot_count"],"all predeclared spatial snapshots")
        row["status"]="PASS_PUBLIC_NATIVE_OBSERVATION"
    except BaseException:row["error"]=traceback.format_exc()
    finally:
        for token in list(reversed(owned)):
            if token is not None:
                try:drop(token)
                except BaseException:row.setdefault("cleanup_errors",[]).append(traceback.format_exc());break
        try:row["transport"]=n.finish()
        except BaseException:row["finish_error"]=traceback.format_exc();row["status"]="FAIL"
        if row.get("cleanup_errors"):row["status"]="FAIL"
        row["frames"]=len(n.rows)
        row["actual_pid"]=n.p.pid;row["native_exit_code"]=n.p.returncode
        row["native_executed"]=session_factory is None;row["Torch_executed"]=False
        row["only_public_protocol_used"]=True;row["process_memory_accessed"]=False
        save(out/"report.json",row)
    return row

# The complete original12 rollback population remains in the separate unchanged regression driver.
