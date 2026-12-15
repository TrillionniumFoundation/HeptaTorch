def _leaf(spec,role):
    return role if role.startswith("leaf")else cases.leaf_of(spec,role)
def _view_geometry(spec,g):
    leaf=_leaf(spec,g["parent"]);base=spec["leaves"][int(leaf[4:])]
    return dict(dtype=spec["dtype"],shape=g["shape"],strides=g["strides"],offset=g["storage_offset_elements"],storage_elements=base["storage_elements"])
def _live_graph(spec,public):
    live=set()
    roots=[n for n in public if n.startswith("v")]
    if"sum"in public:roots += [spec["left"],spec["right"]]
    for name in roots:live.update(cases.ancestors(spec,name))
    live.update(n for n in public if n.startswith("leaf"))
    return live
def all_owned(f,m,public,state):
    spec=state["spec"];live=_live_graph(spec,public);owned={};physical={}
    leaves=cases.leaf_roles(spec);views={x["role"]:x for x in spec["views"]}
    names=sorted((n for n in live if n.startswith("v")),key=lambda n:int(n[1:]))
    state["alive_leaves"]={n for n in leaves if n in live}
    for name in leaves:
        if name not in live:continue
        token=state["tokens"][name];owned[name]=token;physical[name]=m.base(token,public=name in public);p=physical[name]
        immediate=sum(views[n]["parent"]==name for n in names)
        holders=sum(_leaf(spec,n)==name for n in names)
        need(p["graph_incoming"]==immediate and p["viewinfo_incoming"]==holders and p["total_incoming"]==immediate+holders,
             "each unique leaf has exact immediate graph and independent ViewInfo retains")
        need(p["offset"]==0 and p["storage_bytes"]==2*p["numel"],"complete leaf raw16 allocation")
    for name in names:
        g=views[name];leaf=_leaf(spec,name);parent=physical[g["parent"]]
        token=state["tokens"][name];owned[name]=token
        p=m.view(token,public=name in public,base_public=leaf in public);physical[name]=p
        need(p["depth"]==len(cases.ancestors(spec,name))-1 and p["graph_parent"]==parent["node"]
             and p["chain_words"][5]==parent["incarnation"],"each actual mixed-view immediate edge/depth/incarnation")
        incoming=sum(views[n]["parent"]==name for n in names)
        if"sum"in public:incoming+=int(spec["left"]==name)+int(spec["right"]==name)
        need(p["graph_incoming"]==0 and p["total_incoming"]==incoming,"all actual child retains including both Add edges")
        delta=p["offset"]-parent["offset"]
        need(0<=delta<=parent["numel"]-p["numel"],"each complete visible parent interval")
        magic=0x4849414358323137 if g["family"]==217 else 0x4849414348323231
        need(p["chain_words"][0]==magic and p["chain_words"][7]==physical[leaf]["node"],"exact per-node creator and ultimate real leaf")
    if"sum"in public:
        token=public["sum"];owned["sum"]=token;physical["sum"]=m.add(token,public=True);p=physical["sum"]
        need(p["graph_parents"]==[physical[spec["left"]]["node"],physical[spec["right"]]["node"]],"both actual Add slots retain the declared immediate tensors")
    for name,token in public.items():
        if name in owned:continue
        need(not name.startswith("leaf")and not name.startswith("v"),"every live source role included")
        owned[name]=token;physical[name]=m.gradient(token,public=True)if name.startswith("grad")else m.tensor(token)
    bindings={name:physical[name]["gradient_node"]for name in leaves if name in physical}
    for leaf,node in bindings.items():
        if not node:continue
        matching=[name for name,p in physical.items()if p["node"]==node]
        if matching:need(len(matching)==1 and matching[0].startswith("grad"),"one actual public gradient identity for each leaf binding")
        else:
            name="pending_"+leaf;token=m.node(node)[24];owned[name]=token;physical[name]=m.gradient(token,public=False)
    for name,p in physical.items():
        need(p["strides"]==cases.strides(p["shape"]),"all canonical singleton/nonsingleton geometry words")
        if name.startswith("grad")or name.startswith("pending_"):
            count=sum(node==p["node"]for node in bindings.values())
            need(count<=1 and p["gradient_references"]==count,"all and only one exact unique leaf binding retain")
            for leaf in bindings:
                b=physical[leaf];need(p["storage"]!=b["storage"]and p["version_handle"]!=b["version_handle"],"every gradient is independent of every source leaf")
    if len(leaves)==2 and all(n in physical for n in leaves):
        a,b=(physical[n]for n in leaves)
        need(a["storage"]!=b["storage"]and a["version_handle"]!=b["version_handle"],"two genuinely independent input leaves")
    need(len(set(owned.values()))==len(owned),"all actual live Tensor roles are distinct")
    return owned,physical
def _image(m,p,role):
    n=m.node(p["node"])
    value=dict(shape=p["shape"],strides=p["strides"],numel=p["numel"],storage_offset=2*p["offset"],storage_bytes=p["storage_bytes"],version=p["version"],
        requires_grad=int(n[4]),is_leaf=n[5]==0,grad_fn="AddBackward0"if role=="sum"else"AsStridedBackward0"if role.startswith("v")else None,
        physical_hex=p["physical_hex"],logical_hex=p["logical_hex"],contiguous=model.contiguous(p["shape"],p["strides"]),
        channels_last=False,dtype=model.NAMES[p["dtype"]],element_width=2,is_view=bool(n[51]),base_is_none=n[83]==0)
    need(set(value)==model.FIELDS,"complete actual physical17");return value
def capture(m,handle,role,state):
    if role.startswith("leaf"):p=m.base(handle,public=True)
    elif role.startswith("v"):p=m.view(handle,public=True,base_public=_leaf(state["spec"],role)in state["public_roles"])
    elif role=="sum":p=m.add(handle,public=True)
    elif role.startswith("grad"):p=m.gradient(handle,public=True)
    else:p=m.tensor(handle)
    return _image(m,p,role),p
def _physical_graph(m,p,root):
    reverse={x["node"]:name for name,x in p.items()if name.startswith("leaf")or name.startswith("v")or name=="sum"}
    roles=[root];indices={root:0};nodes=[]
    for role in roles:
        here=p[role];n=m.node(here["node"]);leaf=role if role.startswith("leaf")else None
        parent_nodes=[]if leaf else here["graph_parents"]if role=="sum"else[here["graph_parent"]]
        edges=[]
        for node in parent_nodes:
            need(node in reverse,"every physical graph parent is actually owned")
            parent=reverse[node]
            if parent not in indices:indices[parent]=len(roles);roles.append(parent)
            edges.append(dict(node=indices[parent],output=0))
        nodes.append(dict(index=indices[role],name="AccumulateGrad"if leaf else"AddBackward0"if role=="sum"else"AsStridedBackward0",edges=edges,leaf=leaf))
    return dict(root=0,nodes=nodes)
def project(event,state,public):
    result=copy.deepcopy(event);spec=state["spec"]
    result["images"]={n:copy.deepcopy(state["negative_gradient_images"][n])if n.startswith("grad")else result["images"][n]for n in public}
    result["relations"]=model.relation_map(spec,result["images"])
    live=_live_graph(spec,public)
    result["leaf_grad_roles"]={n:state["active"][n]if n in live else None for n in cases.leaf_roles(spec)}
    result["weak_liveness"]={n:(n in live if n.startswith("leaf")else n in public)for n in event["weak_liveness"]
        if not n.startswith("grad")or n in state["ever_grad_roles"]}
    result["native_scope_projection"]=dict(original_Torch_status=state["reference_status"],native_boundaries_are_not_Torch_errors=True,
        original_event_images_not_modified=True,excluded_Torch_only_gradients=sorted(set(event["images"])-set(public)),
        native_prior_gradient_preserved_after_whole_frame_refusal=True)
    return result
def observe(f,run,public,state,event,label):
    need(set(public)==set(event["images"]),"complete actual public role census")
    state["public_roles"]=set(public);commands=[]
    for name,token in public.items():
        op,a,b=(2301,4,5)if name.startswith("grad")else(2301,8,9)if name.startswith("leaf")or name.startswith("v")or name=="sum"else(147,2,3)
        commands.extend(((op,1,a,token,0,0,0,0),(op,1,b,token,0,0,0,0)))
    results=run.call(commands,label=label+"-public-read",readonly=True)if commands else[]
    owner,m,o,p,w,audit=state_capture(f,run,public,state,label+"-full-owner");images={}
    for i,(role,token)in enumerate(public.items()):
        value,seen=capture(m,token,role,state);images[role]=value
        q,data=results[2*i:2*i+2];words=f.native.words(q["payload"]);rank=seen["rank"]
        op=2301 if role.startswith(("leaf","v","grad"))or role=="sum"else 147
        expected_value=1 if op==2301 else token
        need(q["opcode"]==data["opcode"]==op and q["value"]==data["value"]==expected_value,"complete actual public response identity")
        need(len(words)==14+2*rank and words[:6]==(1,seen["dtype"],rank,seen["numel"],seen["offset"],seen["storage_bytes"]//2),"entire public geometry extent")
        need(words[8:12]==(value["version"],value["requires_grad"],int(value["is_view"]),int(not value["base_is_none"]))
            and list(words[14:14+rank])==seen["shape"]and list(words[14+rank:])==seen["strides"],"all Version/AD flags and every shape/stride word")
        f.retained.compare_identity(words,seen,(label,role));need(data["payload"].hex()==seen["logical_hex"],"every public raw16 word equals actual physical Owner")
    model.compare_images(images,event["images"],label)
    relations={a+"--"+b:dict(same_tensor=public[a]==public[b],same_storage=p[a]["storage"]==p[b]["storage"],
        left_version=p[a]["version"],right_version=p[b]["version"])for a,b in itertools.combinations(public,2)}
    need(relations==event["relations"],"all public Tensor/Storage/Version relationships")
    for leaf in cases.leaf_roles(state["spec"]):
        target=event["leaf_grad_roles"][leaf];bound=p.get(leaf,{}).get("gradient_node",0)
        need(bound==(p[target]["node"]if target is not None else 0),"every actual leaf.grad identity equals its complete expected event")
    live={n:(n in state["alive_leaves"]if n.startswith("leaf")else n in public)for n in event["weak_liveness"]}
    need(live==event["weak_liveness"],"all public Python wrapper and private leaf lifetime observations")
    graphs={n:_physical_graph(m,p,n)for n in public if n=="sum"or n.startswith("v")}
    if state["supported"]:need(graphs==event["graphs"],"whole actual two-parent function DAG and duplicate/common-tail identities equal fresh Torch")
    run.structural.append(dict(label=label,images=images,relations=relations,physical=p,witnesses=w,audit=audit,
        native_function_DAG=graphs,native_public_liveness=live,native_private_intermediates=sorted(n for n in o if n.startswith("v")and n not in public),
        native_scope_projection=event.get("native_scope_projection"),owner_sha256=support.sha(owner["bytes"]),owner_length=owner["length"]))
    run.counts["snapshots"]+=len(images)
    return owner,m,o,p,w,audit

def backward(f,run,public,state,event,label,*,private=False):
    spec=state["spec"];root=event["root"]
    target_leaves=cases.leaf_roles(spec)if root=="sum"else[_leaf(spec,root)]
    before,m,o,p,w,audit=state_capture(f,run,public,state,label+"-before")
    request=(2301,1,1,public[root],public["seed"],1,0,0)
    late=(2301,1,99,public[root],0,0,0,0)
    run.call((request,late),label=label+"-late-rollback",error=7)
    need(run.owner(label+"-late-complete-owner",True)==before,"late failure restores the entire Owner including both leaf commits and all temporary contributions")
    run.counts["late_rollbacks"]+=1
    check_ack(run.call((request,),label=label))
    after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,label+"-committed")
    expected=copy.deepcopy(w);fresh=[]
    for leaf in target_leaves:
        target=event["leaf_grad_roles"][leaf];need(target is not None,"actual expected leaf gradient role")
        if p[leaf]["gradient_node"]==0:
            pending="pending_"+leaf;g=p2[pending];fresh.append((leaf,target,pending,g))
            need(g["version"]==event["images"][target]["version"]and g["gradient_references"]==1 and g["public_count"]==0,
                "fresh actual private gradient has its exact independently checked Torch Version and one real leaf retain")
            model.compare_images({target:_image(m2,g,target)},{target:event["images"][target]},label+"-fresh-private-gradient")
            expected[leaf]["descriptor"][45]=1;expected[leaf]["descriptor"][48]=g["node"];expected[leaf]["descriptor"][49]=g["incarnation"]
            need(all(g["storage"]!=x["storage"]and g["version_handle"]!=x["version_handle"]for x in p.values()),
                 "fresh gradient independently owns data/Version relative to all existing objects")
            need(leaf in public,"first publication requires its real still-public leaf")
        else:
            need(target in public and p[target]["node"]==p[leaf]["gradient_node"],"repeat backward targets this exact unique bound gradient")
            expected[target]["data_hex"]=event["images"][target]["physical_hex"]
            expected[target]["version_row"][2]+=1
            need(p2[target]["version"]==event["images"][target]["version"],"each updated unique leaf increments its gradient Version exactly once")
        state["active"][leaf]=target
    need({name:w2[name]for name in w}==expected,"only declared leaf binding words or target gradient raw16/Version change; all other complete owned bytes unchanged")
    need(set(w2)==set(w)|{x[2]for x in fresh},"all and only expected new private gradients remain after full command collection")
    need(len({g["storage"]for _,_,_,g in fresh})==len(fresh)and len({g["version_handle"]for _,_,_,g in fresh})==len(fresh),
         "two fresh leaf gradients have genuinely distinct Storage and Version")
    for leaf,target,pending,g in fresh:
        before_publish,mp,op,pp,wp,ap=state_capture(f,run,public,state,label+"-publish-"+leaf+"-before")
        result=run.call(((2301,1,2,state["tokens"][leaf],0,0,0,0),),label=label+"-publish-real-"+leaf)
        token=result[0]["value"];need(token and not result[0]["payload"]and token not in [h for n,h in op.items()if n!=pending],"one real distinct public gradient handle")
        public[target]=token;state["ever_grad_roles"].add(target)
        after_publish,mq,oq,pq,wq,aq=state_capture(f,run,public,state,label+"-publish-"+leaf+"-after")
        need(all(wq[n]==wp[n]for n in wp if n!=pending),"publication leaves every other complete owned object unchanged")
        expected_public=copy.deepcopy(wp[pending]);expected_public["descriptor"][24]=token;expected_public["descriptor"][25]=1
        expected_public["public"][0]=token>>32
        need(wq[target]==expected_public,"only exact public Tensor generation/count and descriptor publication words change")
        need((pq[target]["node"],pq[target]["incarnation"],pq[target]["storage"],pq[target]["version_handle"])==
             (g["node"],g["incarnation"],g["storage"],g["version_handle"]),"publication preserves actual underlying gradient identity")
        if token!=g["token"]:need(f.retained.raw_slot(mq,1,g["token"])[0]!=g["token"]>>32 or f.retained.raw_slot(mq,1,g["token"])[1]==0,"obsolete private Tensor generation is invalid")
        run.counts["gradients_created"]+=1
    for leaf in target_leaves:
        role=state["active"][leaf]
        if leaf in public:
            result=run.call(((2301,1,2,state["tokens"][leaf],0,0,0,0),),label=label+"-same-real-"+leaf,readonly=True)
            need(result[0]["value"]==public[role]and not result[0]["payload"],"repeated real leaf.grad has the identical public Tensor identity")
        if not state["supported"]:state["negative_gradient_images"][role]=copy.deepcopy(event["images"][role])
    run.counts["backwards"]+=1
    run.counts["private_leaf_backwards"]+=int(any(n not in public for n in target_leaves))
    run.counts["private_chain_backwards"]+=int(any(n not in public for n in _live_graph(spec,public)if n.startswith("v")))
def clear_grad(f,run,public,state,event):
    before,m,o,p,w,audit=state_capture(f,run,public,state,"clear-all-before")
    leaves=cases.leaf_roles(state["spec"]);bound={}
    for leaf in leaves:
        same=[n for n,x in p.items()if x["node"]==p[leaf]["gradient_node"]]
        need(len(same)==1 and same[0].startswith("grad"),"clear exactly the real current public gradient for each leaf");bound[leaf]=same[0]
    commands=tuple((2301,1,3,state["tokens"][leaf],0,0,0,0)for leaf in leaves)
    run.call((*commands,(2301,1,99,state["tokens"][leaves[0]],0,0,0,0)),label="clear-all-late-rollback",error=7)
    need(run.owner("clear-all-late-owner",True)==before,"clear both leaves then fail restores every byte and binding")
    result=run.call(commands,label="clear-all-real-leaf-gradients")
    need(len(result)==len(leaves)and all(x["value"]==1 and not x["payload"]for x in result),"all exact clear acknowledgements")
    after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"clear-all-after");expected=copy.deepcopy(w)
    for leaf,role in bound.items():
        for i in(45,48,49):expected[leaf]["descriptor"][i]=0
        for i in(26,50):expected[role]["descriptor"][i]-=1
        state["active"][leaf]=None
    need(w2==expected,"clear changes only each three-word binding and one retain; both generations' public bytes/Versions survive")
    result=run.call(tuple((2301,1,2,state["tokens"][leaf],0,0,0,0)for leaf in leaves),label="all-grad-bindings-are-None",readonly=True)
    need(len(result)==len(leaves)and all(x["value"]==0 and not x["payload"]for x in result),"all cleared leaf.grad are absent")
    run.counts["clears"]+=1;run.counts["clear_rollbacks"]+=1

def release(f,run,public,state,role):
    before,m,o,p,w,audit=state_capture(f,run,public,state,"release-"+role+"-before")
    need(role in public,"release one actual currently public Tensor")
    op,action=(2301,10)if role.startswith("leaf")or role.startswith("v")or role=="sum"else(2301,6)if role.startswith("grad")else(147,5)
    check_ack(run.call(((op,1,action,public[role],0,0,0,0),),label="release-"+role));del public[role]
    after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"release-"+role+"-after")
    retired=set(o)-set(o2);retired_views=[n for n in retired if n.startswith("v")]
    retired_adds=[n for n in retired if n=="sum"];retired_leaves=[n for n in retired if n.startswith("leaf")]
    def lost_edges(node):
        return sum(p[r]["graph_parent"]==node for r in retired_views)+sum(parent==node for r in retired_adds for parent in p[r]["graph_parents"])
    for name,actual in w2.items():
        expected=copy.deepcopy(w[name])
        expected["data_row"][5]-=sum(p[r]["storage"]==p[name]["storage"]for r in retired)
        expected["version_row"][3]-=sum(p[r]["version_handle"]==p[name]["version_handle"]for r in retired)
        if name==role:expected["descriptor"][25]=0
        edges=lost_edges(p[name]["node"])
        if name.startswith("leaf"):
            views=sum(p[r]["base_node"]==p[name]["node"]for r in retired_views)
            expected["descriptor"][11]-=edges;expected["descriptor"][75]-=views
            expected["descriptor"][26]-=edges+views
        elif name.startswith("v"):expected["descriptor"][26]-=edges
        elif name=="sum":need(edges==0,"terminal Add never has an incoming child")
        if name.startswith("grad")or name.startswith("pending_"):
            lost=sum(p[leaf]["gradient_node"]==p[name]["node"]for leaf in retired_leaves)
            expected["descriptor"][26]-=lost;expected["descriptor"][50]-=lost
        need(actual==expected,("release",role,name,"every surviving owned byte has only exact two-edge/ViewInfo/gradient reference changes"))
    retired_rows={};shared=[]
    for name in sorted(retired):
        node=m2.node(p[name]["node"]);hold=p[name]["geometry_hold"];gs=w[name]["geometry_hold"][2]
        need(f.retained.raw_slot(m2,1,o[name])[1]==0 and node[25]==node[30]==node[38]==0,"retired real Tensor and complete public/private descriptor")
        need(f.retained.raw_slot(m2,6,hold)[1]==0 and f.retained.raw_slot(m2,2,gs)[1]==0,"last incoming edge reclaims private geometry Hold/Storage")
        row=dict(descriptor=list(node),tensor_slot=list(f.retained.raw_slot(m2,1,o[name])),
            geometry_hold_slot=list(f.retained.raw_slot(m2,6,hold)),geometry_storage_slot=list(f.retained.raw_slot(m2,2,gs)))
        if name.startswith("v")or name=="sum":
            gh=p[name]["chain_hold"];gs=p[name]["chain_storage"]
            need(node[80:84]==(0,0,0,0)and node[26]==0,"all ViewInfo and real incoming references released")
            need(f.retained.raw_slot(m2,6,gh)[1]==0 and f.retained.raw_slot(m2,2,gs)[1]==0,"complete64-byte provenance Hold and Storage actually reclaimed")
            row.update(chain_hold_slot=list(f.retained.raw_slot(m2,6,gh)),chain_storage_slot=list(f.retained.raw_slot(m2,2,gs)))
        if name.startswith("leaf"):need(all(node[i]==0 for i in(11,26,45,48,49,75)),"dead actual leaf has no graph/ViewInfo/gradient reference")
        if name.startswith("grad")or name.startswith("pending_"):need(node[26]==node[50]==0,"retired gradient has no private binding retain")
        retired_rows[name]=row
        for kind,key,field,rowkey in((2,"storage",5,"data_row"),(3,"version_handle",3,"version_row")):
            token=p[name][key]
            if any(x["kind"]==kind and x["token"]==token for x in shared):continue
            count=sum(p[r][key]==token for r in retired);old=w[name][rowkey];now=f.retained.raw_slot(m2,kind,token)
            need(old[field]>=count>0,"exact nonnegative shared retain decrement")
            if old[field]==count:need(now[1]==0,"last actual data Storage or Version owner reclaimed")
            else:
                expected=old.copy();expected[field]-=count;need(list(now)==expected,"every surviving shared row word preserved")
            shared.append(dict(kind=kind,token=token,released=count,row=list(now)))
    if role.startswith("v")and role in o2:
        need(role not in public and p2[role]["public_count"]==0 and p2[role]["total_incoming"]>0,"real graph-owned private parent survives public release")
        run.counts["private_intermediates_retained"]+=1
    if role.startswith("leaf")and role in o2:
        need(p2[role]["public_count"]==0 and p2[role]["total_incoming"]>0,"real private leaf survives while graph/ViewInfo owns it")
        run.counts["private_leaves_retained"]+=1
    run.structural.append(dict(label="physical-release-"+role,retired=retired_rows,shared_rows=shared,
        survivor_witnesses=w2,audit=a2,duplicate_Add_edges_released_with_multiplicity=True))
    run.counts["tensors_retired"]+=len(retired);run.counts["chain_holds_reclaimed"]+=len(retired_views)
    run.counts["add_holds_reclaimed"]+=len(retired_adds)

def _construction_capture(f,run,public,enabled,label):
    owner=run.owner(label,True);m=f.observe.Memory(owner["bytes"]);p={}
    for name,token in public.items():p[name]=m.base(token,public=True)if name in enabled else m.tensor(token)
    return owner,m,p,witnesses(f,m,public,p),audit_memory(f,m,public,p)
def setup(f,run,spec):
    initial=run.owner("initial-complete-owner",True)
    if initial["length"]==0:need(initial["pointer"]==0 and initial["bytes"]==b""and initial["live"]==1,"fresh unmaterialized complete Owner")
    else:audit_memory(f,f.observe.Memory(initial["bytes"]),{},{})
    public={};state=dict(spec=spec,tokens={},active={n:None for n in cases.leaf_roles(spec)},ever_grad_roles=set(),
        negative_gradient_images={},supported=spec["implementation_domain"]=="supported",alive_leaves=set(),public_roles=set())
    enabled=set();previous={}
    for name,g in zip(cases.leaf_roles(spec),spec["leaves"]):
        result=run.call((run.create(constructor(g)),),label="create-exact-"+name);token=result[0]["value"]
        need(token and token not in public.values()and not result[0]["payload"],"one distinct real noAD leaf input")
        public[name]=token;state["tokens"][name]=token
        owner,m,p,w,a=_construction_capture(f,run,public,enabled,"created-"+name+"-whole-owner")
        need(all(w[n]==old for n,old in previous.items()),"independent leaf construction preserves every other existing owned byte")
        previous=w
    result=run.call((run.create(constructor(spec["seed"])),),label="create-exact-independent-seed")
    token=result[0]["value"];need(token and token not in public.values()and not result[0]["payload"],"one distinct real seed")
    public["seed"]=token
    owner,m,p,w,a=_construction_capture(f,run,public,enabled,"created-seed-whole-owner")
    need(all(w[n]==old for n,old in previous.items()),"seed construction preserves all existing owned bytes")
    if spec["refusal"]=="stale_left":
        previous=copy.deepcopy(w);old_physical=p
        result=run.call((run.alias(public["leaf0"],constructor(spec["leaves"][0])),),label="create-noAD-shared-Version-mutator")
        token=result[0]["value"];need(token and token not in public.values()and not result[0]["payload"],"real independent mutator Tensor sharing leaf Storage/Version")
        public["mutator"]=token
        owner,m,p,w,a=_construction_capture(f,run,public,enabled,"mutator-whole-owner")
        for name,old in previous.items():
            expected=copy.deepcopy(old)
            if old_physical[name]["storage"]==old_physical["leaf0"]["storage"]:expected["data_row"][5]+=1
            if old_physical[name]["version_handle"]==old_physical["leaf0"]["version_handle"]:expected["version_row"][3]+=1
            need(w[name]==expected,"mutator changes only exact shared Storage and Version retain counts")
    for name in cases.leaf_roles(spec):
        previous=copy.deepcopy(w);result=run.call(((164,1,1,public[name],0,0,0,0),),label="enable-real-"+name)
        need(result[0]["value"]==public[name]and not result[0]["payload"],"same actual Tensor becomes a true requires-grad leaf")
        enabled.add(name);owner,m,p,w,a=_construction_capture(f,run,public,enabled,"enabled-"+name+"-whole-owner")
        previous[name]["descriptor"][4]=1;need(w==previous,"only the exact leaf requires-grad word changes")
    for g in spec["views"]:
        name,parent=g["role"],g["parent"];leaf=_leaf(spec,name)
        before,m,o,p,w,a=state_capture(f,run,public,state,"create-"+name+"-before")
        raw=f.native.geometry(_view_geometry(spec,g))
        command=(2301,1,11 if g["family"]==217 else 7,public[parent],run.wire.Payload(raw),len(raw),0,0)
        run.call((command,(2301,1,99,public[parent],0,0,0,0)),label="create-"+name+"-late-rollback",error=7)
        need(run.owner("create-"+name+"-rollback-owner",True)==before,"late failed view creation restores every allocation, parent edge and Hold byte")
        result=run.call((command,),label="create-real-"+name);token=result[0]["value"]
        need(token and token not in o.values()and not result[0]["payload"],"distinct real immediate view Tensor")
        state["tokens"][name]=token;public[name]=token
        after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"created-"+name+"-whole-owner")
        for other,old in w.items():
            expected=copy.deepcopy(old)
            if other==leaf:expected["descriptor"][75]+=1;expected["descriptor"][26]+=1
            if other==parent:
                expected["descriptor"][26]+=1
                if other.startswith("leaf"):expected["descriptor"][11]+=1
            if p[other]["storage"]==p[leaf]["storage"]:expected["data_row"][5]+=1
            if p[other]["version_handle"]==p[leaf]["version_handle"]:expected["version_row"][3]+=1
            need(w2[other]==expected,("create-view",name,other,"only exact parent/ViewInfo/shared-data retains change"))
        need(p2[name]["attr_version"]==0,"initial actual cached shared Version")
        run.counts["views_created"]+=1;run.counts["create_rollbacks"]+=1
    if spec["refusal"]!="forward_overflow":
        before,m,o,p,w,a=state_capture(f,run,public,state,"Add-create-before")
        command=(2301,1,12,public[spec["left"]],public[spec["right"]],0,0,0)
        run.call((command,(2301,1,99,public[spec["left"]],0,0,0,0)),label="Add-create-late-rollback",error=7)
        need(run.owner("Add-create-rollback-owner",True)==before,"both Add edges, private Hold and output allocation rollback together")
        result=run.call((command,),label="create-real-terminal-Add");token=result[0]["value"]
        need(token and token not in o.values()and not result[0]["payload"],"one fresh actual two-parent Add")
        public["sum"]=token;state["tokens"]["sum"]=token
        after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"Add-created-whole-owner")
        for name,old in w.items():
            expected=copy.deepcopy(old)
            expected["descriptor"][26]+=int(name==spec["left"])+int(name==spec["right"])
            need(w2[name]==expected,("Add-create",name,"only both actual parent retains change, duplicate parent counted twice"))
        run.counts["adds_created"]+=1;run.counts["add_create_rollbacks"]+=1
    if spec["refusal"]=="stale_left":
        before,m,o,p,w,a=state_capture(f,run,public,state,"actual-shared-Version-mutation-before")
        word=0x3c00 if spec["dtype"]==5 else 0x3f80
        check_ack(run.call(((163,1,1,public["mutator"],word,1,0,0),),label="actual-shared-Version-increment"))
        after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"actual-shared-Version-mutation-after")
        for name,old in w.items():
            expected=copy.deepcopy(old)
            if p[name]["version_handle"]==p["leaf0"]["version_handle"]:expected["version_row"][2]+=1
            need(w2[name]==expected,"only shared Version changes, exact all-one data and every cached edge word stay unchanged")
        need(all(p2[g["role"]]["attr_version"]==0 and p2[g["role"]]["version"]==1 for g in spec["views"]if _leaf(spec,g["role"])=="leaf0"),
             "every actual shared left-leaf parent edge is stale")
        release(f,run,public,state,"mutator")
    order=[*cases.leaf_roles(spec),*[g["role"]for g in spec["views"]],"sum","seed"]
    ordered={n:public[n]for n in order if n in public};public.clear();public.update(ordered)
    run.structural.append(dict(label="complete-real-Add-input-construction",spec_index=spec["index"],public=dict(public),actual_source_handles=dict(state["tokens"])))
    return public,state

def _expected_snapshots(spec):
    public=set(cases.source_roles(spec)+["seed"]+(["sum"]if spec["refusal"]!="forward_overflow"else[]))
    active={n:None for n in cases.leaf_roles(spec)};round_number=0;total=0
    for event in cases.plan(spec):
        if event["action"]=="backward":
            leaves=cases.leaf_roles(spec)if event["root"]=="sum"else[_leaf(spec,event["root"])]
            for leaf in leaves:
                if active[leaf]is None:
                    active[leaf]=cases.gradient_role(round_number,leaf);public.add(active[leaf])
        elif event["action"]=="clear":
            for leaf in active:active[leaf]=None
            round_number+=1
        elif event["action"]in("release","release-if-present"):public.discard(event["label"])
        total+=len(public)
    return total
def execute_case(f,run,row):
    spec=row["spec"];supported=spec["implementation_domain"]=="supported";model.validate_record(row,spec)
    keys=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created",
          "clears","clear_rollbacks","domain_refusals","format_refusals","legacy_family_refusals","tensors_retired",
          "views_created","create_rollbacks","create_refusals","private_intermediates_retained","private_leaves_retained",
          "chain_holds_reclaimed","adds_created","add_create_rollbacks","add_holds_reclaimed","add_role_refusals")
    run.counts=dict.fromkeys(keys,0);public,state=setup(f,run,spec);state["reference_status"]=row["status"]
    root=public.get("sum",public[spec["left"]])
    for label,command in(
        ("keep-graph-false",(2301,1,1,root,public["seed"],0,0,0)),
        ("nonzero-reserved",(2301,1,1,root,public["seed"],1,1,0)),
        ("unknown-action",(2301,1,99,root,0,0,0,0))):
        run.call((command,),label="format-refusal-"+label,error=7);run.counts["format_refusals"]+=1
    for opcode in(217,218,220,221,2300):
        before=run.owner("legacy-family-"+str(opcode)+"-before",True)
        run.call(((opcode,1,1,root,public["seed"],1,0,0),),label="legacy-family-"+str(opcode)+"-refusal",error=7)
        need(run.owner("legacy-family-"+str(opcode)+"-after",True)==before,"complete original session-family guard remains effective")
        run.counts["legacy_family_refusals"]+=1
    parent=spec["left"];base=copy.deepcopy(next(g for g in spec["views"]if g["role"]==parent))
    control=dict(base,parent=parent);control["shape"][-1]=2;control["strides"][-1]=2
    controls=[("noncontiguous-child",217,control),("noncontiguous-child",220,control)]
    if len(cases.ancestors(spec,parent))-1==8:
        controls += [("depth9",family,dict(base,parent=parent))for family in(217,220)]
    for label,family,g in controls:
        raw=f.native.geometry(_view_geometry(spec,g));before=run.owner(label+"-"+str(family)+"-before",True)
        run.call(((2301,1,11 if family==217 else 7,public[parent],run.wire.Payload(raw),len(raw),0,0),),
            label=label+"-"+str(family)+"-refusal",error=7)
        need(run.owner(label+"-"+str(family)+"-after",True)==before,"entire Owner restored under every geometry/depth constructor refusal")
        run.counts["create_refusals"]+=1
    if"sum"in public:
        commands=[("nested-Add",(2301,1,12,public["sum"],public[spec["left"]],0,0,0))]
        raw=f.native.geometry(_view_geometry(spec,dict(base,parent=parent)))
        for family in(217,220):commands.append(("view-of-Add-"+str(family),(2301,1,11 if family==217 else 7,public["sum"],run.wire.Payload(raw),len(raw),0,0)))
        for label,command in commands:
            run.call((command,),label=label+"-bounded-refusal",error=7);run.counts["add_role_refusals"]+=1
    for event in row["events"]:
        action,label=event["action"],event["label"]
        if action=="backward":backward(f,run,public,state,event,label)
        elif action=="clear":clear_grad(f,run,public,state,event)
        elif action in("release","release-if-present"):
            if label in public:release(f,run,public,state,label)
            else:
                need(action=="release-if-present","only explicitly optional absent native role is skipped")
                run.structural.append(dict(label="native-absent-release-"+label,original_event_retained=True))
        elif action in("refused-backward","refused-create"):
            before,m,o,p,w,a=state_capture(f,run,public,state,"declared-domain-boundary-before")
            request=(2301,1,12,public[spec["left"]],public[spec["right"]],0,0,0)if action=="refused-create"else(
                2301,1,1,public["sum"],public["seed"],int(event["retain_graph"]),0,0)
            run.call((request,),label="declared-native-domain-boundary",error=7)
            after,m2,o2,p2,w2,a2=state_capture(f,run,public,state,"declared-domain-boundary-after")
            need(after==before and o2==o and p2==p and w2==w and a2==a,"entire Owner and every input, leaf gradient, edge and Hold remain exact after actual bounded refusal")
            if spec["refusal"]=="late_second_leaf_overflow":
                need(p["leaf0"]["gradient_node"]==0 and p["leaf1"]["gradient_node"]!=0,"first leaf remains unbound and preexisting second leaf gradient remains finite after later commit fails")
                run.structural.append(dict(label="two-leaf-late-overflow-full-rollback",both_leaf_witnesses={n:w[n]for n in cases.leaf_roles(spec)},
                    second_gradient_witness=w[state["active"]["leaf1"]],all_owner_bytes_equal=True))
            run.counts["domain_refusals"]+=1
            run.structural.append(dict(label="independent-actual-Torch-native-boundary",original_Torch_status=row["status"],
                original_Torch_error=event.get("torch_error"),native_status=7,native_refusal_is_not_Torch_refusal=True,
                mathematical_Torch_event_remains_complete_in_reference=True))
        expected=event if supported else project(event,state,public)
        observe(f,run,public,state,expected,"actual-"+action+"-"+label)
    need(not public and not state["alive_leaves"],"all public and graph-owned private source roles released")
    owner,m,o,p,w,audit=state_capture(f,run,public,state,"final-full-reclamation")
    need(not o and not p and not w,"complete8 live tables and descriptor arenas empty")
    views=len(spec["views"]);leaves=len(spec["leaves"]);has_add=int(spec["refusal"]!="forward_overflow")
    grads=2*leaves if supported else int(spec["refusal"]=="late_second_leaf_overflow")
    backs=sum(e["action"]=="backward"for e in cases.plan(spec))
    need(run.counts["backwards"]==run.counts["late_rollbacks"]==backs and run.counts["gradients_created"]==grads,"all predetermined successful calls, late transaction rollbacks and real new gradients")
    need(run.counts["views_created"]==run.counts["create_rollbacks"]==run.counts["chain_holds_reclaimed"]==views,"every actual mixed view edge and64-byte Hold created, rolled back and reclaimed")
    need(run.counts["adds_created"]==run.counts["add_create_rollbacks"]==run.counts["add_holds_reclaimed"]==has_add,"each actual two-edge Add and provenance Hold created, rolled back and reclaimed once")
    need(run.counts["tensors_retired"]==views+leaves+has_add+1+grads+int(spec["refusal"]=="stale_left"),"entire predetermined real Tensor lifetime population")
    retained=views if has_add else views-len({spec["left"],spec["right"]})
    need(run.counts["private_intermediates_retained"]==retained and run.counts["private_leaves_retained"]==leaves*has_add,"all and only graph-owned private parents and leaves survive public release")
    need(run.counts["private_leaf_backwards"]==int(supported)and run.counts["private_chain_backwards"]==2*int(supported),"both complete retained private-intermediate/leaf backward stages")
    need(run.counts["clears"]==run.counts["clear_rollbacks"]==int(supported)and run.counts["domain_refusals"]==int(not supported),"all clear and native-boundary events")
    need(run.counts["format_refusals"]==3 and run.counts["legacy_family_refusals"]==5
        and run.counts["add_role_refusals"]==3*has_add
        and run.counts["create_refusals"]==2+2*int(spec["topology"]=="common-tail8"),"all original role/family/format/depth controls")
    need(run.counts["snapshots"]==_expected_snapshots(spec),"whole independently planned native full17 observation count")
    return dict(index=spec["index"],name=spec["name"],implementation_domain=spec["implementation_domain"],actual_counts=run.counts,
        frames=len(run.frames),owners=len(run.owners),ordered_events=len(run.events),final_audit=audit,
        automatic_backward_executed=supported,actual_two_parent_Add=bool(has_add),actual_different_leaves=leaves==2,actual_shared_tail_once=True,
        all_real_Store_Version_binding_and_edge_lifetimes=True,all_duplicate_edges_preserved=True,original92_inputs_unchanged=True,
        native_allocator_faults_executed=False,retained_graph_only=True,full_pytorch_rewrite_complete=False)
