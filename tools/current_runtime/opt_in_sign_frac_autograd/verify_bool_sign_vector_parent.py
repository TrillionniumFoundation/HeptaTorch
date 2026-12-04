#!/usr/bin/env python3
"""Replay rank-one Bool sign on the exact #129 and proposed successor ELFs."""
import argparse
import ast
import json
from pathlib import Path
import sys

import qualify as q

PARENT = "6c12af7df8c9e9524d446f282391a0385dc847f763877764c78a45e7c523f41d"
CANDIDATE = "ee9edac0507a1d676a5769bb20b2e6ab6144b16f5d7685e817f86b9ee8b5cd18"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "candidate", "install_report", "output"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    assert (q.sha(a.parent.read_bytes()), q.sha(a.candidate.read_bytes())) == (PARENT, CANDIDATE)
    a.output.mkdir()
    (a.output / "oracle").mkdir()
    runtime = a.repository / "tools/current_runtime"
    prod = q.load(runtime / "opt_in_integral_prod/qualify.py", "vector_prod",
                  q.PINS["opt_in_integral_prod/qualify.py"])
    old = q.load(runtime / "opt_in_round_rne/qualify.py", "vector_output",
                 q.PINS["opt_in_round_rne/qualify.py"])
    count = q.load(runtime / "opt_in_count_nonzero/qualify.py", "vector_count",
                   q.PINS["opt_in_count_nonzero/qualify.py"])
    life = q.load(runtime / "opt_in_count_nonzero/lifecycle.py", "vector_life",
                  q.PINS["opt_in_count_nonzero/lifecycle.py"])
    _, checks = prod.observe(a.repository, a.output / "oracle", a.install_report, [])
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "vector_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    # Recover the exact eligible tuple of test cases from the CI observer.
    tree = ast.parse(Path(q.__file__).read_bytes())
    tables = [node.iter for node in ast.walk(tree)
              if isinstance(node, ast.For) and isinstance(node.target, ast.Tuple)
              and all(isinstance(x, ast.Name) for x in node.target.elts)
              and [x.id for x in node.target.elts] == ["n", "step", "offset"]]
    assert len(tables) == 1
    cases = ast.literal_eval(tables[0])
    raw = bytes(int((i * i + 7 * i + 3) % 23 < 11) for i in range(223))
    results = {}
    for label, elf in (("parent", a.parent), ("candidate", a.candidate)):
        s = w.Session(elf, directory=a.output / label)
        count.initialize(prod, w, s, Memory, life)
        rows = []
        for n, step, offset in cases:
            view_spec = (n,), (step,), offset
            oracle = torch.frombuffer(bytearray(raw), dtype=torch.bool).as_strided(*view_spec)
            assert not oracle.is_contiguous()
            base = prod.create(w, s, 1, (len(raw),), raw)
            view = prod.view_token(w, s, base, view_spec)
            base_meta, view_meta = prod.meta(w, s, base), prod.meta(w, s, view)
            if label == "parent":
                s.error([(3, 18, view)], 7)
                s.run([(41, base), (41, view)])
                rows.append({"shape": [n], "stride": step, "offset": offset,
                             "status": 7, "owner_byte_rollback": True})
            else:
                y = s.run([(3, 18, view)])[0]["value"]
                expected = torch.sign(oracle)
                assert prod.physical(s, Memory, base, base_meta)[0] == raw
                assert prod.meta(w, s, base) == base_meta and prod.meta(w, s, view) == view_meta
                s.run([(41, base), (41, view)])
                meta, result = old.output(prod, w, Memory, s, y, expected, 1, [base_meta, view_meta])
                assert meta["strides"][0] == 1
                s.run([(41, y)])
                rows.append({"shape": [n], "stride": step, "offset": offset,
                             "status": 0, "words": len(result), "sha256": q.sha(result)})
        counts = old.finish(s, life, Memory)
        results[label] = {"trace_frames": s.frames, "rows": rows, "terminal_counts": counts}
    summary = {"schema": "heptatorch.bool-sign-vector-exact-hosted-predecessor.v1",
               "oracle_checks": checks, "parent_sha256": PARENT, "candidate_sha256": CANDIDATE,
               "candidate_words": sum(row["words"] for row in results["candidate"]["rows"]),
               "case_count": len(cases), "results": results}
    q.save(a.output / "summary.json", summary)
    print(json.dumps({"case_count": len(cases), "candidate_words": summary["candidate_words"]}))


if __name__ == "__main__":
    main()
