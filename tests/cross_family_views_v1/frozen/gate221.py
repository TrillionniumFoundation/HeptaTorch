#!/usr/bin/env python3
"""Full148 physical parent-edge, gradient, transaction and lifecycle qualification."""
import copy,itertools,math,sys,types
from pathlib import Path
import support,model,cases
need=support.need
OLD_SUPPORT_SHA="5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
_framework=None
def framework(original_package):
    global _framework
    if _framework is not None:return _framework
    original_package=Path(original_package).resolve(strict=True)
    need(support.identity(original_package/"support.py")["sha256"]==OLD_SUPPORT_SHA,"whole immutable1988 transport and Owner package")
    old=support.load(original_package/"support.py","typed221_original_support")
    saved=sys.modules.pop("cases",None);path=sys.path.copy()
    try:f=old.framework()
    finally:
        sys.path[:]=path
        if saved is not None:sys.modules["cases"]=saved
    sys.path.insert(0,str(support.HERE))
    observer=support.load(support.HERE/"observer221.py","typed221_complete_owner")
    import retained_adview_gate,arena
    replay=old.load(original_package/"original/replay.py","typed221_original_pure_replay")
    _framework=types.SimpleNamespace(old=old,wire=f.wire,native=f.native,observe=observer,retained=retained_adview_gate,arena=arena,replay=replay)
    return _framework
def constructor(g):
    return dict(dtype=g["dtype"],shape=g["shape"],strides=g["strides"],offset=g["storage_offset_elements"],storage_elements=g["storage_elements"],physical_hex=g["physical_hex"])
def view_constructor(spec,g):
    return dict(dtype=spec["base"]["dtype"],shape=g["shape"],strides=g["strides"],offset=g["storage_offset_elements"],storage_elements=spec["base"]["storage_elements"])
def check_ack(result):need(len(result)==1 and result[0]["value"]==1 and not result[0]["payload"],"one exact backward/clear/drop acknowledgement")
def all_owned(f,m,public,state):
    last=max((int(n[1:])for n in public if n.startswith("v")),default=-1)
    alive=last>=0 or"base"in public;state["base_alive"]=alive;state["base_public"]="base"in public
    owned={};physical={}
    if alive:
        owned["base"]=state["base"];physical["base"]=m.base(state["base"],public=state["base_public"])
        b=physical["base"]
        need(b["graph_incoming"]==int(last>=0)and b["viewinfo_incoming"]==last+1 and b["total_incoming"]==int(last>=0)+last+1,"exact immediate base edges plus all ViewInfo retains")
        need(b["offset"]==0 and b["storage_bytes"]==2*b["numel"]and model.contiguous(b["shape"],b["strides"]),"complete bounded leaf geometry")
    for i in range(last+1):
        name="v"+str(i);token=state["views"][i];owned[name]=token
        v=m.view(token,public=name in public,base_public=state["base_public"]);physical[name]=v
        parent=physical["base"if i==0 else"v"+str(i-1)]
        need(v["depth"]==i+1 and v["graph_parent"]==parent["node"]and v["chain_words"][5]==parent["incarnation"],"each real immediate parent edge/depth/incarnation")
        need(v["graph_incoming"]==0 and v["total_incoming"]==int(i<last),"exact immediate child retain; word88 counts leaf-only edges")
        delta=v["offset"]-parent["offset"]
        need(model.contiguous(v["shape"],v["strides"])and all(0<x<(1<<63)for x in v["strides"])and 0<=delta<=parent["numel"]-v["numel"],"every nested visible contiguous interval")
        need(v["chain_words"][7]==physical["base"]["node"],"one exact underlying leaf")
    for name,token in public.items():
        if name=="base"or name.startswith("v"):continue
        owned[name]=token;physical[name]=m.gradient(token,public=True)if name.startswith("grad")else m.tensor(token)
    bound=physical.get("base",{}).get("gradient_node",0)
    if bound:
        same=[n for n,p in physical.items()if p["node"]==bound]
        if same:need(len(same)==1 and same[0].startswith("grad"),"exact public bound gradient")
        else:
            node=m.node(bound);owned["pending"]=node[24];physical["pending"]=m.gradient(node[24],public=False)
    for n,p in physical.items():
        if n.startswith("grad")or n=="pending":need(p["gradient_references"]==int(p["node"]==bound),"all and only real leaf gradient binding retains")
    need(len(set(owned.values()))==len(owned),"distinct actual owned Tensor roles")
    return owned,physical

def audit_memory(f,m,owned,physical):
    identity=f.arena.inspect(m,reclaimed=not owned);tables=f.arena.live_tables(m)
    arenas={x["storage_token"]for x in identity["descriptor_pages"]};arena_holds={x["hold_token"]for x in identity["descriptor_pages"]}
    data={x["storage"]for x in physical.values()};versions={x["version_handle"]for x in physical.values()}
    geometry={x["geometry_hold"]for x in physical.values()};geomstor={m.row(6,h)[2]for h in geometry}
    graph={x["chain_hold"]for x in physical.values()if"chain_hold"in x};graphstor={m.row(6,h)[2]for h in graph}
    groups=(data,geomstor,graphstor,arenas)
    need(all(not(a&b)for a,b in itertools.combinations(groups,2)),"data, geometry, graph metadata and arenas are disjoint")
    need(len(physical)==len(owned)==len(geometry)and len({x["node"]for x in physical.values()})==len(owned),"one complete live rankN Tensor/geometry per owned descriptor")
    expected={"1":set(owned.values()),"2":set().union(*groups),"3":versions,"4":set(),"5":set(),"6":geometry|graph|arena_holds,"7":set(),"8":set()}
    for kind,tokens in expected.items():need(set(tables[kind])==tokens,("complete eight-table ownership census",kind))
    need(m.geometry_holds()=={x["geometry_hold"]:x["node"]for x in physical.values()},"all and only actual private geometry holds")
    for n,p in physical.items():
        ds=sum(x["storage"]==p["storage"]for x in physical.values());vs=sum(x["version_handle"]==p["version_handle"]for x in physical.values())
        sr,_=m.storage(p["storage"]);vr=m.row(3,p["version_handle"])
        need(sr[5:8]==(ds,1,0)and vr[3]==vs,(n,"all exact data Storage and shared Version retains"))
    return dict(descriptor_arena=identity,complete_live_tables={k:{str(t):list(v)for t,v in x.items()}for k,x in tables.items()})
def witnesses(f,m,owned,physical):
    result=f.retained.full_witnesses(m,owned)
    for n,p in physical.items():
        if"chain_hold"not in p:continue
        hold=m.row(6,p["chain_hold"]);row,raw=m.storage(hold[2])
        result[n].update(chain_hold=list(hold),chain_storage=list(row),chain_hex=raw.hex())
    return result
def state_capture(f,run,public,state,label):
    owner=run.owner(label,True);m=f.observe.Memory(owner["bytes"]);o,p=all_owned(f,m,public,state)
    return owner,m,o,p,witnesses(f,m,o,p),audit_memory(f,m,o,p)
def capture(m,handle,role,state):
    if role=="base":p=m.base(handle,public=state["base_public"])
    elif role.startswith("v"):p=m.view(handle,public=True,base_public=state["base_public"])
    elif role.startswith("grad"):p=m.gradient(handle,public=True)
    else:p=m.tensor(handle)
    n=m.node(p["node"])
    value=dict(shape=p["shape"],strides=p["strides"],numel=p["numel"],storage_offset=2*p["offset"],storage_bytes=p["storage_bytes"],version=p["version"],
        requires_grad=int(n[4]),is_leaf=n[5]==0,grad_fn="AsStridedBackward0"if role.startswith("v")else None,physical_hex=p["physical_hex"],logical_hex=p["logical_hex"],
        contiguous=model.contiguous(p["shape"],p["strides"]),channels_last=False,dtype=model.NAMES[p["dtype"]],element_width=2,is_view=bool(n[51]),base_is_none=n[83]==0)
    need(set(value)==model.FIELDS,"complete physical public17");return value,p
def project(event):
    event=copy.deepcopy(event);names={n for n in event["images"]if not n.startswith("grad")}
    event["images"]={n:x for n,x in event["images"].items()if n in names}
    event["relations"]={n:x for n,x in event["relations"].items()if all(v in names for v in n.split("--"))}
    event["weak_liveness"]={n:x for n,x in event["weak_liveness"].items()if not n.startswith("grad")};event["leaf_grad_role"]=None
    return event
def observe(f,run,public,state,event,label):
    need(set(public)==set(event["images"]),"exact complete public role census")
    commands=[]
    for n,h in public.items():
        op,a,b=(221,4,5)if n.startswith("grad")else(221,8,9)if n=="base"or n.startswith("v")else(147,2,3)
        commands.extend(((op,1,a,h,0,0,0,0),(op,1,b,h,0,0,0,0)))
    results=run.call(commands,label=label+"-public-read",readonly=True)if commands else[]
    owner,m,o,p,w,audit=state_capture(f,run,public,state,label+"-full-owner");images={}
    for i,(role,h)in enumerate(public.items()):
        value,seen=capture(m,h,role,state);images[role]=value;q,read=results[2*i:2*i+2];words=f.native.words(q["payload"]);rank=seen["rank"]
        op=221 if role.startswith("grad")or role=="base"or role.startswith("v")else 147;val=1 if op==221 else h
        need(q["opcode"]==read["opcode"]==op and q["value"]==read["value"]==val,"complete public response identity")
        need(len(words)==14+2*rank and words[:6]==(1,seen["dtype"],rank,seen["numel"],seen["offset"],seen["storage_bytes"]//2),"complete public rank/extent")
        need(words[8:12]==(value["version"],value["requires_grad"],int(value["is_view"]),int(not value["base_is_none"]))and list(words[14:14+rank])==seen["shape"]and list(words[14+rank:])==seen["strides"],"every public Version/AD flag and full geometry")
        f.retained.compare_identity(words,seen,(label,role));need(read["payload"].hex()==seen["logical_hex"],"complete public raw16 equals physical Owner")
    model.compare_images(images,event["images"],label)
    relations={a+"--"+b:dict(same_tensor=public[a]==public[b],same_storage=p[a]["storage"]==p[b]["storage"],left_version=p[a]["version"],right_version=p[b]["version"])for a,b in itertools.combinations(public,2)}
    need(relations==event["relations"],"all actual public Tensor/Storage/Version relationships")
    bound=p.get("base",{}).get("gradient_node",0);target=event["leaf_grad_role"]
    need(bound==(p[target]["node"]if target is not None else 0),"actual leaf.grad identity equals actual Torch")
    live={n:(state["base_alive"]if n=="base"else n in public)for n in event["weak_liveness"]}
    need(live==event["weak_liveness"],"actual public wrapper and private leaf lifetimes")
    if state["supported"]:need(event["graph_chains"]=={n:["AsStridedBackward0"]*p[n]["depth"]+["AccumulateGrad"]for n in public if n.startswith("v")},"complete actual Torch and native function-parent path depths")
    private=[n for n in o if n.startswith("v")and n not in public]
    run.structural.append(dict(label=label,images=images,relations=relations,physical=p,witnesses=w,audit=audit,native_public_liveness=live,
        native_private_intermediate_roles=private,Python_wrapper_lifetime_is_distinct_from_native_graph_Tensor=True,owner_sha256=support.sha(owner["bytes"]),owner_length=owner["length"]))
    run.counts["snapshots"]+=len(images)
    return owner,m,o,p,w,audit

def backward(f,run,handles,state,stage,label,*,private=False):
    before,m,owned,physical,witness,audit=state_capture(f,run,handles,state,label+"-before")
    request=(221,1,1,handles[state["root"]],handles["seed"],1,0,0)
    late=(221,1,99,handles[state["root"]],0,0,0,0)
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
        result=run.call(((221,1,2,state["base"],0,0,0,0),),label=label+"-publish-real-grad")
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
            result=run.call(((221,1,2,state["base"],0,0,0,0),),label=label+"-same-real-grad",readonly=True)
            need(result[0]["value"]==handles[target]and not result[0]["payload"],"actual repeated leaf.grad retains its public Tensor identity")
    run.counts["backwards"]+=1;run.counts["private_leaf_backwards"]+=int(private);run.counts["private_chain_backwards"]+=int(label=="private-chain-backward")

def clear_grad(f,run,handles,state,stage):
    before,m,owned,p,w,a=state_capture(f,run,handles,state,"clear-before")
    old=[n for n,x in p.items()if x["node"]==p["base"]["gradient_node"]];need(len(old)==1 and old[0].startswith("grad"),"clear exact currently bound public gradient")
    check_ack(run.call(((221,1,3,state["base"],0,0,0,0),),label="clear-real-leaf-grad"))
    after,m2,o2,p2,w2,a2=state_capture(f,run,handles,state,"clear-after")
    expected=copy.deepcopy(w)
    for i in(45,48,49):expected["base"]["descriptor"][i]=0
    for i in(26,50):expected[old[0]]["descriptor"][i]-=1
    need(w2==expected,"clear removes exactly leaf binding and its gradient retain; public grad data/Version stays live")
    result=run.call(((221,1,2,state["base"],0,0,0,0),),label="actual-grad-is-None",readonly=True)
    need(result[0]["value"]==0 and not result[0]["payload"],"actual cleared leaf.grad is absent")
    run.counts["clears"]+=1

def release(f,run,public,state,role):
    before,m,owned,p,w,audit=state_capture(f,run,public,state,"release-"+role+"-before")
    need(role in public,"release a real currently public Tensor")
    op,action=(221,10)if role=="base"or role.startswith("v")else(221,6)if role.startswith("grad")else(147,5)
    check_ack(run.call(((op,1,action,public[role],0,0,0,0),),label="release-"+role));del public[role]
    after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"release-"+role+"-after")
    retired=set(owned)-set(o2);retired_views=[n for n in retired if n.startswith("v")]
    for name,actual in w2.items():
        expected=copy.deepcopy(w[name])
        expected["data_row"][5]-=sum(p[r]["storage"]==p[name]["storage"]for r in retired)
        expected["version_row"][3]-=sum(p[r]["version_handle"]==p[name]["version_handle"]for r in retired)
        if name==role:expected["descriptor"][25]=0
        lost_edges=sum(p[r]["graph_parent"]==p[name]["node"]for r in retired_views)
        if name=="base":
            expected["descriptor"][11]-=lost_edges;expected["descriptor"][75]-=len(retired_views)
            expected["descriptor"][26]-=lost_edges+len(retired_views)
        elif name.startswith("v"):expected["descriptor"][26]-=lost_edges
        if name.startswith("grad")and"base"in retired and p["base"]["gradient_node"]==p[name]["node"]:
            expected["descriptor"][26]-=1;expected["descriptor"][50]-=1
        need(actual==expected,("release",role,name,"all surviving owned bytes have only exact ownership changes"))
    retired_rows={};shared=[]
    for name in sorted(retired):
        node=m2.node(p[name]["node"]);hold=p[name]["geometry_hold"];gs=w[name]["geometry_hold"][2]
        need(f.retained.raw_slot(m2,1,owned[name])[1]==0 and node[25]==node[30]==node[38]==0,"retired actual public/private Tensor and descriptor")
        need(f.retained.raw_slot(m2,6,hold)[1]==0 and f.retained.raw_slot(m2,2,gs)[1]==0,"last edge reclaims private geometry Hold and Storage")
        row=dict(descriptor=list(node),tensor_slot=list(f.retained.raw_slot(m2,1,owned[name])),geometry_hold_slot=list(f.retained.raw_slot(m2,6,hold)),geometry_storage_slot=list(f.retained.raw_slot(m2,2,gs)))
        if name.startswith("v"):
            gh=p[name]["chain_hold"];gs=p[name]["chain_storage"]
            need(node[80:84]==(0,0,0,0)and node[26]==0,"all ViewInfo and immediate incoming references released")
            need(f.retained.raw_slot(m2,6,gh)[1]==0 and f.retained.raw_slot(m2,2,gs)[1]==0,"exact64-byte graph metadata Hold and Storage reclaimed")
            row.update(chain_hold_slot=list(f.retained.raw_slot(m2,6,gh)),chain_storage_slot=list(f.retained.raw_slot(m2,2,gs)))
        if name=="base":need(all(node[i]==0 for i in(11,26,45,48,49,75)),"retired real leaf has no graph or gradient reference")
        if name.startswith("grad"):need(node[26]==node[50]==0,"retired gradient has no private retain")
        retired_rows[name]=row
        for kind,key,field,rowkey in((2,"storage",5,"data_row"),(3,"version_handle",3,"version_row")):
            token=p[name][key]
            if any(x["kind"]==kind and x["token"]==token for x in shared):continue
            count=sum(p[r][key]==token for r in retired);old=w[name][rowkey];now=f.retained.raw_slot(m2,kind,token)
            need(old[field]>=count>0,"nonnegative exact shared ownership release")
            if old[field]==count:need(now[1]==0,"last data Storage or Version reclaimed")
            else:
                expect=old.copy();expect[field]-=count;need(list(now)==expect,"all surviving shared row words preserved")
            shared.append(dict(kind=kind,token=token,released=count,row=list(now)))
    if role.startswith("v")and role in o2:
        need(role not in public and p2[role]["public_count"]==0 and p2[role]["total_incoming"]>0,"public wrapper release retains a real graph-owned private Tensor")
        run.counts["private_intermediates_retained"]+=1
    run.structural.append(dict(label="physical-release-"+role,retired=retired_rows,shared_rows=shared,survivor_witnesses=w2,audit=a2))
    run.counts["tensors_retired"]+=len(retired);run.counts["chain_holds_reclaimed"]+=len(retired_views)

def setup(f,run,spec):
    initial=run.owner("initial-complete-owner",True)
    if initial["length"]==0:need(initial["pointer"]==0 and initial["bytes"]==b""and initial["live"]==1,"fresh unmaterialized Owner")
    else:audit_memory(f,f.observe.Memory(initial["bytes"]),{},{})
    result=run.call((run.create(constructor(spec["base"])),),label="create-exact-leaf-input");base=result[0]["value"]
    need(base and not result[0]["payload"],"one real noAD leaf input")
    public={"base":base};state=dict(base=base,views=[],root=cases.root_role(spec),base_alive=True,base_public=True,supported=spec["implementation_domain"]=="supported")
    noad=run.owner("noAD-leaf-full-owner",True);m=f.observe.Memory(noad["bytes"]);p={"base":m.tensor(base)}
    w=witnesses(f,m,public,p);audit_memory(f,m,public,p)
    if spec["seed_alias"]:result=run.call((run.alias(base,constructor(spec["seed"])),),label="create-exact-shared-seed-before-leaf-enable")
    else:result=run.call((run.create(constructor(spec["seed"])),),label="create-exact-independent-seed")
    seed=result[0]["value"];need(seed not in(0,base)and not result[0]["payload"],"distinct real seed");public["seed"]=seed
    owner=run.owner("seed-full-owner",True);m=f.observe.Memory(owner["bytes"]);p={n:m.tensor(h)for n,h in public.items()}
    w2=witnesses(f,m,public,p);audit_memory(f,m,public,p);expected=copy.deepcopy(w["base"])
    if spec["seed_alias"]:expected["data_row"][5]+=1;expected["version_row"][3]+=1
    need(w2["base"]==expected,"seed creation changes only exact shared retains")
    if spec["refusal"]=="stale_view_version":
        before=copy.deepcopy(w2);result=run.call((run.alias(base,constructor(spec["base"])),),label="create-noAD-shared-Version-mutator")
        h=result[0]["value"];need(h not in(0,*public.values())and not result[0]["payload"],"distinct real mutation alias");public["mutator"]=h
        owner=run.owner("mutator-full-owner",True);m=f.observe.Memory(owner["bytes"]);p={n:m.tensor(t)for n,t in public.items()}
        w2=witnesses(f,m,public,p);audit_memory(f,m,public,p)
        for n,prior in before.items():
            expected=copy.deepcopy(prior)
            if p[n]["storage"]==p["base"]["storage"]:expected["data_row"][5]+=1
            if p[n]["version_handle"]==p["base"]["version_handle"]:expected["version_row"][3]+=1
            need(w2[n]==expected,"temporary alias changes only exact shared row retains")
    result=run.call(((164,1,1,base,0,0,0,0),),label="enable-real-leaf")
    need(result[0]["value"]==base and not result[0]["payload"],"same actual Tensor becomes a requires-grad leaf")
    owner,m,o,p,w3,audit=state_capture(f,run,public,state,"enabled-leaf-owner")
    expected=copy.deepcopy(w2);expected["base"]["descriptor"][4]=1
    need(w3==expected,"only exact leaf requires-grad word changes")
    for i,g in enumerate(spec["views"]):
        parent="base"if i==0 else"v"+str(i-1);before,m,o,p,w,audit=state_capture(f,run,public,state,"create-view"+str(i)+"-before")
        raw=f.native.geometry(view_constructor(spec,g));create=(221,1,7,public[parent],run.wire.Payload(raw),len(raw),0,0)
        late=(221,1,99,public[parent],0,0,0,0)
        run.call((create,late),label="create-view"+str(i)+"-late-rollback",error=7)
        need(run.owner("create-view"+str(i)+"-rollback-owner",True)==before,"whole Owner restored after late failed child and Hold allocation")
        run.counts["create_rollbacks"]+=1
        result=run.call((create,),label="create-real-immediate-view"+str(i));h=result[0]["value"]
        need(h not in(0,*o.values())and not result[0]["payload"],"one distinct real child Tensor")
        state["views"].append(h);public["v"+str(i)]=h
        after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"created-view"+str(i)+"-owner")
        for name in w:
            expected=copy.deepcopy(w[name])
            if name=="base":expected["descriptor"][75]+=1;expected["descriptor"][26]+=1
            if name==parent:
                expected["descriptor"][26]+=1
                if name=="base":expected["descriptor"][11]+=1
            if p[name]["storage"]==p["base"]["storage"]:expected["data_row"][5]+=1
            if p[name]["version_handle"]==p["base"]["version_handle"]:expected["version_row"][3]+=1
            need(w2[name]==expected,("child-create",i,name,"exact immediate edge, leaf ViewInfo, shared Storage/Version; all other owned bytes unchanged"))
        need(p2["v"+str(i)]["attr_version"]==0,"initial exact saved shared Version")
        run.counts["views_created"]+=1

    root=public[state["root"]];controls=[]
    g=cases.geometry(len(spec["views"][-1]["shape"]),1,0);controls.append(("outside-immediate-parent",g))
    g=cases.geometry(len(spec["views"][-1]["shape"]),2,spec["views"][-1]["storage_offset_elements"]);g["strides"][-1]=2;controls.append(("noncontiguous-positive-stride",g))
    g=cases.geometry(len(spec["views"][-1]["shape"]),0,spec["views"][-1]["storage_offset_elements"]);controls.append(("empty-child",g))
    if len(spec["views"])==64:controls.append(("depth65",copy.deepcopy(spec["views"][-1])))
    for name,g in controls:
        raw=f.native.geometry(view_constructor(spec,g));run.call(((221,1,7,root,run.wire.Payload(raw),len(raw),0,0),),label="bounded-create-refusal-"+name,error=7)
        run.counts["create_refusals"]+=1
    if spec["refusal"]=="stale_view_version":
        before,m,o,p,w,a=state_capture(f,run,public,state,"shared-Version-mutation-before");bits=0x3c00 if spec["base"]["dtype"]==5 else 0x3f80
        check_ack(run.call(((163,1,1,public["mutator"],bits,1,0,0),),label="actual-shared-Version-increment"))
        after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"shared-Version-mutation-after")
        for n,prior in w.items():
            expected=copy.deepcopy(prior)
            if p[n]["version_handle"]==p["base"]["version_handle"]:expected["version_row"][2]+=1
            need(w2[n]==expected,"only shared Version counter changes; existing all-one data remains identical")
        need(all(p2["v"+str(i)]["attr_version"]==0 and p2["v"+str(i)]["version"]==1 for i in range(len(spec["views"]))),"every actual saved parent edge is stale")
        release(f,run,public,state,"mutator")
    ordered={n:public[n]for n in cases.roles(spec)};public.clear();public.update(ordered)
    run.structural.append(dict(label="complete-input-construction",spec_index=spec["index"],public=dict(public),real_view_nodes=list(state["views"])))
    return public,state
def execute_case(f,run,row):
    spec=row["spec"];supported=spec["implementation_domain"]=="supported";model.validate_record(row,spec)
    keys=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created","clears","domain_refusals","format_refusals","tensors_retired","views_created","create_rollbacks","create_refusals","private_intermediates_retained","chain_holds_reclaimed")
    run.counts=dict.fromkeys(keys,0);public,state=setup(f,run,spec);root=public[state["root"]]
    for label,command in(("keep-graph-false",(221,1,1,root,public["seed"],0,0,0)),("nonzero-reserved",(221,1,1,root,public["seed"],1,1,0)),("unknown-action",(221,1,99,root,0,0,0,0))):
        run.call((command,),label="format-refusal-"+label,error=7);run.counts["format_refusals"]+=1
    for event in row["events"]:
        action,label=event["action"],event["label"]
        if not supported and label.startswith("grad"):continue
        if action=="backward":backward(f,run,public,state,event,label,private="base"not in public)
        elif action=="clear":clear_grad(f,run,public,state,event)
        elif action in("release","release-if-present"):release(f,run,public,state,label)
        elif action=="refused-backward":
            target=public["base"]if spec["refusal"]=="root_leaf"else root;keep=int(spec["refusal"]!="retain_graph_false")
            run.call(((221,1,1,target,public["seed"],keep,0,0),),label="declared-native-domain-refusal",error=7)
            result=run.call(((221,1,2,public["base"],0,0,0,0),),label="refusal-does-not-bind-gradient",readonly=True)
            need(result[0]["value"]==0 and not result[0]["payload"],"refused root/seed never binds or writes a gradient")
            run.counts["domain_refusals"]+=1
            run.structural.append(dict(label="independent-Torch-native-scope",Torch_status=row["status"],Torch_error=row.get("torch_error"),native_status=7,native_refusal_is_not_Torch_refusal=True))
        observe(f,run,public,state,event if supported else project(event),"actual-"+action+"-"+label)
    need(not public and not state["base_alive"],"all public and graph-owned private Tensor roles released")
    owner,m,o,p,w,audit=state_capture(f,run,public,state,"final-complete-reclamation")
    need(not o and not p and not w,"all8 live tables/arenas audited after full reclamation")
    depth=len(spec["views"]);g=1+int(spec["clear_grad"])if supported else 0;b=5+int(spec["clear_grad"])if supported else 0
    need(run.counts["backwards"]==run.counts["late_rollbacks"]==b and run.counts["gradients_created"]==g,"whole backward/fresh-gradient/rollback denominator")
    need(run.counts["views_created"]==run.counts["create_rollbacks"]==run.counts["chain_holds_reclaimed"]==depth,"every immediate edge and64-byte Hold reclaimed")
    need(run.counts["private_intermediates_retained"]==depth-1 and run.counts["tensors_retired"]==depth+2+g+int(spec["refusal"]=="stale_view_version"),"all private intermediate retains and actual Tensor retirements")
    need(run.counts["format_refusals"]==3 and run.counts["domain_refusals"]==int(not supported)and run.counts["create_refusals"]==3+int(depth==64),"whole exact refusal population")
    return dict(index=spec["index"],name=spec["name"],implementation_domain=spec["implementation_domain"],actual_counts=run.counts,
        frames=len(run.frames),owners=len(run.owners),ordered_events=len(run.events),final_audit=audit,
        automatic_backward_executed=supported,real_leaf_grad_binding=supported,actual_immediate_parent_edges=depth,
        bounded_multilevel_op44=True,retained_graph_only=True,native_allocator_faults_executed=False,full_pytorch_rewrite_complete=False)
