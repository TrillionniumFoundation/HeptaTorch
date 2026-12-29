"""Client diagnostic controls only; no HIA, native process, Torch or numerical execution."""
import hashlib
import itertools
import json
import math
import struct
import sys
import threading
import types

def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def need(ok, label):
    if not ok:
        raise AssertionError(label)
def module(name, raw, path, package=None):
    m=types.ModuleType(name);m.__file__=str(path)
    if package is not None:m.__package__=package
    sys.modules[name]=m
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m
def load_client(group,tag,source,originals):
    name="_seed_diagnostic_"+group+"_"+tag
    p=types.ModuleType(name);p.__path__=[];sys.modules[name]=p
    for stem in ("_native","_rankn"):
        setattr(p,stem,module(name+"."+stem,originals[stem],stem+".py",name))
    m=module(name+"._tensor",source,tag+"_tensor.py",name);p._tensor=m
    return m
def frames(raw,magic):
    result=[];at=0
    while at<len(raw):
        need(raw[at:at+8]==magic,"owned wire magic")
        n=struct.unpack_from("<Q",raw,at+8)[0];end=at+16+n
        need(end<=len(raw),"whole wire frame");result.append(raw[at:end]);at=end
    need(at==len(raw),"whole wire stream")
    return result
def response(raw):
    need(raw[:8]==b"HTOWNS01","owned response")
    body=raw[16:];need(len(body)==struct.unpack_from("<Q",raw,8)[0] and body[:8]==b"HTORSP03","response ABI3")
    version,count,status=struct.unpack_from("<3Q",body,8);need(version==3,"response version")
    if status:
        need(count==0 and len(body)==32,"atomic refusal")
        return status,[]
    rows=[];at=32
    for _ in range(count):
        opcode,error,value,size=struct.unpack_from("<4Q",body,at);at+=32
        payload=body[at:at+size];need(len(payload)==size and error==0,"complete success row")
        rows.append((opcode,value,payload));at+=size
    need(at==len(body),"whole response")
    return 0,rows
def original_fixtures(q,read):
    ds=json.loads(read(q["differences"]));observations=json.loads(read(q["observations"]));evidence=json.loads(read(q["evidence"]))
    need([d["case"]["id"]for d in ds]==[2926,2927,2928,2929] and len(observations)==196,"full196 and original four")
    ob={x["case_id"]:x for x in observations};ev={x["case_id"]:x for x in evidence}
    events=[json.loads(x)for x in read(q["frames"]).splitlines()]
    requests=frames(read(q["requests"]),b"HTOWNR01");responses=frames(read(q["responses"]),b"HTOWNS01")
    need(len(events)==len(requests)==len(responses)==24441,"complete original batch6 wire")
    decoded=[]
    for e,req,res in zip(events,requests,responses):
        need(pin(req)==e["request"] and pin(res)==e["response"],"every recorded wire pin")
        body=req[16:];count,length,versioned=struct.unpack_from("<3Q",body,8);need(length==len(body),"whole request")
        cmds=[struct.unpack_from("<8Q",body,32+64*j)for j in range(count)]
        status,rows=response(res);need(status==e["status"],"wire event status")
        decoded.append((cmds,status,rows))
    fixtures=[]
    for d in ds:
        cid=d["case"]["id"];need(d["actual"]==ob[cid] and len(d["fields"])==3,"complete four actual observations")
        a=json.loads(json.dumps(d["actual"]))
        for field in ("message","type","qualified_type"):
            a["backward"][0]["result"]["error"][field]=d["expected"]["backward"][0]["result"]["error"][field]
        need(a==d["expected"],"only three diagnostic fields differ")
        for j in (1,2):need(d["actual"]["backward"][j]==d["expected"]["backward"][j],"later backward and gradients exact")
        bounds=ev[cid]["frames"]
        bad=[i for i in range(bounds["start"],bounds["end"])if decoded[i][1]]
        need(len(bad)==1,"one refusal per original case");failure=bad[0]
        cmds,status,rows=decoded[failure]
        need(len(cmds)==1 and cmds[0][0]==57 and status==2 and not rows,"actual opcode57 atomic status2")
        output_handle,seed_handle=cmds[0][1:3];captured={}
        for handle,role in ((output_handle,"output"),(seed_handle,"seed")):
            selected={}
            for i in range(bounds["start"],failure+2):
                cs,rc,rs=decoded[i]
                if rc or len(cs)!=len(rs):continue
                for c,row in zip(cs,rs):
                    key=("typed"if c[0]==96 and c[1]==handle and c[2]in(0,2,6)
                         else "descriptor"if c[:3]==(147,1,2)and c[3]==handle
                         else "legacy"if c[0]==13 and c[1]==handle else None)
                    if key:
                        selected[key]=dict(frame=i+1,command=list(c),opcode=row[0],value=row[1],payload_hex=row[2].hex(),event=events[i])
            need("typed"in selected and ("descriptor"in selected or "legacy"in selected),"whole captured "+role+" metadata")
            captured[role]=selected
        typed=captured["output"]["typed"]
        need(typed["command"][2]==6 and typed["value"]==14 and struct.unpack("<5Q",bytes.fromhex(typed["payload_hex"]))[:2]==(14,1),"true float8 physical code14 width1")
        fixtures.append(dict(case_id=cid,case=d["case"],expected_error=d["expected"]["backward"][0]["result"]["error"],
            actual_error=d["actual"]["backward"][0]["result"]["error"],captured=captured,
            output=d["actual"]["forward"]["state"]["output"]["value"],seed=d["actual"]["backward"][0]["seed"]["value"],
            bad_frame=failure+1,output_handle=output_handle,seed_handle=seed_handle,
            all_other_observation_fields_equal=True,both_later_complete_backward_and_gradients_equal=True))
    return fixtures

class FakeSession:
    def __init__(self,native):
        self.native=native;self._gate=threading.RLock();self._grad_nodes={};self._requires_partial_backward=False
        self.handles={};self.handle_calls=[]
    def _handle(self,tensor):
        self.handle_calls.append(tensor.handle)
        if self.handles.get(tensor.handle)is not tensor:
            raise self.native.m.ProtocolError("control tensor does not belong to this session")
        return tensor.handle
    def _take_gradient_layout_warning(self):return None
class FakeNative:
    def __init__(self,m,status=2,partial=False):
        self.m=m;self.status=status;self.partial=partial;self.rows={};self.calls=[];self.overrides={};self.counts={}
    def command(self,*command):
        self.calls.append(command);opcode=command[0]
        if opcode in (57,58):
            if self.partial:return types.SimpleNamespace(value=self.status,payload=struct.pack("<4Q",self.status,0,0,0))
            if self.status:raise self.m.NativeError(self.status)
            return types.SimpleNamespace(value=1,payload=b"")
        key=command;self.counts[key]=self.counts.get(key,0)+1
        row=self.overrides.get((key,self.counts[key]),self.overrides.get(key,self.rows.get(key)))
        if isinstance(row,BaseException):raise row
        need(row is not None,"unexpected diagnostic command: "+repr(command))
        return types.SimpleNamespace(value=row[0],payload=row[1])
def synthetic(m,n,s,*,handle=100,dtype="float8_e4m3fn",shape=(1,1,1,2,3),requires=True,leaf=False):
    dt=m.DType[dtype];strides=[];product=1
    for x in reversed(shape):strides.append(product);product*=max(x,1)
    strides=tuple(reversed(strides));count=math.prod(shape)
    t=types.SimpleNamespace(_session=s,_rankn=len(shape)>4,handle=handle,dtype=dt,ndim=len(shape),
                            requires_grad=requires,is_leaf=leaf,grad_fn=None)
    s.handles[handle]=t
    n.rows[(96,handle,6)]=(dt.value,struct.pack("<5Q",dt.value,dt.itemsize,99,int(leaf),0))
    words=[1,dt.value,len(shape),count,0,count,300,400,0,int(requires),0,0,500,(4+2*len(shape))*8,*shape,*strides]
    n.rows[(147,1,2,handle)]=(handle,struct.pack("<%dQ"%len(words),*words))
    legacy=[len(shape),count,int(requires),*(list(shape)+[0]*4)[:4],*(list(strides)+[0]*4)[:4],300,400,0,0,count*dt.itemsize]
    n.rows[(13,handle)]=(handle,struct.pack("<16Q",*legacy))
    return t
def fixture_pair(m,f,status=2,partial=False):
    n=FakeNative(m,status,partial);s=FakeSession(n);ts=[]
    for role,handle in (("output",f["output_handle"]),("seed",f["seed_handle"])):
        v=f[role];t=synthetic(m,n,s,handle=handle,dtype=v["dtype"].split(".")[-1],shape=tuple(v["shape"]),requires=v["requires_grad"],leaf=v["is_leaf"])
        for kind,row in f["captured"][role].items():
            key=(96,handle,6)if kind=="typed"else((147,1,2,handle)if kind=="descriptor"else(13,handle))
            payload=bytes.fromhex(row["payload_hex"])
            if kind=="typed"and row["command"][2]==0:
                words=struct.unpack("<4Q",payload)
                need(role=="seed"and v["is_leaf"]and words[3]==1 and f["case"]["backward"][0]["seed_kind"]=="bad_shape","recorded mode0 literal seed")
                # Explicit unit-input derivation: mode0 has no view word.
                # The original seed is a fresh literal; append view=0 for the
                # physical-helper control. This is not a recorded mode6 result.
                payload+=struct.pack("<Q",0)
            n.rows[key]=(row["value"],payload)
        ts.append(t)
    return n,s,*ts
def metadata_value(result):
    if result is None:return None
    return {k:(v.name if k=="dtype"else v)for k,v in vars(result).items()}
def caught(fn):
    try:value=fn()
    except BaseException as e:
        return dict(type=type(e).__name__,qualified_type=type(e).__module__+"."+type(e).__qualname__,message=str(e),status=getattr(e,"status",None))
    return dict(returned=metadata_value(value)if hasattr(value,"__dataclass_fields__")else value)
def run(q,read,index,patches):
    fixtures=original_fixtures(q["evidence"],read)
    pop=json.loads(read(q["population196"]))
    need(len(pop["case_ids"])==len(set(pop["case_ids"]))==196 and set(f["case_id"]for f in fixtures)<set(pop["case_ids"]),"complete196 population")
    pop257=[json.loads(read(x))for x in q["population257"]]
    need(all(x["population"]=="source"for x in pop257)and pop257[0]["case_ids"]==pop257[1]["case_ids"]and len(set(pop257[0]["case_ids"]))==257,"both original257 fixed populations")
    rows=[];domains=[];negatives=[];fallbacks=[]
    for change in patches:
        group=change["group"];inv=json.loads(read(change["whole_inverse"]))
        support={n:read(index[group]["heptatorch/"+n+".py"])for n in ("_native","_rankn")}
        before=load_client(group,"before",inv["before_utf8"].encode(),support)
        after=load_client(group,"after",inv["after_utf8"].encode(),support)
        for f in fixtures:
            for tag,m in (("before",before),("after",after)):
                n,s,output,seed=fixture_pair(m,f)
                error=caught(lambda:m.Tensor.backward(output,seed,retain_graph=True))
                if tag=="before":
                    need(error["type"]==f["actual_error"]["type"]and error["message"]==f["actual_error"]["message"]and error["status"]==2,"old failure reproduced")
                else:
                    need({k:error[k]for k in("type","qualified_type","message")}==f["expected_error"]and error["status"]is None,"exact original expected errors")
                need(all(c[2]==6 for c in n.calls if c[0]==96),"physical queries never rebased")
                rows.append(dict(group=group,case_id=f["case_id"],version=tag,error=error,commands=[list(c)for c in n.calls],handle_checks=len(s.handle_calls)))
            if group=="client14":
                n,s,output,seed=fixture_pair(after,f,partial=True);s._requires_partial_backward=True
                error=caught(lambda:after.Tensor.backward(output,seed,retain_graph=True))
                need({k:error[k]for k in("type","qualified_type","message")}==f["expected_error"],"matching semantic status2 path")
                rows.append(dict(group=group,case_id=f["case_id"],version="after_partial_semantic2",error=error,commands=[list(c)for c in n.calls]))
        for high,dt,half,cflag,dflag,fflag in itertools.product((False,True),list(after.DType),(False,True),(False,True),(False,True),(False,True)):
            flags=dict(half_only=half,complex_output=cflag,f64_output=dflag);observed=[];calls=[]
            for tag,m in (("before",before),("after",after)):
                n=FakeNative(m);s=FakeSession(n);t=synthetic(m,n,s,dtype=dt.name,shape=(1,1,1,2,3)if high else(2,3))
                value=m._physical_backward_metadata(t,**flags,**({"float8_output":fflag}if tag=="after"else{}))
                observed.append(metadata_value(value));calls.append(n.calls)
                need(all(c[2]==6 for c in n.calls if c[0]==96),"domain physical mode6")
            old_admit=(not half or dt.name in("float16","bfloat16")or cflag and dt.name in("complex32","complex64","complex128")or dflag and dt.name=="float64")
            fp8=dt.name in("float8_e4m3fn","float8_e4m3fnuz","float8_e5m2","float8_e5m2fnuz")
            need((observed[0]is not None)==old_admit and(observed[1]is not None)==(old_admit or fflag and fp8),"independent dtype admission")
            if not(fflag and fp8 and half and not old_admit):need(observed[0]==observed[1]and calls[0]==calls[1],"all unaffected helper behavior")
            domains.append(dict(group=group,rankn=high,dtype=dt.name,**flags,float8_output=fflag,before_admitted=observed[0]is not None,after_admitted=observed[1]is not None))

        def negative(label,mutate,*,shape=(1,1,1,2,3),dtype="float8_e4m3fn",expected="ProtocolError"):
            n=FakeNative(after);s=FakeSession(n);t=synthetic(after,n,s,shape=shape,dtype=dtype);mutate(n,s,t)
            error=caught(lambda:after._physical_backward_metadata(t,half_only=True,complex_output=True,f64_output=True,float8_output=True))
            need(error.get("type")==expected if expected else error=={"returned":None},label)
            negatives.append(dict(group=group,label=label,result=error))
        def typed_mut(n,s,t,field,value,ordinal=None):
            key=(96,t.handle,6);row=n.rows[key];words=list(struct.unpack("<5Q",row[1]));words[field]=value
            replacement=(row[0],struct.pack("<5Q",*words))
            if ordinal is None:n.rows[key]=replacement
            else:n.overrides[(key,ordinal)]=replacement
        for field,value,label in ((0,3,"unknown_dtype"),(1,2,"wrong_width"),(2,0,"zero_incarnation"),(3,3,"invalid_leaf"),(4,2,"invalid_view"),(3,2,"float8_invalid_nograd_view_leaf")):
            negative(label,lambda n,s,t,f=field,v=value:typed_mut(n,s,t,f,v))
        negative("typed_wrong_value",lambda n,s,t:n.rows.__setitem__((96,t.handle,6),(15,n.rows[(96,t.handle,6)][1])))
        negative("typed_short_payload",lambda n,s,t:n.rows.__setitem__((96,t.handle,6),(14,b"\0"*39)))
        negative("foreign_owner_rejected",lambda n,s,t:s.handles.clear())
        for phase in("initial_typed","rank_descriptor","rank_typed"):
            def fault(n,s,t,phase=phase):
                key=(147,1,2,t.handle)if phase=="rank_descriptor"else(96,t.handle,6)
                n.overrides[(key,2)if phase=="rank_typed"else key]=after.NativeError(2)
            negative("native_refusal_"+phase,fault,expected=None)
        def descriptor_mut(n,s,t,field,value):
            key=(147,1,2,t.handle);row=n.rows[key];words=list(struct.unpack("<%dQ"%(len(row[1])//8),row[1]));words[field]=value
            n.rows[key]=(row[0],struct.pack("<%dQ"%len(words),*words))
        for field,value,label in((0,2,"version"),(2,65,"rank"),(3,7,"count"),(4,7,"offset"),(5,5,"storage_span"),(6,0,"storage_identity"),(7,0,"version_identity"),(9,2,"requires"),(10,2,"view"),(14,262145,"extent"),(19,1<<63,"stride")):
            negative("rank_"+label,lambda n,s,t,f=field,v=value:descriptor_mut(n,s,t,f,v))
        negative("rank_wrong_handle",lambda n,s,t:n.rows.__setitem__((147,1,2,t.handle),(999,n.rows[(147,1,2,t.handle)][1])))
        negative("rank_short_payload",lambda n,s,t:n.rows.__setitem__((147,1,2,t.handle),(t.handle,b"\0"*111)))
        negative("rank_payload_alignment",lambda n,s,t:n.rows.__setitem__((147,1,2,t.handle),(t.handle,b"\0"*113)))
        for field,value,label in((0,15,"dtype"),(1,2,"width"),(2,0,"incarnation"),(3,2,"leaf"),(4,1,"view")):
            negative("second_typed_"+label,lambda n,s,t,f=field,v=value:typed_mut(n,s,t,f,v,2))
        def legacy_mut(n,s,t,field,value):
            key=(13,t.handle);row=n.rows[key];words=list(struct.unpack("<16Q",row[1]));words[field]=value
            n.rows[key]=(row[0],struct.pack("<16Q",*words))
        negative("legacy_rank_decline",lambda n,s,t:legacy_mut(n,s,t,0,5),shape=(2,3),expected=None)
        negative("legacy_requires",lambda n,s,t:legacy_mut(n,s,t,2,2),shape=(2,3))
        negative("legacy_count",lambda n,s,t:legacy_mut(n,s,t,1,7),shape=(2,3))
        negative("legacy_offset_alignment",lambda n,s,t:legacy_mut(n,s,t,14,1),shape=(2,3),dtype="float64")
        negative("legacy_native_refusal",lambda n,s,t:n.overrides.__setitem__((13,t.handle),after.NativeError(2)),shape=(2,3),expected=None)
        for status,seed_present in((2,False),(5,True),(7,True),(12,True),(64214,True),(64215,True),(64216,True),(64217,True)):
            errors=[]
            for m in(before,after):
                n,s,output,seed=fixture_pair(m,fixtures[0],status=status)
                errors.append(caught(lambda:m.Tensor.backward(output,seed if seed_present else None,retain_graph=True)))
            need({k:v for k,v in errors[0].items()if k!="qualified_type"}=={k:v for k,v in errors[1].items()if k!="qualified_type"},"unchanged backward fallback status")
            fallbacks.append(dict(group=group,status=status,seed_present=seed_present,before=errors[0],after=errors[1]))
        for dtype in("float8_e4m3fn","float8_e4m3fnuz","float8_e5m2","float8_e5m2fnuz"):
            n=FakeNative(after);s=FakeSession(n);output=synthetic(after,n,s,dtype=dtype)
            seed=synthetic(after,n,s,handle=101,dtype="complex64",shape=(7,),requires=False,leaf=True)
            error=caught(lambda:after.Tensor.backward(output,seed,retain_graph=True))
            need(error["type"]=="RuntimeError"and error["message"]==fixtures[0]["expected_error"]["message"],"shape error precedes complexity")
            fallbacks.append(dict(group=group,dtype=dtype,shape_before_complexity=True,error=error))
            n=FakeNative(after);s=FakeSession(n);output=synthetic(after,n,s,dtype=dtype)
            seed=synthetic(after,n,s,handle=101,dtype="complex64",requires=False,leaf=True)
            error=caught(lambda:after.Tensor.backward(output,seed,retain_graph=True))
            expected=fixtures[1]["expected_error"]["message"].replace("torch.float8_e4m3fn.","torch."+dtype+".")
            need(error["type"]=="RuntimeError"and error["message"]==expected,"true float8 name retained")
            fallbacks.append(dict(group=group,dtype=dtype,complexity_dtype_name=True,error=error))
    return dict(schema="r47.combined47.float8-seed-diagnostic-client-controls.v2",status="PASS_CLIENT_DIAGNOSTIC_CONTROLS_ONLY",
        original_four_recorded_input_controls=rows,complete_recorded_four_fixtures=fixtures,
        all_dtype_flag_domain_controls=domains,negative_controls=negatives,fallback_and_precedence_controls=fallbacks,
        all196_original_ids=pop["case_ids"],unchanged_original192_ids=[x for x in pop["case_ids"]if x not in(2926,2927,2928,2929)],
        all257_original_ids=pop257[0]["case_ids"],recorded_batch6_frames_fully_read=24441,
        native_execution=False,Torch_execution=False,compiler_execution=False,numerical_execution=False,
        fixtures_are_recorded_or_explicit_synthetic_client_inputs=True,seed_mode2_recorded_dtype_payloads_used_as_control_inputs_only=True,mode0_literal_seed_view0_is_explicit_control_derivation=True,
        new_original196_result=None,new_original257_result=None,new_Owner_result=None,full_SOURCE_admission=None)
