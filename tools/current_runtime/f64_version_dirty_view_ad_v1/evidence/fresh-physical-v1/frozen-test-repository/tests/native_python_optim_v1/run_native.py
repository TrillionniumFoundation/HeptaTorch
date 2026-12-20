"""Execute the public SGD object against a pinned HIA native executable."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bindings/python"))
import heptatorch as ht


def need(value, message):
    if not value:
        raise AssertionError(message)


def refuses(kind, operation, status=None):
    try:
        operation()
    except kind as error:
        if status is not None:
            need(error.status == status, "exact native refusal status")
        return
    raise AssertionError("required refusal did not occur")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def trained_pair(s):
    x = s.tensor([2., 3.], requires_grad=True)
    y = s.tensor([4.], requires_grad=True)
    loss = (x * x).sum() + (y * y).sum()
    loss.backward()
    return x, y


def native_multi_parameter_step(s):
    x, y = trained_pair(s)
    versions = [x.metadata().version, y.metadata().version]
    optimizer = ht.optim.SGD([x, y], lr=0.125)
    need(optimizer.step() is None, "ordinary step return")
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [3.], "both native parameter updates")
    need([x.metadata().version, y.metadata().version] == [v + 1 for v in versions], "one real mutation per active parameter")
    need(x.grad.tolist() == [4., 6.] and y.grad.tolist() == [8.], "step preserves actual gradients")


def groups_and_scheduler_edit(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([{"params": [x], "lr": 0.125}, {"params": [y], "lr": 0.25}])
    optimizer.step()
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [2.], "per-group rates")
    optimizer.param_groups[0]["lr"] = 0.25
    optimizer.param_groups[1]["lr"] = 0.125
    optimizer.step()
    need(x.tolist() == [0.5, 0.75] and y.tolist() == [1.], "live scheduler-style rate changes")


def skip_missing_gradient(s):
    x = s.tensor([2.], requires_grad=True)
    unused = s.tensor([9.], requires_grad=True)
    untracked = s.tensor([12.])
    (x * x).sum().backward()
    before = [unused.metadata(), untracked.metadata()]
    optimizer = ht.optim.SGD([x, unused, untracked], lr=0.25)
    optimizer.step()
    need(x.item() == 1. and unused.item() == 9. and untracked.item() == 12., "None gradients skip values")
    need([unused.metadata(), untracked.metadata()] == before, "None gradients skip all versions and identities")


def zero_grad_modes(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([x, y])
    gradient = x.grad
    identity = gradient.metadata().storage_id
    optimizer.zero_grad(set_to_none=False)
    need(x.grad.tolist() == [0., 0.] and y.grad.tolist() == [0.], "native gradient zeroing")
    need(x.grad.metadata().storage_id == identity, "zeroing retains real gradient binding")
    optimizer.zero_grad()
    need(x.grad is None and y.grad is None and gradient.tolist() == [0., 0.], "None clearing preserves an already published gradient")
    optimizer.zero_grad(False)
    need(x.grad is None and y.grad is None, "zeroing does not allocate missing gradients")


def repeated_training(s):
    x = s.tensor([4.], requires_grad=True)
    optimizer = ht.optim.SGD([x], lr=0.25)
    observed = []
    for _ in range(4):
        optimizer.zero_grad()
        loss = (x * x).sum()
        observed.append(loss.item())
        loss.backward()
        optimizer.step()
    need(observed == [16., 4., 1., 0.25] and x.item() == 0.25, "four genuine forward/backward/update iterations")
    need(optimizer.state == {}, "plain native SGD needs no per-parameter state")


def closure_once_and_return(s):
    x = s.tensor([4.], requires_grad=True)
    optimizer = ht.optim.SGD([x], lr=0.25)
    called = []
    def closure():
        optimizer.zero_grad()
        loss = (x * x).sum()
        loss.backward()
        called.append(loss)
        return loss
    result = optimizer.step(closure)
    need(len(called) == 1 and result is called[0] and result.item() == 16. and x.item() == 2., "one native training closure and returned loss")


def closure_failure_no_update(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([x, y], lr=0.125)
    before = (x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata())
    def closure():
        raise RuntimeError("caller closure failure")
    refuses(RuntimeError, lambda: optimizer.step(closure))
    need((x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata()) == before, "closure failure precedes optimizer mutation")


def configuration_state_roundtrip(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([{"params": [x], "lr": 0.125}, {"params": [y], "lr": 0.25}])
    state = optimizer.state_dict()
    need(state["state"] == {} and [g["params"] for g in state["param_groups"]] == [[0], [1]], "plain-SGD state and stable parameter order")
    state = json.loads(json.dumps(state))
    optimizer.param_groups[0]["lr"] = 0.5
    optimizer.param_groups[1]["lr"] = 0.5
    optimizer.load_state_dict(state)
    need(optimizer.param_groups[0]["params"][0] is x and optimizer.param_groups[1]["params"][0] is y, "restoring config preserves actual parameter objects")
    optimizer.step()
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [2.], "restored rates drive native updates")


def snapshot_independence(s):
    x = s.tensor([2.], requires_grad=True)
    optimizer = ht.optim.SGD([x], lr=0.125)
    state = optimizer.state_dict()
    state["param_groups"][0]["lr"] = 0.25
    state["param_groups"][0]["params"].append(500)
    need(optimizer.param_groups[0]["lr"] == 0.125 and optimizer.param_groups[0]["params"] == [x], "state snapshot has no mutable optimizer aliases")
    restored = optimizer.state_dict()
    optimizer.load_state_dict(restored)
    restored["param_groups"][0]["lr"] = 0.5
    need(optimizer.param_groups[0]["lr"] == 0.125, "loaded groups do not alias caller dictionaries")


def malformed_state_no_partial_restore(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([{"params": [x], "lr": 0.125}, {"params": [y], "lr": 0.25}])
    original = optimizer.state_dict()
    bad = []
    item = copy.deepcopy(original); item["param_groups"][1]["lr"] = -1; bad.append((ValueError, item))
    item = copy.deepcopy(original); item["param_groups"][1]["momentum"] = 0.5; bad.append((NotImplementedError, item))
    item = copy.deepcopy(original); item["param_groups"][1]["params"] = [0]; bad.append((ValueError, item))
    item = copy.deepcopy(original); item["param_groups"][1]["params"] = []; bad.append((ValueError, item))
    item = copy.deepcopy(original); item["param_groups"].pop(); bad.append((ValueError, item))
    item = copy.deepcopy(original); item["state"] = {0: {"momentum_buffer": "unsupported"}}; bad.append((NotImplementedError, item))
    item = copy.deepcopy(original); item["param_groups"][1]["secret_option"] = True; bad.append((TypeError, item))
    for kind, state in bad:
        refuses(kind, lambda state=state: optimizer.load_state_dict(state))
        need(optimizer.state_dict() == original, "entire optimizer configuration unchanged after failed restore")


def add_parameter_group(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD((parameter for parameter in [x]), lr=0.125)
    optimizer.add_param_group({"params": y, "lr": 0.25})
    optimizer.step()
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [2.], "new native parameter group")
    before = optimizer.state_dict()
    refuses(ValueError, lambda: optimizer.add_param_group({"params": [x]}))
    need(optimizer.state_dict() == before, "failed duplicate-group addition changes no configuration")


def duplicate_parameters(s):
    x = s.tensor([1.], requires_grad=True)
    before = s.native._attempted
    refuses(ValueError, lambda: ht.optim.SGD([x, x]))
    refuses(ValueError, lambda: ht.optim.SGD([{"params": [x]}, {"params": [x]}]))
    need(s.native._attempted == before, "duplicate identities rejected before native requests")


def cross_session_parameters(s):
    x = s.tensor([1.], requires_grad=True)
    with ht.TensorSession(s.native.binary, expected_sha256=s.native.identity["sha256"], trace_directory=s.native._trace / "peer") as peer:
        y = peer.tensor([2.], requires_grad=True)
        before = (s.native._attempted, peer.native._attempted)
        refuses(ValueError, lambda: ht.optim.SGD([x, y]))
        need((s.native._attempted, peer.native._attempted) == before, "cross-session parameters rejected before native requests")
        need(peer.audit(), "peer audit")


def leaf_and_dtype_contracts(s):
    x = s.tensor([1.], requires_grad=True)
    refuses(ValueError, lambda: ht.optim.SGD([x + x]))
    refuses(TypeError, lambda: ht.optim.SGD([s.tensor([1.], dtype=ht.float64, requires_grad=True)]))
    refuses(TypeError, lambda: ht.optim.SGD([s.tensor([1], dtype=ht.int64)]))
    refuses(TypeError, lambda: ht.optim.SGD([s.tensor([True], dtype=ht.bool)]))


def higher_rank_native_boundary(s):
    parameter = s.tensor([[[[[4.]]]]], requires_grad=True)
    parameter.grad = s.ones((1, 1, 1, 1, 1))
    before = (parameter.to_bytes(), parameter.metadata())
    refuses(NotImplementedError, lambda: ht.optim.SGD([parameter], lr=.25))
    need((parameter.to_bytes(), parameter.metadata()) == before, "rank-N data remains unchanged at the rank-4 optimizer command boundary")


def invalid_rates_no_wire_effect(s):
    x = s.tensor([1.], requires_grad=True)
    before = s.native._attempted
    for rate in (-1., float("nan"), float("inf"), 1e100):
        refuses(ValueError, lambda rate=rate: ht.optim.SGD([x], lr=rate))
    for rate in (True, "0.1", object()):
        refuses(TypeError, lambda rate=rate: ht.optim.SGD([x], lr=rate))
    need(s.native._attempted == before, "invalid rates rejected before native effects")


def unsupported_options_no_wire_effect(s):
    x = s.tensor([1.], requires_grad=True)
    before = s.native._attempted
    for option in ({"momentum": .5}, {"dampening": .5}, {"weight_decay": .5}, {"nesterov": True}, {"maximize": True}, {"foreach": True}, {"differentiable": True}, {"fused": True}):
        refuses(NotImplementedError, lambda option=option: ht.optim.SGD([x], **option))
    need(s.native._attempted == before, "unsupported optimizer profiles rejected before native effects")


def invalid_runtime_group(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([{"params": [x], "lr": .125}, {"params": [y], "lr": .25}])
    before = (x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata())
    optimizer.param_groups[1]["lr"] = -1
    refuses(ValueError, optimizer.step)
    need((x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata()) == before, "invalid later group cannot update an earlier parameter")
    optimizer.param_groups[1]["lr"] = .25
    optimizer.step()
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [2.], "valid group repair recovers the optimizer")


def native_atomic_failure_and_recovery(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([x, y], lr=.125)
    before = (x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata())
    request = s.native.request
    mutation_frames = []
    def inject_late_invalid_handle(commands):
        commands = tuple(commands)
        if commands and commands[0][0] == 9:
            need(len(commands) == 2 and all(c[0] == 9 for c in commands), "all updates share one native transaction")
            mutation_frames.append(commands)
            commands = commands[:-1] + ((9, 0, commands[-1][2]),)
        return request(commands)
    s.native.request = inject_late_invalid_handle
    try:
        refuses(ht.NativeError, optimizer.step, status=1)
    finally:
        s.native.request = request
    need(len(mutation_frames) == 1, "one deliberately faulted mutation frame, without retry")
    need((x.to_bytes(), y.to_bytes(), x.metadata(), y.metadata()) == before, "real HIA late rejection rolls back every earlier update and version")
    optimizer.step()
    need(x.tolist() == [1.5, 2.25] and y.tolist() == [3.], "same session and optimizer recover after native rejection")


def released_parameter_preflight(s):
    x, y = trained_pair(s)
    optimizer = ht.optim.SGD([x, y], lr=.125)
    y.release()
    before = (x.to_bytes(), x.metadata())
    refuses(ht.ProtocolError, optimizer.step)
    need((x.to_bytes(), x.metadata()) == before, "released later parameter cannot partially update earlier parameters")


def zero_rate_version(s):
    x, _ = trained_pair(s)
    optimizer = ht.optim.SGD([x], lr=0.)
    version = x.metadata().version
    optimizer.step()
    need(x.tolist() == [2., 3.] and x.metadata().version == version + 1, "zero-rate requested native mutation retains its actual version increment")


def empty_parameter(s):
    x = s.zeros((0,), requires_grad=True)
    x.grad = s.zeros((0,))
    optimizer = ht.optim.SGD([x], lr=.125)
    version = x.metadata().version
    optimizer.step()
    need(x.tolist() == [] and x.metadata().version == version + 1, "empty parameter native update")


def leaf_aliases(s):
    x = s.tensor([1., 2.], requires_grad=True)
    alias = x.detach().requires_grad_()
    x.grad = s.tensor([2., 2.])
    alias.grad = s.tensor([3., 3.])
    optimizer = ht.optim.SGD([x, alias], lr=.25)
    version = x.metadata().version
    optimizer.step()
    need(x.tolist() == [-.25, .75] and alias.tolist() == [-.25, .75], "distinct leaf parameters retain ordered updates to shared native storage")
    need(x.metadata().version == alias.metadata().version == version + 2, "shared native version records both mutations")


def concurrent_steps(s):
    x = s.tensor([10.], requires_grad=True)
    x.grad = s.tensor([1.])
    optimizer = ht.optim.SGD([x], lr=.25)
    before = x.metadata().version
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda _: optimizer.step(), range(12)))
    need(x.item() == 7. and x.metadata().version == before + 12, "concurrent optimizer calls serialize native updates")


def caller_contracts(s):
    x = s.tensor([1.], requires_grad=True)
    before = s.native._attempted
    for kind, call in ((ValueError, lambda: ht.optim.SGD([])), (TypeError, lambda: ht.optim.SGD(x)), (TypeError, lambda: ht.optim.SGD([1])), (TypeError, lambda: ht.optim.SGD({x})), (TypeError, lambda: ht.optim.SGD([{"params": [x], "bad": 1}]))):
        refuses(kind, call)
    need(s.native._attempted == before, "invalid caller contracts have no native requests")
    optimizer = ht.optim.SGD([x])
    refuses(TypeError, lambda: optimizer.zero_grad(1))
    refuses(TypeError, lambda: optimizer.step(1))


CASES = [native_multi_parameter_step, groups_and_scheduler_edit, skip_missing_gradient,
         zero_grad_modes, repeated_training, closure_once_and_return,
         closure_failure_no_update, configuration_state_roundtrip, snapshot_independence,
         malformed_state_no_partial_restore, add_parameter_group, duplicate_parameters,
         cross_session_parameters, leaf_and_dtype_contracts, higher_rank_native_boundary, invalid_rates_no_wire_effect,
         unsupported_options_no_wire_effect, invalid_runtime_group,
         native_atomic_failure_and_recovery, released_parameter_preflight,
         zero_rate_version, empty_parameter, leaf_aliases, concurrent_steps, caller_contracts]


def read_frames(path, magic):
    raw = path.read_bytes()
    frames, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete trace envelope")
        size, = struct.unpack_from("<Q", raw, offset + 8)
        end = offset + 16 + size
        need(end <= len(raw), "complete trace frame")
        frames.append(raw[offset:end])
        offset = end
    return frames


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0 and not terminal["cleanup_errors"], "complete clean native process")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "native executable identity before and after")
    requests = read_frames(directory / "requests.frames.bin", b"HTOWNR01")
    responses = read_frames(directory / "responses.frames.bin", b"HTOWNS01")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    need(len(requests) == len(responses) == len(events) == terminal["completed_frames"], "every request has one complete recorded response")
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        need(event["frame"] == number and event["request"] == pin(request) and event["response"] == pin(response), "independent whole-frame readback")
        need(response[16:24] == b"HTORSP03" and struct.unpack_from("<Q", response, 40)[0] == event["status"], "native application response status")
    return len(events)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "pinned native image")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    source_root = Path(__file__).resolve().parents[2]
    source_files = [Path(__file__).resolve()] + sorted({
        Path(module.__file__).resolve()
        for module in (ht, ht.optim, ht._tensor, ht._native, ht._tensor._rankn)
    })
    sources = {str(path.relative_to(source_root)): pin(path.read_bytes()) for path in source_files}
    rows = []
    for case in CASES:
        row = {"case": case.__name__, "status": "FAIL"}
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256, trace_directory=out / case.__name__, timeout=120) as session:
                case(session)
                need(session.audit(), "native obligations after case")
            trace_dirs = [out / case.__name__]
            if (out / case.__name__ / "peer").is_dir():
                trace_dirs.append(out / case.__name__ / "peer")
            row["frames"] = sum(check_trace(path, native) for path in trace_dirs)
            row["native_processes"] = len(trace_dirs)
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
        save(out / (case.__name__ + ".json"), row)
        print(json.dumps(row, sort_keys=True), flush=True)
    unchanged = pin(args.binary.read_bytes()) == native and all(pin((source_root / path).read_bytes()) == identity for path, identity in sources.items())
    report = {"status": "PASS" if unchanged and all(row["status"] == "PASS" for row in rows) else "FAIL", "cases": rows, "passed": sum(row["status"] == "PASS" for row in rows), "total": len(rows), "native": native, "source_identity": sources, "all_inputs_unchanged": unchanged, "frames": sum(row.get("frames", 0) for row in rows), "native_processes": sum(row.get("native_processes", 0) for row in rows), "tensor_arithmetic": "HIA native commands", "torch_or_numpy_executed": False, "scope": "F32 plain SGD Python optimizer object", "full_optimizer_contract_qualified": False, "full_PyTorch_frontend_qualified": False}
    save(out / "report.json", report)
    need(report["status"] == "PASS", "complete public SGD regression")


if __name__ == "__main__":
    main()
