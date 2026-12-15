#!/usr/bin/env python3
"""Exercise native225 geometry, aliases, rollback and optional actual Torch rows."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


wire = load(ROOT / "tests/differentiable_view_native_review/protocol.py", "expand225_wire")
observer = load(HERE / "observer.py", "expand225_owner")
fixed = load(HERE / "fixed_cases.py", "expand225_fixed")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def create(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    geometry = struct.pack("<" + "Q" * len(words), *words)
    raw = bytes.fromhex(row["physical_hex"])
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def expand(source, sizes):
    data = struct.pack("<" + "q" * len(sizes), *sizes)
    return (225, 1, 1, source, wire.Payload(data), len(sizes), 0, 0)


def query_words(reply):
    raw = reply["payload"]
    need(len(raw) % 8 == 0, "whole metadata words")
    return struct.unpack("<" + "Q" * (len(raw) // 8), raw)


class Runner:
    def __init__(self, runtime, output, owner_cas=False):
        self.output = output
        self.session = wire.Session(runtime, directory=output / "transport")
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.rollbacks = self.owners = 0
        self.cas = None
        self.cas_source = None
        if owner_cas:
            path = ROOT / "tests/rankn_views/owner_cas.py"
            self.cas_source = dict(bytes=path.stat().st_size, sha256=sha(path.read_bytes()))
            module = load(path, "expand225_owner_cas")
            self.cas = module.Writer(output / "owner-cas")
        else:
            (output / "owner-bytes").mkdir()
        self.call([], "initialize")

    def owner(self, label):
        state = self.session.owner()
        digest = sha(state["bytes"])
        if self.cas is not None:
            need(self.cas.put(state["bytes"]) == digest, "whole Owner CAS identity")
        else:
            path = self.output / "owner-bytes" / (digest + ".bin.gz")
            if not path.exists():
                path.write_bytes(gzip.compress(state["bytes"], compresslevel=1, mtime=0))
        self.witnesses.write(json.dumps(dict(label=label, frame=self.calls, sha256=digest,
            length=state["length"], pointer=state["pointer"], pid=self.session.pid), sort_keys=True) + "\n")
        self.witnesses.flush()
        self.owners += 1
        return state

    def memory(self, label):
        return observer.Memory(self.owner(label)["bytes"])

    def call(self, commands, label, status=0):
        before = self.owner(label + ":before") if status else None
        request = wire.packet(commands)
        response = self.session.exchange(request)
        actual, replies = wire.parse(response)
        self.calls += 1
        record = dict(label=label, frame=self.calls, expected_status=status, actual_status=actual,
                      request_sha256=sha(request), response_sha256=sha(response))
        if status:
            after = self.owner(label + ":after")
            record["owner_unchanged"] = before == after
            self.rollbacks += 1
            need(before == after, (label, "full committed Owner/pointer unchanged"))
        self.frames.write(json.dumps(record, sort_keys=True) + "\n")
        self.frames.flush()
        need(actual == status, (label, "actual transaction status", actual, status))
        if status:
            need(replies == [], (label, "failed frame publishes no partial results"))
        else:
            need(len(replies) == len(commands) and [reply["opcode"] for reply in replies]
                 == [command[0] for command in commands], (label, "complete ordered responses"))
        return replies

    def finish(self):
        self.session.finish()
        self.frames.close()
        self.witnesses.close()


def check_tensor(memory, handle, expected, query, read, base_handle):
    actual = memory.tensor(handle)
    for key in ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes", "logical_hex", "version"):
        need(actual[key] == expected[key], (key, actual[key], expected[key]))
    need(actual["is_view"] is True and actual["base_handle"] == base_handle,
         "true view retains the actual original root")
    expected_words = (1, actual["dtype"], actual["rank"], actual["numel"], actual["offset"],
                      actual["storage_bytes"] // actual["width"], actual["storage"], actual["version_handle"],
                      actual["version"], 0, 1, base_handle, actual["geometry_hold"], actual["geometry_bytes"],
                      *actual["shape"], *actual["strides"])
    need(query_words(query) == expected_words and query["value"] == read["value"] == handle,
         "all public metadata matches independent physical ownership decoder")
    need(read["payload"].hex() == expected["logical_hex"], "exact logical output bits")
    return actual


def execute(run, row):
    label = row["id"]
    source = run.call([create(row["input"])], label + ":create")[0]["value"]
    other = None
    if row["action"] == 2:
        other = run.call([create(row["other"])], label + ":other")[0]["value"]
        command = (225, 1, 2, source, other, 0, 0, 0)
    else:
        command = expand(source, row["sizes"])
    owners = [source] + ([] if other is None else [other])
    before = run.memory(label + ":created")
    before.population(owners, owners)
    root = before.tensor(source)
    outcome = row["outcome"]
    if outcome["status"] == "error":
        run.call([command], label + ":refused", status=7)
        run.call([(147, 1, 5, handle) for handle in owners], label + ":release")
        run.memory(label + ":reclaimed").population([], [])
        return dict(id=label, status="PASS", outcome="error", native_status=7, full_owner_rollback=True)
    need(outcome["status"] == "success", "literal reference success/error")
    expected = outcome["result"]
    replies = run.call([command, (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))], label + ":expand")
    handle = replies[0]["value"]
    need(handle not in owners and replies[0]["payload"] == b"", "fresh public view Tensor")
    memory = run.memory(label + ":view")
    memory.population(owners + [handle], owners + [handle])
    result = check_tensor(memory, handle, expected, replies[1], replies[2], source)
    need(result["storage"] == root["storage"] and result["version_handle"] == root["version_handle"]
         and result["physical_hex"] == root["physical_hex"], "view shares unchanged data Storage and Version")
    if result["rank"] > 4:
        need(result["geometry_hold"] != root["geometry_hold"], "private geometry is independently owned")
    chain = run.call([expand(handle, [-1] * result["rank"]), (147, 1, 2, wire.reference(1)),
                      (147, 1, 3, wire.reference(1))], label + ":chain")
    child = chain[0]["value"]
    chain_memory = run.memory(label + ":chain-live")
    chain_memory.population(owners + [handle, child], owners + [handle, child])
    check_tensor(chain_memory, child, expected, chain[1], chain[2], source)
    run.call([(147, 1, 5, handle), (147, 1, 5, source)], label + ":release-parents")
    remaining = [child] + ([] if other is None else [other])
    surviving = run.memory(label + ":retained-root")
    surviving.population([source] + remaining, remaining)
    reads = run.call([(147, 1, 2, child), (147, 1, 3, child)], label + ":survivor-read")
    check_tensor(surviving, child, expected, reads[0], reads[1], source)
    run.call([expand(source, row["input"]["shape"])], label + ":stale-root", status=1)
    run.call([(163, 1, 1, child, 9, 0, 0, 0) if row["input"]["dtype"] == 7
              else (204, 1, 2, child, 2, 9, 0, 0)], label + ":mutate-alias")
    mutated = run.memory(label + ":mutated")
    mutated.population([source] + remaining, remaining)
    changed = mutated.tensor(child)
    need(changed["storage"] == root["storage"] and changed["version_handle"] == root["version_handle"]
         and changed["version"] == root["version"] + 1, "alias mutation increments the real shared Version once")
    need(changed["logical_hex"] == (fixed.scalar9(changed["dtype"]) * changed["numel"]).hex(),
         "native fill reaches every aliased output element")
    run.call([(147, 1, 5, token) for token in remaining], label + ":release-last")
    run.memory(label + ":reclaimed").population([], [])
    return dict(id=label, status="PASS", outcome="success", result=expected,
                independent_owner_decode=True, root_retained_after_public_release=True,
                chain_root_flattened=True, shared_version_mutated=True, all_tensor_owners_reclaimed=True)


def protocol_controls(run):
    root = run.call([create(fixed.source(0, [1, 3], [3, 1], 0, 3))], "controls:create")[0]["value"]
    good = expand(root, [2, 3])
    bad = [
        ("version", (225, 2, 1, root, wire.Payload(struct.pack("<2q", 2, 3)), 2, 0, 0), 7),
        ("action0", (225, 1, 0, root), 7), ("action3", (225, 1, 3, root), 7),
        ("reserved48", (*good[:6], 1, 0), 7), ("reserved56", (*good[:7], 1), 7),
        ("other-unused", (225, 1, 2, root, root, 1), 7),
        ("unaligned", (225, 1, 1, root, 97, 2), 100),
        ("inside-table", (225, 1, 1, root, 32, 2), 100),
        ("outside-request", (225, 1, 1, root, 104, 2), 100),
        ("wrap-range", (225, 1, 1, root, (1 << 64) - 8, 2), 100),
        ("missing-source", (225, 1, 1, 0, wire.Payload(b""), 0), 1),
        ("missing-other", (225, 1, 2, root, 0), 1),
    ]
    for label, command, status in bad:
        run.call([command], "controls:" + label, status=status)
    run.call([good, expand(wire.reference(1), [2, 4])], "controls:late-error", status=7)
    run.call([(147, 1, 5, root)], "controls:release")
    run.memory("controls:reclaimed").population([], [])
    for dtype in (0, 4, 5, 6):
        for rank in (1, 5, 64):
            shape = [1] * rank
            leaf = run.call([create(fixed.source(dtype, shape, [1] * rank, 0, 1)),
                             (202, 1, 1, wire.reference(1))], f"ad:{dtype}:{rank}:leaf")[0]["value"]
            run.call([expand(leaf, shape)], f"ad:{dtype}:{rank}:explicit-refusal", status=7)
            plain = run.call([create(fixed.source(dtype, shape, [1] * rank, 0, 1))],
                             f"ad:{dtype}:{rank}:plain-source")[0]["value"]
            run.call([(225, 1, 2, plain, leaf, 0, 0, 0)],
                     f"ad:{dtype}:{rank}:grad-other-refusal", status=7)
            run.call([(202, 1, 4, leaf), (147, 1, 5, plain)], f"ad:{dtype}:{rank}:release")
            run.memory(f"ad:{dtype}:{rank}:reclaimed").population([], [])
    return dict(protocol_refusals=len(bad), late_error_rollbacks=1, explicit_ad_refusals=24,
                source_ad_refusals=12, expand_as_other_ad_refusals=12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--torch-python", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--owner-cas", action="store_true",
                        help="Retain complete Owner bytes using the existing lossless 64-KiB block store.")
    args = parser.parse_args()
    need(not (args.reference and args.torch_python), "supply actual rows or their reference interpreter")
    need(bool(args.torch_python) == bool(args.wheel), "--torch-python requires its exact --wheel")
    args.output.mkdir(parents=True, exist_ok=False)
    if args.torch_python:
        reference_dir = args.output / "torch-reference"
        subprocess.run([str(args.torch_python.resolve()), "-I", "-B", str(HERE / "expand_reference.py"),
                        "--wheel", str(args.wheel.resolve()), "--output", str(reference_dir)], check=True)
        args.reference = reference_dir / "cases.jsonl"
    rows = fixed.cases()
    reference_binding = None
    if args.reference:
        raw = args.reference.read_bytes()
        rows += [json.loads(line) for line in raw.splitlines() if line.strip()]
        reference_binding = dict(path=str(args.reference.resolve()), bytes=len(raw), sha256=sha(raw))
    runtime = args.runtime.resolve(strict=True)
    binary_sha = sha(runtime.read_bytes())
    started = time.monotonic()
    run = Runner(runtime, args.output, owner_cas=args.owner_cas)
    completed = []
    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for row in rows:
                result = execute(run, row)
                records.write(json.dumps(result, sort_keys=True) + "\n")
                records.flush()
                completed.append(result)
        controls = protocol_controls(run)
        run.finish()
        need(sha(runtime.read_bytes()) == binary_sha, "executed image unchanged")
        report = dict(schema="heptatorch.rankn-expand.native.v1", status="PASS_NATIVE_EXPAND_SCOPED_TESTS",
            runtime=str(runtime), native_sha256=binary_sha, fixed_cases=len(fixed.cases()),
            supplied_reference_cases=len(rows) - len(fixed.cases()), actual_reference=reference_binding,
            cases=len(rows), successes=sum(row["outcome"] == "success" for row in completed),
            domain_refusals=sum(row["outcome"] == "error" for row in completed),
            controls=controls, frames=run.calls, owner_observations=run.owners, rollback_frames=run.rollbacks,
            native_executed=True, torch_executed=bool(args.torch_python),
            runtime_qualified=False, full_pytorch_rewrite_complete=False,
            complete_original_regression_executed=False, native_oom_recovery_executed=False,
            exit_code=run.session.exit_code, stdout_EOF=True, stderr_EOF=True,
            owner_storage=(dict(kind="whole-owner-cas", writer=run.cas_source, **run.cas.report())
                           if run.cas is not None else dict(kind="whole-owner-gzip")),
            elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        run.session.close_input()
        run.frames.close()
        run.witnesses.close()
        (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL_NATIVE_EXPAND",
            cases_completed=len(completed), traceback=traceback.format_exc()), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
