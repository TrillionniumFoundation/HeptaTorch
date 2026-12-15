#!/usr/bin/env python3
"""Complete136 actual leaf-backward gates over retained original transport and Owner audits."""
import copy,itertools,sys,types
from pathlib import Path
import support,model
need=support.need
ROLES=("base","view","seed","grad0","grad1")
OLD_SUPPORT_SHA="5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
_framework=None
def framework(original_package):
    global _framework
    if _framework is not None:return _framework
    original_package=Path(original_package).resolve(strict=True)
    need(support.identity(original_package/"support.py")["sha256"]==OLD_SUPPORT_SHA,"whole frozen1988 gate support")
    old=support.load(original_package/"support.py","typed220_original_support")
    saved=sys.modules.pop("cases",None);path=sys.path.copy()
    try:f=old.framework()
    finally:
        sys.path[:]=path
        if saved is not None:sys.modules["cases"]=saved
    sys.path.insert(0,str(support.HERE))
    observer=support.load(support.HERE/"observer220.py","typed220_complete_owner")
    import retained_adview_gate
    replay=old.load(original_package/"original/replay.py","typed220_original_pure_replay")
    _framework=types.SimpleNamespace(old=old,wire=f.wire,native=f.native,setup=f.gate,observe=observer,retained=retained_adview_gate,replay=replay)
    return _framework
def all_owned(f,memory,handles,state):
    owned={};physical={}
    need(state["base_alive"]==(state["base_public"]or"view"in handles),"exact retained real leaf lifetime")
    if state["base_alive"]:
        owned["base"]=state["base"];physical["base"]=memory.base(state["base"],public=state["base_public"])
        incoming=int("view"in handles)
        base=physical["base"]
        need(base["graph_incoming"]==base["viewinfo_incoming"]==incoming and base["total_incoming"]==2*incoming,"full graph-edge plus ViewInfo ownership")
    for role in ROLES[1:]:
        if role not in handles:continue
        h=handles[role];owned[role]=h
        if role=="view":physical[role]=memory.view(h,base_public=state["base_public"])
        elif role=="seed":physical[role]=memory.tensor(h)
        else:physical[role]=memory.gradient(h,public=True)
    bound=physical.get("base",{}).get("gradient_node",0)
    if bound:
        node=memory.node(bound);token=node[24]
        same=[name for name,p in physical.items()if p["node"]==bound]
        if same:need(len(same)==1 and same[0].startswith("grad"),"binding names the exact public gradient")
        else:
            owned["pending"]=token;physical["pending"]=memory.gradient(token,public=False)
    for role,p in physical.items():
        if role.startswith("grad")or role=="pending":need(p["gradient_references"]==int(p["node"]==bound),"all and only the real binding retains")
    need(len(set(owned.values()))==len(owned),"distinct actual Tensor roles")
    return owned,physical
def capture(memory,handle,role,state):
    if role=="base":p=memory.base(handle,public=state["base_public"])
    elif role=="view":p=memory.view(handle,base_public=state["base_public"])
    elif role=="seed":p=memory.tensor(handle)
    else:p=memory.gradient(handle,public=True)
    node=memory.node(p["node"])
    value=dict(shape=p["shape"],strides=p["strides"],numel=p["numel"],storage_offset=2*p["offset"],
        storage_bytes=p["storage_bytes"],version=p["version"],requires_grad=int(node[4]),is_leaf=node[5]==0,
        grad_fn="AsStridedBackward0"if role=="view"else None,physical_hex=p["physical_hex"],logical_hex=p["logical_hex"],
        contiguous=model.contiguous(p["shape"],p["strides"]),channels_last=False,dtype=model.NAMES[p["dtype"]],
        element_width=2,is_view=bool(node[51]),base_is_none=node[83]==0)
    need(set(value)==model.FIELDS,"all17 actual physical fields")
    return value,p
def state_capture(f,run,handles,state,label):
    owner=run.owner(label,True);m=f.observe.Memory(owner["bytes"]);owned,physical=all_owned(f,m,handles,state)
    audit=f.retained.audit_memory(m,owned,physical)
    witnesses=f.retained.full_witnesses(m,owned)
    return owner,m,owned,physical,witnesses,audit
def visible(handles,state):
    return {name:(state["base"]if name=="base"else handles[name])for name in ROLES if(name=="base"and state["base_public"])or(name!="base"and name in handles)}
def observe(f,run,handles,state,reference,label,*,query=True,weak=True):
    public=visible(handles,state);need(set(public)==set(reference["images"]),"exact actual public role census")
    commands=[]
    for role,h in public.items():
        op,a,b=(220,4,5)if role.startswith("grad")else(165,2,3)if role in("base","view")else(147,2,3)
        commands.extend(((op,1,a,h,0,0,0,0),(op,1,b,h,0,0,0,0)))
    results=run.call(commands,label=label+"-public-read",readonly=True)if commands and query else[]
    owner,m,owned,physical,witness,audit=state_capture(f,run,handles,state,label+"-full-owner")
    images={}
    for index,(role,h)in enumerate(public.items()):
        value,p=capture(m,h,role,state);images[role]=value
        if query:
            q,read=results[2*index:2*index+2];words=f.native.words(q["payload"]);rank=p["rank"]
            opcode=220 if role.startswith("grad")else 165 if role in("base","view")else 147
            val=1 if role.startswith("grad")else h
            need(q["opcode"]==read["opcode"]==opcode and q["value"]==read["value"]==val,"exact public query/read identity")
            need(len(words)==14+2*rank and words[:6]==(1,p["dtype"],rank,p["numel"],p["offset"],p["storage_bytes"]//2),"complete public shape and Storage extent")
            need(words[8:12]==(value["version"],value["requires_grad"],int(value["is_view"]),int(not value["base_is_none"])),"all public Version/AD flags")
            need(list(words[14:14+rank])==p["shape"]and list(words[14+rank:])==p["strides"],"every rankN public geometry word")
            f.retained.compare_identity(words,p,(label,role))
            need(read["payload"].hex()==p["logical_hex"],"full raw16 public data equals physical Owner")
    model.compare_images(images,reference["images"],label)
    relation={a+"--"+b:dict(same_tensor=public[a]==public[b],same_storage=physical[a]["storage"]==physical[b]["storage"],
        left_version=physical[a]["version"],right_version=physical[b]["version"])for a,b in itertools.combinations(public,2)}
    need(relation==reference["relations"],"all actual Tensor/Storage/Version relationships")
    if "leaf_grad_role"in reference:
        role=reference["leaf_grad_role"];bound=physical.get("base",{}).get("gradient_node",0)
        need(bound==(physical[role]["node"]if role is not None else 0),"actual leaf.grad identity equals actual Torch binding")
    live={name:(state["base_alive"]if name=="base"else name in handles)for name in reference["weak_liveness"]}
    if weak:need(live==reference["weak_liveness"],"every real private/public object lifetime equals actual Torch weak liveness")
    run.structural.append(dict(label=label,images=images,relations=relation,physical=physical,witnesses=witness,audit=audit,
        native_liveness=live,owner_sha256=support.sha(owner["bytes"]),owner_length=owner["length"]))
    run.counts["snapshots"]+=len(images)
    return owner,m,owned,physical,witness,audit
def check_ack(result):
    need(len(result)==1 and result[0]["value"]==1 and not result[0]["payload"],"one exact backward/clear/drop acknowledgement")
def backward(f,run,handles,state,stage,label,*,private=False):
    before,m,owned,physical,witness,audit=state_capture(f,run,handles,state,label+"-before")
    request=(220,1,1,handles["view"],handles["seed"],1,0,0)
    late=(220,1,99,handles["view"],0,0,0,0)
    run.call((request,late),label=label+"-late-rollback",error=7)
    need(run.owner(label+"-late-complete-owner",True)==before,"late failure retains complete original Owner and identity")
    run.counts["late_rollbacks"]+=1
    check_ack(run.call((request,),label=label))
    after,m2,owned2,p2,w2,audit2=state_capture(f,run,handles,state,label+"-committed")
    bound_before=physical["base"]["gradient_node"]
    target=stage["leaf_grad_role"]
    expected=copy.deepcopy(witness)
    if bound_before==0:
        g=p2["pending"];need(g["version"]==1 and g["gradient_references"]==1 and g["public_count"]==0,"new actual private grad with committed write Version1")
        expected["base"]["descriptor"][45]=1;expected["base"]["descriptor"][48]=g["node"];expected["base"]["descriptor"][49]=g["incarnation"]
        need({n:w2[n]for n in witness}==expected,"first binding changes exactly three leaf words, every old input-owned byte is preserved")
        need(all(g["storage"]!=p["storage"]and g["version_handle"]!=p["version_handle"]for p in physical.values()),"new real gradient independently owns Storage and Version")
        need(not private,"first publication requires the live public leaf")
        result=run.call(((220,1,2,state["base"],0,0,0,0),),label=label+"-publish-real-grad")
        h=result[0]["value"];need(h and not result[0]["payload"]and h not in owned.values(),"one distinct real public grad handle")
        handles[target]=h
        published,mp,ownedp,pp,wp,ap=state_capture(f,run,handles,state,label+"-published")
        need(all(wp[n]==w2[n]for n in w2 if n!="pending"),"gradient publication does not alter any existing unrelated owned byte")
        prior=copy.deepcopy(w2["pending"])
        prior["descriptor"][24]=h;prior["descriptor"][25]=1
        prior["public"][0]=h>>32
        need(wp[target]==prior,"only gradient public generation and public descriptor fields change on publish")
        need((pp[target]["node"],pp[target]["incarnation"],pp[target]["storage"],pp[target]["version_handle"])==
             (g["node"],g["incarnation"],g["storage"],g["version_handle"]),"publication preserves actual underlying gradient identity")
        if h!=g["token"]:need(f.retained.raw_slot(mp,1,g["token"])[0]!=g["token"]>>32 or f.retained.raw_slot(mp,1,g["token"])[1]==0,"old private Tensor generation invalidated")
        run.counts["gradients_created"]+=1
    else:
        need(target in handles and physical[target]["node"]==bound_before,"repeat backward targets existing real bound gradient")
        expected[target]["data_hex"]=stage["images"][target]["physical_hex"]
        expected[target]["version_row"][2]+=1
        need(w2==expected,"accumulation changes only all expected gradient raw16 bytes and its single Version word")
        if not private:
            result=run.call(((220,1,2,state["base"],0,0,0,0),),label=label+"-same-real-grad",readonly=True)
            need(result[0]["value"]==handles[target]and not result[0]["payload"],"actual repeated leaf.grad retains its public Tensor identity")
    run.counts["backwards"]+=1;run.counts["private_leaf_backwards"]+=int(private)
    observe(f,run,handles,state,stage,label+"-reference")
def clear_grad(f,run,handles,state,stage):
    before,m,owned,p,w,a=state_capture(f,run,handles,state,"clear-before")
    old=[n for n,x in p.items()if x["node"]==p["base"]["gradient_node"]];need(len(old)==1 and old[0].startswith("grad"),"clear exact currently bound public gradient")
    check_ack(run.call(((220,1,3,state["base"],0,0,0,0),),label="clear-real-leaf-grad"))
    after,m2,o2,p2,w2,a2=state_capture(f,run,handles,state,"clear-after")
    expected=copy.deepcopy(w)
    for i in(45,48,49):expected["base"]["descriptor"][i]=0
    for i in(26,50):expected[old[0]]["descriptor"][i]-=1
    need(w2==expected,"clear removes exactly leaf binding and its gradient retain; public grad data/Version stays live")
    result=run.call(((220,1,2,state["base"],0,0,0,0),),label="actual-grad-is-None",readonly=True)
    need(result[0]["value"]==0 and not result[0]["payload"],"actual cleared leaf.grad is absent")
    run.counts["clears"]+=1;observe(f,run,handles,state,stage,"cleared-reference")
def release(f,run,handles,state,role):
    before,m,owned,p,w,a=state_capture(f,run,handles,state,"release-"+role+"-before")
    h=state["base"]if role=="base"else handles[role]
    op,action=(165,4)if role in("base","view")else(220,6)if role.startswith("grad")else(147,5)
    check_ack(run.call(((op,1,action,h,0,0,0,0),),label="release-"+role))
    retired=[]
    if role=="base":
        state["base_public"]=False
        if "view"not in handles:state["base_alive"]=False;retired.append("base")
    else:
        del handles[role];retired.append(role)
        if role=="view"and not state["base_public"]:state["base_alive"]=False;retired.append("base")
    after,m2,o2,p2,w2,a2=state_capture(f,run,handles,state,"release-"+role+"-after")
    for name,actual in w2.items():
        expected=copy.deepcopy(w[name])
        expected["data_row"][5]-=sum(p[r]["storage"]==p[name]["storage"]for r in retired)
        expected["version_row"][3]-=sum(p[r]["version_handle"]==p[name]["version_handle"]for r in retired)
        if name=="base"and role=="base":expected["descriptor"][25]=0
        if name=="base"and role=="view":
            expected["descriptor"][11]-=1;expected["descriptor"][75]-=1;expected["descriptor"][26]-=2
        if name.startswith("grad")and"base"in retired and p["base"]["gradient_node"]==p[name]["node"]:
            expected["descriptor"][26]-=1;expected["descriptor"][50]-=1
        need(actual==expected,("release",role,name,"every complete surviving owned byte changes only exact released references"))
    retired_rows={};shared=[]
    for name in retired:
        node=m2.node(p[name]["node"]);hold=p[name]["geometry_hold"];geometry_storage=w[name]["geometry_hold"][2]
        need(f.retained.raw_slot(m2,1,owned[name])[1]==0 and node[25]==node[30]==node[38]==0,"retired actual Tensor slot and descriptor")
        need(f.retained.raw_slot(m2,6,hold)[1]==0 and f.retained.raw_slot(m2,2,geometry_storage)[1]==0,"reclaimed private geometry hold and bytes")
        if name=="view":need(node[80:84]==(0,0,0,0),"all ViewInfo words cleared")
        if name=="base":need(all(node[i]==0 for i in(11,26,45,48,49,75)),"retired leaf has no graph or gradient reference")
        if name.startswith("grad"):need(node[26]==node[50]==0,"released gradient has no private retain")
        retired_rows[name]=dict(descriptor=list(node),tensor_slot=list(f.retained.raw_slot(m2,1,owned[name])),
            geometry_hold_slot=list(f.retained.raw_slot(m2,6,hold)),geometry_storage_slot=list(f.retained.raw_slot(m2,2,geometry_storage)))
        for kind,key,field,rowkey in((2,"storage",5,"data_row"),(3,"version_handle",3,"version_row")):
            token=p[name][key]
            if any(x["kind"]==kind and x["token"]==token for x in shared):continue
            count=sum(p[r][key]==token for r in retired);old=w[name][rowkey];now=f.retained.raw_slot(m2,kind,token)
            need(old[field]>=count>0,"exact nonnegative shared ownership release")
            if old[field]==count:need(now[1]==0,"last shared Storage/Version reclaimed")
            else:
                expected=old.copy();expected[field]-=count;need(list(now)==expected,"all surviving shared row words preserved")
            shared.append(dict(kind=kind,token=token,released=count,row=list(now)))
    run.structural.append(dict(label="physical-release-"+role,retired=retired_rows,shared_rows=shared,survivor_witnesses=w2,audit=a2))
    run.counts["tensors_retired"]+=len(retired)
def project_refusal(record):
    images={n:v for n,v in record["images"].items()if n in("base","view","seed")}
    relations={k:v for k,v in record["relations"].items()if all(x in images for x in k.split("--"))}
    weak={n:v for n,v in record["weak_liveness"].items()if n in("base","view","seed")}
    return dict(images=images,relations=relations,weak_liveness=weak)
def execute_case(f,run,row):
    spec=row["spec"];supported=spec["implementation_domain"]=="supported"
    model.validate_record(row,spec)
    run.counts=dict(snapshots=0,backwards=0,late_rollbacks=0,private_leaf_backwards=0,gradients_created=0,clears=0,domain_refusals=0,format_refusals=0,tensors_retired=0)
    run.view_counts={};run.vjp_counts={}
    h,state=f.setup.begin_case(run,dict(spec=spec,original=dict(spec=spec,before=row["stages"][0]["images"])))
    handles={"view":h["input"],"seed":h["seed"]}
    stale=spec["refusal"]=="stale_view_version"
    if stale:
        check_ack(run.call(((163,1,1,state["base"],0x3c00 if spec["base"]["dtype"]==5 else 0x3f80,1,0,0),),label="actual-shared-Version-bump"))
        pre,m,o,p,w,a=state_capture(f,run,handles,state,"actual-stale-shared-Version")
        need(p["base"]["version"]==p["view"]["version"]==1 and p["view"]["attr_version"]==0,"real shared Version changed while saved edge attr-Version remains stale")
    observe(f,run,handles,state,row["stages"][0],"before-backward",query=not stale)
    for label,cmd in(
        ("retained-graph-false-refusal",(220,1,1,handles["view"],handles["seed"],0,0,0)),
        ("reserved-word-refusal",(220,1,1,handles["view"],handles["seed"],1,1,0)),
        ("unknown-action-refusal",(220,1,99,handles["view"],0,0,0,0))):
        run.call((cmd,),label=label,error=7);run.counts["format_refusals"]+=1
    if supported:
        for stage in row["stages"][1:]:
            if stage["label"]=="private-leaf-backward":continue
            if stage["label"]=="cleared":clear_grad(f,run,handles,state,stage)
            else:backward(f,run,handles,state,stage,stage["label"])
    else:
        root=state["base"]if spec["refusal"]=="root_leaf"else handles["view"]
        error=7 if spec["refusal"]in("infinite_seed","nan_seed","stale_view_version")else 2
        run.call(((220,1,1,root,handles["seed"],1,0,0),),label="declared-native-domain-refusal",error=error)
        result=run.call(((220,1,2,state["base"],0,0,0,0),),label="refusal-does-not-bind-grad",readonly=True)
        need(result[0]["value"]==0 and not result[0]["payload"],"rejected backward never binds leaf.grad")
        observe(f,run,handles,state,project_refusal(row["stages"][1]),"unchanged-after-refusal",query=not stale)
        run.counts["domain_refusals"]+=1
        run.structural.append(dict(label="independent-Torch-native-domain",Torch_status=row["status"],Torch_error=row.get("torch_error"),native_status=error,native_refusal_is_not_Torch_refusal=True))
    private=[s for s in row["stages"]if s["label"]=="private-leaf-backward"]
    for event in row["release"]:
        role=event["released"]
        if role.startswith("grad")and not supported:continue
        release(f,run,handles,state,role)
        if role=="base"and supported and spec["private_leaf_backward"]:
            need(len(private)==1,"exact retained private-leaf backward reference")
            backward(f,run,handles,state,private[0],"private-leaf-backward",private=True)
        observe(f,run,handles,state,event if supported else project_refusal(event),"after-release-"+role,query=not stale)
    need(not handles and not state["base_alive"]and not state["base_public"],"all actual public and private objects released")
    final,m,o,p,w,a=state_capture(f,run,handles,state,"final-complete-reclamation")
    need(not o and not p and not w,"all8 live role tables/geometry/arena audited after full reclamation")
    back=3+int(spec["clear_grad"])+int(spec["private_leaf_backward"])if supported else 0
    gradients=1+int(spec["clear_grad"])if supported else 0
    need(run.counts["backwards"]==run.counts["late_rollbacks"]==back and run.counts["gradients_created"]==gradients and run.counts["clears"]==int(supported and spec["clear_grad"]),"complete declared backward/late rollback/clear denominator")
    need(run.counts["domain_refusals"]==int(not supported)and run.counts["format_refusals"]==3 and run.counts["tensors_retired"]==3+gradients,"complete refusal and all allocated Tensor releases")
    return dict(index=spec["index"],name=spec["name"],implementation_domain=spec["implementation_domain"],
        actual_counts=run.counts,frames=len(run.frames),owners=len(run.owners),ordered_events=len(run.events),
        final_audit=a,automatic_backward_executed=supported,real_leaf_grad_binding=supported,
        retained_graph_only=True,native_allocator_faults_executed=False,full_pytorch_rewrite_complete=False)
