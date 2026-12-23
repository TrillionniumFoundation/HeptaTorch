#!/usr/bin/env python3
"""Meaningful negative controls for the complete actual owner-header proof."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import traceback


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    args.output.mkdir(parents=True, exist_ok=False)
    fragment_path = Path(__file__).absolute().with_name("owner_header_fragment.py")
    fragment = fragment_path.read_bytes()
    assert pin(fragment) == dict(bytes=14236, sha256="6e906166893fad317e9a69a08f8adb5712c30f52499c05ed0134fac718f861f4")
    source = (args.native / "runtime.hepta").read_bytes()
    assert pin(source) == dict(bytes=13116878, sha256="9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324")
    pattern = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
    bodies = {name.decode(): body for body, name in pattern.findall(source)}
    assert len(bodies) == 3965
    namespace = {}
    exec(compile(fragment, str(fragment_path), "exec"), namespace)
    checker, positive = namespace["prove_state_tag_checker"](bodies)
    assert checker == "ua2019_state_header"
    changes = [
        ("different_actual_checker", "default_scalar_previous_state_header",
         b'{"function":"ua2019_state_header"}', b'{"function":"so_state_header"}'),
        ("swallowed_nonzero_error", "state_header",
         b"block previous(error:u64)\n  ret(error)",
         b'block previous(error:u64)\n  swallowed:u64 = const() {"value":0}\n  ret(swallowed)'),
        ("mutating_callee_after_check", "state_header",
         b"  branch good size(s) previous(inherited)",
         b'  wrote:u64 = call(s,zero,zero) {"function":"putw"}\n  branch good size(s) previous(inherited)'),
        ("marker_rejection_bypass", "ua2019_state_header",
         b"  branch v25 b7(v24) b8(v24)", b"  branch v25 b8(v24) b8(v24)"),
        ("wrong_marker_offset", "ua2019_state_header",
         b'  v26:u64 = const() {"value":64}', b'  v26:u64 = const() {"value":72}'),
        ("producer_checker_marker_disagree", "init_state",
         b'{"value":3616483195992888392}', b'{"value":3616483195992953928}'),
    ]
    records = []
    for label, name, before, after in changes:
        original = bodies[name]
        assert original.count(before) == 1 and after not in original
        changed = original.replace(before, after, 1)
        assert changed.replace(after, before, 1) == original
        current = dict(bodies)
        current[name] = changed
        tree = ast.parse(fragment)
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef))
        assignment = next(node for node in function.body
                          if isinstance(node, ast.Assign)
                          and any(isinstance(target, ast.Name) and target.id == "pins" for target in node.targets))
        pins = ast.literal_eval(assignment.value)
        pins[name] = pin(changed)
        assignment.value = ast.parse(repr(pins), mode="eval").body
        ast.fix_missing_locations(tree)
        experimental = (ast.unparse(tree) + "\n").encode()
        scope = {}
        exec(compile(tree, str(fragment_path) + "#" + label, "exec"), scope)
        result = dict(name=label, changed_function=name, before=pin(original), after=pin(changed),
                      experimental_proof=pin(experimental),
                      identity_pin_for_only_mutated_function_updated=True,
                      bypassed_identity_check=False, native_executed=False,
                      before_fragment=before.decode(), after_fragment=after.decode(),
                      mutation_whole_original_inverse_exact=True)
        try:
            scope["prove_state_tag_checker"](current)
            result.update(status="FAIL_UNDETECTED_MUTATION")
        except ValueError as error:
            assert "complete actual function identity" not in str(error)
            result.update(status="PASS_REJECTED_BY_SEMANTIC_PROOF", rejection=str(error))
        directory = args.output / label
        directory.mkdir()
        (directory / "mutated-function.hepta").write_bytes(changed)
        (directory / "experimental-proof.py").write_bytes(experimental)
        records.append(result)
    report = dict(schema="heptatorch.root64.owner-checker-proof-controls.v1",
                  status="PASS" if all(row["status"] == "PASS_REJECTED_BY_SEMANTIC_PROOF" for row in records) else "FAIL",
                  actual_positive=positive, controls=records, control_count=len(records),
                  original_proof_unchanged=fragment_path.read_bytes() == fragment,
                  actual_source_unchanged=(args.native / "runtime.hepta").read_bytes() == source,
                  native_or_Torch_executed=False, numerical_qualification=False)
    assert report["original_proof_unchanged"] and report["actual_source_unchanged"]
    with (args.output / "report.json").open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], controls=len(records),
                          rejections=[row.get("rejection") for row in records])), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
