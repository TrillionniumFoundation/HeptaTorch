#!/usr/bin/env python3
"""Compare complete native 933 protocol, Owner bytes and real allocation refusal."""
import argparse
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
RUNTIME = HERE.parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-build", type=Path, required=True)
    parser.add_argument("--candidate-build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not sys.flags.optimize
    project = module(HERE / "project.py", "owner_word_io_project")
    common = module(RUNTIME / "unified_cpu/qualify.py", "owner_word_io_common")
    before_build, _ = common.admit_build(REPOSITORY, args.baseline_build)
    after_build, _ = common.admit_build(REPOSITORY, args.candidate_build)
    admission = project.verify((args.baseline_build / "runtime.hepta").read_bytes(),
                               (args.candidate_build / "runtime.hepta").read_bytes())
    prod = module(RUNTIME / "opt_in_integral_prod/qualify.py", "owner_word_io_prod")
    wire = prod.load(REPOSITORY / "tests/integer_tensor_review/wire/protocol.py",
                     "owner_word_io_wire", prod.WIRE)
    prod.bind(REPOSITORY / "tests/half_logical/native.py", prod.OWNER)
    life = prod.load(RUNTIME / "opt_in_count_nonzero/lifecycle.py", "owner_word_io_life",
                     "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8")
    sys.path.insert(0, str(REPOSITORY / "tests"))
    from half_logical.native import Memory
    args.output.mkdir(parents=True, exist_ok=False)
    sessions = {name: wire.Session(path / "heptatorch", directory=args.output / name)
                for name, path in (("baseline", args.baseline_build), ("unrolled", args.candidate_build))}
    checkpoints, resources = [], []
    started = time.perf_counter()

    def run(commands):
        a = sessions["baseline"].run(commands)
        b = sessions["unrolled"].run(commands)
        assert a == b
        return a

    def stats(session):
        row = Path("/proc/%d/stat" % session.pid).read_text().split()
        return {"user_ticks": int(row[13]), "system_ticks": int(row[14]),
                "minor_faults": int(row[9]), "major_faults": int(row[11])}

    def owners(label):
        observed = {name: session.owner() for name, session in sessions.items()}
        assert observed["baseline"]["bytes"] == observed["unrolled"]["bytes"]
        raw = observed["baseline"]["bytes"]
        (args.output / (label + ".owner.xz")).write_bytes(lzma.compress(raw, preset=1))
        return observed, {"bytes": len(raw), "sha256": sha(raw),
                          "path": label + ".owner.xz"}

    try:
        token = run([wire.full((37,), -1.25)])[0]["value"]
        highwater = 2
        for target in (2, 256, 1024, 4096):
            while highwater < target:
                count = min(32, target - highwater)
                made = run([wire.full((), 1.0)] * count)
                run([(41, row["value"]) for row in made])
                highwater += count
            observed, captured = owners("highwater-%d" % target)
            memory = Memory(observed["baseline"]["bytes"])
            assert memory.q(8) == target
            counts = life.counts(observed["baseline"], Memory)
            assert counts["valid_descriptors"] == 1
            timings = []
            for label, commands in (("empty_frame_clone", []), ("metadata", [(13, token)]),
                                    ("logical_read", [(39, token, 0, 37)])):
                before = {name: stats(session) for name, session in sessions.items()}
                seconds = {name: 0.0 for name in sessions}
                for repetition in range(50):
                    results = {}
                    order = ("baseline", "unrolled") if repetition % 2 == 0 else ("unrolled", "baseline")
                    for name in order:
                        begin = time.perf_counter()
                        results[name] = sessions[name].run(commands)
                        seconds[name] += time.perf_counter() - begin
                    assert results["baseline"] == results["unrolled"]
                after = {name: stats(session) for name, session in sessions.items()}
                timings.append({"name": label, "calls_per_image": 50,
                                "seconds": seconds,
                                "native_cpu_and_fault_delta": {
                                    name: {key: after[name][key] - before[name][key] for key in before[name]}
                                    for name in sessions}})
            row = {"highwater": target, "owner": captured, "slots": memory.slots,
                   "pool": memory.pool, "complete_census": counts, "timings": timings}
            checkpoints.append(row)
            print(json.dumps({"checkpoint": target, "owner_bytes": captured["bytes"],
                              "all_native_responses_and_owner_bytes_equal": True}), flush=True)
        for label, command in (("metadata", (13, token)), ("logical_read", (39, token, 0, 37)),
                               ("typed_metadata", (96, token, 0))):
            failures = {}
            for name, session in sessions.items():
                before = session.owner()
                raw_statm = Path("/proc/%d/statm" % session.pid).read_bytes()
                virtual = int(raw_statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
                prior = resource.prlimit(session.pid, resource.RLIMIT_AS)
                limit = virtual + 65536
                assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
                try:
                    resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, prior[1]))
                    assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, prior[1])
                    status, records = wire.parse(session.exchange(wire.packet([command])))
                    assert status == 3 and not records
                    assert session.owner() == before
                    failures[name] = {"status": status, "owner_bytes": before["length"],
                                      "owner_sha256": sha(before["bytes"]),
                                      "before_statm": raw_statm.decode(), "limit": limit,
                                      "previous_limit": list(prior), "rollback_complete": True}
                finally:
                    resource.prlimit(session.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(session.pid, resource.RLIMIT_AS) == prior
            run([command])
            owners("after-resource-" + label)
            resources.append({"name": label, "actual_refusal": failures,
                              "same_request_after_restore_succeeded": True})
        run([(41, token)])
        terminal, captured = owners("terminal")
        final = life.counts(terminal["baseline"], Memory)
        assert final["valid_descriptors"] == 0
        assert all(final["live_objects"][i] == 0 for i in (0, 2, 3, 6))
        for session in sessions.values():
            session.finish()
        transports = {}
        for name in ("requests.frames.bin", "responses.frames.bin"):
            first = (args.output / "baseline" / name).read_bytes()
            assert first == (args.output / "unrolled" / name).read_bytes()
            transports[name] = {"bytes": len(first), "sha256": sha(first), "byte_identical": True}
        report = {"schema": "heptatorch.owner-word-io-native-micro.v1",
                  "status": "PASS_NATIVE_PROTOCOL_OWNER_AND_RESOURCE_DIFFERENTIAL",
                  "seconds": time.perf_counter() - started, "source_admission": admission,
                  "baseline_native_sha256": before_build["native_sha256"],
                  "candidate_native_sha256": after_build["native_sha256"],
                  "source_sha256": after_build["source_sha256"],
                  "checkpoints": checkpoints, "real_allocation_refusals": resources,
                  "terminal_owner": captured, "terminal_census": final,
                  "transport": transports, "native_executed": True,
                  "complete_9672_gate_performed": False, "canonical_credit": False,
                  "full_pytorch_rewrite_complete": False}
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "seconds", "source_sha256")}), flush=True)
    finally:
        for session in sessions.values():
            if session.poll() is None:
                session.finish()


if __name__ == "__main__":
    main()
