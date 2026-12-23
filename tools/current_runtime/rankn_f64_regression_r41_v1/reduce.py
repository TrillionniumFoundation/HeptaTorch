"""Six rank-lifting reduction checks against unchanged, extracted Torch words."""
import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback

FIXTURE = {"bytes": 116716, "sha256": "82382d3c27854b8bfa504916ffd21effd38d8e35b615a5db9ea65cc16e84fa5f"}


def require(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="ascii") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def failure(error):
    return {"type": type(error).__name__, "message": str(error),
            "native_status": getattr(error, "status", None), "traceback": traceback.format_exc()}


def shape_at_rank(shape, rank):
    require(len(shape) <= rank, "rank lift cannot remove an axis")
    return (1,) * (rank - len(shape)) + tuple(shape)


def create(session, api, spec, rank, tracked):
    base = session.from_bytes(bytes.fromhex(spec["data_hex"]), shape_at_rank(spec["shape"], rank),
                              dtype=api.float64, requires_grad=tracked)
    view = spec.get("view")
    if view is None:
        return base, base
    require(view["kind"] == "as_strided", "only the selected original strided fixtures")
    shape = shape_at_rank(view["size"], rank)
    strides = (math.prod(spec["shape"]),) * (rank - len(view["size"])) + tuple(view["stride"])
    return base, base.as_strided(shape, strides, view["offset"])


def snapshot(tensor):
    meta = tensor.metadata()
    return {"handle": tensor._handle, "shape": list(meta.shape), "strides": list(meta.strides),
            "dtype": meta.dtype.name, "itemsize": meta.dtype.itemsize,
            "requires_grad": meta.requires_grad, "is_leaf": meta.is_leaf,
            "storage_id": meta.storage_id, "version_id": meta.version_id,
            "version": meta.version, "offset_bytes": meta.storage_offset_bytes,
            "storage_bytes": meta.storage_bytes, "data_hex": tensor.to_bytes().hex()}


def compare(observation, label, tensor, expected, rank, gradient=False):
    actual = None if tensor is None else snapshot(tensor)
    passed = (actual is not None and actual["shape"] == list(shape_at_rank(expected["shape"], rank))
              and actual["dtype"] == "float64" and actual["itemsize"] == 8
              and actual["data_hex"] == expected["data_hex"])
    if gradient:
        passed = passed and actual["is_leaf"] and not actual["requires_grad"]
    observation["comparisons"].append({"label": label, "passed": bool(passed),
                                       "expected_hex": expected["data_hex"], "actual": actual})
    require(actual is not None, label + ": gradient must exist")
    return actual


def observe(session, api, source, rank, observation):
    case = source["original_case"]
    base, view = create(session, api, case["right"], rank, True)
    seed_base, seed = create(session, api, case["seed"], rank, False)
    view.retain_grad()
    before = source["expected_before"]
    compare(observation, "before.base", base, before["right_base"], rank)
    compare(observation, "before.view", view, before["right"], rank)
    compare(observation, "before.seed_base", seed_base, before["seed_base"], rank)
    compare(observation, "before.seed", seed, before["seed"], rank)
    initial = {"base": snapshot(base), "view": snapshot(view),
               "seed": snapshot(seed), "seed_base": snapshot(seed_base)}
    require(initial["base"]["storage_id"] == initial["view"]["storage_id"]
            and initial["base"]["version_id"] == initial["view"]["version_id"],
            "rank-lifted view retains the original Storage and Version")
    retained_aliases, reset_aliases, previous_leaf = [], [], None
    for index, expected in enumerate(source["expected_rounds"]):
        if index == 2:
            old_leaf, old_view = base.grad, view.grad
            reset_aliases = [(old_leaf, snapshot(old_leaf)), (old_view, snapshot(old_view))]
            base.grad = None
            view.grad = None
            require(base.grad is None and view.grad is None, "original third-round gradient reset")
            previous_leaf = None
        view.backward(seed, retain_graph=index < 2)
        leaf, retained = base.grad, view.grad
        leaf_record = compare(observation, "backward/" + str(index) + "/right_base",
                              leaf, expected["right_base"], rank, True)
        retained_record = compare(observation, "backward/" + str(index) + "/right",
                                  retained, expected["right"], rank, True)
        require(base.grad is leaf and view.grad is retained, "repeated gradient getter identity")
        if previous_leaf is not None:
            require(leaf is previous_leaf, "leaf accumulation keeps its public object")
        previous_leaf = leaf
        for tensor, prior in retained_aliases + reset_aliases:
            require(snapshot(tensor) == prior, "held prior gradient aliases remain unchanged")
        if retained_aliases:
            prior_tensor, prior = retained_aliases[-1]
            require(retained is not prior_tensor and retained_record["storage_id"] != prior["storage_id"]
                    and retained_record["version_id"] != prior["version_id"],
                    "retained accumulation uses independent public Storage and Version")
        retained_aliases.append((retained, retained_record))
        require({"base": snapshot(base), "view": snapshot(view), "seed": snapshot(seed),
                 "seed_base": snapshot(seed_base)} == initial, "backward preserves all forward and seed objects")
        require(session.audit(), "native audit after original backward round")
        observation["completed_backward_rounds"] = index + 1


def replay(binary, expected, native, destination, api):
    requests, responses = (native / "requests.frames.bin").read_bytes(), (native / "responses.frames.bin").read_bytes()
    session = api.NativeSession(binary, expected_sha256=expected, trace_directory=destination, timeout=15)
    cursor, frames = 0, 0
    try:
        while cursor < len(requests):
            require(requests[cursor:cursor + 8] == b"HTOWNR01" and len(requests) - cursor >= 16,
                    "complete recorded frame header")
            size = struct.unpack_from("<Q", requests, cursor + 8)[0]
            body = requests[cursor + 16:cursor + 16 + size]
            require(len(body) == size, "complete recorded frame body")
            try:
                session.exchange(body)
            except api.NativeError:
                pass
            cursor += 16 + size
            frames += 1
    finally:
        session.close()
    require((destination / "requests.frames.bin").read_bytes() == requests
            and (destination / "responses.frames.bin").read_bytes() == responses,
            "every actual request and response byte replays identically")
    return frames


def transport(path):
    result = json.loads(path.read_bytes())
    require(result["clean_eof"] is True and result["exit_code"] == 0
            and result["process_stopped"] is True and result["cleanup_errors"] == [],
            "complete native transport termination")
    return result


def execute_case(api, binary, image_sha, directory, source, rank):
    row = {"id": "f64-rank" + str(rank) + "-reduce-" + source["kind"],
           "original_case_id": source["original_case"]["id"], "rank": rank,
           "status": "FAIL", "wire_replay": False,
           "lifetime": {"status": "FAIL", "errors": []},
           "observation": {"comparisons": [], "completed_backward_rounds": 0}}
    session, owned, original_wrap = None, [], None
    try:
        session = api.TensorSession(binary, expected_sha256=image_sha,
                                    trace_directory=directory / "native", timeout=15)
        original_wrap = session._wrap

        def wrap(response, *, rankn=False):
            value = original_wrap(response, rankn=rankn)
            if not any(value is prior for prior in owned):
                owned.append(value)
            return value

        session._wrap = wrap
        observe(session, api, source, rank, row["observation"])
        row["status"] = "PASS" if all(item["passed"] for item in row["observation"]["comparisons"]) else "FAIL"
    except BaseException as error:
        row["error"] = failure(error)
    finally:
        if session is not None:
            errors = row["lifetime"]["errors"]
            try:
                require(session.audit(), "audit before explicit release")
            except BaseException as error:
                errors.append({"stage": "audit_before_release", **failure(error)})
            for tensor in reversed(owned):
                try:
                    if not tensor._released:
                        tensor.release()
                except BaseException as error:
                    errors.append({"stage": "release", "handle": tensor._handle, **failure(error)})
            try:
                require(session.audit(), "audit after every release attempt")
            except BaseException as error:
                errors.append({"stage": "audit_after_release", **failure(error)})
            for handle in sorted({tensor._handle for tensor in owned}):
                try:
                    session.native.command(96, handle, 4)
                except api.NativeError as error:
                    if error.status != 1:
                        errors.append({"stage": "handle_revocation", "handle": handle, **failure(error)})
                except BaseException as error:
                    errors.append({"stage": "handle_revocation", "handle": handle, **failure(error)})
                else:
                    errors.append({"stage": "handle_revocation", "handle": handle,
                                   "message": "public handle survived explicit cleanup"})
            row["lifetime"].update(status="FAIL" if errors else "PASS", owned_wrappers=len(owned),
                                   all_public_handles_revoked=not errors)
            if original_wrap is not None:
                session._wrap = original_wrap
            try:
                session.close()
            except BaseException as error:
                row["close_error"] = failure(error)
    try:
        row["transport"] = transport(directory / "native/transport.json")
    except BaseException as error:
        row["transport_error"] = failure(error)
    try:
        row["replayed_frames"] = replay(binary, image_sha, directory / "native", directory / "replay", api)
        row["replay_transport"] = transport(directory / "replay/transport.json")
        row["wire_replay"] = True
    except BaseException as error:
        row["replay_error"] = failure(error)
    if (row["lifetime"]["status"] != "PASS" or not row["wire_replay"]
            or "transport_error" in row or "close_error" in row):
        row["status"] = "FAIL"
    save(directory / "result.json", row)
    return row


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--diagnostic", action="store_true", help="Explicit diagnostic image; no cold-build qualification")
    parser.add_argument("--case", action="append", help="Diagnostic subset; default is the complete six cases")
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "use unoptimized Python -I -S -B")
    require(all(path.is_absolute() for path in (args.client, args.binary, args.output)), "absolute input/output paths")
    require(not args.output.exists(), "new output directory")
    binary, client = args.binary.resolve(strict=True), args.client.resolve(strict=True)
    image = pin(binary.read_bytes())
    require(image["sha256"] == args.expected_image_sha256, "exact caller-selected native image")
    modules = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    require(len(modules) == 13 and {path.name for path in (client / "heptatorch").iterdir()} == set(modules),
            "exact complete thirteen-module client")
    fixture_path = Path(__file__).absolute().with_name("reduction-fixtures.json")
    fixture_raw = fixture_path.read_bytes()
    require(pin(fixture_raw) == FIXTURE, "complete fixed reference extraction")
    frozen, runner = json.loads(fixture_raw), pin(Path(__file__).read_bytes())
    require(frozen["relation"]["original_full_field_oracle"] is False
            and [row["kind"] for row in frozen["cases"]] == ["gap", "contiguous", "cascade"],
            "three exact original source cases")
    population = [(rank, source) for rank in (5, 64) for source in frozen["cases"]]
    if args.case:
        requested = set(args.case)
        known = {"f64-rank" + str(rank) + "-reduce-" + source["kind"] for rank, source in population}
        require(requested <= known, "known diagnostic cases")
        population = [(rank, source) for rank, source in population
                      if "f64-rank" + str(rank) + "-reduce-" + source["kind"] in requested]
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output / "request.json", {"argv": sys.argv, "image": image, "client": modules,
                                      "fixtures": FIXTURE, "runner": runner, "diagnostic": args.diagnostic})
    save(args.output / "plan.json", {"relation": frozen["relation"], "reference": frozen["reference"],
                                    "cases": [{"rank": rank, "source": source} for rank, source in population]})
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    results = []
    for rank, source in population:
        name = "f64-rank" + str(rank) + "-reduce-" + source["kind"]
        row = execute_case(api, binary, args.expected_image_sha256, args.output / "cases" / name, source, rank)
        results.append(row)
        print(json.dumps({"case": name, "status": row["status"], "lifetime": row["lifetime"]["status"],
                          "wire_replay": row["wire_replay"], "rounds": row["observation"]["completed_backward_rounds"]}), flush=True)
    unchanged = (pin(binary.read_bytes()) == image and pin(fixture_path.read_bytes()) == FIXTURE
                 and pin(Path(__file__).read_bytes()) == runner
                 and {path.name: pin(path.read_bytes()) for path in (client / "heptatorch").glob("*.py")} == modules)
    passed = sum(row["status"] == "PASS" for row in results)
    report = {"schema": "heptatorch.rankn-f64-reduction-lifted-reference.r41.v1",
              "status": "PASS" if passed == len(population) and unchanged else "FAILURES_PRESERVED",
              "cases": len(results), "passed": passed, "failed": len(results) - passed,
              "complete_population": len(results) == 6, "diagnostic_image": args.diagnostic,
              "cold_build_qualification_claimed": False, "original_full_field_oracle": False,
              "relation": frozen["relation"], "reference": frozen["reference"], "source_identities": frozen["sources"],
              "fixtures": FIXTURE, "image": image, "client": modules, "runner": runner,
              "all_inputs_unchanged": unchanged, "torch_executed": False,
              "comparison": "exact original binary64 bytes; no tolerance or signed-zero normalization",
              "deterministic_replay_is_not_an_independent_numerical_oracle": True,
              "results": [{"id": row["id"], "original_case_id": row["original_case_id"], "status": row["status"],
                           "lifetime": row["lifetime"], "wire_replay": row["wire_replay"], "error": row.get("error"),
                           "failed_comparisons": [item["label"] for item in row["observation"]["comparisons"]
                                                  if not item["passed"]]} for row in results]}
    save(args.output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
