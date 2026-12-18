"""One complete leaf contract over live physical transport or all recorded bytes."""
import hashlib
import binding
import cases
import model

UNKNOWN = ((1<<64)-1,0,0,0,0,0,0,0)

def public(n, token, expected, label):
    actual,node=n.tensor(token)
    s,i=expected["snapshot"],expected["identity"]
    wanted=dict(dtype=s["dtype"],element_size=s["width"],shape=s["shape"],strides=s["strides"],
        numel=s["numel"],storage_bytes=s["storage_bytes"],storage_offset=s["offset"],
        version=s["version"],requires_grad=i["requires_grad"],is_leaf=i["is_leaf"],
        is_view=i["is_view"],history_present=i["grad_fn"] is not None,retains_grad=i["retains_grad"],
        logical=bytes.fromhex(s["logical_hex"]),storage=bytes.fromhex(s["physical_hex"]))
    n.check("whole actual Torch public value: "+label,actual,wanted)
    return node

def refusal(n, request, status, label, mappings=False):
    old_maps=n.s.maps() if mappings else None
    actual,records,before,after=n.issue(request)
    n.check(label+" status",actual,status)
    n.check(label+" empty response list",records,[])
    n.check(label+" complete Owner rollback",after,before)
    if mappings: n.check(label+" complete maps rollback",n.s.maps(),old_maps)
    return dict(label=label,status=actual,request_bytes=len(request),
        request_sha256=hashlib.sha256(request).hexdigest(),complete_owner_rollback=True,
        complete_mapping_rollback=mappings)

def execute(n, native, sample, reference):
    generator,rng=n.begin()
    state=model.Model(n.s.owner()["bytes"],native.Memory)
    controls=[]
    controls.append(refusal(n,cases.ad_factory(sample,suffix=UNKNOWN),4,"factory prefix",True))
    status,records,_,_=n.issue(cases.ad_factory(sample))
    n.check("new explicit F64 leaf factory accepted",status,0)
    n.check("one exact literal factory response",[r["opcode"] for r in records],[60029])
    leaf=records[0]["value"]
    state.register(n.s.owner()["bytes"],"leaf",reference["initial"],token=leaf)
    state.bind_gradient("leaf",None)
    state.observe(n,"factory")
    public(n,leaf,reference["initial"],"leaf")
    seeds=[]
    for index,recipe in enumerate(sample["seeds"]):
        token=n.create(4,[2],bytes.fromhex(recipe["physical_hex"]),False)
        seeds.append(token)
        state.register(n.s.owner()["bytes"],"seed"+str(index),reference["seeds_before"][index],token=token)
        state.observe(n,"seed"+str(index))
        public(n,token,reference["seeds_before"][index],"seed"+str(index))
    for index in range(2):
        n.one(93,leaf)
        n.check("leaf retain_grad query remains false",n.one(94,leaf)["value"],0)
        state.observe(n,"leaf-retain-noop"+str(index))
    gradient_tokens={}
    def backward(index, gradname, expected, existing=False):
        request=n.wire.packet([(57,leaf,seeds[index],0),UNKNOWN])
        controls.append(refusal(n,request,4,"backward%d prefix"%index,True))
        state.observe(n,"backward%d rollback"%index)
        n.one(57,leaf,seeds[index],0)
        raw=n.s.owner()["bytes"];memory=native.Memory(raw)
        leafnode=model.indexed(memory,state.known["leaf"]["index"])
        if existing:
            n.check("existing raw private gradient identity",
                    [leafnode[48],leafnode[49]],
                    [state.known[gradname]["index"],state.known[gradname]["incarnation"]])
            state.update(gradname,expected)
        else:
            state.register(raw,gradname,expected,index=leafnode[48])
            n.check("complete private binding incarnation",leafnode[49],state.known[gradname]["incarnation"])
            state.bind_gradient("leaf",gradname)
        state.observe(n,"backward%d private"%index)
        token=n.one(91,leaf)["value"]
        if existing:
            n.check("public existing gradient retains exact capability",token,gradient_tokens[gradname])
        else:
            state.publish(gradname,token);gradient_tokens[gradname]=token
        public(n,token,expected,"backward%d gradient"%index)
        public(n,leaf,reference["initial"],"backward%d leaf"%index)
        for seedindex,seed in enumerate(seeds):
            public(n,seed,reference["seeds_after"][seedindex],"unchanged seed")
        state.observe(n,"backward%d published"%index)
    backward(0,"gradient0",reference["results"][0]["gradient"])
    backward(1,"gradient0",reference["results"][1]["gradient"],True)
    controls.append(refusal(n,n.wire.packet([(92,leaf,0),UNKNOWN]),4,"clear prefix",True))
    state.observe(n,"clear rollback")
    n.one(92,leaf,0);state.bind_gradient("leaf",None)
    n.check("cleared actual gradient binding",n.one(91,leaf)["value"],0)
    state.observe(n,"first gradient survives clear")
    public(n,gradient_tokens["gradient0"],reference["results"][2]["after"]["held"][0],"held after clear")
    backward(2,"gradient1",reference["results"][3]["gradient"])
    if sample["lifetime"]=="private-gradient-republish":
        old=gradient_tokens["gradient1"]
        n.one(41,old);state.hide("gradient1")
        state.observe(n,"gradient remains privately owned")
        controls.append(refusal(n,n.wire.packet([(96,old,0)]),1,"hidden public gradient is stale"))
        controls.append(refusal(n,n.wire.packet([(91,leaf),UNKNOWN]),4,"private republish prefix",True))
        state.observe(n,"republish rollback")
        new=n.one(91,leaf)["value"]
        state.publish("gradient1",new);gradient_tokens["gradient1"]=new
        public(n,new,reference["results"][4]["private"]["republished_gradient"],"republished same private TensorImpl")
        state.observe(n,"same gradient republished with new public capability")
    else:
        n.one(92,leaf,0);state.bind_gradient("leaf",None)
        state.observe(n,"second gradient survives clear")
    controls.append(refusal(n,n.wire.packet([(41,leaf),UNKNOWN]),4,"source drop prefix",True))
    state.observe(n,"source drop rollback")
    n.one(41,leaf);state.drop("leaf")
    state.observe(n,"source released with both gradients held")
    controls.append(refusal(n,n.wire.packet([(96,leaf,0)]),1,"released source capability"))
    for name,expected in zip(("gradient0","gradient1"),reference["results"][4]["held_after_leaf_release"]):
        public(n,gradient_tokens[name],expected,"whole gradient after source release")
    for name,token in [(name,gradient_tokens[name]) for name in ("gradient0","gradient1")]+[
            ("seed"+str(i),token) for i,token in enumerate(seeds)]:
        n.one(41,token);state.drop(name)
        state.observe(n,"released "+name)
        controls.append(refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    n.end(generator,rng)
    final=state.finish(n)
    prefix=sum(c["status"]==4 for c in controls);stale=sum(c["status"]==1 for c in controls)
    expected_controls=7 if sample["lifetime"]=="private-gradient-republish" else 6
    n.check("complete successful-prefix rollback population",prefix,expected_controls)
    n.check("complete old/stale capability population",stale,expected_controls)
    return dict(id=sample["id"],input_sha256=cases.digest(sample),
        actual_reference_events=5,actual_backward_calls=3,actual_leaf_retain_noops=2,
        whole_actual_gradient_objects=2,successful_prefix_rollbacks=prefix,stale_capability_refusals=stale,
        controls=controls,complete_owner_contract=final,checks=n.checks,
        host_expected_gradient_arithmetic=False,original_refusal_predicate_modified=False,
        any_whole_historical_group_qualification_transferred=False)

def legacy_probe(n,native,sample,reference,original_functions,original_proofs):
    """Execute the original status5 assertion unchanged; retain its real FAIL and release safely."""
    generator,rng=n.begin()
    state=model.Model(n.s.owner()["bytes"],native.Memory)
    captured=[]
    class TraceOriginal:
        wire=n.wire
        def issue(self,request):
            result=n.issue(request);captured.append((request,result))
            return result
        def check(self,label,actual,expected): return n.check(label,actual,expected)
    failure=None
    try:
        original_functions[sample["packet"]](TraceOriginal())
    except ValueError as exc:
        failure=dict(type=type(exc).__name__,message=str(exc))
    binding.need(len(captured)==1,"exact one original factory request executed")
    request,(status,records,before,after)=captured[0]
    n.check("entire original factory packet",request,cases.factory(sample))
    binding.need(status==0 and len(records)==1 and records[0]["opcode"]==97
                 and failure is not None, "original status5 assertion actually fails on current F64 capability")
    token=records[0]["value"]
    state.register(after["bytes"],"leaf",reference["initial"],token=token)
    state.bind_gradient("leaf",None)
    state.observe(n,"historical original predicate failed; complete new leaf contract")
    public(n,token,reference["initial"],"historical original request accepted")
    n.one(41,token);state.drop("leaf");state.observe(n,"historical probe leaf released")
    n.end(generator,rng);final=state.finish(n)
    return dict(id=sample["packet"],status="FAIL_ORIGINAL_F64_REFUSAL_PREDICATE_RETAINED",
        expected_native_status=5,actual_native_status=status,original_predicate_failure=failure,
        original_predicate=original_proofs[sample["packet"]],request_sha256=binding.sha(request),
        source_and_assertion_unchanged=True,whole_old_group_executed=False,
        successor_numerical_qualification_transferred=False,
        complete_explicit_successor_structure_and_release=final,checks=n.checks)
