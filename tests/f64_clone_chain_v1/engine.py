"""Actual multi-clone graph/backward differential gate; all expectations are observed."""
import binding
import model
import reader

UNKNOWN=((1<<64)-1,0,0,0,0,0,0,0)


def original_engine():
    path=binding.ROOT/"tests/common2699_f64_factory_successor_v1/engine.py"
    binding.read(path,"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
    return binding.load(path,"f64_chain_original_public_and_rollback_predicates")


def execute(n,native,sample,actual):
    old=original_engine()
    generator,rng=n.begin()
    state=model.Model(n.s.owner()["bytes"],native.Memory)
    controls=[];held={};tokens={};forwards=[]
    initial=reader.clean(actual["initial"]["leaf"])
    leaf=n.create(4,initial["snapshot"]["shape"],bytes.fromhex(initial["snapshot"]["physical_hex"]),True)
    tokens["leaf"]=leaf
    state.register(n.s.owner()["bytes"],"leaf",initial,token=leaf)
    state.bind("leaf",None)
    state.observe(n,"complete initial direct F64 leaf")
    old.public(n,leaf,initial,"literal complete terminal leaf")

    parent="leaf"
    for at,opcode in enumerate(sample["opcodes"]):
        name="clone%d"%at
        expected=reader.clean(actual["initial"]["clones"][at])
        command=(18,tokens[parent]) if opcode==18 else (143,tokens[parent],sample["memory_format"])
        controls.append(old.refusal(n,n.wire.packet([command,UNKNOWN]),4,
                                    "actual clone%d allocated prefix"%at,True))
        state.observe(n,"complete clone%d prefix rollback"%at)
        token=n.one(*command)["value"];tokens[name]=token
        raw=n.s.owner()["bytes"];memory=native.Memory(raw)
        node,parent_node=memory.node(token),memory.node(tokens[parent])
        n.check("entire actual clone%d op17 edge"%at,
                [node[4],node[5],node[6],node[7],node[9],node[10]],
                [1,17,parent_node[8],0,1,0])
        n.check("actual clone%d independent Tensor Storage Version"%at,
                [token!=tokens[parent],node[27]!=parent_node[27],node[28]!=parent_node[28]],[True]*3)
        forwards.append(dict(name=name,parent=parent,opcode=opcode,descriptor=list(node),
                             parent_descriptor=list(parent_node),owner_sha256=binding.sha(raw)))
        if at in sample["retained"]:n.one(93,token)
        n.check("literal clone%d retained flag"%at,n.one(94,token)["value"],int(at in sample["retained"]))
        state.register(n.s.owner()["bytes"],name,expected,token=token,parent=parent)
        state.bind(name,None)
        state.observe(n,"complete independent clone%d and actual graph reference"%at)
        old.public(n,token,expected,"literal whole clone%d"%at)
        parent=name
    root=parent

    seeds=[]
    for at,value in enumerate(actual["held_seeds_before"]):
        expected=reader.clean(value)
        token=n.create(4,expected["snapshot"]["shape"],bytes.fromhex(expected["snapshot"]["physical_hex"]),False)
        name="seed%d"%at;seeds.append(token)
        state.register(n.s.owner()["bytes"],name,expected,token=token)
        old.public(n,token,expected,name)
        state.observe(n,"complete externally held seed%d"%at)
    owners=["leaf",*["clone%d"%at for at in sample["retained"]]]
    records=[]
    for iteration,event_index in enumerate((0,1,3)):
        if iteration==2:
            for owner in owners:
                token=tokens[owner]
                controls.append(old.refusal(n,n.wire.packet([(92,token,0),UNKNOWN]),4,
                                            "clear "+owner+" prefix",True))
                state.observe(n,"all Owner bytes after clear rollback "+owner)
                n.one(92,token,0);state.bind(owner,None)
                n.check("actual private binding cleared "+owner,n.one(91,token)["value"],0)
                state.observe(n,"all previously held gradient objects survive clear "+owner)
        seed=seeds[iteration] if seeds else 0
        controls.append(old.refusal(n,n.wire.packet([(57,tokens[root],seed,0),UNKNOWN]),4,
                                    "backward%d allocated prefix"%iteration,True))
        state.observe(n,"complete multi-edge backward rollback%d"%iteration)
        n.one(57,tokens[root],seed,0)
        raw=n.s.owner()["bytes"];memory=native.Memory(raw)
        observation=actual["results"][event_index]["after"]
        expected_values={"leaf":observation["leaf_gradient"]}
        expected_values.update({"clone%d"%at:value for at,value in enumerate(observation["clone_gradients"])})
        for owner,value in expected_values.items():
            descriptor=memory.node(tokens[owner])
            if value is None:
                n.check("unretained node has no gradient binding "+owner,
                        [descriptor[45],descriptor[48],descriptor[49]],[0,0,0])
                continue
            expected=reader.clean(value)
            if owner=="leaf":
                name="leaf-gradient0" if iteration<2 else "leaf-gradient1"
            else:
                name=owner+"-gradient%d"%iteration
            if owner=="leaf" and iteration==1:
                n.check("same original accumulated leaf-gradient object",
                        [descriptor[48],descriptor[49]],
                        [state.known[name]["index"],state.known[name]["incarnation"]])
                state.update(name,expected)
            else:
                state.register(raw,name,expected,index=descriptor[48])
                state.bind(owner,name)
                n.check("actual private gradient incarnation "+owner,
                        descriptor[49],state.known[name]["incarnation"])
        state.observe(n,"complete all private gradients after backward%d"%iteration)
        for owner in owners:
            name=state.bindings[owner];expected=state.known[name]["expected"]
            gradient=n.one(91,tokens[owner])["value"]
            if name in held:
                n.check("same public accumulated gradient "+name,gradient,held[name])
            else:
                state.publish(name,gradient);held[name]=gradient
            old.public(n,gradient,expected,"entire actual "+name)
        old.public(n,leaf,initial,"entire source after identity backward")
        for at in range(sample["depth"]):
            old.public(n,tokens["clone%d"%at],reader.clean(actual["initial"]["clones"][at]),
                       "entire clone%d after backward"%at)
        state.observe(n,"complete published gradients after backward%d"%iteration)
        records.append(dict(event=event_index,gradients={owner:state.known[state.bindings[owner]]["expected"] for owner in owners}))

    by_actual_identity={item["expected"]["identity"]["tensor_impl"]:name
                        for name,item in state.known.items() if name in held}
    for value in actual["held_gradients_after"]:
        expected=reader.clean(value);name=by_actual_identity[expected["identity"]["tensor_impl"]]
        n.check("entire independently held old gradient observation",state.known[name]["expected"],expected)
        old.public(n,held[name],expected,"literal final held "+name)
    for at,token in enumerate(seeds):
        old.public(n,token,reader.clean(actual["held_seeds_after"][at]),"entire held seed after every backward")

    n.check("literal parent-first release population",sample["release_order"],"parent-first")
    for name in ["leaf",*["clone%d"%at for at in range(sample["depth"])]]:
        token=tokens[name]
        controls.append(old.refusal(n,n.wire.packet([(41,token),UNKNOWN]),4,
                                    "release "+name+" prefix",True))
        state.observe(n,"whole allocated release rollback "+name)
        n.one(41,token);state.drop(name)
        state.observe(n,"whole graph survives actual parent-first public release "+name)
        controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    for name,token in list(held.items())+[("seed%d"%at,token) for at,token in enumerate(seeds)]:
        old.public(n,token,state.known[name]["expected"],"independent gradient/seed after all graph nodes released")
        n.one(41,token);state.drop(name)
        state.observe(n,"complete independent object release "+name)
        controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    n.end(generator,rng)
    final=state.finish(n)
    expected_prefix=2*sample["depth"]+len(sample["retained"])+5
    n.check("all three repeated no-Saved identity backwards",len(records),3)
    n.check("all exact allocated-prefix rollback controls",
            sum(row["status"]==4 for row in controls),expected_prefix)
    return dict(id=sample["id"],status="PASS_BOUNDED_F64_CLONE_CHAIN_DIFFERENTIAL",
        complete_forward_graph=forwards,backwards=records,controls=controls,complete_owner_contract=final,
        actual_backward_calls=3,successful_prefix_rollbacks=expected_prefix,
        parent_first_release=True,checks=n.checks,
        numerical_expected_values_versions_layouts_or_identity_calculated_by_host=False,
        broader_dtype_rank_layout_or_full_PyTorch_qualification_claimed=False)
