#!/usr/bin/env python3
"""Measure real count_nonzero OOM rollback, temporary reclamation and recovery."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import struct
import sys

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def exercise(a, q, prod, logical, life, w, decoder, torch, dtype, requires):
    directory = a.output / (f"dtype{dtype}-grad{int(requires)}")
    session = w.Session(a.candidate, directory=directory)
    baseline = q.initialize(prod, w, session, decoder, life)
    shape = (16384, 1)
    fmt, pattern = logical.WORDS[dtype]
    raw = struct.pack("<" + fmt * 16384, *(pattern[i % len(pattern)] for i in range(16384)))
    ty = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
    x = torch.frombuffer(bytearray(raw), dtype=ty).clone().reshape(shape).requires_grad_(requires)
    expected = torch.count_nonzero(x, dim=-1)
    wanted = bytes(expected.untyped_storage())
    source = prod.create(w, session, dtype, shape, raw, requires=int(requires))
    source_meta = prod.meta(w, session, source)
    source_node = prod.physical(session, decoder, source, source_meta)[1]
    request = w.packet([q.command(w, source, (-1,))])
    initial_owner = session.owner()
    source_counts = life.counts(initial_owner, decoder)
    statm = Path(f"/proc/{session.pid}/statm").read_bytes()
    limits = Path(f"/proc/{session.pid}/limits").read_bytes()
    virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
    previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
    page = lambda size: (size + 4095) & ~4095
    limit = virtual + page(initial_owner["length"] + 16) + page(5056 + 16) + 65536
    assert previous[1] == resource.RLIM_INFINITY or limit <= previous[1]
    (directory / "before-limit.statm").write_bytes(statm)
    (directory / "before-limit.limits").write_bytes(limits)
    resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, previous[1]))
    assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, previous[1])
    live, attempts, refusal = [], [], None
    try:
        for attempt in range(32):
            before = session.owner()
            before_counts = life.counts(before, decoder)
            status, records = w.parse(session.exchange(request))
            after = session.owner()
            after_counts = life.counts(after, decoder)
            row = {"attempt": attempt + 1, "native_status": status,
                   "counts_before": before_counts, "counts_after": after_counts,
                   "before": life.save_owner(directory / "owners", before),
                   "after": life.save_owner(directory / "owners", after)}
            attempts.append(row)
            if status:
                assert status == 3 and records == [] and before == after
                assert before_counts == after_counts
                refusal = row
                break
            assert len(records) == 1
            life.assert_results(before_counts, after_counts, 1)
            live.append(records[0]["value"])
        assert refusal is not None, "actual allocation exhaustion was not reached"
    finally:
        if session.poll() is None:
            resource.prlimit(session.pid, resource.RLIMIT_AS, previous)
            assert resource.prlimit(session.pid, resource.RLIMIT_AS) == previous
    recovery_before = session.owner()
    recovery_before_counts = life.counts(recovery_before, decoder)
    status, records = w.parse(session.exchange(request))
    recovery_after = session.owner()
    recovery_after_counts = life.counts(recovery_after, decoder)
    assert status == 0 and len(records) == 1
    life.assert_results(recovery_before_counts, recovery_after_counts, 1)
    output = records[0]["value"]
    live.append(output)
    public = session.run([(98, output, 0, expected.numel())])[0]
    assert public["payload"] == wanted and public["value"] == expected.numel()
    output_meta = prod.meta(w, session, output)
    physical, result_node = prod.physical(session, decoder, output, output_meta)
    assert physical == wanted
    assert [result_node[o // 8] for o in q.NO_EDGES] == [0] * len(q.NO_EDGES)
    assert output_meta["requires_grad"] == 0 and output_meta["storage_offset"] == 0
    assert tuple(output_meta["shape"][:expected.dim()]) == tuple(expected.shape)
    assert tuple(output_meta["strides"][:expected.dim()]) == tuple(expected.stride())
    assert prod.meta(w, session, source) == source_meta
    assert prod.physical(session, decoder, source, source_meta) == (raw, source_node)
    session.run([(41, source)])
    released_input_counts = life.counts(session.owner(), decoder)
    life.assert_results(baseline, released_input_counts, len(live))
    assert prod.physical(session, decoder, output, output_meta)[0] == wanted
    release_counts = []
    for index, token in enumerate(live):
        session.run([(41, token)])
        observed = life.counts(session.owner(), decoder)
        life.assert_results(baseline, observed, len(live) - index - 1)
        release_counts.append(observed)
    assert session.run([(53,)])[0]["value"] == 1
    session.finish()
    transport = json.loads((directory / "transport.json").read_text())
    assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
    return {"dtype": dtype, "input_requires_grad": requires, "shape": shape, "axes": [-1],
            "old_limit": previous, "applied_soft_limit": limit, "restored_limit": previous,
            "before_statm_sha256": hashlib.sha256(statm).hexdigest(),
            "before_limits_sha256": hashlib.sha256(limits).hexdigest(),
            "request_sha256": hashlib.sha256(request).hexdigest(),
            "counts_before_source": baseline, "counts_with_source": source_counts,
            "attempts": attempts, "oom_attempt": refusal["attempt"],
            "full_owner_rollback": True, "identical_request_succeeds_after_limit_restore": True,
            "recovery_counts_before": recovery_before_counts, "recovery_counts_after": recovery_after_counts,
            "recovery_owners": {"before": life.save_owner(directory / "owners", recovery_before),
                                "after": life.save_owner(directory / "owners", recovery_after)},
            "counts_after_source_release": released_input_counts, "counts_after_each_result_release": release_counts,
            "input_unchanged": True, "physical_storage_compared": True,
            "output_sha256": hashlib.sha256(wanted).hexdigest(), "output_elements": expected.numel(),
            "frames": transport["frames"], "requests_sha256": sha(directory / "requests.frames.bin"),
            "responses_sha256": sha(directory / "responses.frames.bin")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    watched = {str(path): sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "lifecycle.py")}
    image_sha = sha(a.candidate)
    q = module(HERE / "qualify.py", "count_resource_qualifier")
    life = module(HERE / "lifecycle.py", "count_resource_lifecycle")
    prefix = a.repository / "tools/current_runtime"
    prod = q.load(prefix / "opt_in_integral_prod/qualify.py", "count_resource_helpers", q.PRODUCT_HELPER)
    logical = q.load(prefix / "verify_existing_logical/qualify.py", "count_resource_fixtures", q.LOGICAL_FIXTURES)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "count_resource_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    a.output.mkdir(parents=True, exist_ok=False)
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    results = [exercise(a, q, prod, logical, life, w, Memory, torch, dtype, requires)
               for dtype, requires in [(dtype, False) for dtype in logical.WORDS] + [(0, True)]]
    assert sha(a.candidate) == image_sha and all(sha(path) == expected for path, expected in watched.items())
    report = {"status": "SCOPED_PASS", "candidate_sha256": image_sha, "oracle_checks": provenance,
              "actual_resource_controls": len(results), "canonical_credit": False,
              "input_pins": watched, "results": results}
    (a.output / "resources.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "candidate_sha256": image_sha,
                      "actual_resource_controls": len(results), "oom_attempts": [r["oom_attempt"] for r in results]}, sort_keys=True))


if __name__ == "__main__":
    main()
