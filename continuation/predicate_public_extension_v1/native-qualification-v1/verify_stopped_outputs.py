"""Whole-file, journal, frame, Owner and byte replay after each stopped native child."""
from pathlib import Path
import hashlib
import struct
import types


def need(condition, message):
    if not condition:
        raise ValueError("isfinite complete output replay: " + message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def fixed_fact(base, fact, root, inputs):
    path = Path(fact["path"])
    path.relative_to(root)
    raw, actual = base.whole(path,fact["identity"])
    need(actual == fact, "complete physical child file unchanged")
    inputs.bind(path,fact["identity"])
    return raw


def receipt(base, row, root, inputs):
    raw = fixed_fact(base,row["receipt_file"],root,inputs)
    need(base.decode(raw) == {key:value for key,value in row.items() if key != "receipt_file"},
         "entire original saved receipt equals its complete returned object")


def frames(raw, magic):
    found, at = [],0
    while at < len(raw):
        need(at+16 <= len(raw), "complete original frame header")
        actual,size = struct.unpack_from("<8sQ",raw,at)
        at += 16
        need(actual == magic and 32 <= size <= 1<<20 and at+size <= len(raw),
             "original frame magic and complete unchanged extent")
        found.append(raw[at:at+size])
        at += size
    need(at == len(raw), "whole original EOF with no trailing frame bytes")
    return found


def predicate_frame(wire, operation, opcode, input_handle, output_handle, requests, responses, start, end):
    pairs = (("isnan",120),("isinf",121),("isposinf",123),("isneginf",124),("signbit",126))
    need(type(operation) is str and type(opcode) is int and (operation,opcode) in pairs,
         "one exact actual public predicate opcode")
    need(type(start) is type(end) is int and 0 <= start < end <= len(requests) == len(responses),
         "whole actual frame interval between the input and result checkpoints")
    need(type(input_handle) is type(output_handle) is int
         and 0 < input_handle < 1 << 64 and 0 < output_handle < 1 << 64
         and input_handle != output_handle, "distinct actual input and returned Tensor handles")
    expected = wire.packet([(opcode,input_handle,0,0,0,0,0,0)])
    matches = []
    for position in range(start,end):
        raw = requests[position]
        need(type(raw) is bytes and len(raw) >= 32, "complete predicate interval request")
        magic,count,size,reserved = struct.unpack_from("<8s3Q",raw)
        need(magic == b"HTORCH03" and size == len(raw) and reserved == 0
             and 32+64*count <= len(raw), "complete original packet record extent")
        for index in range(count):
            observed_opcode = struct.unpack_from("<Q",raw,32+64*index)[0]
            if observed_opcode in (120,121,122,123,124,126):
                need(raw == expected, "exact one-record native predicate request and its input handle")
                status,records = wire.parse(responses[position])
                need(status == 0 and len(records) == 1 and records[0]["opcode"] == opcode
                     and records[0]["value"] == output_handle and records[0]["payload"] == b"",
                     "complete successful actual predicate response owns the observed result handle")
                matches.append(dict(frame_ordinal=position,complete_request=identity(raw),
                                    complete_response=identity(responses[position])))
    need(len(matches) == 1, "exactly one real native predicate frame produced this public result")
    return dict(operation=operation,opcode=opcode,input_handle=input_handle,output_handle=output_handle,
                checkpoint_frame_interval=[start,end],whole_frame=matches[0],
                actual_classification_recomputed=False,new_native_execution=False)


def predicate_frame_source_controls(wire, operation, opcode):
    source = (1 << 32)+(1 << 24)+1
    result = source+1
    request = wire.packet([(opcode,source,0,0,0,0,0,0)])
    response = b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",opcode,0,result,0)
    accepted = predicate_frame(wire,operation,opcode,source,result,[request],[response],0,1)
    mutations = (
        ("wrong-native-opcode",[wire.packet([(122,source,0,0,0,0,0,0)])],[response],1),
        ("wrong-returned-Tensor",[request],[b"HTORSP03"+struct.pack("<3Q",3,1,0)+
            struct.pack("<4Q",opcode,0,result+1,0)],1),
        ("duplicate-predicate-frame",[request,request],[response,response],2),
        ("nonempty-return-payload",[request],[b"HTORSP03"+struct.pack("<3Q",3,1,0)+
            struct.pack("<4Q",opcode,0,result,1)+b"x"],1))
    rejected = []
    for name,requests,responses,end in mutations:
        try:
            predicate_frame(wire,operation,opcode,source,result,requests,responses,0,end)
        except ValueError as error:
            rejected.append(dict(name=name,rejected=True,error_type=type(error).__name__,message=str(error)))
        else:
            raise ValueError("predicate source control accepted "+name)
    need(len(rejected) == 4, "four exact opcode/result/count/payload refusals")
    return dict(explicit_synthetic_protocol_fixtures=True,actual_native=False,actual_Torch=False,
                accepted=accepted,rejections=rejected,original_wire_packet_and_parse_executed=True)


def verify(base, env, I, S, source_pin, suite, report, child_out, side, copied,
           adapter, journal, wire, originals, observer):
    child_out = Path(child_out)
    readback = report["complete_original_native_readback"]
    need(readback["status"] == "PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
         and readback["actual_original_runtime_terminal_checked"] is True
         and readback["original_Runtime_overridden"] is False
         and readback["original_Session_overridden"] is False
         and readback["Tensor_methods_simulated"] is False
         and readback["canonical_public_installation_modified"] is False,
         "complete original readback result and unchanged execution boundaries")
    raw = {}
    for role in ("runtime_report","runtime_state","original_event_readback","original_event_log",
                 "original_transport","complete_requests","complete_responses","receipt_file"):
        raw[role] = fixed_fact(base,readback[role],child_out,env["inputs"])
    need(base.decode(raw["receipt_file"]) == {key:value for key,value in readback.items() if key != "receipt_file"},
         "complete native readback receipt")
    terminal,state,transport = (base.decode(raw[key]) for key in
                                ("runtime_report","runtime_state","original_transport"))
    original_root = child_out/"original-runtime"
    expected_paths = dict(runtime_report=original_root/"runtime.json",
        runtime_state=original_root/"runtime-state.json",
        original_event_readback=original_root/"request-events-readback.json",
        original_event_log=original_root/"request-events.jsonl",
        original_transport=original_root/"session/transport.json",
        complete_requests=original_root/"session/requests.frames.bin",
        complete_responses=original_root/"session/responses.frames.bin")
    for key,path in expected_paths.items():
        need(Path(readback[key]["path"]) == path, "exact current stopped native role " + key)
    proof = terminal["complete_original_build_readback"]
    adapter.verify_owner_successor_provenance(base,terminal,proof,"public4019-predicate-extension-owner-candidate-v1")
    expected_source = {key:copied["candidate_profile"]["source"][key] for key in ("bytes","sha256")}
    need(terminal["status"] == state["status"] == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
         and terminal["closed"] is state["closed"] is True
         and terminal["broken_transport"] is state["broken_transport"] is False
         and terminal["errors"] == state["errors"] == []
         and terminal["native_exit_code"] == state["native_exit_code"] == transport["exit_code"] == 0
         and terminal["pending_release_count"] == state["pending_release_count"] == 0
         and terminal["tracked_public_handles"] == [] and state["tracked_public_handle_count"] == 0
         and terminal["source"] == expected_source
         and terminal["native"] == report["actual_native_image"] == copied["candidate_profile"]["native"]
         and terminal["side"] == side
         and terminal["original_session_source_unchanged"] is True
         and terminal["numerical_kernels_in_HIA"] is True and terminal["Python_numerical_kernels"] is False,
         "complete current source/image, native exit and all original lifetime predicates")
    need(proof["schema"] == "heptatorch.public-predicate-extension.complete-public-native-admission.v1"
         and proof["fixture"] == source_pin and proof["build_fixture"] == S["common_build_fixture"]
         and proof["source_construction"] == S["source_construction"]
         and proof["union_source_inputs"] == S["union_source_inputs"]
         and proof["public_runtime_component"] == S["runtime_loading_component"]
         and proof["isfinite_frontend_component"] == S["isfinite_frontend_component"]
         and proof["current_parent_fixture"] == S["current_parent_fixture"]
         and proof["predicate_frontend_component"] == S["predicate_frontend_component"]
         and proof["predicate_parent_fixture"] == S["predicate_parent_fixture"]
         and proof["predicate_extension_application_qualified"] is False
         and proof["current_HIA_units_changed"] is False
         and proof["isfinite_application_qualified"] is False
         and proof["actual_native_application"] is False and proof["actual_Torch"] is False
         and proof["old_image_qualification_transferred"] is False
         and proof["cold_side"] == side and proof["source"] == expected_source
         and proof["native"] == terminal["native"]
         and proof["public_parent_routes_replayed"] == S["source_control_contract"]["whole_parent_route_roles"],
         "current exact14-parent admission grants no predicate numerical result")
    # The caller binds the full proof directly; no source dictionary substitutes for it.
    need(report["complete_actual_admission"] == proof
         and report["complete_actual_binding"]["complete_admission_identity"] == identity(base.encode(proof)),
         "complete live Runtime proof retained unchanged")

    events = journal.read_event_log(Path(readback["original_event_log"]["path"]),
                                   readback["original_event_log"]["identity"],require_terminal=True)
    need(events == base.decode(raw["original_event_readback"])
         and terminal["complete_request_events"] == events["complete_request_events"]
         and events["open_ordinal"] is None and events["started"] == events["finished"]
         and events["all_complete_records_read"] is True and events["expected_identity_checked"] is True
         and events["identity"] == readback["original_event_log"]["identity"],
         "original whole journal parser and complete saved terminal history agree")
    writer = readback["original_closed_writer_state"]
    need(writer == state["journal"] and writer["closed"] is True and writer["failed"] is False
         and writer["open_ordinal"] is None and writer["started"] == writer["finished"]
         and writer["records"] == 2*writer["finished"]
         and writer["identity"] == events["identity"]
         and terminal["native_frames"] == state["native_frames"] == transport["frames"] ==
             writer["finished"] == len(events["complete_request_events"])
         and terminal["child_pid"] == state["child_pid"] == transport["pid"]
         and transport["frames"] > 0 and transport["responses_before_stdin_eof"] is True
         and transport["executable_sha256"] == terminal["native"]["sha256"],
         "complete original closed writer, process and frame census")
    context = types.SimpleNamespace(base=base,runtime=types.SimpleNamespace(_wire=wire))
    frame_rows = adapter.NativeAPI._verify_frames(context,raw["complete_requests"],raw["complete_responses"],
                                                  events["complete_request_events"],transport)
    need(frame_rows == readback["complete_actual_frame_checks"],
         "unchanged original full frame predicate independently replays all retained bytes")
    requests = frames(raw["complete_requests"],wire.transport.REQUEST_MAGIC)
    responses = frames(raw["complete_responses"],wire.transport.RESPONSE_MAGIC)
    need(len(requests) == len(responses) == len(frame_rows), "same complete original frame populations")

    empties = suite["complete_empty_Owner_checks"]
    observations = suite["complete_native_case_observations"]
    need(len(empties) == 159 and len(observations) == 158
         and readback["complete_empty_Owner_checks"] == empties,
         "all159 explicit actual original empty Owner observations")
    ordered = [empties[0]["checkpoint"]]
    for index,observed in enumerate(observations):
        need(observed["ordinal"] == index and observed["name"] == suite["paired"][index]["name"],
             "same actual native case and original recipe")
        ordered.extend(observed[key]["checkpoint"] for key in
                       ("input_before","result","input_after","result_after_input_release"))
        ordered.append(empties[index+1]["checkpoint"])
    need(len(ordered) == 791 == readback["checkpoint_count"]
         and len(readback["complete_checkpoint_prefix_checks"]) == len(ordered),
         "all791 actual complete checkpoint receipts are accounted for in exact order")
    cas = {}
    for fact in readback["complete_Owner_CAS_files"]:
        Path(fact["path"]).relative_to(child_out/"native-adapter/owner-cas")
        body = fixed_fact(base,fact,child_out,env["inputs"])
        need(fact["path"] not in cas, "unique complete Owner CAS file")
        cas[fact["path"]] = (body,fact)
    for sequence,(row,prefix) in enumerate(zip(ordered,readback["complete_checkpoint_prefix_checks"])):
        receipt(base,row,child_out,env["inputs"])
        need(row["sequence"] == prefix["sequence"] == sequence
             and row["label"] == prefix["label"] and prefix["complete_prefix_equal"] is True
             and row["journal_prefix"]["identity"] == prefix["identity"]
             and row["owner_file"]["identity"] == row["owner"]["identity"]
             and row["owner_file"]["path"] in cas
             and cas[row["owner_file"]["path"]][1] == row["owner_file"]
             and row["original_Owner_read"] is True and row["native_request_sent"] is False,
             "complete physical checkpoint, exact sequence, complete raw Owner and original prefix")
        count = prefix["identity"]["bytes"]
        need(count <= len(raw["original_event_log"])
             and base.identity(raw["original_event_log"][:count]) == prefix["identity"],
             "every committed prefix is present byte-for-byte in the complete final journal")
        snap = row["journal_prefix"]["writer_snapshot"]
        need(snap["closed"] is snap["failed"] is False and snap["open_ordinal"] is None
             and snap["started"] == snap["finished"] and snap["records"] == 2*snap["finished"]
             and snap["finished"] <= writer["finished"] and snap["identity"] == prefix["identity"],
             "complete original live checkpoint writer state")

    # Execute the entire original metadata observer on three recorded query frames
    # and the complete saved Owner at that exact checkpoint. This is offline replay
    # of real child bytes, not a new native result or a synthetic numerical oracle.
    replayed = []
    predicate_frames = []
    need(suite["predicate_operation"] == I["operation"] and suite["predicate_opcode"] == I["opcode"],
         "actual stopped suite and one numeric input bind the same predicate")
    for index,observed in enumerate(observations):
        case = suite["paired"][index]
        result_nodes = {}
        before_event = observed["input_before"]["checkpoint"]["journal_prefix"]["writer_snapshot"]["finished"]
        result_event = observed["result"]["checkpoint"]["journal_prefix"]["writer_snapshot"]["finished"]
        predicate_frames.append(predicate_frame(wire,I["operation"],I["opcode"],
            observed["input_before"]["handle"],observed["result"]["handle"],
            requests,responses,before_event,result_event))
        for key,expected in (("input_before",case["input"]),("result",case["output"]),
                             ("input_after",case["input"]),
                             ("result_after_input_release",case["output_after_input_release"])):
            private = observed[key]
            checkpoint = private["checkpoint"]
            end = checkpoint["journal_prefix"]["writer_snapshot"]["finished"]
            need(3 <= end <= len(requests), "complete three original metadata query frames")
            query_requests,query_responses = requests[end-3:end],responses[end-3:end]
            position = 0
            original = originals["native"]["ExactOriginalPredicateObserver"]()
            original.checks,original.wire = 0,wire
            def one(*command):
                nonlocal position
                need(position < 3 and query_requests[position] == wire.packet([command]),
                     "exact actual original metadata request body")
                status,records = wire.parse(query_responses[position])
                position += 1
                need(status == 0 and len(records) == 1 and records[0]["opcode"] == command[0],
                     "complete actual original successful query response")
                return records[0]
            owner_raw = cas[checkpoint["owner_file"]["path"]][0]
            original.one = one
            original.s = types.SimpleNamespace(owner=lambda:dict(bytes=owner_raw))
            value,node = original.tensor(private["handle"])
            need(position == 3 and list(node) == private["complete_descriptor_words"]
                 and node[27] == private["storage"] and node[28] == private["version_handle"],
                 "all84 descriptor words and Storage/Version identities independently re-read")
            for field,actual in value.items():
                if field in ("logical","storage"):
                    wanted = expected[field]
                    path = child_out/"native-adapter"/wanted["path"]
                    body,fact = base.whole(path,wanted)
                    need(body == actual and base.identity(body) ==
                         {name:wanted[name] for name in ("bytes","sha256")},
                         "all actual logical and Storage bytes equal the original whole Owner replay")
                    env["inputs"].bind(path,fact["identity"])
                else:
                    need(actual == expected[field], "complete actual original metadata field " + field)
            result_nodes[key] = node
            replayed.append(dict(ordinal=index,phase=key,checkpoint_sequence=checkpoint["sequence"],
                                 all84_words_equal=True,all_complete_public_fields_and_bytes_equal=True))
        need(result_nodes["input_before"] == result_nodes["input_after"],
             "all84 input descriptor words unchanged independently of the child verdict")
        need(observed["input_before"]["handle"] != observed["result"]["handle"]
             and result_nodes["input_before"][27] != result_nodes["result"][27]
             and result_nodes["input_before"][28] != result_nodes["result"][28],
             "fresh actual result Tensor Storage and Version identities")
        no_edges = (32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,
                    584,592,600,608,616,624,640,648,656,664)
        need([result_nodes["result"][offset//8] for offset in no_edges] == [0]*len(no_edges),
             "original complete no-autograd and no-input-owner edge predicates")
    for row in empties:
        receipt(base,row,child_out,env["inputs"])
        owner_raw = cas[row["checkpoint"]["owner_file"]["path"]][0]
        proof_empty = observer.Memory(owner_raw).empty_public_and_graph()
        need(row["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
             and proof_empty == row["complete_original_observer_proof"] ==
                 {"live_tensor_slots":0,"live_descriptors":[]},
             "unchanged original empty public and complete graph predicate replayed from actual full Owner")
    return dict(schema="heptatorch.public-predicate-extension.complete-stopped-native-replay.v1",
        status="PASS_COMPLETE_ORIGINAL_NATIVE_FILES_JOURNAL_FRAMES_OWNER_AND_BYTES",
        native_child_side=side,complete_frame_count=len(frame_rows),complete_checkpoint_count=791,
        complete_empty_Owner_count=159,complete_original_tensor_replays=replayed,
        original_Runtime_or_Session_overridden=False,new_native_execution=False,
        complete_original_admission=proof,exact_source_fixture=source_pin,
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],
        complete_predicate_frame_checks=predicate_frames,actual_predicate_frame_count=len(predicate_frames))
