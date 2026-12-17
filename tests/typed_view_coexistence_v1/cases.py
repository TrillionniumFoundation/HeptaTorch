"""Explicit activation boundaries using the complete original typed recipes and physical Owner program."""
import collections
import copy
import struct

ACTIVATE = (60028, 1, 1, 225, 0, 0, 0, 0)
SELECTED = (12, 1428, 1452, 2868)
SELECTOR = 4088


def mode(program, owner):
    program.need(owner["length"] >= SELECTOR + 8 and owner["live"] == 1 and owner["pointer"] != 0
                 and len(owner["bytes"]) == owner["length"], "complete actual live Owner header")
    return struct.unpack_from("<Q", owner["bytes"], SELECTOR)[0]


def activate(run, program, label):
    before = run.owner(label + ":whole-before")
    program.need(mode(program, before) == 0, "explicit activation starts in neutral unselected state")
    reply, = run.call([ACTIVATE], label)
    program.need(reply == dict(opcode=60028, value=225, payload=b""),
                 "actual versioned activation returns the declared session mode without payload")
    after = run.owner(label + ":whole-after")
    expected = bytearray(before["bytes"])
    struct.pack_into("<Q", expected, SELECTOR, 225)
    program.need(mode(program, after) == 225 and after["length"] == before["length"]
                 and after["bytes"] == bytes(expected),
                 "successful activation changes exactly the existing committed selector word")
    return dict(before_sha256=program.s.sha(before["bytes"]),after_sha256=program.s.sha(after["bytes"]),
                before_pointer=before["pointer"],after_pointer=after["pointer"],
                complete_Owner_length=after["length"],exact_changed_offset=SELECTOR,
                actual_response_value=reply["value"])


def malformed():
    result = []
    for field, values in ((1,(0,2,(1<<64)-1)),(2,(0,2,(1<<64)-1)),
                          (3,(0,224,226,(1<<64)-1)),
                          (4,(1,(1<<64)-1)),(5,(1,(1<<64)-1)),
                          (6,(1,(1<<64)-1)),(7,(1,(1<<64)-1))):
        for value in values:
            command=list(ACTIVATE)
            command[field]=value
            result.append(("field-" + str(field) + "-value-" + str(value),[tuple(command)]))
    result.extend((("two-activations",[ACTIVATE,ACTIVATE]),
                   ("activation-then-neutral",[ACTIVATE,(147,1,2,0,0,0,0,0)]),
                   ("neutral-then-activation",[(147,1,2,0,0,0,0,0),ACTIVATE])))
    return result


def activation_controls(run, program):
    initial = run.owner("activation-controls:initial")
    program.need(mode(program,initial) == 0, "whole original initialized neutral Owner")
    for label,commands in malformed():
        run.call(commands,"activation-controls:inactive:" + label,status=7)
    run.call([(60029,1,1,225,0,0,0,0)],"activation-controls:unregistered60029",status=4)
    before = run.owner("activation-controls:all-refusals-retained")
    program.need(before == initial, "all inactive format failures preserve every actual Owner byte and pointer")
    activated = activate(run,program,"activation-controls:activate")
    for label,commands in [("repeat",[ACTIVATE]),*malformed()]:
        run.call(commands,"activation-controls:active:" + label,status=7)
    final = run.owner("activation-controls:final")
    program.need(mode(program,final) == 225, "no pending mode commits after any rejected activation")
    return dict(kind="activation-controls",malformed_shapes=len(malformed()),
                inactive_refusals=len(malformed())+1,active_refusals=len(malformed())+1,
                activation_frames=1,activation=activated)


def plain_lifetime(run, program, row, label):
    state = program.new_state()
    reply, = run.call([program.s.create(row["input"])],label + ":create")
    program.need(reply["value"] and not reply["payload"], "real independent neutral Tensor input")
    state["records"]["plain"] = dict(kind="seed",token=reply["value"])
    state["public"]["plain"] = reply["value"]
    before=program.capture(run,state,label + ":complete-created-Owner")
    actual=before["seen"]["plain"]
    program.need(all(actual[key] == row["input"][key] for key in
        ("dtype","shape","strides","offset","width","physical_hex")),
        "complete original neutral Tensor bytes and geometry")
    counts=collections.Counter()
    program.release(run,row,state,"plain",counts)
    after=program.capture(run,state,label + ":complete-reclaimed-Owner")
    program.need(not state["public"] and not program.observer.owned_roles(state),
                 "all actual neutral Tensor, geometry, Storage and Version owners reclaimed")
    return after,dict(counts)


def nonfresh(run, program, row):
    initial=run.owner("nonfresh:initial")
    program.need(mode(program,initial) == 0, "neutral initial mode")
    after,counts=plain_lifetime(run,program,row,"nonfresh")
    program.need(mode(program,after["owner"]) == 0, "ordinary neutral lifetime did not select a session")
    run.call([ACTIVATE],"nonfresh:after-complete-reclamation",status=7)
    reset,=run.call([(33,0,0,0,0,0,0,0)],"nonfresh:actual-graph-reset")
    program.need(reset["opcode"] == 33 and reset["value"] == 1 and not reset["payload"],
                 "the actual original graph_reset executes and acknowledges")
    reset_owner=run.owner("nonfresh:after-actual-reset")
    program.need(mode(program,reset_owner) == 0 and struct.unpack_from("<Q",reset_owner["bytes"],8)[0] == 1
                 and struct.unpack_from("<Q",reset_owner["bytes"],32)[0] > 0
                 and struct.unpack_from("<Q",reset_owner["bytes"],120)[0] > 0,
                 "actual reset may rewind descriptors but retains real transaction/incarnation history")
    run.call([ACTIVATE],"nonfresh:after-actual-reset-refused",status=7)
    return dict(kind="nonfresh",actual_graph_reset=True,descriptor_counter_rewound_to1=True,
                historical_counter_retained=True,activation_refusals=2,counts=counts)


def private_boundaries(run, program, row, state, counts, cycle):
    label=row["id"] + ":cycle" + str(cycle)
    legacy=state["public"]["view0"]
    plain_geometry=program.geometry(row,row["views"][0])
    requests = [
        (1,(221,1,1,legacy,state["public"]["seed0"],1,0,0)),
        (7,(221,1,7,legacy,program.wire.Payload(plain_geometry),len(plain_geometry),0,0)),
    ]
    requests += [(action,(221,1,action,legacy,0,0,0,0)) for action in (2,3,4,5,6,8,9,10)]
    for action,request in requests:
        run.call([request],label + ":221-refuses-zero-private-metadata-action" + str(action),status=7)
    for engine in (217,221):
        name="probe" + str(engine)
        spec=copy.deepcopy(row["views"][0])
        spec.update(engine=engine,scoped=True)
        program.create_view(run,row,state,name,"root",spec,1,counts)
        physical=program.capture(run,state,label + ":actual-private-tag-" + str(engine))
        program.need(physical["seen"][name]["metadata"] is not None
                     and physical["seen"][name]["descriptor"][34] != 0,
                     "actual valid scoped constructor created private metadata, without changing Owner bytes on host")
    physical=program.capture(run,state,label + ":all-private-domains")
    program.need(physical["seen"]["view0"]["metadata"] is None
                 and physical["seen"]["view0"]["descriptor"][34] == 0,
                 "original218 source retains its required zero private-metadata field")
    for name in ("compat","probe217","probe221"):
        token=state["public"][name]
        rows=program.readonly(run,[(221,1,8,token,0,0,0,0),(221,1,9,token,0,0,0,0)],
                             label + ":221-accepts-valid-private-" + name)
        program.check_wire(physical["seen"][name],221,*rows)
        run.call([(218,1,1,token,program.wire.Payload(plain_geometry),len(plain_geometry),0,0)],
                 label + ":218-refuses-private-" + name,status=9)
    for opcode,action in ((168,1),(217,1),(220,1),(218,2),(218,3),(2300,1),(2300,2),(2300,12)):
        run.call([(opcode,1,action,state["public"]["root"],state["public"]["seed0"],1,0,0)],
                 label + ":unsupported-legacy-" + str(opcode) + "-" + str(action),status=7)
    run.call([ACTIVATE],label + ":repeat-activation",status=7)
    program.public_reads(run,state,physical["seen"],label + ":all-original-public-reads",counts)
    return dict(wrong221_metadata_refusals=10,wrong218_metadata_status9_refusals=3,
                valid221_private_metadata_query_read_pairs=3,unsupported_legacy_refusals=8,
                actual_scoped_private_tag_views=2,repeated_activation_refusals=1)


def recipe(run, program, row):
    program.need(row["index"] in SELECTED and row["kind"] == "legacy218"
                 and (row["dtype"],row["rank"]) in ((5,5),(5,64),(6,5),(6,64)),
                 "complete original case12 and three exact dtype/rank companion recipes")
    activated=activate(run,program,row["id"] + ":explicit-session-activation")
    results=[]
    for cycle in range(2):
        counts=collections.Counter()
        state=program.setup(run,row,counts)
        controls=private_boundaries(run,program,row,state,counts,cycle)
        for name in reversed(tuple(state["public"])):
            program.release(run,row,state,name,counts)
        final=program.capture(run,state,row["id"] + ":cycle" + str(cycle) + ":all-reclaimed")
        program.need(not state["public"] and not program.observer.owned_roles(state)
                     and mode(program,final["owner"]) == 225,
                     "all real graph/input/metadata owners reclaimed while explicit session activation persists")
        run.call([ACTIVATE],row["id"] + ":cycle" + str(cycle) + ":activation-after-reclamation",status=7)
        results.append(dict(cycle=cycle,controls=controls,counts=dict(counts),
                            complete_original_setup_and_release=True,all_owners_reclaimed=True))
    return dict(kind="recipe",index=row["index"],id=row["id"],recipe_sha256=program.fixtures.digest(row),
                dtype=row["dtype"],rank=row["rank"],activation=activated,activation_frames=1,
                complete_original_setup_cycles=2,cycles=results,
                complete3104_numerical_execution_claimed=False,actual_Torch_comparison_claimed=False)


def short_output(run, program, capacity, row):
    program.need(capacity in (32,63), "two explicit separately linked actual caller buffers")
    before=run.owner("short" + str(capacity) + ":before")
    program.need(mode(program,before) == 0, "companion ordinary initialization used the original production Owner step")
    for index in range(2):
        run.call([ACTIVATE],"short" + str(capacity) + ":activation-" + str(index),status=3)
        program.need(run.owner("short" + str(capacity) + ":after-" + str(index)) == before,
                     "actual owners.step returned the exact old Owner pointer, length and all bytes")
    _,counts=plain_lifetime(run,program,row,"short" + str(capacity) + ":ordinary-after-refusal")
    final=run.owner("short" + str(capacity) + ":final")
    program.need(mode(program,final) == 0, "short output never commits pending/effect/session bits")
    return dict(kind="short-output",capacity=capacity,actual_status3_refusals=2,
                actual_unchanged_Owner_return_checked=True,ordinary_lifetime_after_refusals=counts,
                production_stream_short_path_claimed=False)


def parent(run,program):
    before=run.owner("parent:before-unknown-activation")
    program.need(mode(program,before) == 0, "whole unchanged parent starts neutral")
    run.call([ACTIVATE],"parent:old-unknown-activation",status=4)
    program.need(run.owner("parent:after-unknown-activation") == before,
                 "whole parent preserves original unknown-opcode refusal and exact Owner")
    return dict(kind="parent",old_unknown_opcode_status=4,activation_supported=False)


def plan(program):
    rows=program.fixtures.cases()
    program.need(len(rows) == 3104 and program.fixtures.SESSIONS == 194
                 and [row["index"] for row in rows] == list(range(3104)),
                 "complete original declared input population remains physically unchanged")
    return [dict(name="activation-controls",kind="activation-controls",image="candidate"),
            dict(name="nonfresh",kind="nonfresh",image="candidate",index=12),
            *[dict(name="case-" + str(index),kind="recipe",image="candidate",index=index) for index in SELECTED],
            dict(name="parent",kind="parent",image="parent"),
            *[dict(name="short" + str(capacity),kind="short-output",image="short" + str(capacity),
                   capacity=capacity,index=12) for capacity in (32,63)]]


def execute(run,program,spec):
    rows=program.fixtures.cases()
    if spec["kind"] == "activation-controls":
        return activation_controls(run,program)
    if spec["kind"] == "nonfresh":
        return nonfresh(run,program,rows[spec["index"]])
    if spec["kind"] == "recipe":
        return recipe(run,program,rows[spec["index"]])
    if spec["kind"] == "parent":
        return parent(run,program)
    program.need(spec["kind"] == "short-output", "exact complete boundary case kind")
    return short_output(run,program,spec["capacity"],rows[spec["index"]])
