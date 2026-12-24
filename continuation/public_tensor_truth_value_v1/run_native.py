#!/usr/bin/env python3
"""Execute bounded truth-value cases on the exact HIA image, with full Owner and fresh replay."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}


def bootstrap():
    root = Path(__file__).resolve(strict=True).parents[2]
    path = root / COMMON["path"]
    raw = path.read_bytes()
    got = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
           "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if got != {k: COMMON[k] for k in got} or "truth_common" in sys.modules:
        raise ValueError("fresh exact complete common program")
    module = types.ModuleType("truth_common")
    module.__file__ = str(path)
    sys.modules["truth_common"] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.physical(path, COMMON)
    return module


def unchanged_owner(C, before, after):
    C.need(before["raw"] == after["raw"]
           and before["record"]["pointer"] == after["record"]["pointer"]
           and before["record"]["length"] == after["record"]["length"],
           "truth conversion preserves every original Owner byte and pointer")


def replay(C, S, H, OWNER, binary, expected, case_directory):
    source = case_directory / "native"
    destination = case_directory / "replay"
    requests, _ = C.physical(source / "requests.frames.bin", track=False)
    import struct
    at = 0
    frames = 0
    with OWNER.replay_type(H.NativeSession)(
            binary, expected_sha256=expected, trace_directory=destination, timeout=10) as session:
        while at < len(requests):
            magic, size = struct.unpack_from("<8sQ", requests, at)
            C.need(magic == b"HTOWNR01" and at + 16 + size <= len(requests),
                   "complete recorded replay request")
            body = requests[at + 16:at + 16 + size]
            at += 16 + size
            try:
                session.exchange(body)
            except H.NativeError:
                pass
            frames += 1
    C.need(at == len(requests), "all original requests replayed once")
    for name in ("requests.frames.bin", "responses.frames.bin"):
        original, _ = C.physical(source / name, track=False)
        restored, _ = C.physical(destination / name, track=False)
        C.need(original == restored, "full cold replay wire bytes")
    raw, fact = C.physical(destination / "full-owner-replay.json", track=False)
    proof = C.decode(raw)
    C.need(proof["status"] == "PASS" and proof["reads"] == proof["expected_reads"] > 0,
           "every complete Owner observation matched in fresh native process")
    for directory in (source, destination):
        value, _ = C.physical(directory / "transport.json", track=False)
        transport = C.decode(value)
        C.need(transport["exit_code"] == 0 and transport["process_stopped"] is True
               and transport["clean_eof"] is True and not transport["cleanup_errors"]
               and transport["attempted_frames"] == transport["completed_frames"] == frames
               and transport["stderr"]["bytes"] == transport["stdout_after_responses"]["bytes"] == 0,
               "native processes stopped with original complete EOF/streams")
    return {"frames": frames, "complete_owner_reads": proof["reads"],
            "all_wire_bytes_equal": True, "complete_replay_report": fact}


def one_case(C, S, H, OWNER, binary, expected, output, case):
    directory = output / "cases" / case["id"]
    directory.mkdir(parents=True)
    result = {"id": case["id"], "status": "RUNNING", "primary": None, "retention": [],
              "native_execution_performed": False, "operations": [], "frame_intervals": []}
    session = collector = None
    owned = []
    intervals = []
    try:
        C.need(H.is_grad_enabled() is True, "default native request mode")
        session = H.TensorSession(binary, expected_sha256=expected,
                                  trace_directory=directory / "native", timeout=10)
        result["native_execution_performed"] = True
        result["native_pid"] = session.native.pid
        root = session.from_bytes(bytes.fromhex(case["base_raw"]), case["base_shape"],
                                  dtype=getattr(H, case["dtype"]),
                                  requires_grad=case["requires_grad"])
        owned.append(root)
        collector = OWNER.Collector(session.native, directory / "native" / "owners")
        collector.bind_root(root._handle)
        if case["layout"] == "offset-one":
            tensor = root.as_strided((1,), (2,), 1)
        elif case["layout"] == "transpose":
            tensor = root.transpose(0, 1)
        else:
            tensor = root
        if tensor is not root:
            owned.append(tensor)
        meta = C.primitive_metadata(tensor.metadata())
        logical = tensor.to_bytes().hex()
        result["metadata_before"] = meta
        result["logical_raw_before"] = logical
        C.need(meta["shape"] == case["shape"] and meta["strides"] == case["stride"]
               and meta["dtype"] == case["dtype"] and meta["requires_grad"] is case["requires_grad"]
               and meta["storage_offset_bytes"] == case["storage_offset"] * getattr(H, case["dtype"]).itemsize
               and logical == case["logical_raw"], "actual complete native fixture geometry and bytes")
        before = collector.capture("before-five-truth-operations")
        observations = result["operations"]
        result["frame_intervals"] = intervals
        for operation in S.OPERATIONS:
            start = session.native._completed
            actual = S.observe_operation(tensor, operation)
            end = session.native._completed
            intervals.append({"operation": operation, "start": start, "end": end})
            observations.append({"operation": operation, "result": actual})
            C.need(actual == S.expected_operation(case, operation),
                   "actual HIA-backed Python truth result: " + case["id"])
        after = collector.capture("after-five-truth-operations")
        unchanged_owner(C, before, after)
        item_start = session.native._completed
        if case["expected"]["kind"] == "raise":
            try:
                tensor.item()
            except Exception as exc:
                item = C.error(exc)
            else:
                raise ValueError("native nonsingleton item unexpectedly returned")
            C.need(item == {"type": "ValueError",
                           "message": "item() requires exactly one Tensor element"},
                   "original item() exception behavior unchanged")
        else:
            value = tensor.item()
            item = {"python_type": type(value).__name__, "truth": bool(value)}
            C.need(item["truth"] is case["expected"]["value"], "actual unchanged native scalar decoder")
        after_item = collector.capture("after-independent-item-control")
        unchanged_owner(C, after, after_item)
        result["metadata_after"] = C.primitive_metadata(tensor.metadata())
        result["logical_raw_after"] = tensor.to_bytes().hex()
        C.need(result["metadata_after"] == meta and result["logical_raw_after"] == logical,
               "all complete native input state unchanged")
        after_readback = collector.capture("after-full-input-readback")
        unchanged_owner(C, after_item, after_readback)
        result.update(status="PASS_NATIVE_TRUTH_OBSERVATION", native_pid=session.native.pid,
                      metadata_before=meta, metadata_after=meta, logical_raw=logical,
                      operations=observations, frame_intervals=intervals, item_behavior=item,
                      item_interval={"start": item_start, "end": after_item["record"]["frame"]},
                      complete_owner_bytes_and_pointer_unchanged=True)
    except BaseException as exc:
        result["status"] = "FAIL_NATIVE_TRUTH_PRESERVED"
        result["primary"] = {**C.error(exc), "traceback": traceback.format_exc()}
    finally:
        if session is not None:
            try:
                for tensor in reversed(owned):
                    if not tensor._released:
                        tensor.release()
                result["native_audit"] = session.audit()
                if collector is not None:
                    result["complete_release"] = collector.finish_after_release()
            except BaseException as exc:
                result["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
            finally:
                try:
                    session.close()
                except BaseException as exc:
                    result["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if result["primary"] is None and not result["retention"]:
        try:
            requests, _ = C.physical(directory / "native" / "requests.frames.bin", track=False)
            frames = S.parse_requests(requests)
            pattern = ([[13, 96]] * 3 + [[98]] if case["expected"]["kind"] == "return"
                       else [[13, 96]])
            for interval in intervals:
                C.need(frames[interval["start"]:interval["end"]] == pattern,
                       "actual truth consumes only fixed metadata/getter frames")
            result["cold_replay"] = replay(C, S, H, OWNER, binary, expected, directory)
        except BaseException as exc:
            result["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if result["primary"] is not None or result["retention"]:
        result["status"] = "FAIL_NATIVE_TRUTH_PRESERVED"
    fact = C.put(directory / "result.json", result)
    return result, fact


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "binary", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C = bootstrap()
    root = Path(args.repository)
    output = C.output_directory(root, args.output)
    report = {"schema": "heptatorch.tensor-truth-value.native-report.v1",
              "status": "RUNNING", "primary": None, "retention": [],
              "full_PyTorch_qualification": False,
              "native_image_modified": False, "native_image_recompiled_here": False,
              "native_execution_performed": False}
    package_state = None
    try:
        root, inputs, own = C.load_inputs(root, args.input, args.input_sha256)
        report["input"] = own
        binary = Path(args.binary)
        C.need(binary.is_absolute() and binary == binary.resolve(strict=True), "canonical actual HIA image")
        basis_raw, basis_fact = C.physical(root / inputs["native_basis"]["path"], inputs["native_basis"])
        basis = C.decode(basis_raw)
        expected = inputs["native_image"]
        C.need(expected == basis["native"] == {
            "bytes": 16101376,
            "sha256": "4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747"},
            "fixed published source image identity")
        raw, fact = C.physical(binary)
        C.need(len(raw) == expected["bytes"] and C.identity(raw)["sha256"] == expected["sha256"]
               and raw.startswith(b"\x7fELF"), "whole actual unchanged native executable")
        report["actual_native_image"] = fact
        report["image_source_contract"] = basis_fact
        source = C.load_module("truth_source", root / inputs["programs"]["source"]["path"],
                               inputs["programs"]["source"])
        (output / "source").mkdir()
        source_report, source_fact = source.run(C, root, inputs, own, output / "source")
        C.need(source_report["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY",
               "fresh actual same-package SOURCE before HIA")
        report["actual_same_run_source"] = source_fact
        S = C.load_module("truth_suite", root / inputs["programs"]["suite"]["path"],
                          inputs["programs"]["suite"])
        H, name, old_path = C.load_package(root, inputs)
        package_state = (name, old_path)
        OWNER = C.load_module("truth_owner", root / inputs["owner_observer"]["path"],
                              inputs["owner_observer"])
        rows = []
        report["cases"] = rows
        for case in S.fixed_cases(root, inputs):
            result, result_fact = one_case(C, S, H, OWNER, binary, expected["sha256"], output, case)
            report["native_execution_performed"] |= result["native_execution_performed"]
            rows.append({"id": case["id"], "status": result["status"], "report": result_fact,
                         "primary": result["primary"], "retention": result["retention"]})
        report["cases"] = rows
        C.need(len(rows) == 79 and all(r["status"] == "PASS_NATIVE_TRUTH_OBSERVATION" for r in rows),
               "every original native case and cold replay")
        C.need(not any(n == "torch" or n.startswith("torch.") or n == "numpy"
                       or n.startswith("numpy.") for n in sys.modules),
               "native side imports no oracle implementation")
        C.stable()
        report.update(status="PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH",
                      native_cases_passed=79, truth_operations_passed=395,
                      complete_original_and_fresh_native_processes=158,
                      native_execution_performed=True, complete_Owner_and_wire_replay=True,
                      all_fixed_inputs_after=list(C.WATCH.values()))
    except BaseException as exc:
        report["status"] = "FAIL_NATIVE_TENSOR_TRUTH_PRESERVED"
        report["primary"] = {**C.error(exc), "traceback": traceback.format_exc()}
    finally:
        if package_state is not None:
            try:
                C.unload_package(*package_state)
            except BaseException as exc:
                report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("truth_source", "truth_suite", "truth_owner"):
            sys.modules.pop(name, None)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = "FAIL_NATIVE_TENSOR_TRUTH_PRESERVED"
    result = C.put(output / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": result,
                      "full_PyTorch_qualification": False}, sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "PASS_BOUNDED_ACTUAL_NATIVE_TENSOR_TRUTH" else 1


if __name__ == "__main__":
    raise SystemExit(main())
