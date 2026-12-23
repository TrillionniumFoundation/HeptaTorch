"""Exercise native F64 self-multiplication with gradient recording disabled."""

import argparse
from fractions import Fraction
import hashlib
import importlib
import json
from pathlib import Path
import sys
import traceback
import types


HELPER_SHA256 = "acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"


def helper_module():
    path = Path(__file__).absolute().parent.parent / "rankn_f64_regression_r41_v1/run.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HELPER_SHA256:
        raise ValueError("the complete original regression helper must remain unchanged")
    module = types.ModuleType("heptatorch_r42_unchanged_regression_helpers")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module, {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


HELPER, HELPER_PIN = helper_module()
require, pin, save, pack = HELPER.require, HELPER.pin, HELPER.save, HELPER.pack
snapshot, check_gradient = HELPER.snapshot, HELPER.check_gradient


def plan():
    return [{"id": "selfmul-nograd-rank" + str(rank) + "-" + parent + "-" + kind,
             "rank": rank, "parent": parent, "kind": kind}
            for rank in (5, 64) for parent in ("leaf", "dense_view", "transpose", "broadcast", "offset")
            for kind in ("ownership", "nested_restoration")]


def squared(values):
    result = []
    for value in values:
        exact = Fraction.from_float(value) ** 2
        rounded = float(exact)
        require(Fraction.from_float(rounded) == exact, "exact dyadic self-multiply test design")
        result.append(rounded)
    return result


def observe_case(api, session, case):
    rank = case["rank"]
    leaf_shape = (1,) * (rank - 2) + (2, 3)
    values = [2.0, -3.0, 0.5, 1.25, 4.0, -0.25]
    leaf = session.from_bytes(pack(values), leaf_shape, dtype=api.float64, requires_grad=True)
    shape, strides, offset, indices = leaf_shape, HELPER.strides(leaf_shape), 0, list(range(6))
    if case["parent"] == "transpose":
        shape = (1,) * (rank - 2) + (3, 2)
        strides = (6,) * (rank - 2) + (1, 3)
        indices = [0, 3, 1, 4, 2, 5]
    elif case["parent"] == "broadcast":
        strides = (6,) * (rank - 2) + (0, 1)
        indices = [0, 1, 2, 0, 1, 2]
    elif case["parent"] == "offset":
        shape = (1,) * (rank - 2) + (2, 2)
        strides = (6,) * (rank - 2) + (3, 1)
        offset, indices = 1, [1, 2, 4, 5]
    parent = leaf if case["parent"] == "leaf" else leaf.as_strided(shape, strides, offset)
    logical = [values[index] for index in indices]
    parent_before, leaf_before = snapshot(parent), snapshot(leaf)
    require(api.is_grad_enabled(), "each case starts with gradient recording enabled")
    with api.no_grad():
        require(not api.is_grad_enabled(), "outer thread-local gradient mode is disabled")
        explicit = session.from_bytes(pack(values), leaf_shape, dtype=api.float64, requires_grad=True)
        require(explicit.requires_grad and explicit.is_leaf, "explicit requires_grad factory exception is preserved")
        output = parent * parent
        meta = output.metadata()
        require(output.shape == shape and output.dtype is api.float64, "complete output shape and dtype")
        require(output.to_bytes() == pack(squared(logical)), "complete logical F64 square values")
        require(not output.requires_grad and output.is_leaf and output.grad is None,
                "no-grad multiplication publishes an ordinary untracked leaf")
        require(meta.storage_id != parent.metadata().storage_id
                and meta.version_id != parent.metadata().version_id,
                "untracked result owns independent Storage and Version")
        require(meta.version == 0 and meta.storage_offset_bytes == 0,
                "fresh untracked result has no mutation or storage offset")
        if case["kind"] == "nested_restoration":
            with api.enable_grad():
                require(api.is_grad_enabled(), "inner gradient mode is enabled")
                tracked = explicit * explicit
                require(tracked.requires_grad and not tracked.is_leaf, "inner context records the original graph")
                tracked.retain_grad()
                require(tracked.retains_grad, "inner tracked graph retains the native query fix")
            require(not api.is_grad_enabled(), "inner exit restores the outer disabled mode")
            again = parent * parent
            require(not again.requires_grad and again.is_leaf
                    and again.to_bytes() == pack(squared(logical)), "outer no-grad operation remains untracked")
    require(api.is_grad_enabled(), "outer exit restores recording")
    require(snapshot(parent) == parent_before and snapshot(leaf) == leaf_before,
            "all forward operations preserve input bytes and complete metadata")
    output_before = snapshot(output)
    if case["kind"] == "nested_restoration":
        incoming = session.from_bytes(pack([1.0] * 6), leaf_shape, dtype=api.float64)
        tracked.backward(incoming)
        check_gradient(explicit.grad, leaf_shape, [2.0 * value for value in values], "restored factory gradient", api)
        check_gradient(tracked.grad, leaf_shape, [1.0] * 6, "restored retained gradient", api)
        require(leaf.grad is None, "the outer untracked operation creates no original-leaf gradient")
        require(snapshot(output) == output_before, "later backward preserves the untracked result")
    else:
        with api.no_grad():
            leaf.fill_(9.0)
        require(leaf.metadata().version == leaf_before["version"] + 1, "original leaf mutation increments Version once")
        require(snapshot(output) == output_before, "independent result survives original storage mutation")
        if parent is not leaf:
            parent.release()
        leaf.release()
        require(snapshot(output) == output_before, "untracked result survives all input public releases")
        require(output.grad is None and not output.requires_grad and output.is_leaf, "no hidden backward graph appears")
    require(session.audit(), "complete ownership audit after no-grad operation")
    return {"output": output_before, "input": parent_before, "logical_input": [value.hex() for value in logical],
            "restored_gradient_mode": api.is_grad_enabled(), "forward_layout_cross_engine_equivalence": False}


def run_case(api, binary, digest, output, case):
    directory = output / "cases" / case["id"]
    result = {"case": case, "status": "FAIL", "lifetime": {"status": "FAIL"}}
    session = api.TensorSession(binary, expected_sha256=digest, trace_directory=directory / "native", timeout=15)
    owned = []
    original_wrap = session._wrap

    def wrap(response, *, rankn=False):
        previous = session._tensors.get(response.value)
        tensor = original_wrap(response, rankn=rankn)
        if previous is None:
            owned.append(tensor)
        return tensor

    session._wrap = wrap
    try:
        result["observation"] = observe_case(api, session, case)
        result["status"] = "PASS"
    except Exception as error:
        result["error"] = {"type": type(error).__name__, "message": str(error),
                           "native_status": getattr(error, "status", None), "traceback": traceback.format_exc()}
    finally:
        try:
            require(session.audit(), "audit before cleanup")
            for tensor in reversed(owned):
                if not tensor._released:
                    tensor.release()
            require(session.audit(), "audit after cleanup")
            for handle in sorted({tensor._handle for tensor in owned}):
                try:
                    session.native.command(96, handle, 4)
                except api.NativeError as error:
                    require(error.status == 1, "exact stale-handle refusal after cleanup")
                else:
                    raise AssertionError("public handle survived explicit cleanup")
            result["lifetime"] = {"status": "PASS", "owned_wrappers": len(owned), "all_public_handles_revoked": True}
        except Exception as error:
            result["lifetime"]["error"] = {"type": type(error).__name__, "message": str(error)}
            result["status"] = "FAIL"
        session._wrap = original_wrap
        session.close()
    transport = json.loads((directory / "native/transport.json").read_text())
    require(transport["clean_eof"] and transport["exit_code"] == 0, "clean native EOF and exit")
    result["transport"] = transport
    try:
        result["replayed_frames"] = HELPER.replay(binary, digest, directory / "replay", directory / "native",
                                                   api.NativeSession, api.NativeError)
        result["wire_replay"] = True
    except Exception as error:
        result["wire_replay"] = False
        result["replay_error"] = {"type": type(error).__name__, "message": str(error)}
        result["status"] = "FAIL"
    save(directory / "result.json", result)
    return result


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "run with unoptimized python3 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", required=True, type=Path)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    binary, client = args.binary.resolve(strict=True), args.client.resolve(strict=True)
    output = args.output.absolute()
    image_pin = pin(binary.read_bytes())
    require(image_pin["sha256"] == args.expected_image_sha256, "explicit exact native image")
    client_pins = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    require(len(client_pins) == 14, "complete fourteen-module public client")
    output.mkdir(parents=True, exist_ok=False)
    cases = plan()
    require(len(cases) == 20 and len({case["id"] for case in cases}) == 20, "complete fixed population")
    save(output / "plan.json", cases)
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    results = []
    for case in cases:
        result = run_case(api, binary, args.expected_image_sha256, output, case)
        results.append(result)
        print(json.dumps({"case": case["id"], "status": result["status"],
                          "lifetime": result["lifetime"]["status"], "wire_replay": result["wire_replay"]}), flush=True)
    require(pin(binary.read_bytes()) == image_pin, "native image remains unchanged")
    require({path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
            == client_pins, "complete client remains unchanged")
    passed = sum(result["status"] == "PASS" for result in results)
    report = {"schema": "heptatorch.rankn-selfmul-nograd.native.r42.v1",
              "status": "PASS" if passed == len(cases) else "FAILURES_PRESERVED",
              "cases": len(cases), "passed": passed, "failed": len(cases) - passed,
              "complete_population": True, "image": image_pin, "client": client_pins,
              "runner": pin(Path(__file__).read_bytes()), "helper": HELPER_PIN,
              "oracle": "exact rational dyadic squares; native graph suppression, factory exception, mode restoration and independent ownership",
              "torch_executed": False, "native_sessions": 2 * len(cases),
              "deterministic_replay_is_not_an_independent_numerical_oracle": True,
              "full_pytorch_rewrite_complete": False,
              "results": [{key: result[key] for key in ("case", "status", "lifetime", "wire_replay")}
                          | {"error": result.get("error")} for result in results]}
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    return 0 if passed == len(cases) else 2


if __name__ == "__main__":
    raise SystemExit(main())
