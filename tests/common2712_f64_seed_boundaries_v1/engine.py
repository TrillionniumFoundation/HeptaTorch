"""Actual direct-layout boundaries with full independent Owner state and literal reference gradients."""
import ast
import hashlib
from pathlib import Path
import struct

UNKNOWN = ((1 << 64)-1,0,0,0,0,0,0,0)


def create(wire, snapshot):
    original=Path(__file__).resolve().parents[1]/"rankn_expand_v1/run.py"
    raw=original.read_bytes()
    if hashlib.sha256(raw).hexdigest()!="46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab":
        raise ValueError("entire original literal rankN factory transport")
    source=raw.decode();lines=source.splitlines(keepends=True)
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="create")
    function="".join(lines[node.lineno-1:node.end_lineno])
    scope=dict(wire=wire,struct=struct)
    exec(compile(function,str(original)+":whole-create","exec",dont_inherit=True,optimize=0),scope)
    if original.read_bytes()!=raw:raise ValueError("complete original factory source changed")
    return scope["create"](dict(dtype=4,shape=snapshot["shape"],strides=snapshot["strides"],
        offset=snapshot["offset"],storage_elements=snapshot["storage_bytes"]//8,
        physical_hex=snapshot["physical_hex"]))


def execute(n, native, sample, observed, model, original_engine, reference):
    n.check("only the explicit direct-leaf boundary contract",sample["target"],"direct")
    clean = lambda value: reference.checked_value(value,model.binding.need)
    initial = clean(observed["initial"]["leaf"])
    model.check_reference_value(initial)
    generator,rng=n.begin()
    state=model.Model(n.s.owner()["bytes"],native.Memory)
    controls=[];held={};seeds=[];seed_names=[]
    command=create(n.wire,initial["snapshot"])
    controls.append(original_engine.refusal(n,n.wire.packet([command,UNKNOWN]),4,"direct layout factory prefix",True))
    status,records,_,_=n.issue(n.wire.packet([command]))
    n.check("complete literal rankN factory accepts exact inline geometry",status,0)
    n.check("one literal factory response",[row["opcode"] for row in records],[147])
    leaf=records[0]["value"]
    controls.append(original_engine.refusal(n,n.wire.packet([(90,leaf,1),UNKNOWN]),4,"requires_grad prefix",True))
    n.one(90,leaf,1)
    state.register(n.s.owner()["bytes"],"leaf",initial,token=leaf)
    state.bind_gradient("leaf",None);state.observe(n,"complete direct leaf enabled")
    original_engine.public(n,leaf,initial,"initial exact direct layout")
    def new_seed(index, expected, temporary=False):
        name=("temporary-seed" if temporary else "held-seed")+str(index)
        status,records,_,_=n.issue(n.wire.packet([create(n.wire,expected["snapshot"])]))
        n.check("literal actual seed factory status",status,0)
        n.check("one complete seed response",[row["opcode"] for row in records],[147])
        token=records[0]["value"]
        state.register(n.s.owner()["bytes"],name,expected,token=token)
        original_engine.public(n,token,expected,name);state.observe(n,name)
        return token,name
    for index,actual in enumerate(observed["held_seeds_before"]):
        token,name=new_seed(index,clean(actual));seeds.append(token);seed_names.append(name)
    versions=[];backwards=[]
    for index,event_index in enumerate((0,1,3)):
        if index==2:
            controls.append(original_engine.refusal(n,n.wire.packet([(92,leaf,0),UNKNOWN]),4,"clear prefix",True))
            state.observe(n,"complete clear rollback")
            n.one(92,leaf,0);state.bind_gradient("leaf",None)
            n.check("actual clear leaves no gradient",n.one(91,leaf)["value"],0)
            state.observe(n,"complete original gradient survives clear")
        expected=clean(observed["results"][event_index]["after"]["leaf_gradient"])
        if sample["seed"]=="implicit":
            seed=0;temporary_name=None
        elif sample["seed"]=="held-explicit":
            seed=seeds[index];temporary_name=None
        else:
            n.check("explicit temporary-seed branch",sample["seed"],"temporary-explicit")
            seed,temporary_name=new_seed(index,clean(observed["temporary_seeds"][index]),True)
        controls.append(original_engine.refusal(n,n.wire.packet([(57,leaf,seed,1),UNKNOWN]),4,
                                                 "backward%d prefix"%index,True))
        state.observe(n,"complete backward%d rollback"%index)
        n.one(57,leaf,seed,1)
        raw=n.s.owner()["bytes"];memory=native.Memory(raw)
        node=model.indexed(memory,state.known["leaf"]["index"])
        name="gradient0" if index<2 else "gradient1"
        if index==1:
            n.check("complete existing private binding",[node[48],node[49]],
                    [state.known[name]["index"],state.known[name]["incarnation"]])
            state.update(name,expected)
        else:
            state.register(raw,name,expected,index=node[48])
            n.check("complete private binding incarnation",node[49],state.known[name]["incarnation"])
            state.bind_gradient("leaf",name)
        state.observe(n,"complete private backward%d"%index)
        gradient=n.one(91,leaf)["value"]
        if index==1:
            n.check("same exact public accumulated gradient",gradient,held[name])
        else:
            state.publish(name,gradient);held[name]=gradient
        original_engine.public(n,gradient,expected,"whole actual boundary gradient%d"%index)
        original_engine.public(n,leaf,initial,"complete source unchanged")
        state.observe(n,"complete published backward%d"%index)
        versions.append(expected["snapshot"]["version"])
        backwards.append(dict(event=event_index,complete_actual_gradient=expected,public_token=gradient,
                              independent_owner_observation=state.observations[-1]))
        if temporary_name is not None:
            n.one(41,seed);state.drop(temporary_name);state.observe(n,"temporary seed released")
    for index,token in enumerate(seeds):
        original_engine.public(n,token,clean(observed["held_seeds_after"][index]),"complete held seed unchanged")
    controls.append(original_engine.refusal(n,n.wire.packet([(41,leaf),UNKNOWN]),4,"leaf release prefix",True))
    state.observe(n,"complete source release rollback")
    n.one(41,leaf);state.drop("leaf");state.observe(n,"source released with independent gradients held")
    controls.append(original_engine.refusal(n,n.wire.packet([(96,leaf,0)]),1,"released leaf capability"))
    for name,token in list(held.items())+list(zip(seed_names,seeds)):
        n.one(41,token);state.drop(name);state.observe(n,"complete release "+name)
        controls.append(original_engine.refusal(n,n.wire.packet([(96,token,0)]),1,"stale "+name))
    n.end(generator,rng);final=state.finish(n)
    n.check("all three fixed actual backward observations",len(backwards),3)
    n.check("all seven complete transaction rollback boundaries",sum(c["status"]==4 for c in controls),7)
    return dict(id=sample["id"],status="PASS_EXACT_DIRECT_LAYOUT_AND_ALL_OWNER_TABLES",
        initial_actual_leaf=initial,actual_reference_gradient_versions=versions,
        complete_backwards=backwards,controls=controls,complete_owner_contract=final,
        checks=n.checks,all84_words_all8_tables_and_private_gradients_preserved=True,
        actual_backward_calls=3,successful_prefix_rollbacks=7,
        temporary_seed_lifetime_native_only=sample["seed"]=="temporary-explicit",
        whole_actual_Torch_source_release_lifetime_qualification_claimed=False,
        nonleaf_or_clone_qualification_claimed=False)
