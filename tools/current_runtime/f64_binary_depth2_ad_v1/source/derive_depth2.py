"""Whole-body derivation for an ordinary bounded second F64 binary layer."""
import argparse
import hashlib
import json
import os
from pathlib import Path

PINS = {
    "f64binaryad_node_valid": "19fd080826d38326bb8044608dcaf211c82b91666cdf348f9f5ba44134353506",
    "f64binaryad_backward": "88a200f752a6785b4809fb40c9f47b1e461ba29e2acfae9bb2eb4deeafa81ac3",
    "f64binary_broadcast_forward_v1": "ada0687823e060d9e560b8703a6fe3f5d1e68438714626fbab89064bda8f6980",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("evidence", "manual", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    originals = {name: (a.evidence / (name + ".hepta")).read_bytes() for name in PINS}
    assert all(sha(raw) == PINS[name] for name, raw in originals.items())
    changes = []

    def replace(raw, old, new, count):
        old, new = old.encode(), new.encode()
        assert raw.count(old) == count
        result = raw.replace(old, new)
        assert result.count(new) == count and result.replace(new, old) == raw
        changes.append({"before_text": old.decode(), "after_text": new.decode(), "count": count})
        return result

    outputs, derivations = {}, {}
    for name in ("f64binaryad_node_valid", "f64binary_broadcast_forward_v1"):
        changes = []
        outputs[name] = replace(originals[name], '"function":"f64binary_broadcast_operand_v1"',
                                '"function":"f64binary_depth2_operand_v1"', 2)
        derivations[name] = list(changes)

    name = "f64binaryad_backward"
    changes = []
    raw = replace(originals[name], '"function":"f64binaryad_saved_check"',
                  '"function":"f64binary_depth2_saved_check_v1"', 1)
    for before, after in (
        ('call(as,al,ag) {"function":"f64binaryad_computed_leaf"}',
         'call(as,al,ag,aretain) {"function":"f64binary_depth2_parent_backward_v1"}'),
        ('call(als,all,alg) {"function":"f64binaryad_computed_leaf"}',
         'call(als,all,alg,alretain) {"function":"f64binary_depth2_parent_backward_v1"}'),
        ('call(ars,arr,argrad) {"function":"f64binaryad_computed_leaf"}',
         'call(ars,arr,argrad,arretain) {"function":"f64binary_depth2_parent_backward_v1"}'),
    ):
        raw = replace(raw, before, after, 1)
    outputs[name] = raw
    derivations[name] = list(changes)

    changes = []
    outputs["f64binary_depth1_valid_v1"] = replace(
        originals["f64binaryad_node_valid"], "fn f64binaryad_node_valid(",
        "fn f64binary_depth1_valid_v1(", 1)
    derivations["f64binary_depth1_valid_v1"] = list(changes)
    changes = []
    raw = replace(originals["f64binaryad_backward"], "fn f64binaryad_backward(",
                  "fn f64binary_depth1_backward_v1(", 1)
    raw = replace(raw, '"function":"f64binaryad_node_valid"',
                  '"function":"f64binary_depth1_valid_v1"', 1)
    outputs["f64binary_depth1_backward_v1"] = raw
    derivations["f64binary_depth1_backward_v1"] = list(changes)
    for name in ("f64binary_depth2_operand_v1", "f64binary_depth2_saved_check_v1",
                 "f64binary_depth2_parent_backward_v1"):
        outputs[name] = (a.manual / (name + ".hepta")).read_bytes()
    rows = {}
    for name, raw in outputs.items():
        put(a.output / (name + ".hepta"), raw)
        rows[name] = {"bytes": len(raw), "sha256": sha(raw), "instructions": raw.count(b" = "),
                      "source_changes": derivations.get(name)}
    report = {"schema": "heptatorch.f64-binary-depth2.derivation.v1", "originals": PINS,
              "modified": list(PINS), "added": [name for name in outputs if name not in PINS],
              "rows": rows, "ordinary_domain": "at most two binary layers above existing leaf/view operands",
              "third_binary_layer_added": False, "native_executed": False,
              "source33_qualified": False, "original35_qualified": False}
    put(a.output / "derivation.json", (json.dumps(report, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"status": "DERIVED_COMPLETE_BODIES", "modified": len(PINS),
                      "added": len(outputs)-len(PINS),
                      "rows": {name: {key: value for key, value in row.items() if key != 'source_changes'}
                               for name, row in rows.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
