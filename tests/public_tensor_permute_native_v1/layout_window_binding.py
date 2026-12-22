"""Strict local layout payload and complete Owner-window binding.

Use the immutable case-plan entry and original complete_native_wire snapshots.
The original snapshot walk still binds whole numeric data, including its
existing real zero-count opcode98 records for empty tensors.
No original reader or transport predicate is modified.
"""
import struct


def _request(commands, payload=b""):
    end = 32 + 64 * len(commands)
    return (b"HTORCH03" + struct.pack("<3Q", len(commands), end + len(payload), 0)
            + b"".join(struct.pack("<8Q", *c) for c in commands) + payload)


def _response(records, status=0):
    return (struct.pack("<8s3Q", b"HTORSP03", 3, len(records), status)
            + b"".join(struct.pack("<4Q", op, 0, value, len(payload)) + payload
                       for op, value, payload in records))


def bind_empty_tensor98(C, frame, handle):
    words = (98, handle, 0, 0, 0, 0, 0, 0)
    request = _request([words])
    response = _response([(98, 0, b"")])
    C.need(frame["commands"] == [words] and frame["status"] == 0
           and frame["records"] == [dict(opcode=98, value=0, payload=b"")]
           and frame["complete_request_body"] == request
           and frame["request"] == C.identity(request)
           and frame["response"] == C.identity(response),
           "complete original zero-count98 request and64-byte successful response")
    return dict(request=frame["request"], response=frame["response"])


def bind_layout_window(C, original, interval, owners, window, *,
                       case_spec, stage_index, before_wire,
                       after_wire=None, native_error=None):
    ordinal = case_spec["ordinal"]
    C.need(type(ordinal) is int and 0 <= ordinal < 27
           and type(stage_index) is int
           and 0 <= stage_index < len(case_spec["stages"]),
           "fixed27 entry and exact immutable stage")
    stage = case_spec["stages"][stage_index]
    C.need(stage["kind"] in ("permute", "as_strided"), "two exact layout operations")
    opcode = 116 if stage["kind"] == "permute" else 111
    handle = int(before_wire["tensor_identity"])
    C.need(0 < handle < 1 << 64 and handle >> 32
           and (handle >> 24) & 255 == 1 and handle & 0xffffff,
           "actual live public Tensor source")
    C.need(before_wire["owner_root"] == window["owner_root"]
           and before_wire["query_last_frame"] < window["first_frame"],
           "complete source snapshot precedes this same-Owner window")
    selected = interval(C, owners, window)
    expected_status = 0
    if opcode == 116:
        dims = tuple(stage["dims"])
        C.need(len(dims) <= 4 and all(type(d) is int and -(1 << 63) <= d < 1 << 63
                                     for d in dims), "complete signed-int64 axes")
        rank = len(before_wire["shape"])
        axes = tuple(d + rank if d < 0 else d for d in dims)
        expected_status = (7 if len(dims) != rank else
                           2 if any(d < 0 or d >= rank for d in axes) else
                           7 if len(set(axes)) != len(axes) else 0)
        payload = struct.pack("<" + str(len(dims)) + "q", *dims) if dims else b""
        command = (116, handle, len(dims), 96 if dims else 0, 0, 0, 0, 0)
    else:
        shape, strides = tuple(stage["shape"]), tuple(stage["strides"])
        offset = stage["storage_offset"]
        C.need(len(shape) == len(strides) <= 4
               and all(type(x) is int and 0 <= x < 1 << 63
                       for x in shape + strides + (offset,)), "explicit layout geometry")
        payload = struct.pack("<10Q", len(shape),
                              *(shape + (0,) * (4 - len(shape))),
                              *(strides + (0,) * (4 - len(strides))), offset)
        C.need(len(payload) == 80, "whole fixed80-byte descriptor")
        command = (111, handle, 96, 80, 0, 0, 0, 0)
    refusal_cases = {22: (7, (0, 0), (2, 3)), 23: (2, (2, 0), (2, 3)),
                     24: (2, (-3, 0), (2, 3)), 25: (7, (0,), (2, 3)),
                     26: (7, (0,), ())}
    if ordinal in refusal_cases:
        status, wanted_dims, wanted_shape = refusal_cases[ordinal]
        C.need(opcode == 116 and stage_index == 0 and len(case_spec["stages"]) == 1
               and dims == wanted_dims and tuple(before_wire["shape"]) == wanted_shape
               and expected_status == status
               and case_spec["native_refusal"] == dict(
                   opcode=116, status=status, bind_exact_before_after_owner_window=True),
               "only five exact fixed-plan refusals")
    else:
        C.need(expected_status == 0 and native_error is None, "all other stages succeed")
    targets = [i for i, frame in enumerate(selected)
               if any(words[0] in (111, 116) for words in frame["commands"])]
    C.need(len(targets) == 1, "one layout frame in the entire window")
    target_index = targets[0]
    target = selected[target_index]
    request = _request([command], payload)
    C.need(target["commands"] == [command]
           and target["complete_request_body"] == request
           and target["request"] == C.identity(request),
           "entire actual request, pointer, payload, padding and reserved words")
    result_handle = None
    if expected_status == 0:
        C.need(after_wire is not None and native_error is None
               and after_wire["owner_root"] == window["owner_root"]
               and after_wire["query_first_frame"] > window["last_frame"],
               "following complete result snapshot")
        result_handle = int(after_wire["tensor_identity"])
        C.need(0 < result_handle < 1 << 64 and result_handle >> 32
               and (result_handle >> 24) & 255 == 1 and result_handle & 0xffffff
               and result_handle != handle, "distinct actual public result capability")
        response = _response([(opcode, result_handle, b"")])
        C.need(target["status"] == 0
               and target["records"] == [dict(opcode=opcode, value=result_handle, payload=b"")]
               and target["response"] == C.identity(response),
               "whole one-record successful original response")
    else:
        C.need(ordinal in refusal_cases and opcode == 116
               and after_wire is None and type(native_error) is dict
               and target_index == len(selected) - 1
               and target["status"] == expected_status and target["records"] == []
               and target["response"] == C.identity(_response([], expected_status))
               and native_error["native_status"] == expected_status
               and native_error["native_opcodes"] == [116]
               and native_error["complete_native_failure_window"] == window,
               "exact terminal refusal, complete32-byte response and no trial records")

    def bind_metadata(frame, wire):
        h = int(wire["tensor_identity"])
        meta = wire["complete_native_metadata"]
        body13 = bytes.fromhex(meta["native_query"])
        body96 = bytes.fromhex(meta["native_dtype_query"])
        C.need(len(body13) == 128 and len(body96) == 32, "whole13/96 metadata payloads")
        code = struct.unpack("<4Q", body96)[0]
        commands = [(13, h, 0, 0, 0, 0, 0, 0), (96, h, 0, 0, 0, 0, 0, 0)]
        request = _request(commands)
        response = _response([(13, h, body13), (96, code, body96)])
        C.need(frame["status"] == 0 and frame["commands"] == commands
               and frame["complete_request_body"] == request
               and frame["request"] == C.identity(request)
               and frame["records"] == [
                   dict(opcode=13, value=h, payload=body13),
                   dict(opcode=96, value=code, payload=body96)]
               and frame["response"] == C.identity(response),
               "entire actual wrapper metadata request and response")

    source_metadata = 0
    for frame in selected[:target_index]:
        if [x[0] for x in frame["commands"]] == [13, 96]:
            C.need(opcode == 116 and source_metadata == 0, "one permute source pre-query")
            bind_metadata(frame, before_wire)
            source_metadata += 1
        else:
            C.need(source_metadata == 0 and frame["status"] == 0 and frame["commands"]
                   and len(frame["commands"]) == len(frame["records"]),
                   "only successful original deferred releases precede the operation")
            responses = []
            for words, record in zip(frame["commands"], frame["records"]):
                op, released = words[:2]
                C.need(op in (41, 66) and released not in (handle, result_handle)
                       and words[2:] == (0, 0, 0, 0, 0, 0)
                       and 0 < released < 1 << 64 and released >> 32
                       and released & 0xffffff
                       and (released >> 24) & 255 == (1 if op == 41 else 7)
                       and record == dict(opcode=op, value=1, payload=b""),
                       "exact Tensor/Generator deferred-release acknowledgement")
                responses.append((op, 1, b""))
            request = _request(frame["commands"])
            C.need(frame["complete_request_body"] == request
                   and frame["request"] == C.identity(request)
                   and frame["response"] == C.identity(_response(responses)),
                   "whole deferred-release bytes")
    C.need(source_metadata == (1 if opcode == 116 else 0), "exact source pre-query count")
    refusal_proof = None
    if expected_status == 0:
        C.need(len(selected) == target_index + 2, "one result metadata frame after success")
        bind_metadata(selected[-1], after_wire)
        C.need(all(frame["status"] == 0 for frame in selected), "whole successful window")
    else:
        refusal_proof = original.bind_expected_native_error(
            C, native_error, owners, (expected_status,))
    return dict(
        classification="ACTUAL_ORIGINAL_OWNER_LAYOUT_WINDOW_BINDING",
        window=window, case_ordinal=ordinal, stage_index=stage_index,
        opcode=opcode, complete_command=list(command), complete_payload_hex=payload.hex(),
        request=target["request"], response=target["response"], native_status=expected_status,
        original_refusal_proof=refusal_proof,
        complete_frame_identities=[
            dict(request=frame["request"], response=frame["response"], status=frame["status"])
            for frame in selected])
