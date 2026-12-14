#!/usr/bin/env python3
"""Same-image probes of bounded automatic220 and every retained explicit VJP entry."""
import collections
import copy

POSITIVE_INDICES = (1,59,61,119)
STALE_SOURCES = ((0,127),(60,135))
OPCODES = (212,213,214,215,216)

def need(ok,message):
    if not ok:
        raise AssertionError(message)

def owned(g,f,run,handles,state,label,output=None):
    owner=run.owner(label,True)
    memory=f.observe.Memory(owner["bytes"])
    objects,physical=g.all_owned(f,memory,handles,state)
    if output is not None:
        need(output not in objects.values(),"new independent explicit result")
        objects["mixed-output"]=output
        physical["mixed-output"]=memory.tensor(output)
    audit=f.retained.audit_memory(memory,objects,physical)
    witnesses=f.retained.full_witnesses(memory,objects)
    return owner,memory,objects,physical,witnesses,audit

def explicit_probe(g,f,run,row,handles,state,label,opcode,phase):
    need(state["base_public"],"explicit VJP receives its still-public base handle")
    before,m,objects,p,w,a=owned(g,f,run,handles,state,label+"-before")
    bound=p["base"]["gradient_node"]
    need(bool(bound)==(phase!="cleared"),"exact attached or explicitly cleared gradient phase")
    request=(166 if opcode==212 else opcode,1,1,handles["view"],state["base"],handles["seed"],0,0)
    late=(220,1,99,handles["view"],0,0,0,0)
    run.call((request,late),label=label+"-late-rollback",error=7)
    need(run.owner(label+"-rollback-complete-owner",True)==before,
         "full Owner, public identity and leaf gradient binding survive the late VJP failure")
    result=run.call((request,),label=label+"-committed")
    need(len(result)==1 and result[0]["opcode"]==request[0] and not result[0]["payload"],
         "one real explicit VJP result in the declared routed entry")
    output=result[0]["value"]
    need(output not in (0,*objects.values()),"distinct explicit result Tensor")
    after,am,ao,ap,aw,aa=owned(g,f,run,handles,state,label+"-output-owner",output)
    need({n:aw[n] for n in objects}==w,
         "explicit export preserves every original base/view/seed/bound-or-unbound-grad owned byte")
    produced=ap["mixed-output"]
    need(all(produced["storage"]!=v["storage"] and produced["version_handle"]!=v["version_handle"]
         for n,v in ap.items() if n!="mixed-output"),
         "explicit export independently owns its complete Storage and Version")
    decoded,_=g.capture(am,output,"seed",state)
    first=row["stages"][1]
    need(first["label"]=="backward1" and first["leaf_grad_role"]=="grad0",
         "fresh actual first automatic contribution")
    expected=copy.deepcopy(first["images"]["grad0"])
    need(expected["version"]==1,"fresh actual first committed gradient Version")
    expected["version"]=0
    mathematical=g.model.grad_snapshot(row["spec"],g.model.scatter(row["spec"]),0)
    g.model.compare_images({"explicit":decoded},{"explicit":expected},label+"-fresh-contribution-and-export-Version")
    g.model.compare_images({"explicit":decoded},{"explicit":mathematical},label+"-independent-integer-scatter")
    replies=run.call(((147,1,2,output,0,0,0,0),(147,1,3,output,0,0,0,0)),
                     label=label+"-whole-public17",readonly=True)
    f.setup.query_metadata(replies[0],replies[1],output,decoded,produced,"export_grad",label)
    g.check_ack(run.call(((147,1,5,output,0,0,0,0),),label=label+"-release-output"))
    released,rm,ro,rp,rw,ra=owned(g,f,run,handles,state,label+"-after-release")
    need(ro==objects and rw==w,
         "the whole original object graph and every prior owned byte survive temporary export/release")
    node=rm.node(produced["node"])
    need(f.retained.raw_slot(rm,1,output)[1]==0 and node[25]==node[30]==node[38]==0,
         "the actual temporary Tensor and descriptor are reclaimed")
    hold=produced["geometry_hold"]
    geometry_storage=aw["mixed-output"]["geometry_hold"][2]
    retired=dict(tensor=list(f.retained.raw_slot(rm,1,output)),descriptor=list(node),
        geometry_hold=list(f.retained.raw_slot(rm,6,hold)),
        geometry_storage=list(f.retained.raw_slot(rm,2,geometry_storage)),
        storage=list(f.retained.raw_slot(rm,2,produced["storage"])),
        version=list(f.retained.raw_slot(rm,3,produced["version_handle"])))
    need(all(retired[n][1]==0 for n in ("geometry_hold","geometry_storage","storage","version")),
         "all independent temporary geometry/Storage/Version allocations are reclaimed")
    run.mixed_counts["explicit_exports"]+=1
    run.mixed_counts["explicit_late_rollbacks"]+=1
    run.mixed_counts["explicit_releases"]+=1
    run.mixed_counts["explicit_full17_snapshots"]+=1
    run.mixed_counts["opcode"+str(opcode)]+=1
    run.mixed_counts["cleared_binding_exports"]+=int(phase=="cleared")
    run.mixed_counts["attached_binding_exports"]+=int(phase!="cleared")
    run.structural.append(dict(label=label,kind="mixed220-and-explicit-VJP",opcode=opcode,phase=phase,
        original_owned_witnesses=w,output_physical=produced,output_complete17=decoded,
        actual_fresh_first_gradient=first["images"]["grad0"],
        expected_export_derivation="all first-gradient fields unchanged except export Version1->0",
        independent_integer_scatter_all17=mathematical,output_owned_witness=aw["mixed-output"],
        retired=retired,final_owned_witnesses=rw,final_audit=ra,
        before_owner_sha256=g.support.sha(before["bytes"]),
        after_release_owner_sha256=g.support.sha(released["bytes"])))

def positive(g,f,run,row):
    need(row["spec"]["index"] in POSITIVE_INDICES and row["spec"]["implementation_domain"]=="supported",
         "the exact four declared complete lifecycle traces")
    original_backward,original_clear=g.backward,g.clear_grad
    run.mixed_counts=collections.Counter(dict(explicit_exports=0,explicit_late_rollbacks=0,
        explicit_releases=0,explicit_full17_snapshots=0,cleared_binding_exports=0,
        attached_binding_exports=0,private_leaf_backwards_preserved=0,stale_backward_refusals=0,
        clear_late_rollbacks=0,**{"opcode"+str(op):0 for op in OPCODES}))
    def backward(*args,**kwargs):
        original_backward(*args,**kwargs)
        _,_,handles,state,stage,label=args
        if kwargs.get("private",False):
            need(not state["base_public"],"original private-leaf automatic path is preserved")
            run.mixed_counts["private_leaf_backwards_preserved"]+=1
            return
        for opcode in OPCODES:
            explicit_probe(g,f,run,row,handles,state,label+"-explicit"+str(opcode),opcode,stage["label"])
    def clear(*args,**kwargs):
        original_clear(*args,**kwargs)
        _,_,handles,state,_=args
        for opcode in OPCODES:
            explicit_probe(g,f,run,row,handles,state,"cleared-explicit"+str(opcode),opcode,"cleared")
    try:
        g.backward=backward
        g.clear_grad=clear
        final=g.execute_case(f,run,row)
    finally:
        g.backward,g.clear_grad=original_backward,original_clear
    need(g.backward is original_backward and g.clear_grad is original_clear,
         "exact original automatic gate functions restored")
    count=3+2*int(row["spec"]["clear_grad"])
    need(run.mixed_counts["explicit_exports"]==run.mixed_counts["explicit_late_rollbacks"]
         ==run.mixed_counts["explicit_releases"]==run.mixed_counts["explicit_full17_snapshots"]==5*count,
         "every original public backward phase and each declared clear invokes all five entries")
    need(all(run.mixed_counts["opcode"+str(op)]==count for op in OPCODES),
         "complete same-image five-entry denominator")
    final.update(kind="full-original-lifecycle-with-explicit-probes",original_recipe_index=row["spec"]["index"],
        mixed_counts=dict(run.mixed_counts),all_original_automatic_gate_predicates_reexecuted=True)
    return final
def stale(g,f,run,row,stale_row,index):
    spec=row["spec"]
    need((spec["index"],stale_row["spec"]["index"]) in STALE_SOURCES,
         "two declared original supported/stale input pairs")
    need(spec["base"]==stale_row["spec"]["base"] and spec["view"]==stale_row["spec"]["view"]
         and spec["seed"]==stale_row["spec"]["seed"],
         "entire actual input descriptors and all bytes match the two fresh reference records")
    g.model.validate_record(row,spec)
    g.model.validate_record(stale_row,stale_row["spec"])
    run.counts=dict(snapshots=0,backwards=0,late_rollbacks=0,private_leaf_backwards=0,
        gradients_created=0,clears=0,domain_refusals=0,format_refusals=0,tensors_retired=0)
    run.view_counts={}
    run.vjp_counts={}
    run.mixed_counts=collections.Counter(dict(explicit_exports=0,explicit_late_rollbacks=0,
        explicit_releases=0,explicit_full17_snapshots=0,cleared_binding_exports=0,
        attached_binding_exports=0,private_leaf_backwards_preserved=0,stale_backward_refusals=0,
        clear_late_rollbacks=0,**{"opcode"+str(op):0 for op in OPCODES}))
    h,state=f.setup.begin_case(run,dict(spec=spec,original=dict(spec=spec,before=row["stages"][0]["images"])))
    handles={"view":h["input"],"seed":h["seed"]}
    g.observe(f,run,handles,state,row["stages"][0],"mixed-stale-before")
    g.backward(f,run,handles,state,row["stages"][1],"mixed-stale-first-backward")
    before,m,objects,p,w,a=owned(g,f,run,handles,state,"mixed-bound-before-mutation")
    need(p["base"]["gradient_node"]==p["grad0"]["node"] and p["grad0"]["version"]==1,
         "mutation occurs after a real leaf binding and first committed gradient")
    word=0x3c00 if spec["base"]["dtype"]==5 else 0x3f80
    g.check_ack(run.call(((163,1,1,state["base"],word,1,0,0),),label="mixed-bound-leaf-fill"))
    after,am,ao,ap,aw,aa=owned(g,f,run,handles,state,"mixed-bound-after-mutation")
    expected=copy.deepcopy(w)
    images=stale_row["stages"][0]["images"]
    for role in ("base","view"):
        expected[role]["data_hex"]=images[role]["physical_hex"]
        expected[role]["version_row"][2]+=1
    need(aw==expected and ap["base"]["version"]==ap["view"]["version"]==1
         and ap["view"]["attr_version"]==0 and ap["grad0"]["version"]==1,
         "bound-leaf fill changes only original shared data/Version and leaves saved edge and gradient intact")
    comparison=dict(images=copy.deepcopy(images),leaf_grad_role="grad0")
    comparison["images"]["grad0"]=copy.deepcopy(row["stages"][1]["images"]["grad0"])
    comparison["relations"]=g.model.relation_map(comparison["images"],False)
    comparison["weak_liveness"]={n:True for n in comparison["images"]}
    g.observe(f,run,handles,state,comparison,"mixed-bound-mutated-inputs",query=False)
    owner_before=run.owner("mixed-before-stale-refusal",True)
    run.call(((220,1,1,handles["view"],handles["seed"],1,0,0),),
             label="mixed-bound-stale-backward-refusal",error=7)
    need(run.owner("mixed-after-stale-refusal",True)==owner_before,
         "stale backward preserves all existing bound gradient data, Version, identity and complete Owner")
    run.mixed_counts["stale_backward_refusals"]+=1
    run.call(((220,1,3,state["base"],0,0,0,0),(220,1,99,handles["view"],0,0,0,0)),
             label="mixed-clear-then-late-failure",error=7)
    need(run.owner("mixed-after-clear-rollback",True)==owner_before,
         "late failure after clear restores the whole leaf binding and exact gradient retain")
    run.mixed_counts["clear_late_rollbacks"]+=1
    run.structural.append(dict(label="mixed-bound-gradient-and-stale-Version",original_index=spec["index"],
        actual_stale_reference_index=stale_row["spec"]["index"],original_bound_witnesses=w,
        mutated_bound_witnesses=aw,combined_reference_images=comparison,
        reference_derivation="fresh stale input17 plus fresh actual first-gradient17; no new automatic support claim",
        all_leaf_binding_gradient_data_and_Version_unchanged_on_refusal=True))
    for role in ("view","base","seed","grad0"):
        g.release(f,run,handles,state,role)
        if "grad0" in handles:
            owner,m,objects,p,w,a=owned(g,f,run,handles,state,"mixed-grad-survivor-after-"+role)
            value,_=g.capture(m,handles["grad0"],"grad0",state)
            g.model.compare_images({"grad0":value},{"grad0":row["stages"][1]["images"]["grad0"]},
                                   "public gradient survives stale view/leaf release")
    last,m,objects,p,w,a=owned(g,f,run,handles,state,"mixed-stale-final-reclamation")
    need(not handles and not state["base_alive"] and not objects and not p and not w,
         "every real Tensor/Storage/Version/geometry role reclaimed")
    need(run.counts["backwards"]==run.counts["late_rollbacks"]==run.counts["gradients_created"]==1
         and run.counts["tensors_retired"]==4,"entire bounded stale-control execution plan")
    return dict(index=index,name="bound-gradient-stale-Version-dtype"+str(spec["base"]["dtype"]),
        kind="bound-gradient-then-real-Version-mutation",original_recipe_index=spec["index"],
        actual_stale_reference_index=stale_row["spec"]["index"],actual_counts=run.counts,
        mixed_counts=dict(run.mixed_counts),frames=len(run.frames),owners=len(run.owners),
        ordered_events=len(run.events),final_audit=a,automatic_backward_executed=True,
        real_leaf_grad_binding=True,retained_graph_only=True,native_allocator_faults_executed=False,
        full_pytorch_rewrite_complete=False)

def plan(rows):
    need(len(rows)==136 and [r["spec"]["index"] for r in rows]==list(range(136)),
         "all136 complete original fresh reference rows remain present")
    result=[dict(index=i,kind="positive",row=rows[i]) for i in POSITIVE_INDICES]
    result.extend(dict(index=136+j,kind="stale",row=rows[source],stale_row=rows[control])
                  for j,(source,control) in enumerate(STALE_SOURCES))
    need([x["index"] for x in result]==[1,59,61,119,136,137],"fixed separate six-case integration plan")
    return result

def execute(g,f,run,item):
    if item["kind"]=="positive":
        return positive(g,f,run,item["row"])
    need(item["kind"]=="stale","declared integration case kind")
    return stale(g,f,run,item["row"],item["stale_row"],item["index"])

def totals(children):
    need(len(children)==6 and [x["geometry_index"] for x in children]==[1,59,61,119,136,137],
         "every declared independent integration case")
    count=collections.Counter()
    for child in children:
        count.update(child["final"]["mixed_counts"])
    expected=dict(explicit_exports=80,explicit_late_rollbacks=80,explicit_releases=80,
        explicit_full17_snapshots=80,cleared_binding_exports=10,attached_binding_exports=70,
        private_leaf_backwards_preserved=4,stale_backward_refusals=2,clear_late_rollbacks=2,
        **{"opcode"+str(op):16 for op in OPCODES})
    need(dict(count)==expected,"all five entry points at every planned attached/cleared gradient phase")
    need(sum(c["final"]["actual_counts"]["backwards"] for c in children)==20
         and sum(c["final"]["actual_counts"]["clears"] for c in children)==2,
         "all original automatic repeat/clear/private-leaf paths plus both Version controls")
    return dict(mixed_counts=dict(count),frames=sum(c["frames"] for c in children),
        owner_observations=sum(c["owner_observations"] for c in children),
        ordered_events=sum(c["final"]["ordered_events"] for c in children),
        integration_cases=6,explicit_output_fields=17*count["explicit_full17_snapshots"])
