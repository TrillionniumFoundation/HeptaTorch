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


def logical_frame(wire, operation, opcode, spec, contract, input_handle, output_handle,
                  requests, responses, start, end):
    need((operation,opcode) in (("any",118),("all",119)) and type(opcode) is int,
         "one exact actual public logical opcode")
    need(type(start) is type(end) is int and 0 <= start <= end <= len(requests) == len(responses),
         "whole original request interval around the actual public call")
    need(type(input_handle) is int and 0 < input_handle < 1<<64, "actual live input handle")
    outcome = spec["argument_outcome"]
    if outcome == "PARSER_TYPE":
        need(output_handle is None and start == end, "Python parser refusal sends no native request")
        return dict(operation=operation,opcode=opcode,outcome=outcome,checkpoint_frame_interval=[start,end],
                    complete_frames=[],new_native_execution=False)
    dim,keepdim = contract.call_arguments(spec)
    axes = None if dim is None else ([dim] if type(dim) is int else [int(axis) for axis in dim])
    payload = 0 if not axes else wire.Payload(struct.pack("<"+"q"*len(axes),*axes))
    command = (opcode,input_handle,(1<<64)-1 if axes is None else len(axes),
               payload,int(keepdim),1,0,0)
    before = wire.packet([(13,input_handle),(96,input_handle,0)])
    expected = [before,wire.packet([command])]
    wanted_status = {"RETURNED":0,"AXIS_RANGE":2,"DUPLICATE_AXIS":7}[outcome]
    if outcome == "RETURNED":
        need(type(output_handle) is int and 0 < output_handle < 1<<64 and output_handle != input_handle,
             "distinct actual returned Tensor")
        expected += [wire.packet([(13,output_handle),(96,output_handle,0)]),before]
    else:
        need(output_handle is None, "native refusal publishes no invented output handle")
    need(end-start == len(expected) and requests[start:end] == expected,
         "exact complete metadata/logical/postcondition packet sequence, no extra or trailing requests")
    records_out = []
    for offset,(request,response) in enumerate(zip(requests[start:end],responses[start:end])):
        status,records = wire.parse(response)
        if offset == 1:
            need(status == wanted_status, "exact original actual logical status")
            if wanted_status:
                need(records == [], "refusal publishes no result records")
            else:
                need(len(records) == 1 and records[0]["opcode"] == opcode
                     and records[0]["value"] == output_handle and records[0]["payload"] == b"",
                     "complete actual result owns the observed handle")
        else:
            need(status == 0 and len(records) == 2
                 and [row["opcode"] for row in records] == [13,96],
                 "complete actual successful original metadata responses")
        records_out.append(dict(frame_ordinal=start+offset,request=identity(request),response=identity(response),
                                native_status=status,response_records=len(records)))
    return dict(operation=operation,opcode=opcode,outcome=outcome,checkpoint_frame_interval=[start,end],
                complete_frames=records_out,new_native_execution=False)


def logical_frame_source_controls(wire, contract):
    source = (1<<32)+(1<<24)+1
    result = source+1
    def response(status, records):
        return b"HTORSP03"+struct.pack("<3Q",3,len(records),status)+b"".join(
            struct.pack("<4Q",op,0,value,len(payload))+payload for op,value,payload in records)
    meta = response(0,[(13,0,b""),(96,0,b"")])
    rows = []
    for operation,opcode in (("any",118),("all",119)):
        for kind,value,outcome,shape in (("none",None,"RETURNED",[2,2]),
                                       ("tuple",[],"RETURNED",[2,2]),
                                       ("list",[-3],"AXIS_RANGE",[2,2]),
                                       ("tuple",[0,0],"DUPLICATE_AXIS",[2,2]),
                                       ("scalar",True,"PARSER_TYPE",[2,2])):
            spec = dict(public_call=dict(kind=kind,value=value,keepdim=False),argument_outcome=outcome)
            before = wire.packet([(13,source),(96,source,0)])
            dim,keepdim = contract.call_arguments(spec)
            axes = None if dim is None else ([dim] if type(dim) in (int,bool) else list(dim))
            payload = 0 if not axes else wire.Payload(struct.pack("<"+"q"*len(axes),*axes))
            request = wire.packet([(opcode,source,(1<<64)-1 if axes is None else len(axes),payload,0,1,0,0)])
            requests = [] if outcome == "PARSER_TYPE" else [before,request]
            responses = [] if outcome == "PARSER_TYPE" else [
                meta,response({"RETURNED":0,"AXIS_RANGE":2,"DUPLICATE_AXIS":7}[outcome],
                              [(opcode,result,b"")] if outcome == "RETURNED" else [])]
            returned = result if outcome == "RETURNED" else None
            if returned is not None:
                requests += [wire.packet([(13,result),(96,result,0)]),before]
                responses += [meta,meta]
            checked = logical_frame(wire,operation,opcode,spec,contract,source,returned,
                                    requests,responses,0,len(requests))
            rows.append(dict(name=operation+"-"+kind+"-"+outcome,status="PASS",complete=checked))
    base_spec = dict(public_call=dict(kind="tuple",value=[1],keepdim=True),argument_outcome="RETURNED")
    before = wire.packet([(13,source),(96,source,0)])
    request = wire.packet([(118,source,1,wire.Payload(struct.pack("<q",1)),1,1,0,0)])
    success = response(0,[(118,result,b"")])
    good_requests = [before,request,wire.packet([(13,result),(96,result,0)]),before]
    good_responses = [meta,success,meta,meta]
    mutations = [
        ("wrong-opcode",good_requests[:1]+[wire.packet([(119,source,1,wire.Payload(struct.pack("<q",1)),1,1,0,0)])]+good_requests[2:],good_responses),
        ("wrong-axis",good_requests[:1]+[wire.packet([(118,source,1,wire.Payload(struct.pack("<q",0)),1,1,0,0)])]+good_requests[2:],good_responses),
        ("wrong-keepdim",good_requests[:1]+[wire.packet([(118,source,1,wire.Payload(struct.pack("<q",1)),0,1,0,0)])]+good_requests[2:],good_responses),
        ("extra-request",good_requests+[before],good_responses+[meta]),
        ("wrong-result",good_requests,[meta,response(0,[(118,result+1,b"")]),meta,meta]),
        ("nonempty-result",good_requests,[meta,response(0,[(118,result,b"x")]),meta,meta]),
        ("metadata-refused",good_requests,[response(7,[]),success,meta,meta]),
        ("response-trailing-data",good_requests,[meta,success+b"x",meta,meta])]
    for name,requests,responses in mutations:
        try:
            logical_frame(wire,"any",118,base_spec,contract,source,result,requests,responses,0,len(requests))
        except (ValueError,AssertionError) as error:
            rows.append(dict(name=name,status="REJECTED",error_type=type(error).__name__,message=str(error)))
        else:
            raise ValueError("logical protocol control accepted "+name)
    need(len(rows) == 18, "ten complete synthetic protocol positives and eight refusals")
    return dict(explicit_synthetic_protocol_fixtures=True,actual_native=False,actual_Torch=False,
                original_wire_packet_and_parse_executed=True,controls=rows)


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
    originals["binding"].verify_terminal(base,terminal,proof,originals["composition"]["profile"],originals["composition"])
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
    need(proof["schema"] == originals["composition"]["admission_schema"]
         and proof["fixture"] == source_pin and proof["build_fixture"] == S["common_build_fixture"]
         and proof["source_construction"] == S["source_construction"]
         and proof["union_source_inputs"] == S["union_source_inputs"]
         and proof["public_runtime_component"] == S["runtime_loading_component"]
         and proof["logical_frontend_component"] == S["logical_frontend_component"]
         and proof["actual_native_application"] is False and proof["actual_Torch"] is False
         and proof["old_image_qualification_transferred"] is False
         and proof["cold_side"] == side and proof["source"] == expected_source
         and proof["native"] == terminal["native"]
         and proof["public_parent_routes_replayed"] ==
             originals["composition"]["source_control_contract"]["whole_parent_routes"],
         "exact complete future logical admission grants no numerical qualification")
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
    count = originals["plan"]["paired_case_count"]
    need(len(empties) == count+1 and len(observations) == count
         and readback["complete_empty_Owner_checks"] == empties,
         "every original empty-Owner observation in the exact finite family")
    ordered = [empties[0]["checkpoint"]]
    for index,observed in enumerate(observations):
        case = suite["paired"][index]
        need(observed["ordinal"] == index and observed["name"] == case["name"],
             "same complete actual case and original or new parser recipe")
        ordered += [observed["input_before"]["checkpoint"],observed["public_call_before"],
                    observed["public_call_after"],observed["input_after"]["checkpoint"]]
        if case["accepted"]:
            ordered += [observed[key]["checkpoint"] for key in ("result","result_after_input_release")]
        else:
            need(observed["result"] is observed["result_after_input_release"] is None
                 and observed["complete_public_refusal_Owner_equal"] is True,
                 "refusals have no invented result and preserve the entire public-call Owner")
        ordered.append(empties[index+1]["checkpoint"])
    expected_checkpoints = 1+sum(7 if row["accepted"] else 5 for row in suite["paired"])
    need(len(ordered) == expected_checkpoints == readback["checkpoint_count"]
         and len(readback["complete_checkpoint_prefix_checks"]) == len(ordered),
         "every complete receipt including exact public-call boundaries remains in fixed order")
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
        before_event = observed["public_call_before"]["journal_prefix"]["writer_snapshot"]["finished"]
        after_event = observed["public_call_after"]["journal_prefix"]["writer_snapshot"]["finished"]
        predicate_frames.append(logical_frame(wire,I["operation"],I["opcode"],case["spec"],
            originals["contract"],observed["input_before"]["handle"],
            observed["result"]["handle"] if case["accepted"] else None,
            requests,responses,before_event,after_event))
        if not case["accepted"]:
            left,right = observed["public_call_before"],observed["public_call_after"]
            need(left["owner"] == right["owner"]
                 and cas[left["owner_file"]["path"]][0] == cas[right["owner_file"]["path"]][0],
                 "independent whole refusal pointer/length/live/full raw Owner equality")
        phases = [("input_before",case["input"]),("input_after",case["input"])]
        if case["accepted"]:
            phases += [("result",case["output"]),
                       ("result_after_input_release",case["output_after_input_release"])]
        for key,expected in phases:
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
        if case["accepted"]:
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
    return dict(schema="heptatorch.public-logical.complete-stopped-native-replay.v1",
        status="PASS_COMPLETE_ORIGINAL_NATIVE_FILES_JOURNAL_FRAMES_OWNER_AND_BYTES",
        native_child_side=side,complete_frame_count=len(frame_rows),complete_checkpoint_count=expected_checkpoints,
        complete_empty_Owner_count=originals["plan"]["paired_case_count"]+1,complete_original_tensor_replays=replayed,
        original_Runtime_or_Session_overridden=False,new_native_execution=False,
        complete_original_admission=proof,exact_source_fixture=source_pin,
        predicate_operation=I["operation"],predicate_opcode=I["opcode"],
        complete_predicate_frame_checks=predicate_frames,actual_predicate_frame_count=len(predicate_frames))
