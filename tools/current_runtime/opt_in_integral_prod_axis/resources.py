#!/usr/bin/env python3
"""Exercise actual address-space exhaustion and recovery of axis product."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exercise(a, prod, w, torch, dtype, shape, dim, keep):
    directory = a.output / ("bool" if dtype == 1 else "i64")
    session = w.Session(a.candidate, directory=directory)
    source = prod.create(w, session, dtype, shape, b"")
    before_source = prod.meta(w, session, source)
    reference = torch.prod(torch.empty(shape, dtype={1: torch.bool, 2: torch.int64}[dtype]), dim, keep)
    wanted = bytes(reference.untyped_storage())
    command = w.packet([(130, source, dim, int(keep))])
    initial_owner = session.owner()
    statm = Path(f"/proc/{session.pid}/statm").read_bytes()
    before_limits = Path(f"/proc/{session.pid}/limits").read_bytes()
    virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
    previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
    page = lambda size: (size + 4095) & ~4095
    limit = virtual + page(initial_owner["length"] + 16) + page(5056 + 16) + 65536
    assert previous[1] == resource.RLIM_INFINITY or limit <= previous[1]
    (directory / "before-limit.statm").write_bytes(statm)
    (directory / "before-limit.limits").write_bytes(before_limits)
    resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, previous[1]))
    assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, previous[1])
    live = []
    refusal = None
    try:
        for attempt in range(32):
            before = session.owner()
            status, records = w.parse(session.exchange(command))
            if status:
                assert status == 3 and records == []
                after = session.owner()
                assert before == after
                refusal = {"attempt": attempt + 1, "status": status,
                           "owner_bytes": before["length"], "owner_sha256": sha(before["bytes"]),
                           "full_owner_rollback": True}
                break
            live.append(records[0]["value"])
        assert refusal is not None, "expected a genuine allocation refusal within 32 attempts"
    finally:
        if session.poll() is None:
            resource.prlimit(session.pid, resource.RLIMIT_AS, previous)
            assert resource.prlimit(session.pid, resource.RLIMIT_AS) == previous
    # Retry exactly the same bytes, with only the original process limit restored.
    status, records = w.parse(session.exchange(command))
    assert status == 0 and len(records) == 1
    output = records[0]["value"]
    live.append(output)
    actual = session.run([(98, output, 0, reference.numel())])[0]
    assert actual["payload"] == wanted and actual["value"] == reference.numel()
    output_meta = prod.meta(w, session, output)
    assert tuple(output_meta["shape"][:reference.dim()]) == tuple(reference.shape)
    assert tuple(output_meta["strides"][:reference.dim()]) == tuple(reference.stride())
    assert prod.meta(w, session, source) == before_source
    for token in live:
        session.run([(41, token)])
    session.run([(41, source)])
    session.finish()
    transport = json.loads((directory / "transport.json").read_text())
    assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
    report = {"dtype": dtype, "shape": shape, "dim": dim, "keepdim": keep,
              "old_limit": previous, "applied_soft_limit": limit, "restored_limit": previous,
              "before_statm_sha256": sha(statm), "before_limits_sha256": sha(before_limits),
              "request_sha256": sha(command), "refusal": refusal,
              "identical_request_succeeds_after_limit_restore": True,
              "input_unchanged": True, "output_sha256": sha(wanted),
              "output_elements": reference.numel(), "frames": transport["frames"],
              "requests_sha256": sha((directory / "requests.frames.bin").read_bytes()),
              "responses_sha256": sha((directory / "responses.frames.bin").read_bytes())}
    (directory / "resource.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert __debug__
    candidate_hash = sha(a.candidate.read_bytes())
    a.output.mkdir(parents=True, exist_ok=False)
    prod = load(a.repository / "tools/current_runtime/opt_in_integral_prod/qualify.py", "resource_prod_helpers")
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "resource_axis_wire", prod.WIRE)
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    results = [exercise(a, prod, w, torch, 1, (16384, 0), -1, False),
               exercise(a, prod, w, torch, 2, (0, 16384), 0, True)]
    assert sha(a.candidate.read_bytes()) == candidate_hash
    report = {"status": "SCOPED_PASS", "candidate_sha256": candidate_hash,
              "oracle_checks": provenance, "actual_resource_controls": len(results),
              "canonical_credit": False, "results": results, "qualifier_sha256": sha(Path(__file__).read_bytes())}
    (a.output / "resources.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
