#!/usr/bin/env python3
"""Compare all reserved unknown-command responses on parent848 and successor139."""
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUALIFIER = "8976fd27fc1874987987f8681a232785d1535ea3014f2749af142312d8998d01"


def main():
    import hashlib
    path = HERE / "qualify.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != QUALIFIER:
        raise ValueError("floating arg qualifier digest mismatch")
    spec = importlib.util.spec_from_file_location("floating_arg_dispatch_qualifier", path)
    q = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(q)
    parser = q.arguments(__doc__)
    parser.add_argument("--parent-candidate", required=True, type=lambda value: Path(value).resolve())
    a = parser.parse_args()
    assert __debug__
    m = q.dependencies(a)
    source = q.source_admission(a, m)
    pins = m["project"].source_contract()
    assert q.sha(a.parent_candidate) == pins["parent_native_sha256"]
    a.output.mkdir(parents=True, exist_ok=False)
    wire, decoder = q.runtime(a, m)
    sessions = [wire.Session(image, directory=a.output / label) for label, image in (
        ("parent", a.parent_candidate), ("candidate", a.candidate))]
    prod, count, life = (m[name] for name in ("product", "count", "life"))
    baselines = [count.initialize(prod, wire, session, decoder, life) for session in sessions]
    tokens = [session.run([wire.tensor((2, 3), (1.0, -2.0, 3.0, 4.0, -5.0, 6.0))])[0]["value"] for session in sessions]
    assert tokens[0] == tokens[1]
    rows = []
    for opcode, token, reserved in itertools.product((134, 135, 137), (0, 1, tokens[0]), (0, 1)):
        request = wire.packet([(opcode, token, 0, 0, 0, 0, 0, reserved)])
        replies, observations = [], []
        for label, session in zip(("parent", "candidate"), sessions):
            before = session.owner()
            response = session.exchange(request)
            status, records = wire.parse(response)
            after = session.owner()
            assert status == 4 and records == [] and before == after
            assert life.counts(before, decoder) == life.counts(after, decoder)
            replies.append(response)
            observations.append({"image": label, "status": status, "counts": life.counts(before, decoder),
                                 "before": life.save_owner(a.output / label / "owners", before),
                                 "after": life.save_owner(a.output / label / "owners", after)})
        assert replies[0] == replies[1]
        rows.append({"opcode": opcode, "token": token, "reserved": reserved,
                     "request_sha256": q.digest(request), "response_sha256": q.digest(replies[0]),
                     "responses_byte_identical": True, "observations": observations})
    for session, token, baseline in zip(sessions, tokens, baselines):
        session.run([(41, token)])
        life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
        session.finish()
    assert q.source_admission(a, m) == source and q.sha(a.parent_candidate) == pins["parent_native_sha256"]
    transports = [json.loads((a.output / label / "transport.json").read_text()) for label in ("parent", "candidate")]
    assert all(row["exit_code"] == 0 and row["responses_before_stdin_eof"] for row in transports)
    report = {"status": "SCOPED_PASS", "native_executed": True, "pytorch_executed": False,
              "canonical_credit": False, "source_admission": source,
              "parent_candidate_sha256": q.sha(a.parent_candidate), "candidate_sha256": q.sha(a.candidate),
              "cases": len(rows), "frames": sum(row["frames"] for row in transports), "rows": rows}
    (a.output / "dispatch.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
