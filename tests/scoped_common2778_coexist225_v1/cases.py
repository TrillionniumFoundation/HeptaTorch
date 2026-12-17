"""Complete five-object source-model schedules for production main2817.

This is an explicit production-ELF application population.  Its expected states
are the frozen full HIA source models; it does not claim a PyTorch numerical
reference, the omitted triangles/backwards, or the complete 3104 population.
"""
import base64
import hashlib
import itertools
import json
import struct

NAMES = ("compat", "root", "view0", "view1", "view2")
PREFIX_ROWS = (0, 2, 3, 4, 5, 6, 7)


def need(value, reason):
    if not value:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def owner_fact(owner):
    need(set(owner) == {"pointer", "length", "live", "bytes"}
         and type(owner["pointer"]) is int and owner["pointer"] > 0
         and type(owner["length"]) is int and owner["length"] > 0
         and type(owner["live"]) is int and owner["live"] == 1
         and type(owner["bytes"]) is bytes
         and len(owner["bytes"]) == owner["length"],
         "complete actual live Owner pointer, extent, and full byte string")
    return dict(**identity(owner["bytes"]), pointer=owner["pointer"], live=owner["live"])


def state_equals(owner, expected, label, whole=None):
    owner_fact(owner)
    need(identity(owner["bytes"]) == expected, (label, "whole source-model state identity"))
    if whole is not None:
        need(owner["bytes"] == whole, (label, "every complete expected Owner byte"))


def validate_models(models):
    descriptor, release, state, legacy, controls = (
        models[name] for name in ("descriptor", "release", "state", "legacy", "controls"))
    graph = release["complete_graph"]
    need(descriptor["candidate"] == release["candidate"] == legacy["candidate"]
         and descriptor["candidate"] == state["candidate"]
         and controls["candidate"] == state["candidate"],
         "all complete immutable source models bind one actual candidate")
    need(descriptor["complete_construct_report"] == state["report"],
         "whole source-model construction report equality")
    rows = descriptor["complete_construct_report"]["rows"]
    need(len(rows) == 8 and [int(row["status"]) for row in rows] == [0,3,0,0,0,0,0,0]
         and rows[1]["label"] == "root-create-initial-capacity"
         and descriptor["complete_construct_report"]["original_allocator_retry"]["candidate_discard_modeled_explicitly"] is True,
         "whole original source retry retained, only public successful rows selected")
    seed = bytes(state["state"])
    need(identity(seed) == state["report"]["state"] == rows[-1]["after"]
         and len(seed) == 699024, "whole five-object model seed")
    need(set(state["handles"]) == set(NAMES)
         and len(set(state["handles"].values())) == 5
         and state["handles"] == graph["handles"], "five exact source handles")
    need(len(graph["nodes"]) == 32 and len(graph["edges"]) == 80
         and len(graph["complete_orders"]) == 120
         and {tuple(item["order"]) for item in graph["complete_orders"]}
             == set(itertools.permutations(NAMES)),
         "all 120 distinct full release permutations")
    for index, row in enumerate(graph["nodes"]):
        need(row["id"] == index and len(set(row["remaining"])) == len(row["remaining"])
             and set(row["remaining"]) <= set(NAMES), "complete release graph nodes")
    for row in graph["complete_orders"]:
        node = 0
        need(len(row["edge_indices"]) == 5, "five source release edges")
        for name, edge_index in zip(row["order"], row["edge_indices"]):
            edge = graph["edges"][edge_index]
            need(edge["from"] == node and edge["name"] == name
                 and edge["before"] == graph["nodes"][node]["source"]
                 and int(edge["status"]) == 0 and int(edge["value"]) == 1,
                 "complete ordered source transition")
            node = edge["to"]
            need(edge["after"] == graph["nodes"][node]["source"],
                 "complete transition target")
        need(node == row["final_node"] and not graph["nodes"][node]["remaining"]
             and row["final_state"] == graph["nodes"][node]["source"],
             "whole terminal source state")
    final = base64.b64decode(release["complete_final_state_base64"], validate=True)
    need(all(row["final_state"] == identity(final) for row in graph["complete_orders"]),
         "all complete orders share the same exact terminal bytes")
    protocol = legacy["report"]["results"]
    need(len(protocol) == 15
         and [(row["protocol"], row["name"]) for row in protocol]
             == [(list(p), n) for p in ((221,3,10),(221,1,10),(147,1,5))
                 for n in ("root","compat","view0","view1","view2")]
         and [int(row["status"]) for row in protocol] == [7]*5+[0,0,7,7,7]+[9]*5,
         "complete unchanged source-derived legacy version matrix")
    late = controls["complete_report"]["late_frame"]
    need(late["status"] == "7" and late["semantic_commit_result"] == "0"
         and late["changed_trial_bytes"] > 0 and late["returned"] == "96"
         and late["committed_owner_expected"] == identity(seed),
         "whole actual source late-frame execution and discarded-trial contract")
    initial = controls["complete_initialization"]
    need(initial["initialized"] == "1" and initial["returned"] == "32"
         and initial["before"] == initial["after"] == rows[0]["before"],
         "original empty initialization frame preserves entire initialized state")
    return dict(seed=seed, final=final, graph=graph, prefix=rows,
                handles={name:int(value) for name,value in state["handles"].items()},
                protocol=protocol, late=late, initial=initial,
                recipe=descriptor["recipe"])


def population(models):
    values = validate_models(models)
    result = [dict(index=index, kind="release-order", order=item["order"],
                   edge_indices=item["edge_indices"])
              for index,item in enumerate(values["graph"]["complete_orders"])]
    result += [dict(index=120+index, kind="legacy-protocol", protocol_index=index)
               for index in range(15)]
    result.append(dict(index=135, kind="late-frame-rollback"))
    need([row["index"] for row in result] == list(range(136)),
         "entire explicit application population")
    return result


def counts(models):
    rows = population(models)
    protocol = validate_models(models)["protocol"]
    success = sum(int(row["status"]) == 0 for row in protocol)
    refusal = len(protocol)-success
    cleanup = sum(4 if int(row["status"]) == 0 else 5 for row in protocol)+5
    calls = 120*(1+7+5) + sum(1+7+1+(4 if int(row["status"]) == 0 else 5)
                                for row in protocol) + (1+7+1+5)
    rejected = refusal+1
    result = dict(processes=len(rows), release_order_processes=120,
        legacy_protocol_processes=15, late_frame_processes=1,
        initialize_frames=len(rows), prefix_requests=7*len(rows),
        release_order_requests=600, cleanup_release_requests=cleanup,
        legacy_requests=len(protocol), legacy_successes=success,
        legacy_refusals=refusal, late_frames=1, late_command_records=2,
        frames=calls, nonempty_frames=calls-len(rows),
        command_records=calls-len(rows)+1,
        committed_success_response_records=calls-len(rows)-rejected,
        rejected_frames=rejected,
        complete_owner_observations=len(rows)+2*(calls-len(rows))+2*rejected,
        distinct_original_case12_recipes=1, complete_3104_qualified=False,
        triangle_and_backward_qualified=False)
    small_reads = 4*len(rows)
    large_reads = result["complete_owner_observations"]-small_reads
    initial_bytes = validate_models(models)["initial"]["after"]["bytes"]
    expanded_bytes = len(validate_models(models)["seed"])
    result.update(initial_owner_observations=small_reads,expanded_owner_observations=large_reads,
        cumulative_raw_owner_bytes=small_reads*initial_bytes+large_reads*expanded_bytes)
    need(result["frames"] == 1782 and result["command_records"] == 1647
         and result["complete_owner_observations"] == 3456
         and small_reads == 544 and large_reads == 2912
         and result["cumulative_raw_owner_bytes"] == 2201917440,
         "exact independently derived full application and complete Owner-byte census")
    return result


def execute_case(run, specification, models):
    values = validate_models(models)
    need(specification == population(models)[specification["index"]],
         "whole exact selected case specification")
    observed = []
    initial = run.initialize()
    need(initial["request"] == run.wire.packet([])
         and identity(initial["request"]) == values["initial"]["request"]
         and identity(initial["response"]) == values["initial"]["response"],
         "complete original empty public request and response")
    state_equals(initial["after"], values["initial"]["after"], "initialize")
    previous = initial["after"]

    def frame(commands, label, expected_status, expected_state, request=None,
              response=None, expected_value=None, whole=None, edge_index=None):
        nonlocal previous
        record = run.call(commands, label, expected_status)
        need(record["request"] == run.wire.packet(commands),
             (label, "whole actual public request bytes"))
        need(record["before"] == previous,
             (label, "whole current Owner continuity including pointer/live"))
        state_equals(record["after"], expected_state, label, whole)
        status, replies = run.wire.parse(record["response"])
        need(status == expected_status and replies == record["replies"],
             (label, "complete unchanged public response parser"))
        if expected_status:
            need(record["after"] == record["before"] and replies == [],
                 (label, "whole committed Owner and every field unchanged"))
            expected_error = b"HTORSP03"+struct.pack("<3Q",3,0,expected_status)
            need(record["response"] == expected_error,
                 (label, "whole original wrapper error response"))
        else:
            need(len(replies) == len(commands)
                 and all(reply["payload"] == b"" for reply in replies)
                 and [reply["opcode"] for reply in replies]
                     == [command[0] for command in commands],
                 (label, "complete ordered scalar response records"))
            if expected_value is not None:
                need(len(replies) == 1 and replies[0]["value"] == expected_value,
                     (label, "exact actual returned handle/value"))
        if request is not None:
            need(identity(record["request"]) == request, (label, "whole source-model request"))
        if response is not None:
            need(identity(record["response"]) == response, (label, "whole source-model response"))
        observed.append(dict(label=label,status=status,request=identity(record["request"]),
            response=identity(record["response"]), before=owner_fact(record["before"]),
            after=owner_fact(record["after"]), values=[row["value"] for row in replies],
            edge_index=edge_index, rejected_Owner_unchanged=(record["before"] == record["after"])
                if expected_status else None))
        previous = record["after"]
        return replies

    recipe, expected_handles, handles = values["recipe"], values["handles"], {}
    def geometry(value):
        words = [recipe["input"]["dtype"],len(value["shape"]),value["offset"],
                 recipe["input"]["storage_elements"],*value["shape"],*value["strides"]]
        return struct.pack("<"+"Q"*len(words),*words)
    prefix = values["prefix"]
    row = prefix[0]
    frame([(60028,1,1,225,0,0,0,0)],"explicit-activation",0,row["after"],
          row["input"],row["response"],225)
    geo, data = geometry(recipe["input"]), bytes.fromhex(recipe["input"]["physical_hex"])
    row = prefix[2]
    reply, = frame([(147,1,1,run.wire.Payload(geo),len(geo),
                     run.wire.Payload(data),len(data),0)],"root-create-retry",0,
                    row["after"],row["input"],row["response"],expected_handles["root"])
    handles["root"] = reply["value"]
    row = prefix[3]
    frame([(202,1,1,handles["root"],0,0,0,0)],"enable-root",0,row["after"],
          row["input"],row["response"],handles["root"])
    row, geo = prefix[4], geometry(recipe["compat_view"])
    reply, = frame([(221,1,7,handles["root"],run.wire.Payload(geo),len(geo),0,0)],
        "221-compatibility-view",0,row["after"],row["input"],row["response"],
        expected_handles["compat"])
    handles["compat"] = reply["value"]
    parent = handles["root"]
    for index, view in enumerate(recipe["views"]):
        name, row, geo = view["name"], prefix[5+index], geometry(view)
        need(view["engine"] == 218 and view["scoped"] is False,
             "complete original case12 view requests")
        reply, = frame([(218,1,1,parent,run.wire.Payload(geo),len(geo),0,0)],
            "218-"+name,0,row["after"],row["input"],row["response"],expected_handles[name],
            whole=values["seed"] if index == 2 else None)
        handles[name] = reply["value"]
        parent = reply["value"]
    need(handles == expected_handles, "all five actual native handles equal source-derived identities")
    graph, node, used = values["graph"], 0, []
    def release(name, label):
        nonlocal node
        choices = [(i,e) for i,e in enumerate(graph["edges"]) if e["from"] == node and e["name"] == name]
        need(len(choices) == 1, "exact release transition in complete original graph")
        edge_index, edge = choices[0]
        state_equals(previous, edge["before"], label+":source-before")
        frame([(211,1,4,handles[name],0,0,0,0)], label,0,edge["after"],
              edge["request"],edge["response"],1,edge_index=edge_index)
        node = edge["to"]
        used.append(edge_index)
    if specification["kind"] == "release-order":
        for name in specification["order"]:
            release(name,"release:"+name)
        need(used == specification["edge_indices"], "all five exact expected source graph edges")
    elif specification["kind"] == "legacy-protocol":
        probe = values["protocol"][specification["protocol_index"]]
        command = tuple(probe["protocol"])+(handles[probe["name"]],0,0,0,0)
        status = int(probe["status"])
        frame([command],"legacy:"+str(specification["protocol_index"]),status,
            probe["source_before"] if status else probe["source_after"],
            response=None if status else probe["response"],expected_value=None if status else int(probe["value"]),
            whole=values["seed"] if status else None)
        if not status:
            edges = [e for e in graph["edges"] if e["from"] == 0 and e["name"] == probe["name"]]
            need(len(edges) == 1 and edges[0]["after"] == probe["source_after"],
                 "successful old221 drop matches complete source release state")
            node = edges[0]["to"]
        for name in list(graph["nodes"][node]["remaining"]):
            release(name,"cleanup:"+name)
    else:
        need(specification["kind"] == "late-frame-rollback", "all selected case kinds")
        late = values["late"]
        commands = [(211,1,4,handles["root"],0,0,0,0),
                    (221,3,10,handles["root"],0,0,0,0)]
        frame(commands,"late:first-release-then-v3-refusal",7,late["committed_owner_expected"],
              late["request"],late["public_wrapper_response"],whole=values["seed"])
        for name in NAMES:
            release(name,"cleanup:"+name)
    need(not graph["nodes"][node]["remaining"], "all five application objects released")
    state_equals(previous, identity(values["final"]), "terminal", values["final"])
    return dict(schema="heptatorch.main2817.coexist225.actual-case.v1",
        specification=specification,initialized_owner=owner_fact(initial["after"]),
        actual_handles=handles,complete_observations=observed,
        frames=1+len(observed),command_records=sum(2 if row["label"].startswith("late:") else 1
            for row in observed),rejected_frames=sum(row["status"] != 0 for row in observed),
        committed_success_response_records=sum(len(row["values"]) for row in observed),
        complete_release_edge_indices=used,terminal_node=node,terminal_state=owner_fact(previous),
        full_final_state_equal=True,complete_3104_qualified=False,
        triangles_and_backward_qualified=False)
