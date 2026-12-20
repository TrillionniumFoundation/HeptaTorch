"""Independent Saved/Version lifecycle checks for the detached-leaf repair.

The fill commands are taken from the HIA source: typed_command dispatches
opcode 100 to typed_fill(state, node, word, no_grad). The rank-N dispatcher
selects opcode 201 and u1524_rankn_fill_command decodes version, action,
handle, word and no_grad in that order. Both routes retain actual native
Version updates; no Python array operation substitutes for a mutation.
"""
import argparse
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
import heptatorch as ht
from heptatorch import nn


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def refuses(status, operation):
    try:
        operation()
    except ht.NativeError as error:
        need(error.status == status, "exact native Saved/gradient refusal status")
        return
    raise AssertionError("required native refusal did not occur")


def data(values, dtype):
    return struct.pack("<" + str(len(values)) + dtype.format, *values)


def fill_command(tensor, value, no_grad=1):
    meta = tensor.metadata()
    word = int.from_bytes(struct.pack("<" + meta.dtype.format, value), "little")
    if len(meta.shape) > 4:
        return (201, 1, 1, tensor._handle, word, no_grad)
    return (100, tensor._handle, word, no_grad)


def fill(tensor, value, no_grad=1):
    command = fill_command(tensor, value, no_grad)
    row = tensor._session.native.command(*command)
    need(row.value == 1 and not row.payload, "complete native fill acknowledgement")
    return command[0]


def tensor_snapshot(tensor):
    metadata = asdict(tensor.metadata())
    metadata["dtype"] = metadata["dtype"].name
    return {"metadata": metadata, "values_hex": tensor.to_bytes().hex()}


def snapshots(named):
    return {name: tensor_snapshot(tensor) for name, tensor in named.items()}


def make_pair(session, dtype, layout):
    if layout == "scalar":
        shape, values, touched = (), [2.], [0]
    elif layout == "vector":
        shape, values, touched = (2,), [2., 3.], [0, 1]
    elif layout == "transpose":
        shape, values, touched = (2, 2), [2., 3., 4., 5.], [0, 1, 2, 3]
    elif layout == "offset_stride":
        shape, values, touched = (2, 3), [2., 3., 4., 5., 6., 7.], [1, 3]
    elif layout == "rank5":
        shape, values, touched = (1, 1, 1, 1, 2), [2., 3.], [0, 1]
    else:
        raise ValueError("unknown fixed layout")
    base = session.from_bytes(data(values, dtype), shape, dtype=dtype, requires_grad=True)
    if layout == "transpose":
        source = base.transpose(0, 1)
    elif layout == "offset_stride":
        # Establish the public view independently of its differentiation route.
        base.requires_grad_(False)
        source = base.as_strided((2,), (2,), 1)
        base.requires_grad_(True)
    else:
        source = base
    detached = source.detach().requires_grad_(True)
    base_meta, source_meta, detached_meta = base.metadata(), source.metadata(), detached.metadata()
    need(detached_meta.is_leaf and detached_meta.requires_grad and detached._handle != source._handle, "independent detached native leaf")
    need(base_meta.storage_id == source_meta.storage_id == detached_meta.storage_id, "actual shared Storage")
    need(base_meta.version_id == source_meta.version_id == detached_meta.version_id, "actual shared Version")
    need(base_meta.version == source_meta.version == detached_meta.version, "same initial mutation counter")
    need(source_meta.shape == detached_meta.shape and source_meta.strides == detached_meta.strides and source_meta.storage_offset_bytes == detached_meta.storage_offset_bytes, "complete alias geometry")
    base.grad = session.full(shape, 7., dtype=dtype)
    detached.grad = session.full(detached_meta.shape, 11., dtype=dtype)
    return base, source, detached, values, touched


def saved_graph(tensor):
    # The existing tracked-scan route supplies the rank-5 Saved input contract.
    return tensor.cumprod(-1) if tensor.ndim > 4 else tensor * tensor


def stale_alias_case(session, dtype, layout, direction):
    base, source, detached, values, touched = make_pair(session, dtype, layout)
    active, mutator = (detached, source) if direction == "source_to_detached" else (base, detached)
    output = saved_graph(active)
    seed = session.ones(output.shape, dtype=dtype)
    base_gradient, detached_gradient = base.grad, detached.grad
    watched = {"base": base, "source": source, "detached": detached,
               "base_gradient": base_gradient, "detached_gradient": detached_gradient,
               "output": output, "seed": seed}
    before_fill = snapshots(watched)
    opcode = fill(mutator, 8.)
    expected = list(values)
    for index in touched:
        expected[index] = 8.
    need(base.to_bytes() == data(expected, dtype), "typed fill writes the selected alias storage locations")
    need(detached.to_bytes() == data([8.] * detached.numel(), dtype), "detached alias sees the real storage mutation")
    need(base.metadata().version == source.metadata().version == detached.metadata().version == before_fill["base"]["metadata"]["version"] + 1, "one shared native Version increment")
    after_fill = snapshots(watched)
    refuses(6, lambda: output.backward(seed))
    after_refusal = snapshots(watched)
    need(after_refusal == after_fill, "stale Saved backward leaves every value, gradient, version and public identity unchanged")
    need(base.grad is base_gradient and detached.grad is detached_gradient, "failed backward preserves actual gradient bindings")
    return {"dtype": dtype.name, "layout": layout, "direction": direction,
            "fill_opcode": opcode, "saved_refusal_status": 6,
            "before_fill": before_fill, "after_fill_and_refusal": after_refusal}


def same_frame_rollback(session, dtype, direction):
    base, source, detached, values, _ = make_pair(session, dtype, "vector")
    active, mutator = (detached, source) if direction == "source_to_detached" else (base, detached)
    output = active * active
    seed = session.ones((2,), dtype=dtype)
    watched = {"base": base, "detached": detached, "base_gradient": base.grad,
               "detached_gradient": detached.grad, "output": output, "seed": seed}
    before = snapshots(watched)
    command = fill_command(mutator, 8.)
    refuses(6, lambda: session.native.request([command, (57, output._handle, seed._handle, 0)]))
    need(snapshots(watched) == before, "one failed mutation/backward frame rolls back the fill and all gradient/version changes")
    output.backward(seed)
    prior = 11. if direction == "source_to_detached" else 7.
    need(active.grad.to_bytes() == data([prior + 2. * value for value in values], dtype), "original graph remains usable after the rolled-back trial")
    other = base if active is detached else detached
    need(other.grad.to_bytes() == data([7. if active is detached else 11.] * 2, dtype), "independent gradient leaf remains unchanged")
    need(base.metadata().version == detached.metadata().version == before["base"]["metadata"]["version"], "rolled-back fill leaves no surviving version increment")
    return {"dtype": dtype.name, "direction": direction, "trial_refusal_status": 6,
            "before_trial": before, "after_recovery": snapshots(watched)}


def tracked_fill_guard(session, dtype):
    base, source, detached, _, _ = make_pair(session, dtype, "vector")
    watched = {"base": base, "detached": detached, "base_gradient": base.grad,
               "detached_gradient": detached.grad}
    before = snapshots(watched)
    for parameter in (base, detached):
        command = fill_command(parameter, 8., no_grad=0)
        refuses(5, lambda command=command: session.native.request([command]))
        need(snapshots(watched) == before, "owner repair keeps the gradient-mode mutation guard")
    return {"dtype": dtype.name, "guard_status": 5, "unchanged": before}


def source_release_lifetime(session, dtype):
    base = session.tensor([2., 3.], dtype=dtype, requires_grad=True)
    first = base.detach()
    detached = first.detach().requires_grad_()
    detached.grad = session.tensor([11., 13.], dtype=dtype)
    gradient = detached.grad
    output = detached * detached
    seed = session.ones((2,), dtype=dtype)
    before = detached.metadata()
    base.release()
    first.release()
    need(detached.to_bytes() == data([2., 3.], dtype), "detached storage survives both public source releases")
    need(detached.metadata() == before, "source release does not change detached metadata or version")
    fill(detached, 8.)
    watched = {"detached": detached, "gradient": gradient, "output": output, "seed": seed}
    after_fill = snapshots(watched)
    refuses(6, lambda: output.backward(seed))
    need(snapshots(watched) == after_fill, "released source does not bypass the Saved version check")
    detached.release()
    need(gradient.to_bytes() == data([11., 13.], dtype), "published gradient survives detached public-handle release")
    return {"dtype": dtype.name, "saved_refusal_status": 6,
            "live_after_source_release": after_fill, "surviving_gradient": tensor_snapshot(gradient)}


def clone_version_isolation(session, dtype):
    base = session.tensor([2., 3.], dtype=dtype, requires_grad=True)
    detached = base.detach().requires_grad_()
    independent = detached.clone().detach().requires_grad_()
    output = independent * independent
    seed = session.ones((2,), dtype=dtype)
    before = independent.metadata()
    need(before.storage_id != base.metadata().storage_id and before.version_id != base.metadata().version_id, "clone has independent native Storage and Version")
    fill(base, 8.)
    output.backward(seed)
    need(independent.to_bytes() == data([2., 3.], dtype) and independent.grad.to_bytes() == data([4., 6.], dtype), "unrelated native version changes do not reject an independent clone graph")
    need(independent.metadata() == before and base.grad is None and detached.grad is None, "only the intended independent leaf accumulates a gradient")
    return {"dtype": dtype.name, "base": tensor_snapshot(base),
            "independent": tensor_snapshot(independent), "gradient": tensor_snapshot(independent.grad)}


def parameter_module_sgd_control(session):
    class SquaredParameter(nn.Module):
        def __init__(self, source):
            super().__init__()
            self.weight = nn.Parameter(source)

        def forward(self):
            return (self.weight * self.weight).sum()

    source = session.tensor([4.])
    model = SquaredParameter(source)
    optimizer = ht.optim.SGD(model.parameters(), lr=.25)
    losses = []
    for _ in range(4):
        optimizer.zero_grad()
        loss = model()
        losses.append(loss.item())
        loss.backward()
        optimizer.step()
    state = model.state_dict()
    need(losses == [16., 4., 1., .25] and model.weight.tolist() == [.25], "F32 Module/Parameter/SGD genuine training control")
    need(source.tolist() == [.25] and state["weight"].to_bytes() == model.weight.to_bytes(), "source and state dictionary see actual native parameter storage")
    need(model.weight.is_leaf and model.weight.requires_grad and not state["weight"].requires_grad, "module state preserves parameter versus detached-state roles")
    return {"losses": losses, "parameter": tensor_snapshot(model.weight),
            "source": tensor_snapshot(source), "state": tensor_snapshot(state["weight"])}


def f64_parameter_saved_control(session):
    source = session.tensor([2., 3.], dtype=ht.float64)
    parameter = nn.Parameter(source)
    parameter.grad = session.tensor([11., 13.], dtype=ht.float64)
    output = parameter * parameter
    seed = session.ones((2,), dtype=ht.float64)
    fill(source, 8.)
    watched = {"source": source, "parameter": parameter, "gradient": parameter.grad,
               "output": output, "seed": seed}
    before = snapshots(watched)
    refuses(6, lambda: output.backward(seed))
    need(snapshots(watched) == before, "F64 Parameter preserves native Saved/Version alias obligations")
    source.release()
    need(parameter.tolist() == [8., 8.] and parameter.is_leaf and parameter.requires_grad, "F64 Parameter remains usable after source release")
    return {"saved_refusal_status": 6, "before_refusal": before,
            "parameter_after_source_release": tensor_snapshot(parameter)}


def cases():
    result = []
    directions = ("source_to_detached", "detached_to_source")
    for dtype in (ht.float32, ht.float64):
        for layout in ("scalar", "vector", "transpose", "offset_stride", "rank5"):
            for direction in directions:
                result.append((f"{dtype.name}_{layout}_{direction}",
                               lambda session, d=dtype, l=layout, k=direction: stale_alias_case(session, d, l, k)))
        for direction in directions:
            result.append((f"{dtype.name}_same_frame_{direction}",
                           lambda session, d=dtype, k=direction: same_frame_rollback(session, d, k)))
        for name, operation in (("tracked_fill_guard", tracked_fill_guard),
                                ("source_release_lifetime", source_release_lifetime),
                                ("clone_version_isolation", clone_version_isolation)):
            result.append((dtype.name + "_" + name, lambda session, d=dtype, op=operation: op(session, d)))
    result.extend([("f32_parameter_module_sgd_control", parameter_module_sgd_control),
                   ("f64_parameter_saved_control", f64_parameter_saved_control)])
    return result


def native_source_provenance(path):
    raw = path.read_bytes()
    source = raw.decode("utf-8")
    wanted = {"typed_fill", "u1524_rankn_fill_command", "rankn_half_arithmetic_previous_command"}
    found = {}
    dispatches = []
    for match in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", source, re.M | re.S):
        name, body = match.group(1), match.group()
        if name in wanted:
            found[name] = body
        if '"function":"typed_fill"' in body and '"value":100' in body:
            dispatches.append({"function": name, "identity": pin(body.encode())})
    need(set(found) == wanted and dispatches, "HIA source contains all typed-fill definitions and opcode-100 dispatch")
    need('"value":201' in found["rankn_half_arithmetic_previous_command"] and '"function":"u1524_rankn_fill_command"' in found["rankn_half_arithmetic_previous_command"], "actual rank-N opcode-201 dispatch")
    need('word_at' in found["u1524_rankn_fill_command"] and 'no_grad_at' in found["u1524_rankn_fill_command"] and '"function":"bump_version"' in found["typed_fill"], "fill carries literal word, gradient mode and real version update")
    return {"runtime_source": pin(raw), "functions": {name: pin(body.encode()) for name, body in found.items()}, "opcode100_dispatches": dispatches}


def read_frames(path, magic):
    raw = path.read_bytes()
    frames, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete trace envelope")
        size, = struct.unpack_from("<Q", raw, offset + 8)
        end = offset + 16 + size
        need(end <= len(raw), "complete trace body")
        frames.append(raw[offset:end])
        offset = end
    return frames


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0 and not terminal["cleanup_errors"], "clean native process exit")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "unchanged complete native image")
    requests = read_frames(directory / "requests.frames.bin", b"HTOWNR01")
    responses = read_frames(directory / "responses.frames.bin", b"HTOWNS01")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    need(len(events) == len(requests) == len(responses) == terminal["completed_frames"], "all request/response pairs present")
    for index, (event, request, response) in enumerate(zip(events, requests, responses), 1):
        need(event["frame"] == index and event["request"] == pin(request) and event["response"] == pin(response), "independent complete-frame identity readback")
        need(response[16:24] == b"HTORSP03" and struct.unpack_from("<Q", response, 40)[0] == event["status"], "actual recorded native response status")
    return len(events)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--runtime-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.sha256, "pinned native image")
    provenance = native_source_provenance(args.runtime_source)
    args.output.mkdir(parents=True, exist_ok=False)
    modules = (ht, ht.optim, nn, ht._tensor, ht._native, ht._tensor._rankn)
    paths = {"tests/f64_detach_leaf_v1/check_versions.py": Path(__file__).resolve()}
    paths.update({"bindings/python/heptatorch/" + Path(module.__file__).name: Path(module.__file__).resolve() for module in modules})
    sources = {name: pin(path.read_bytes()) for name, path in paths.items()}
    rows = []
    for name, operation in cases():
        row = {"case": name, "status": "FAIL"}
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.sha256, trace_directory=args.output / name, timeout=120) as session:
                row["observed"] = operation(session)
                need(session.audit(), "native object obligations after complete lifecycle")
            row["frames"] = check_trace(args.output / name, native)
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
        save(args.output / (name + ".json"), row)
        rows.append(row)
        print(json.dumps({key: value for key, value in row.items() if key != "observed"}, sort_keys=True), flush=True)
    unchanged = (pin(args.binary.read_bytes()) == native and pin(args.runtime_source.read_bytes()) == provenance["runtime_source"] and all(pin(path.read_bytes()) == sources[name] for name, path in paths.items()))
    report = {"schema": "heptatorch.detached-leaf.shared-version-lifecycle.v1", "native": native,
              "status": "PASS" if unchanged and all(row["status"] == "PASS" for row in rows) else "FAIL",
              "total": len(rows), "passed": sum(row["status"] == "PASS" for row in rows),
              "frames": sum(row.get("frames", 0) for row in rows), "native_processes": len(rows),
              "cases": [{key: value for key, value in row.items() if key != "observed"} for row in rows],
              "source_identity": sources, "native_command_provenance": provenance,
              "all_inputs_unchanged": unchanged, "torch_or_numpy_executed": False,
              "full_pytorch_qualification": False}
    save(args.output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "total", "passed", "frames")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
