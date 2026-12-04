#!/usr/bin/env python3
"""Real RLIMIT_AS exhaustion and complete owner rollback for floating arg139."""
import importlib.util
import json
import os
from pathlib import Path
import resource
import struct
import sys

HERE = Path(__file__).resolve().parent
QUALIFIER = "8976fd27fc1874987987f8681a232785d1535ea3014f2749af142312d8998d01"


def qualifier():
    import hashlib
    path = HERE / "qualify.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != QUALIFIER:
        raise ValueError("floating arg qualifier digest mismatch")
    spec = importlib.util.spec_from_file_location("floating_arg_resources_qualifier", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def exercise(a, q, m, w, decoder, torch, dtype, requires, mode):
    prod, logical, count, life, extrema = (m[name] for name in ("product", "logical", "count", "life", "extrema"))
    directory = a.output / f"dtype{dtype}-grad{int(requires)}-mode{mode}"
    session = w.Session(a.candidate, directory=directory)
    baseline = count.initialize(prod, w, session, decoder, life)
    shape = (16384, 3)
    fmt, pattern = logical.WORDS[dtype]
    elements = shape[0] * shape[1]
    raw = struct.pack("<" + fmt * elements, *(pattern[index % len(pattern)] for index in range(elements)))
    ty = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
    x = torch.frombuffer(bytearray(raw), dtype=ty).clone().reshape(shape).requires_grad_(requires)
    expected = (torch.argmin if mode == 0 else torch.argmax)(x, dim=-1)
    wanted = bytes(expected.untyped_storage())
    source = prod.create(w, session, dtype, shape, raw, requires=int(requires))
    source_meta = prod.meta(w, session, source)
    source_node = prod.physical(session, decoder, source, source_meta)[1]
    request = w.packet([q.command(source, -1, False, mode)])
    initial = session.owner()
    source_counts = life.counts(initial, decoder)
    statm = Path(f"/proc/{session.pid}/statm").read_bytes()
    limits = Path(f"/proc/{session.pid}/limits").read_bytes()
    virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
    previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
    page = lambda size: (size + 4095) & ~4095
    limit = virtual + page(initial["length"] + 16) + page(5056 + 16) + 65536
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
        assert refusal is not None, "actual native allocation exhaustion was not reached"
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
    output_meta, received = extrema.check_output(w, prod, decoder, session, output, expected, 2, [source_meta])
    assert received == wanted
    result_node = decoder(recovery_after["bytes"]).node(output)
    assert [result_node[offset // 8] for offset in count.NO_EDGES] == [0] * len(count.NO_EDGES)
    assert prod.meta(w, session, source) == source_meta
    assert prod.physical(session, decoder, source, source_meta) == (raw, source_node)
    assert bytes(x.untyped_storage()) == raw
    session.run([(41, source)])
    released_inputs = life.counts(session.owner(), decoder)
    life.assert_results(baseline, released_inputs, len(live))
    assert prod.physical(session, decoder, output, output_meta)[0] == wanted
    releases = []
    for index, token in enumerate(live):
        session.run([(41, token)])
        observed = life.counts(session.owner(), decoder)
        life.assert_results(baseline, observed, len(live) - index - 1)
        releases.append(observed)
    assert session.run([(53,)])[0]["value"] == 1
    session.finish()
    transport = json.loads((directory / "transport.json").read_text())
    assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
    return {"dtype": dtype, "input_requires_grad": requires, "mode": mode, "shape": shape, "axis": -1,
            "old_limit": previous, "applied_soft_limit": limit, "restored_limit": previous,
            "before_statm_sha256": q.digest(statm), "before_limits_sha256": q.digest(limits),
            "request_sha256": q.digest(request), "counts_before_source": baseline,
            "counts_with_source": source_counts, "attempts": attempts, "oom_attempt": refusal["attempt"],
            "full_owner_rollback": True, "identical_request_succeeds_after_limit_restore": True,
            "recovery_counts_before": recovery_before_counts, "recovery_counts_after": recovery_after_counts,
            "recovery_owners": {"before": life.save_owner(directory / "owners", recovery_before),
                                "after": life.save_owner(directory / "owners", recovery_after)},
            "counts_after_source_release": released_inputs, "counts_after_each_result_release": releases,
            "input_unchanged": True, "physical_storage_compared": True,
            "output_sha256": q.digest(wanted), "output_elements": expected.numel(),
            "frames": transport["frames"], "requests_sha256": q.sha(directory / "requests.frames.bin"),
            "responses_sha256": q.sha(directory / "responses.frames.bin")}


def main():
    q = qualifier()
    a = q.arguments(__doc__).parse_args()
    assert __debug__ and not sys.flags.optimize
    m = q.dependencies(a)
    source = q.source_admission(a, m)
    image = q.sha(a.candidate)
    watched = {str(path): q.sha(path) for path in (Path(__file__), HERE / "qualify.py", HERE / "source-contract.json")}
    a.output.mkdir(parents=True, exist_ok=False)
    wire, decoder = q.runtime(a, m)
    _, provenance = m["product"].observe(a.repository, a.output, a.install_report, [])
    import torch
    results = [exercise(a, q, m, wire, decoder, torch, dtype, requires, mode)
               for dtype in q.DTYPES for requires in ((False, True) if dtype == 0 else (False,)) for mode in (0, 1)]
    assert q.sha(a.candidate) == image and q.source_admission(a, m) == source
    assert all(q.sha(path) == expected for path, expected in watched.items())
    report = {"status": "SCOPED_PASS", "profile": "FLOATING_ARG139_SUCCESSOR_OF_EXACT848",
              "candidate_sha256": image, "source_admission": source, "oracle_checks": provenance,
              "native_executed": True, "pytorch_executed": True, "canonical_credit": False,
              "actual_resource_controls": len(results), "frames": sum(row["frames"] for row in results),
              "actual_owner_counts_before_and_after_every_attempt": True, "input_pins": watched, "results": results}
    (a.output / "resources.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "results"}, sort_keys=True))


if __name__ == "__main__":
    main()
