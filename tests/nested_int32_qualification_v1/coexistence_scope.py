def all_owned(f,m,public,state):
    spec=state["spec"];view_roles={n for n in public if n.startswith("v")}
    live=set()
    for name in view_roles:live.update(cases.ancestors(spec,name)[:-1])
    names=sorted(live,key=lambda n:int(n[1:]))
    alive=bool(names)or"base"in public;state["base_alive"]=alive;state["base_public"]="base"in public
    owned={};physical={}
    if alive:
        owned["base"]=state["base"];physical["base"]=m.base(state["base"],public=state["base_public"]);b=physical["base"]
        incoming=sum(spec["views"][int(n[1:])]["parent"]<0 for n in names)
        need(b["graph_incoming"]==incoming and b["viewinfo_incoming"]==len(names)and b["total_incoming"]==incoming+len(names),
             "exact separate immediate leaf edges and every live ViewInfo retain")
        need(b["offset"]==0 and b["storage_bytes"]==2*b["numel"],"complete bounded leaf storage")
    for name in names:
        i=int(name[1:]);g=spec["views"][i];token=state["views"][i];owned[name]=token
        v=m.view(token,public=name in public,base_public=state["base_public"]);physical[name]=v
        parent_role="base"if g["parent"]<0 else"v"+str(g["parent"]);parent=physical[parent_role]
        need(v["depth"]==cases.depth(spec,name)and v["graph_parent"]==parent["node"]and v["chain_words"][5]==parent["incarnation"],
             "each actual immediate parent edge, depth and incarnation")
        incoming=sum(spec["views"][int(child[1:])]["parent"]==i for child in names)
        need(v["graph_incoming"]==0 and v["total_incoming"]==incoming,"exact current number of real child retains")
        delta=v["offset"]-parent["offset"]
        need(0<=delta<=parent["numel"]-v["numel"],"every child lies inside its immediate parent's visible interval")
        magic=0x4849414358323137 if g["family"]==217 else 0x4849414348323231
        need(v["chain_words"][0]==magic and v["chain_words"][7]==physical["base"]["node"],
             "exact per-node creator provenance and common ultimate leaf")
    for name,token in public.items():
        if name=="base"or name.startswith("v"):continue
        owned[name]=token;physical[name]=m.gradient(token,public=True)if name.startswith("grad")else m.tensor(token)
    bound=physical.get("base",{}).get("gradient_node",0)
    if bound:
        same=[n for n,p in physical.items()if p["node"]==bound]
        if same:need(len(same)==1 and same[0].startswith("grad"),"exact public bound gradient")
        else:
            node=m.node(bound);owned["pending"]=node[24];physical["pending"]=m.gradient(node[24],public=False)
    for name,p in physical.items():
        need(p["strides"]==cases.strides(p["shape"]),"canonical full geometry including every singleton axis")
        if name.startswith("grad")or name=="pending":need(p["gradient_references"]==int(p["node"]==bound),"all and only common leaf gradient retains")
    need(len(set(owned.values()))==len(owned),"distinct actual owned Tensor roles")
    return owned,physical

def execute_case(f,run,row):
    spec=row["spec"];supported=spec["implementation_domain"]=="supported";model.validate_record(row,spec)
    keys=("snapshots","backwards","late_rollbacks","private_leaf_backwards","private_chain_backwards","gradients_created","clears","domain_refusals","format_refusals","tensors_retired","views_created","create_rollbacks","create_refusals","private_intermediates_retained","chain_holds_reclaimed","coexistence_successes","coexistence_late_rollbacks",
          "coexistence_views_created","coexistence_views_reclaimed","coexistence_empty_grad_queries")
    run.counts=dict.fromkeys(keys,0);public,state=setup(f,run,spec);root=public[state["root"]]
    for label,command in(("keep-graph-false",(2300,1,1,root,public["seed"],0,0,0)),("nonzero-reserved",(2300,1,1,root,public["seed"],1,1,0)),("unknown-action",(2300,1,99,root,0,0,0,0))):
        run.call((command,),label="format-refusal-"+label,error=7);run.counts["format_refusals"]+=1
    # This is a new independently counted coexistence population. The original
    # MODE223 refusal loop is retained verbatim in the source-inverse evidence.
    for opcode in (217,218,220,221):
        label="coexistence-"+str(opcode)
        before,m,owned,physical,w,audit=state_capture(f,run,public,state,label+"-before")
        if opcode in (217,220):
            request=(opcode,1,2,public["base"],0,0,0,0)
            result=run.call((request,),label=label+"-successful-empty-gradient-query",readonly=True)
            need(len(result)==1 and result[0]["value"]==0 and not result[0]["payload"],
                 "both legacy gradient entries inspect the same unbound leaf beside the mixed graph")
            after_query=run.owner(label+"-successful-query-owner",True)
            need(after_query["length"]==before["length"] and after_query["bytes"]==before["bytes"]
                 and after_query["live"]==before["live"]==1,
                 "entire live Owner bytes and length unchanged by the successful read-only query")
            # A successful frame may commit an identical Owner at a new address.
            # The subsequent refused frame must retain this exact committed Owner,
            # including its current pointer, not the previous successful frame's pointer.
            rollback_before=after_query
            run.counts["coexistence_empty_grad_queries"]+=1
        else:
            g=spec["views"][0]
            raw=f.native.geometry(view_constructor(spec,g))
            request=(opcode,1,1 if opcode==218 else 7,public["base"],run.wire.Payload(raw),len(raw),0,0)
            result=run.call((request,),label=label+"-successful-real-view-create")
            h=result[0]["value"]
            need(len(result)==1 and h not in (0,*owned.values()) and not result[0]["payload"],
                 "one distinct actual legacy view created while both tagged provenance families remain live")
            live=run.owner(label+"-live-view-owner",True);lm=f.observe.Memory(live["bytes"])
            lp={}
            for name,token in owned.items():
                lp[name]=(lm.base(token,public=True)if name=="base"else
                          lm.view(token,public=True,base_public=True)if name.startswith("v")else lm.tensor(token))
            extra=(lm._ad_layout(h)if opcode==218 else lm.view(h,public=True,base_public=True))
            node=lm.node(extra["node"]);base=lp["base"]
            need(node[4]==node[9]==node[25]==node[30]==node[38]==node[51]==node[83]==1
                 and node[5]==44 and node[6]==node[80]==base["node"]
                 and node[81]==base["incarnation"] and node[82]==base["version"]
                 and node[11]==node[26]==0,
                 "actual public view has one immediate retained leaf edge and exact current Version/UID")
            need(extra["dtype"]==base["dtype"] and extra["shape"]==g["shape"]
                 and extra["strides"]==g["strides"] and extra["offset"]==g["storage_offset_elements"]
                 and extra["storage"]==base["storage"] and extra["version_handle"]==base["version_handle"],
                 "the entire real legacy view geometry and shared Storage/Version match the request")
            if opcode==218:
                need(node[34]==0 and all(node[i]==0 for i in f.observe.original.VIEW_ZERO_WORDS),
                     "legacy217 view remains untagged with all original unassigned fields zero")
            else:
                need(extra["depth"]==1 and extra["chain_words"][0]==0x4849414348323231,
                     "legacy220 view retains its original complete64-byte provenance contract")
            transient=dict(owned,coexistence=h);lp["coexistence"]=extra
            transient_audit=audit_memory(f,lm,transient,lp)
            live_w=witnesses(f,lm,transient,lp)
            for name,prior in w.items():
                expected=copy.deepcopy(prior)
                if name=="base":
                    expected["descriptor"][11]+=1
                    expected["descriptor"][75]+=1
                    expected["descriptor"][26]+=2
                if physical[name]["storage"]==physical["base"]["storage"]:expected["data_row"][5]+=1
                if physical[name]["version_handle"]==physical["base"]["version_handle"]:expected["version_row"][3]+=1
                need(live_w[name]==expected,
                     "successful legacy construction changes only exact existing graph, ViewInfo and Storage/Version retains")
            # The unchanged WireAdapter maps logical165 to native211 and back.
            release_request=(165,1,4,h,0,0,0,0)if opcode==218 else(opcode,1,10,h,0,0,0,0)
            check_ack(run.call((release_request,),label=label+"-release-real-legacy-view"))
            rollback_before,rm,ro,rp,rw,ra=state_capture(f,run,public,state,label+"-reclaimed-view-owner")
            need(rw==w and ro==owned and rp==physical,
                 "all existing complete mixed-graph witnesses and live roles return exactly after legacy reclamation")
            retired=rm.node(extra["node"])
            need(f.retained.raw_slot(rm,1,h)[1]==0 and retired[25]==retired[30]==retired[38]==0
                 and f.retained.raw_slot(rm,6,extra["geometry_hold"])[1]==0
                 and f.retained.raw_slot(rm,2,live_w["coexistence"]["geometry_hold"][2])[1]==0,
                 "successful legacy view Tensor and entire geometry Hold/Storage are actually reclaimed")
            if opcode==221:
                need(f.retained.raw_slot(rm,6,extra["chain_hold"])[1]==0
                     and f.retained.raw_slot(rm,2,extra["chain_storage"])[1]==0,
                     "legacy220 graph metadata Hold and Storage are actually reclaimed")
            run.counts["coexistence_views_created"]+=1
            run.counts["coexistence_views_reclaimed"]+=1
            run.structural.append(dict(label=label+"-complete-physical-lifecycle",
                live_view=live_w["coexistence"],live_audit=transient_audit,reclaimed_audit=ra))
        late=(2300,1,99,public["base"],0,0,0,0)
        run.call((request,late),label=label+"-successful-operation-then-late-error",error=7)
        need(run.owner(label+"-late-complete-owner",True)==rollback_before,
             "the same admitted legacy operation followed by an unrelated late error restores the entire Owner")
        run.counts["coexistence_successes"]+=1
        run.counts["coexistence_late_rollbacks"]+=1
    for event in row["events"]:
        action,label=event["action"],event["label"]
        if not supported and label.startswith("grad"):continue
        if "root"in event:state["root"]=event["root"]
        if action=="backward":backward(f,run,public,state,event,label,private="base"not in public)
        elif action=="clear":clear_grad(f,run,public,state,event)
        elif action in("release","release-if-present"):release(f,run,public,state,label)
        elif action=="refused-backward":
            run.call(((2300,1,1,public[state["root"]],public["seed"],1,0,0),),label="declared-native-domain-refusal",error=7)
            result=run.call(((2300,1,2,public["base"],0,0,0,0),),label="refusal-does-not-bind-gradient",readonly=True)
            need(result[0]["value"]==0 and not result[0]["payload"],"refused seed or stale graph never binds a gradient")
            run.counts["domain_refusals"]+=1
            run.structural.append(dict(label="independent-Torch-native-scope",Torch_status=row["status"],Torch_error=row.get("torch_error"),native_status=7,native_refusal_is_not_Torch_refusal=True))
        observe(f,run,public,state,event if supported else project(event),"actual-"+action+"-"+label)
    need(not public and not state["base_alive"],"all public and graph-owned private Tensor roles released")
    owner,m,o,p,w,audit=state_capture(f,run,public,state,"final-complete-reclamation")
    need(not o and not p and not w,"all8 live tables and descriptor arenas empty after full reclamation")
    views=len(spec["views"]);grads=2 if supported else 0
    backwards=sum(e["action"]=="backward"for e in cases.plan(spec))
    need(run.counts["backwards"]==run.counts["late_rollbacks"]==backwards and run.counts["gradients_created"]==grads,
         "whole predetermined backward/new-grad/late rollback population")
    need(run.counts["views_created"]==run.counts["create_rollbacks"]==run.counts["chain_holds_reclaimed"]==views,
         "every actual edge and graph Hold created, rolled back and reclaimed")
    need(run.counts["private_intermediates_retained"]==views-len(spec["roots"])and run.counts["tensors_retired"]==views+2+grads+int(spec["refusal"]=="stale_view_version"),
         "all private parent and final actual Tensor lifetimes")
    need(run.counts["format_refusals"]==3 and run.counts["coexistence_successes"]==4
         and run.counts["coexistence_late_rollbacks"]==4 and run.counts["coexistence_views_created"]==2
         and run.counts["coexistence_views_reclaimed"]==2 and run.counts["coexistence_empty_grad_queries"]==2
         and run.counts["domain_refusals"]==int(not supported)
         and run.counts["create_refusals"]==3+2*int(spec["topology"]=="alternating8"),"exact original format/domain/depth refusals and independently counted successful coexistence/rollback population")
    return dict(index=spec["index"],name=spec["name"],implementation_domain=spec["implementation_domain"],actual_counts=run.counts,
        frames=len(run.frames),owners=len(run.owners),ordered_events=len(run.events),final_audit=audit,
        automatic_backward_executed=supported,real_leaf_grad_binding=supported,actual_immediate_parent_edges=views,
        explicit_per_node_provenance=True,mixed_single_parent_graph=True,retained_graph_only=True,
        new_coexistence_controls=4,original_mode223_family_refusals_transferred=False,
        native_allocator_faults_executed=False,full_pytorch_rewrite_complete=False)
