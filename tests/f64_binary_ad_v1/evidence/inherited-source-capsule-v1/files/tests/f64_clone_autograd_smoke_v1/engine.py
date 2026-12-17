"""First real F64 clone/backward diagnostic with literal Torch expected values."""
import binding
import model
import reader

UNKNOWN=((1<<64)-1,0,0,0,0,0,0,0)


def original_engine():
    path=binding.ROOT/"tests/common2699_f64_factory_successor_v1/engine.py"
    binding.read(path,"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
    return binding.load(path,"f64_clone_original_public_and_refusal_predicates")


def execute(n,native,sample,actual):
    old=original_engine();generator,rng=n.begin();state=model.Model(n.s.owner()["bytes"],native.Memory)
    controls=[];held={};initial=reader.clean(actual["initial"]["leaf"]);target_value=reader.clean(actual["initial"]["target"])
    leaf=n.create(4,initial["snapshot"]["shape"],bytes.fromhex(initial["snapshot"]["physical_hex"]),True)
    state.register(n.s.owner()["bytes"],"leaf",initial,token=leaf);state.bind("leaf",None)
    state.observe(n,"initial complete F64 leaf");old.public(n,leaf,initial,"literal leaf")
    command=(18,leaf) if sample["opcode"]==18 else (143,leaf,sample["memory_format"])
    controls.append(old.refusal(n,n.wire.packet([command,UNKNOWN]),4,"actual clone allocated prefix",True))
    state.observe(n,"clone prefix whole rollback")
    clone=n.one(*command)["value"]
    raw=n.s.owner()["bytes"];memory=native.Memory(raw);node=memory.node(clone);parent=memory.node(leaf)
    n.check("native forward actually creates op17 with gradient edge",[node[4],node[5],node[6],node[7],node[9],node[10]],
            [1,17,parent[8],0,1,0])
    n.check("native forward actually retains the direct leaf",[parent[11],parent[26]],[1,1])
    n.check("native forward owns independent Tensor Storage Version",[clone!=leaf,node[27]!=parent[27],node[28]!=parent[28]],[True]*3)
    forward=dict(clone_descriptor=list(node),parent_descriptor=list(parent),owner_sha256=binding.sha(raw))
    n.one(93,clone);n.check("actual clone retain flag",n.one(94,clone)["value"],1)
    state.register(n.s.owner()["bytes"],"clone",target_value,token=clone,parent="leaf");state.bind("clone",None)
    state.observe(n,"complete real op17 forward and retained row");old.public(n,clone,target_value,"actual clone")
    seeds=[]
    for index,value in enumerate(actual["held_seeds_before"]):
        expected=reader.clean(value);token=n.create(4,expected["snapshot"]["shape"],bytes.fromhex(expected["snapshot"]["physical_hex"]),False)
        name="seed%d"%index;seeds.append(token);state.register(n.s.owner()["bytes"],name,expected,token=token)
        old.public(n,token,expected,name);state.observe(n,"complete held seed%d"%index)
    records=[]
    for index,event in enumerate((0,1,3)):
        if index==2:
            for name,token in (("leaf",leaf),("clone",clone)):
                controls.append(old.refusal(n,n.wire.packet([(92,token,0),UNKNOWN]),4,"clear "+name+" prefix",True))
                state.observe(n,"complete clear rollback "+name)
                n.one(92,token,0);state.bind(name,None);n.check("actual binding cleared",n.one(91,token)["value"],0)
                state.observe(n,"held previous gradient survives clear "+name)
        seed=seeds[index] if seeds else 0
        controls.append(old.refusal(n,n.wire.packet([(57,clone,seed,0),UNKNOWN]),4,"backward%d prefix"%index,True))
        state.observe(n,"complete identity backward rollback%d"%index)
        n.one(57,clone,seed,0)
        raw=n.s.owner()["bytes"];memory=native.Memory(raw)
        for owner,token,kind in (("leaf",leaf,"leaf_gradient"),("clone",clone,"target_gradient")):
            expected=reader.clean(actual["results"][event]["after"][kind])
            descriptor=memory.node(token)
            name=("leaf-gradient0" if index<2 else "leaf-gradient1") if owner=="leaf" else "clone-gradient%d"%index
            if owner=="leaf" and index==1:
                n.check("exact original accumulated private object",[descriptor[48],descriptor[49]],
                        [state.known[name]["index"],state.known[name]["incarnation"]]);state.update(name,expected)
            else:
                state.register(raw,name,expected,index=descriptor[48]);state.bind(owner,name)
                n.check("actual private gradient incarnation",descriptor[49],state.known[name]["incarnation"])
        state.observe(n,"all complete private gradients after backward%d"%index)
        for owner,token in (("leaf",leaf),("clone",clone)):
            name=state.bindings[owner];expected=state.known[name]["expected"];gradient=n.one(91,token)["value"]
            if name in held:n.check("same public accumulated gradient",gradient,held[name])
            else:state.publish(name,gradient);held[name]=gradient
            old.public(n,gradient,expected,"entire "+name)
        old.public(n,leaf,initial,"source after backward");old.public(n,clone,target_value,"clone after backward")
        state.observe(n,"all complete published gradients after backward%d"%index)
        records.append(dict(event=event,leaf_gradient=state.known[state.bindings["leaf"]]["expected"],
                            target_gradient=state.known[state.bindings["clone"]]["expected"]))
    for index,token in enumerate(seeds):old.public(n,token,reader.clean(actual["held_seeds_after"][index]),"held seed after all backwards")
    for name,token in (("clone",clone),("leaf",leaf)):
        controls.append(old.refusal(n,n.wire.packet([(41,token),UNKNOWN]),4,"release "+name+" prefix",True))
        state.observe(n,"whole release rollback "+name)
        n.one(41,token);state.drop(name);state.observe(n,"complete graph release "+name)
        controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    for name,token in list(held.items())+[("seed%d"%i,t) for i,t in enumerate(seeds)]:
        old.public(n,token,state.known[name]["expected"],"independent object after graph released")
        n.one(41,token);state.drop(name);state.observe(n,"whole independent release "+name)
        controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    n.end(generator,rng);final=state.finish(n)
    n.check("all three repeated no-Saved backwards",len(records),3)
    n.check("all eight allocated-prefix rollback controls",sum(r["status"]==4 for r in controls),8)
    return dict(id=sample["id"],status="PASS_BOUNDED_F64_CLONE_FORWARD_BACKWARD_SMOKE",
        actual_forward_graph=forward,backwards=records,controls=controls,complete_owner_contract=final,
        actual_backward_calls=3,successful_prefix_rollbacks=8,checks=n.checks,
        numerical_expected_values_versions_and_layouts_calculated_by_host=False,
        broader_F64_clone_domain_or_full_PyTorch_qualification_claimed=False)
