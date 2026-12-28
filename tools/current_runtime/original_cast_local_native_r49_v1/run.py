#!/usr/bin/env python3
"""Compare frozen original cast cases on the current host's real HIA process.

This new execution retains the original numerical observers and strict comparer.
It records release, native audit and complete wire replay, but does not claim the
historical systemd supervisor or the complete physical Owner observation gate.
"""
import argparse
import importlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_original_cast_local_records", HERE / "records.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


class ExecutionDeadline(BaseException):
    """A supervisor stop must bypass the original product-error observers."""


def client_inventory(root):
    R.require(root.is_dir() and not root.is_symlink(), "client directory required")
    names = sorted(p.relative_to(root).as_posix() for p in root.rglob("*.py"))
    R.require(len(names) == 14 and "heptatorch/__init__.py" in names, "complete fourteen-file client required")
    return {name: R.identity(R.read_regular(R.member(root, name))) for name in names}


def terminal_record(path):
    record = R.parse_json(R.read_regular(path))
    R.require(record["exit_code"] == 0 and record["clean_eof"] and record["process_stopped"]
              and record["error"] is None and record["cleanup_errors"] == [], "unclean native termination")
    R.require(record["stderr"]["bytes"] == record["stdout_after_responses"]["bytes"] == 0,
              "unexpected native process output")
    return record


class NativeAPI:
    """Original public calls; checkpoints record frames without extra operations."""

    def __init__(self, library, session, checkpoints):
        self.library, self.session, self.checkpoints = library, session, checkpoints

    def dtype(self, name):
        return getattr(self.library, name)

    def memory_format(self, name):
        return getattr(self.library, name)

    def no_grad(self):
        return self.library.no_grad()

    def is_tensor(self, value):
        return isinstance(value, self.library.Tensor)

    def option_text(self, value):
        return str(value)

    def source(self, case):
        root = self.session.from_bytes(bytes.fromhex(case["raw_hex"]), tuple(case["base_shape"]),
                                       dtype=self.dtype(case["source"]), requires_grad=case["requires_grad"])
        value = root
        if case["as_strided"] is not None:
            view = case["as_strided"]
            value = value.as_strided(tuple(view["shape"]), tuple(view["strides"]), view["offset"])
        elif case["permutation"] != list(range(case["rank"])):
            value = value.permute(tuple(case["permutation"]))
        return root, value

    def seed(self, argument):
        return self.session.from_bytes(bytes.fromhex(argument["seed_raw_hex"]),
                                       tuple(argument["seed_shape"]), dtype=self.dtype(argument["seed_dtype"]))

    def snapshot(self, tensor):
        metadata = tensor.metadata()
        return {"dtype": "torch." + metadata.dtype.name, "shape": list(metadata.shape),
                "strides": list(metadata.strides), "requires_grad": bool(metadata.requires_grad),
                "is_leaf": bool(metadata.is_leaf), "version": metadata.version,
                "storage_offset": metadata.storage_offset_bytes // metadata.dtype.itemsize,
                "raw_hex": tensor.to_bytes().hex()}

    def shared_storage(self, left, right):
        return left.metadata().storage_id == right.metadata().storage_id

    def checkpoint(self, case_id, label):
        self.checkpoints.append({"case_id": case_id, "label": label,
                                 "frame": self.session.native._completed,
                                 "physical_Owner_snapshot": False})


def release_since(held, mark):
    count = 0
    for tensor in reversed(held[mark:]):
        if not tensor._released:
            tensor.release()
            count += 1
    return count


def replay(library, native, digest, batch_directory):
    source, destination = batch_directory / "native", batch_directory / "replay"
    wire = R.read_regular(source / "requests.frames.bin", 1 << 30)
    offset = count = 0
    with library.NativeSession(native, expected_sha256=digest, trace_directory=destination, timeout=10) as session:
        while offset < len(wire):
            R.require(offset + 16 <= len(wire), "truncated native request header")
            magic, length = struct.unpack_from("<8sQ", wire, offset)
            R.require(magic == b"HTOWNR01" and offset + 16 + length <= len(wire), "malformed native request frame")
            body = wire[offset + 16:offset + 16 + length]
            offset += 16 + length
            try:
                session.exchange(body)
            except library.NativeError:
                pass
            count += 1
    for name in ("requests.frames.bin", "responses.frames.bin"):
        R.require(R.read_regular(source / name, 1 << 30) == R.read_regular(destination / name, 1 << 30),
                  "whole native wire replay differs: " + name)
    return {"frames": count, "whole_requests_responses_equal": True,
            "terminal": terminal_record(destination / "transport.json"), "physical_Owner_replay": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records-package", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--client-root", type=Path, required=True)
    parser.add_argument("--client-role", choices=("matching", "canonical"), default="matching")
    parser.add_argument("--source-index", type=Path)
    parser.add_argument("--population", choices=("all3043", "half318", "highrank196"), default="all3043")
    parser.add_argument("--case-ids", help="explicit comma-separated diagnostic subset; no whole-population credit")
    parser.add_argument("--wall-seconds", type=int, default=1200,
                        help="explicit current-host native/replay wall budget; default 1200")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    R.require(1 <= args.wall_seconds <= 86400, "wall budget must be between 1 and 86400 seconds")
    R.require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
              and not sys.flags.optimize, "run with python3 -I -S -B")
    package, native, client, output = (p.absolute() for p in
                                     (args.records_package, args.native, args.client_root, args.output))
    R.require(not output.exists() and not output.is_symlink(), "fresh output required")
    R.require(output != client and client not in output.parents and package not in output.parents,
              "output must be separate from inputs")
    native_pin = R.identity(R.read_regular(native))
    R.require(native_pin["sha256"] == args.native_sha256 and os.access(native, os.X_OK),
              "exact executable native image required")
    clients = client_inventory(client)
    source_pin = None
    if args.source_index:
        source_bytes = R.read_regular(args.source_index)
        source_pin = {"path": str(args.source_index.absolute()), **R.identity(source_bytes)}
        source = R.parse_json(source_bytes)
        expected_clients = source["client14" if args.client_role == "matching" else "canonical_client14"]
        R.require(clients == {name: {k: value[k] for k in ("bytes", "sha256")}
                              for name, value in expected_clients.items()}, "client differs from supplied source index")
    plan, expected = R.load_population(package)
    observer, custody = R.load_observer(package)
    driver_files = {name: R.identity(R.read_regular(HERE / name)) for name in
                    ("run.py", "records.py", "original/COMMON.py", "original/FIXED_REFERENCE_CONTROLLER.py")}
    ids = None if args.case_ids is None else [int(x) for x in args.case_ids.split(",")]
    cases = R.select_cases(plan, args.population, ids)
    output.mkdir(parents=True, exist_ok=False)
    R.write_new(output / "ORIGINAL_FUNCTION_CUSTODY.json", custody)
    R.write_new(output / "SELECTED_CASES.json", cases)
    report = {"schema": "heptatorch.current-host-original3043.v1", "status": "RUNNING",
              "native": {"path": str(native), **native_pin}, "client_root": str(client),
              "client_role": args.client_role, "client14": clients, "source_index": source_pin,
              "driver_files": driver_files,
              "python": {"path": sys.executable, "version": sys.version,
                         **R.identity(R.read_regular(Path(sys.executable).resolve()))},
              "population": args.population, "selected_case_ids": [c["id"] for c in cases],
              "complete_selected_population": ids is None, "original_reference_pins": R.PINS,
              "batches": [], "counts": {"cases": len(cases), "observed": 0, "matched": 0,
                                        "mismatched": 0, "fields": 0, "errors": 0, "values": 0},
              "bounds": {"wall_seconds": args.wall_seconds, "address_space_bytes": 4 << 30,
                         "native_request_seconds": 30, "replay_request_seconds": 10,
                         "maximum_cases_per_batch": 128, "systemd_cgroup": False},
              "native_executed": False, "Torch_executed": False, "Python_numerical_fallback": False,
              "historical_supervisor_replayed": False, "full_physical_Owner_gate": False,
              "full_SOURCE_admission": False, "full_PyTorch_qualification": False,
              "observer_change": "checkpoints record frame positions; full physical Owner reads are not supplied"}
    R.write_new(output / "START.json", report)
    children, observations, differences, checkpoints = [], [], [], []
    journal = (output / "CASE_OBSERVATIONS.jsonl").open("xb")

    def audit(event, arguments):
        if event == "import" and (arguments[0] in ("torch", "numpy")
                                  or str(arguments[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("external numerical fallback forbidden")
        if event == "subprocess.Popen":
            R.require(str(arguments[0]) == str(native) and list(arguments[1]) == [str(native)]
                      and arguments[2] is None and arguments[3] == {"PATH": ""},
                      "only the selected direct native executable may run")
            children.append({"executable": str(arguments[0]), "argv": list(arguments[1]),
                             "cwd": arguments[2], "env": arguments[3]})
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("extra process or network execution forbidden")

    def expired(signum, frame):
        raise ExecutionDeadline("current-host original-case run exceeded " + str(args.wall_seconds) + " seconds")

    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(args.wall_seconds)
    started = time.monotonic()
    self_usage = resource.getrusage(resource.RUSAGE_SELF)
    child_usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    session = None
    sys.addaudithook(audit)
    sys.path.insert(0, str(client))
    try:
        library = importlib.import_module("heptatorch")
        R.require(Path(library.__file__).resolve() == client / "heptatorch/__init__.py", "wrong imported client")
        library.set_warn_always(True)
        R.require(library.is_warn_always_enabled() is True, "original warn-always mode")
        for batch_index, begin in enumerate(range(0, len(cases), 128)):
            batch_directory = output / "batches" / f"{batch_index:04d}"
            held = []
            session = library.TensorSession(str(native), expected_sha256=args.native_sha256,
                                            trace_directory=batch_directory / "native", timeout=30)
            report["native_executed"] = True
            wrap = session._wrap

            def traced_wrap(response, *, rankn=False):
                tensor = wrap(response, rankn=rankn)
                held.append(tensor)
                return tensor

            session._wrap = traced_wrap
            session.tensor(1.0, dtype=library.float32)
            api = NativeAPI(library, session, checkpoints)
            batch = {"index": batch_index, "case_ids": [], "releases": [], "status": "RUNNING"}
            report["batches"].append(batch)
            for case in cases[begin:begin + 128]:
                mark = len(held)
                got = observer["observe_case"](case, api)
                ds = observer["diff"](expected[case["id"]], got)
                observations.append(got)
                if ds:
                    differences.append({"case": case, "fields": ds,
                                        "expected": expected[case["id"]], "actual": got})
                count = release_since(held, mark)
                journal.write((json.dumps({"case_id": case["id"], "observation": got,
                                           "strict_difference_count": len(ds), "released_handles": count},
                                          sort_keys=True, allow_nan=False) + "\n").encode())
                journal.flush()
                batch["case_ids"].append(case["id"])
                batch["releases"].append({"case_id": case["id"], "released_handles": count})
                counts = report["counts"]
                counts["observed"] += 1
                counts["matched" if not ds else "mismatched"] += 1
                counts["fields"] += len(ds)
                counts["errors" if got["kind"] == "error" else "values"] += 1
                if counts["observed"] % 32 == 0:
                    print(json.dumps({"stage": "cases_observed", "counts": counts}, sort_keys=True), flush=True)
            batch["final_released_handles"] = release_since(held, 0)
            batch["audit_after_release"] = session.audit()
            R.require(batch["audit_after_release"] is True, "native ownership audit failed after release")
            session.close()
            session = None
            batch["native_terminal"] = terminal_record(batch_directory / "native/transport.json")
            batch["replay"] = replay(library, str(native), args.native_sha256, batch_directory)
            batch["status"] = "PASS_CURRENT_HOST_RELEASE_AUDIT_AND_WHOLE_WIRE_REPLAY"
            print(json.dumps({"stage": "batch_complete", "batch": batch_index,
                              "counts": report["counts"]}, sort_keys=True), flush=True)
        R.require(report["counts"]["observed"] == len(cases), "incomplete selected population")
        R.require(len(children) == 2 * len(report["batches"]), "expected native/replay process population")
        R.require(client_inventory(client) == clients and R.identity(R.read_regular(native)) == native_pin,
                  "client or executable changed during execution")
        R.require(driver_files == {name: R.identity(R.read_regular(HERE / name)) for name in driver_files},
                  "driver or original observer changed during execution")
        if source_pin is not None:
            R.require(R.identity(R.read_regular(args.source_index)) == {k: source_pin[k] for k in ("bytes", "sha256")},
                      "source index changed during execution")
        R.require(not any(n in ("torch", "numpy") or n.startswith(("torch.", "numpy."))
                          for n in sys.modules), "numerical fallback module loaded")
        report["status"] = ("PASS_CURRENT_HOST_ORIGINAL_CASE_COMPARISON" if not differences
                            else "FAIL_CURRENT_HOST_ORIGINAL_CASE_DIFFERENCES")
    except BaseException as exc:
        report.update(status="FAIL_CURRENT_HOST_ORIGINAL_CASE_EXECUTION",
                      failure={"type": type(exc).__name__, "message": str(exc)},
                      traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
        if session is not None and not session.closed:
            try:
                session.close()
            except BaseException as exc:
                report["cleanup_failure"] = {"type": type(exc).__name__, "message": str(exc)}
        report["elapsed_seconds"] = time.monotonic() - started
        final_self = resource.getrusage(resource.RUSAGE_SELF)
        final_children = resource.getrusage(resource.RUSAGE_CHILDREN)
        report["cpu_seconds"] = {
            "supervisor_user": final_self.ru_utime - self_usage.ru_utime,
            "supervisor_system": final_self.ru_stime - self_usage.ru_stime,
            "native_children_user": final_children.ru_utime - child_usage.ru_utime,
            "native_children_system": final_children.ru_stime - child_usage.ru_stime}
        journal.close()
        report["actual_children"] = children
        report["observations"] = R.write_new(output / "OBSERVATIONS.json", observations)
        report["differences"] = R.write_new(output / "DIFFERENCES.json", differences)
        report["checkpoints"] = R.write_new(output / "CHECKPOINTS.json", checkpoints)
        report["artifacts"] = {p.relative_to(output).as_posix(): R.identity(R.read_regular(p, 1 << 30))
                               for p in sorted(output.rglob("*")) if p.is_file()}
        receipt = R.write_new(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "counts": report["counts"],
                          "report": receipt, "failure": report.get("failure")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_CURRENT_HOST_ORIGINAL_CASE_COMPARISON" else 1


if __name__ == "__main__":
    raise SystemExit(main())
