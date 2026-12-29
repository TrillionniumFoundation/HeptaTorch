#!/usr/bin/env python3
"""Run fixed half-precision Parameter contracts on explicit native/client pairs."""
import argparse
import contextlib
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def plan():
    shapes = [(), (2,), (2, 2), (1, 2, 2), (1, 1, 2, 2)]
    cases = []
    for dtype in ("float16", "bfloat16"):
        for rank, shape in enumerate(shapes):
            for tracked in (False, True):
                cases.append({"name": f"{dtype}_rank{rank}_source{int(tracked)}", "dtype": dtype,
                              "kind": "leaf", "shape": list(shape), "source_tracked": tracked,
                              "no_grad": not tracked, "parameter_first": bool((rank + tracked) % 2)})
        for kind in ("strided", "containers", "disabled", "empty"):
            cases.append({"name": dtype + "_" + kind, "dtype": dtype, "kind": kind,
                          "shape": [0, 2] if kind == "empty" else [2],
                          "source_tracked": kind == "disabled", "no_grad": kind != "strided",
                          "parameter_first": kind in ("containers", "disabled")})
    for dtype in ("float32", "float64"):
        for tracked in (False, True):
            cases.append({"name": f"{dtype}_control_source{int(tracked)}", "dtype": dtype,
                          "kind": "leaf", "shape": [2, 2], "source_tracked": tracked,
                          "no_grad": not tracked, "parameter_first": tracked})
    cases.append({"name": "constructor_rejections", "kind": "rejections"})
    return cases


def nested(values, shape):
    if not shape:
        return values[0]
    if len(shape) == 1:
        return values
    size = math.prod(shape[1:])
    return [nested(values[i * size:(i + 1) * size], shape[1:]) for i in range(shape[0])]


def data(session, ht, values, shape, dtype, tracked=False):
    if math.prod(shape) == 0:
        return session.from_bytes(b"", shape, dtype=dtype, requires_grad=tracked)
    return session.tensor(nested(values, shape), dtype=dtype, requires_grad=tracked)


def words(session, opcode, handle):
    row = session.native.command(opcode, handle)
    need(row.value == handle and len(row.payload) == 64, "complete native ownership record")
    return list(struct.unpack("<8Q", row.payload))


def weak_alive(session, ht, handle):
    try:
        row = session.native.command(43, handle)
    except ht.NativeError as error:
        need(error.status == 6, "expired weak Storage lock status")
        return False
    need(row.value and not row.payload, "valid public StrongHold")
    released = session.native.command(45, row.value)
    need(released.value == 1 and not released.payload, "balanced StrongHold")
    return True


def metadata(tensor):
    m = tensor.metadata()
    return {"handle": tensor._handle, "shape": list(m.shape), "strides": list(m.strides), "dtype": m.dtype.name,
            "requires_grad": m.requires_grad, "is_leaf": m.is_leaf,
            "storage_id": m.storage_id, "version_id": m.version_id,
            "version": m.version, "offset_bytes": m.storage_offset_bytes,
            "data": tensor.to_bytes().hex()}


def gradient_check(parameter, source, session, ht, shape, dtype, observation):
    count = math.prod(shape)
    target = ht.float64 if dtype is ht.float32 else ht.float32
    output = parameter.to(dtype=target)
    seed_values = [float(i + 2) for i in range(count)]
    seed = data(session, ht, seed_values, shape, target)
    output.backward(seed)
    gradient = parameter.grad
    need(gradient is not None and gradient.dtype is dtype and list(gradient.shape) == list(shape),
         "Parameter owns its native gradient in the source dtype")
    need(gradient.tolist() == nested(seed_values, shape), "exact native cast adjoint")
    need(source.grad is None, "Parameter backward must not populate its source's gradient")
    observation["parameter_gradient"] = gradient.to_bytes().hex()
    observation["source_gradient_after_parameter_backward"] = None
    gradient.release()
    del gradient
    seed.release()
    output.release()
    if source.requires_grad:
        source_output = source.to(dtype=target)
        source_seed = data(session, ht, [7.0] * count, shape, target)
        source_output.backward(source_seed)
        original_grad, parameter_grad = source.grad, parameter.grad
        need(original_grad.tolist() == nested([7.0] * count, shape)
             and parameter_grad.tolist() == nested(seed_values, shape),
             "source and Parameter have independent native gradient bindings")
        need(original_grad._handle != parameter_grad._handle, "distinct gradient Tensor identities")
        observation["independent_source_gradient"] = original_grad.to_bytes().hex()
        original_grad.release()
        parameter_grad.release()
        source_seed.release()
        source_output.release()


def exercise(ht, session, case, observation):
    if case["kind"] == "rejections":
        return rejections(ht, session, observation)
    dtype = getattr(ht, case["dtype"])
    shape, kind = tuple(case["shape"]), case["kind"]
    count = math.prod(shape)
    base = None
    if kind == "strided":
        base = session.tensor([0., 1., 2., 3., 4., 5.], dtype=dtype)
        source = base.as_strided((2,), (2,), 1)
        values = [1., 3.]
    else:
        values = [float(i + 1) for i in range(count)]
        source = data(session, ht, values, shape, dtype, case["source_tracked"])
    observation["source_before"] = metadata(source)
    weak = session.native.command(42, source._handle)
    need(weak.value and not weak.payload, "native weak Storage reference")
    storage, version = source.metadata().storage_id, source.metadata().version_id
    observation["storage_before"] = words(session, 51, storage)
    observation["version_before"] = words(session, 52, version)
    requires = kind != "disabled"
    with ht.no_grad() if case["no_grad"] else contextlib.nullcontext():
        if kind == "containers":
            parameters = ht.nn.ParameterList([source])
            parameter = parameters[0]
            mapping = ht.nn.ParameterDict({"weight": parameter})
            module = ht.nn.Module()
            module.list = parameters
            module.mapping = mapping
            need(list(parameters.parameters()) == [parameter]
                 and mapping["weight"] is parameter and list(module.parameters()) == [parameter],
                 "ParameterList/ParameterDict preserve native parameter identity")
            names = [name for name, _ in module.named_parameters(remove_duplicate=False)]
            need(names == ["list.0", "mapping.weight"], "both registered paths are retained")
            observation["registered_paths"] = names
        else:
            parameter = ht.nn.Parameter(source, requires_grad=requires)
        need(parameter.requires_grad is requires, "Parameter requires_grad is independent of no_grad context")
    observation["parameter_created"] = metadata(parameter)
    need(parameter._handle != source._handle and parameter.is_leaf and parameter.grad_fn is None,
         "Parameter is a distinct native leaf without a source gradient edge")
    need(parameter.metadata().storage_id == storage and parameter.metadata().version_id == version,
         "Parameter shares the actual source Storage and Version")
    need(parameter.to_bytes() == source.to_bytes() and parameter.stride() == source.stride()
         and parameter.storage_offset() == source.storage_offset(), "exact data and strided alias layout")
    need(source.requires_grad is case["source_tracked"] and parameter.grad is None,
         "constructing Parameter preserves the source flag and starts with no gradient")
    need(session.audit(), "complete live Owner audit after Parameter construction")
    observation["live_owner_after_creation"] = True
    if requires:
        gradient_check(parameter, source, session, ht, shape, dtype, observation)
    else:
        need(parameter.grad is None and not parameter.requires_grad, "disabled Parameter has no gradient binding")
    initial_version = parameter._version
    with ht.no_grad():
        source.fill_(4.0)
    need(parameter.to_bytes() == source.to_bytes()
         and parameter.tolist() == nested([4.0] * count, shape), "mutation through source reaches Parameter alias")
    need(source._version == parameter._version == initial_version + 1,
         "one shared native Version increment")
    observation["parameter_after_alias_mutation"] = metadata(parameter)
    observation["version_after_mutation"] = words(session, 52, version)
    if base is not None:
        need(base.tolist() == [0., 4., 2., 4., 4., 5.], "strided mutation touches only logical source elements")
        observation["base_after_mutation"] = base.to_bytes().hex()
    need(session.audit(), "live Owner audit after gradients and alias mutation")
    first, survivor = (parameter, source) if case["parameter_first"] else (source, parameter)
    first.release()
    need(survivor.tolist() == nested([4.0] * count, shape) and weak_alive(session, ht, weak.value),
         "the surviving alias keeps Storage alive after either release order")
    need(session.audit(), "Owner audit between alias releases")
    survivor.release()
    if base is not None:
        base.release()
    observation["storage_final"] = words(session, 51, storage)
    observation["storage_expired"] = not weak_alive(session, ht, weak.value)
    need(observation["storage_expired"] and observation["storage_final"][5] == 0
         and observation["storage_final"][7] == 1, "all alias Storage obligations and payload released")
    row = session.native.command(44, weak.value)
    need(row.value == 1 and not row.payload, "final weak reference released")
    need(session.audit(), "complete final Owner audit")
    observation["final_owner_audit"] = True
    return observation


def rejections(ht, session, observation):
    checked = []
    for name, value in (("int64", 1), ("int32", 1), ("uint8", 1), ("bool", True), ("complex64", 1 + 2j)):
        source = session.tensor([value], dtype=getattr(ht, name))
        before = session.native.command(54).payload
        try:
            ht.nn.Parameter(source)
        except TypeError as error:
            need(str(error) == "only floating-point Parameters can require gradients", "unchanged dtype refusal")
        else:
            raise AssertionError("non-floating Parameter unexpectedly accepted")
        need(session.native.command(54).payload == before, "dtype preflight leaves native ownership unchanged")
        checked.append(name)
        source.release()
    source = session.tensor([1.0])
    for label, invoke in (("non_tensor", lambda: ht.nn.Parameter([1.])),
                          ("invalid_flag", lambda: ht.nn.Parameter(source, requires_grad=1))):
        completed = session.native._completed
        try:
            invoke()
        except TypeError:
            pass
        else:
            raise AssertionError("invalid Parameter caller input accepted")
        need(session.native._completed == completed, "caller rejection occurs before native transport")
        checked.append(label)
    source.release()
    need(session.audit(), "Owner audit after constructor rejections")
    observation["rejections"] = checked
    observation["final_owner_audit"] = True
    return observation


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "clean native process completion")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "unchanged native executable")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    need(len(events) == terminal["completed_frames"], "complete frame index")
    for filename, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                                 ("responses.frames.bin", b"HTOWNS01", "response")):
        raw, offset = (directory / filename).read_bytes(), 0
        for number, event in enumerate(events, 1):
            need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete envelope")
            end = offset + 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
            need(end <= len(raw) and event["frame"] == number and pin(raw[offset:end]) == event[key],
                 "whole transport frame identity")
            offset = end
        need(offset == len(raw), "complete stream EOF")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    client = args.client.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    need(len(paths) == 14, "complete fourteen-file client")
    sources = {p.name: pin(p.read_bytes()) for p in paths}
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "selected native image identity")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    need(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = plan()
    save(args.output / "plan.json", cases)
    rows = []
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    exercise(ht, session, case, row["observation"])
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
                    try:
                        row["owner_audit_after_failure"] = session.audit()
                    except BaseException:
                        row["owner_audit_after_failure"] = False
                        row["owner_failure"] = traceback.format_exc()
            row["frames"] = check_trace(trace, native)
        except BaseException:
            row["status"] = "FAIL"
            row["process_or_trace_error"] = traceback.format_exc()
        finally:
            ht.set_grad_enabled(True)
        rows.append(row)
        save(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "error": row.get("error", row.get("process_or_trace_error"))}), flush=True)
    unchanged = sources == {p.name: pin(p.read_bytes()) for p in paths} and native == pin(args.binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.half-parameter.native.r52.v1", "label": args.label,
              "status": "PASS" if unchanged and passed == len(cases) else "FAIL", "passed": passed,
              "total": len(cases), "cases": rows, "native": native, "client": str(client),
              "sources": sources, "all_inputs_unchanged": unchanged,
              "runner": pin(Path(__file__).read_bytes()), "frames": sum(r.get("frames", 0) for r in rows),
              "numerical_oracle": "fixed exact dyadic values and independently specified cast adjoints",
              "tensor_arithmetic": "HIA native commands", "full_frontend_contract_qualified": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    print(json.dumps({"status": report["status"], "passed": passed, "total": len(cases),
                      "frames": report["frames"]}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
