#!/usr/bin/env python3
"""Compare scoped dense Bool sign on exact #131 and successor native ELFs."""
import argparse
import ast
import json
from pathlib import Path
import sys

PARENT = "deb13a0a8ba1f9f20d72b5b547ef0c31657239d4c18729b4d0c56526345a9b70"
CANDIDATE = "70a28c40ac071ecb63b67a2fcb6d805342d8caaa140d57e5b4a9817f9fbd0d7c"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "candidate", "install_report", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    runtime = a.repository / "tools/current_runtime"
    sys.path.insert(0, str(runtime / "opt_in_sign_frac_autograd"))
    import qualify as q
    assert (q.sha(a.parent.read_bytes()), q.sha(a.candidate.read_bytes())) == (PARENT, CANDIDATE)
    prod = q.load(runtime / "opt_in_integral_prod/qualify.py", "dense_prod",
                  q.PINS["opt_in_integral_prod/qualify.py"])
    life = q.load(runtime / "opt_in_count_nonzero/lifecycle.py", "dense_life",
                  q.PINS["opt_in_count_nonzero/lifecycle.py"])
    count = q.load(runtime / "opt_in_count_nonzero/qualify.py", "dense_count",
                   q.PINS["opt_in_count_nonzero/qualify.py"])
    old = q.load(runtime / "opt_in_round_rne/qualify.py", "dense_old",
                 q.PINS["opt_in_round_rne/qualify.py"])
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "dense_wire", prod.WIRE)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    (a.output / "oracle").mkdir(parents=True)
    _, checks = prod.observe(a.repository, a.output / "oracle", a.install_report, [])
    import torch
    # Use the same fixture inventory as the integrated cold-build observer.
    tree = ast.parse(Path(q.__file__).read_bytes())
    cases = [x.iter for x in ast.walk(tree) if isinstance(x, ast.For)
             and isinstance(x.target, ast.Tuple) and len(x.target.elts) == 3
             and any(isinstance(y, ast.Call) and isinstance(y.func, ast.Attribute)
                     and isinstance(y.func.value, ast.Name) and y.func.value.id == "dense_rows"
                     and y.func.attr == "append" for y in ast.walk(x))]
    assert len(cases) == 1
    positive = ast.literal_eval(cases[0])
    negative = (((2, 4), (13, 2), 3), ((2, 3), (0, 1), 3), ((2, 3), (1, 0), 3), ((3, 4), (2, 1), 3))
    raw = bytes(int((i * i + 5 * i + 2) % 19 < 9) for i in range(397))
    rows = {}
    for label, elf in (("parent", a.parent), ("candidate", a.candidate)):
        s = w.Session(elf, directory=a.output / label)
        count.initialize(prod, w, s, Memory, life)
        rows[label] = []
        for scope, cases in (("dense", positive), ("other", negative)):
            for shape, strides, offset in cases:
                x = torch.frombuffer(bytearray(raw), dtype=torch.bool).as_strided(shape, strides, offset)
                y = torch.sign(x)
                assert not x.is_contiguous()
                root = prod.create(w, s, 1, (len(raw),), raw)
                view = prod.view_token(w, s, root, (shape, strides, offset))
                root_metadata = prod.meta(w, s, root)
                view_metadata = prod.meta(w, s, view)
                info = {"scope": scope, "shape": shape, "strides": strides, "offset": offset}
                if label == "parent" or scope == "other":
                    s.error([(3, 18, view)], 7)
                    s.run([(41, root), (41, view)])
                    info.update(status=7, old_owner_unchanged=True)
                else:
                    assert tuple(y.stride()) == strides
                    result = s.run([(3, 18, view)])[0]["value"]
                    assert prod.meta(w, s, view) == view_metadata
                    assert prod.physical(s, Memory, root, root_metadata)[0] == raw
                    s.run([(41, root), (41, view)])
                    m = prod.meta(w, s, result)
                    assert tuple(m["shape"][:m["rank"]]) == shape and tuple(m["strides"][:m["rank"]]) == strides
                    assert m["storage_offset"] == m["version"] == m["requires_grad"] == 0
                    assert all((m["storage_id"] != n["storage_id"] and m["version_id"] != n["version_id"])
                               for n in (root_metadata, view_metadata))
                    physical, node = prod.physical(s, Memory, result, m)
                    logical = s.run([(98, result, 0, y.numel())])[0]
                    assert physical == bytes(y.untyped_storage()) and len(physical) == y.numel()
                    assert logical["payload"] == bytes(y.contiguous().untyped_storage()) and logical["value"] == y.numel()
                    assert node[72] == 1 and node[51] == node[5] == 0
                    s.run([(41, result)])
                    info.update(status=0, words=y.numel(), physical_sha256=q.sha(physical),
                                logical_sha256=q.sha(logical["payload"]))
                rows[label].append(info)
        old.finish(s, life, Memory)
    out = {"status": "SCOPED_PASS", "parent_elf": PARENT, "candidate_elf": CANDIDATE,
           "oracle_checks": checks, "dense_cases": len(positive), "negative_cases": len(negative),
           "words": sum(x.get("words", 0) for x in rows["candidate"]), "paired": rows}
    (a.output / "summary.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k:out[k] for k in ("status", "dense_cases", "negative_cases", "words")}))
if __name__ == "__main__":
    main()
