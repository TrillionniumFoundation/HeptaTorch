"""Exercise native F64 self-multiply gradient clearing and held-alias lifetime."""

import argparse
from fractions import Fraction
import hashlib
import importlib
import json
from pathlib import Path
import sys
import traceback
import types


KINDS = ("before_backward", "after_backward", "after_graph_release", "after_parent_release")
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
    return [{"id": "selfmul-grad-none-rank" + str(rank) + "-" + parent + "-" + kind,
             "rank": rank, "parent": parent, "kind": kind}
            for rank in (5, 64) for parent in ("leaf", "view") for kind in KINDS]


def contribution(values, incoming):
    result = []
    for value, gradient in zip(values, incoming, strict=True):
        exact = 2 * Fraction.from_float(value) * Fraction.from_float(gradient)
        rounded = float(exact)
        require(Fraction.from_float(rounded) == exact, "exact dyadic derivative test design")
        result.append(rounded)
    return result


def clear(output, held, expected, session):
    before = snapshot(output)
    for attempt in range(2):
        output.grad = None
        require(output.grad is None, "both first and idempotent reset remove the public gradient binding")
        require(snapshot(output) == before, "gradient reset preserves complete forward metadata and data")
        require(output.retains_grad, "reset preserves the retain_grad subscription")
        if held is not None:
            require(snapshot(held) == expected, "reset preserves an externally held previous gradient")
        require(session.audit(), "complete native audit after gradient reset " + str(attempt))


def observe_case(api, session, case):
    shape = (1,) * (case["rank"] - 2) + (2, 3)
    values = [2.0, -3.0, 0.5, 1.25, 4.0, -0.25]
    incoming = [0.25, -0.5, 1.0, 2.0, -2.0, 4.0]
    leaf = session.from_bytes(pack(values), shape, dtype=api.float64, requires_grad=True)
    parent = leaf if case["parent"] == "leaf" else leaf.as_strided(shape, HELPER.strides(shape), 0)
    output = parent * parent
    output.retain_grad()
    forward_before = snapshot(output)
    seed = session.from_bytes(pack(incoming), shape, dtype=api.float64)
    seed_before = snapshot(seed)
    events = []
    if case["kind"] == "before_backward":
        require(output.grad is None and leaf.grad is None, "new graph has no gradients")
        clear(output, None, None, session)
        output.backward(seed)
        events.append({"leaf": check_gradient(leaf.grad, shape, contribution(values, incoming), "leaf", api),
                       "output": check_gradient(output.grad, shape, incoming, "retained output", api)})
    else:
        output.backward(seed, retain_graph=case["kind"] != "after_graph_release")
        held_leaf, held_output = leaf.grad, output.grad
        expected_leaf = contribution(values, incoming)
        leaf_before = check_gradient(held_leaf, shape, expected_leaf, "initial leaf", api)
        output_before = check_gradient(held_output, shape, incoming, "initial retained output", api)
        if case["kind"] == "after_parent_release":
            if parent is not leaf:
                parent.release()
            leaf.release()
        clear(output, held_output, output_before, session)
        require(snapshot(held_leaf) == leaf_before, "clearing a retained gradient leaves leaf accumulation unchanged")
        if case["kind"] == "after_graph_release":
            events.append({"old_leaf": leaf_before, "old_output": output_before, "cleared_after_graph_release": True})
        else:
            second_incoming = [value * 2.0 for value in incoming]
            second_seed = session.from_bytes(pack(second_incoming), shape, dtype=api.float64)
            output.backward(second_seed, retain_graph=True)
            second_expected = HELPER.add_exact(expected_leaf, contribution(values, second_incoming))
            current_output = output.grad
            require(current_output is not held_output, "next backward publishes a new retained gradient object")
            second_output = check_gradient(current_output, shape, second_incoming, "fresh retained output", api)
            require(second_output["storage_id"] != output_before["storage_id"]
                    and second_output["version_id"] != output_before["version_id"],
                    "held old gradient cannot alias the fresh gradient Storage or Version")
            require(snapshot(held_output) == output_before, "later backward preserves the old held gradient")
            second_leaf = check_gradient(held_leaf, shape, second_expected, "accumulated leaf", api)
            if not leaf._released:
                require(leaf.grad is held_leaf, "leaf gradient public identity remains stable")
            events.append({"leaf": second_leaf, "output": second_output, "old_output": output_before})
            if case["kind"] == "after_backward":
                leaf.grad = None
                clear(output, current_output, second_output, session)
                third_incoming = [-value for value in incoming]
                third_seed = session.from_bytes(pack(third_incoming), shape, dtype=api.float64)
                output.backward(third_seed)
                require(leaf.grad is not held_leaf, "clearing the leaf starts a fresh gradient binding")
                require(snapshot(held_leaf) == second_leaf, "old leaf gradient survives reset and later backward")
                require(snapshot(current_output) == second_output, "second retained alias survives the next reset")
                events.append({"leaf": check_gradient(leaf.grad, shape, contribution(values, third_incoming), "reset leaf", api),
                               "output": check_gradient(output.grad, shape, third_incoming, "reset retained output", api)})
    require(snapshot(seed) == seed_before, "all gradient resets preserve the external seed")
    require(snapshot(output) == forward_before, "all gradient operations preserve the forward object")
    require(session.audit(), "native audit after the complete case")
    return {"events": events, "forward": forward_before, "seed": seed_before}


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
    require(len(cases) == 16 and len({case["id"] for case in cases}) == 16, "complete fixed population")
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
    report = {"schema": "heptatorch.rankn-selfmul-grad-none.native.r42.v1",
              "status": "PASS" if passed == len(cases) else "FAILURES_PRESERVED",
              "cases": len(cases), "passed": passed, "failed": len(cases) - passed,
              "complete_population": True, "image": image_pin, "client": client_pins,
              "runner": pin(Path(__file__).read_bytes()), "helper": HELPER_PIN,
              "oracle": "exact rational dyadic derivatives; gradient unbinding and held-alias invariants",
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
