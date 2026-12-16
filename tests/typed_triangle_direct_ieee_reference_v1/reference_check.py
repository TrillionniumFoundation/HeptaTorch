#!/usr/bin/env python3
"""Complete frozen104 and corrected-consumer preflight without executing Torch or native code."""
import argparse
import copy
import json
from pathlib import Path
import sys
import importlib.util
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
path = HERE / "reference_admission.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "8bd399690b370c59751d751846a984563b932e99947fca7cb277cbf97c8099b7"
spec = importlib.util.spec_from_file_location("direct104_current_full_source_preflight", path)
admission = importlib.util.module_from_spec(spec)
exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert path.read_bytes() == raw


def workflow_inverse():
    old = ROOT / ".github/workflows/hia-typed-triangle-direct-layout-reference.yml"
    current = ROOT / ".github/workflows/hia-typed-triangle-direct-ieee-reference.yml"
    ledger_path = HERE / "workflow-edits.json"
    original_raw, current_raw, ledger_raw = old.read_bytes(), current.read_bytes(), ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    admission.need(ledger["schema"] == "heptatorch.direct104-ieee-reference.complete-workflow-inverse.v1"
        and ledger["original_path"] == old.relative_to(ROOT).as_posix()
        and ledger["current_path"] == current.relative_to(ROOT).as_posix()
        and ledger["original"] == admission.byte_identity(original_raw) ==
            dict(bytes=25891,sha256="475297e7cb404e30658ad328e64cdec6eff339f41708dfaf5682552a70a81d75")
        and ledger["current"] == admission.byte_identity(current_raw)
        and ledger["all_original_source_private_Torch_and_reference_predicates_preserved"]
        and ledger["actual_original104_producer_and192_probe_retained"]
        and ledger["original7200_host_budget_unchanged"]
        and not ledger["native_qualification_transferred"],
        "the complete original private collection workflow and every explicit successor edit")
    value, positions = original_raw, []
    for row in ledger["edits"]:
        before, after, count = row["before"].encode(), row["after"].encode(), row["count"]
        admission.need(type(count) is int and count > 0 and before != after and value.count(before) == count,
                       "every exact full-workflow forward edit")
        cursor = 0
        for _ in range(count):
            at = value.index(before,cursor)
            value = value[:at] + after + value[at+len(before):]
            positions.append((at,before,after))
            cursor = at + len(after)
    admission.need(value == current_raw, "the entire successor workflow is exactly derived")
    for at,before,after in reversed(positions):
        admission.need(value[at:at+len(after)] == after, "complete inverse workflow byte position")
        value = value[:at] + before + value[at+len(after):]
    admission.need(value == original_raw, "all25891 original workflow bytes and predicates restored")
    admission.need(old.read_bytes() == original_raw and current.read_bytes() == current_raw
                   and ledger_path.read_bytes() == ledger_raw, "entire workflow inputs unchanged")
    return dict(original=admission.byte_identity(original_raw), current=admission.byte_identity(current_raw),
                ledger=admission.byte_identity(ledger_raw), edits=len(ledger["edits"]),
                complete_original_workflow_inverse=True,
                all_original_actual_reference_and_private_custody_predicates_preserved=True)


def check():
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                   "host isolated unoptimized no-site/no-bytecode preflight")
    initial = admission.actual(globals())
    proof = admission.source_controls()
    proof["complete_workflow_inverse"] = workflow_inverse()
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    rejected = []
    for record in ledger["whole_source_inverses"]:
        old, new = (ROOT / record["source"]).read_bytes(), (ROOT / record["target"]).read_bytes()
        for kind in ("source-byte","target-byte","missing-edit","wrong-edit-count"):
            changed, original, current = copy.deepcopy(record), old, new
            if kind == "source-byte":
                original += b"\n"
            elif kind == "target-byte":
                current += b"\n"
            elif kind == "missing-edit":
                changed["edits"].pop()
            else:
                changed["edits"][0]["count"] += 1
            try:
                admission.whole_source(changed, original, current)
            except ValueError:
                rejected.append(dict(target=record["target"],mutation=kind,rejected=True))
            else:
                raise ValueError("actual complete source corruption accepted")
    admission.need(len(rejected) == 12, "all twelve actual whole-source and inverse corruptions rejected")
    callables = []
    modules = {}
    for filename, target in (("reference_rows.py","validate_snapshot"),("collect.py","dump"),
                             ("reference_custody.py","module")):
        module = admission.fixed_module(HERE / filename, "direct104_current_unchanged_" + target,
            admission.identity(HERE / filename)["sha256"])
        modules[filename] = module
        expected = admission.predicates.assert_actual_module(module)
        function = getattr(module,target)
        old_code = function.__code__
        function.__code__ = (lambda *values: None).__code__
        try:
            try:
                admission.predicates.assert_actual_module(module)
            except ValueError:
                rejected_code = True
            else:
                raise ValueError("actual replacement consumer CodeType accepted")
        finally:
            function.__code__ = old_code
        admission.need(admission.predicates.assert_actual_module(module) == expected,
                       "complete actual original consumer CodeType restored")
        callables.append(dict(source=filename,callable=target,replacement_rejected=rejected_code,
                              complete_current_CodeTypes=expected))
    original_checker = admission.fixed_module(admission.REFERENCE_DIR / "reference_check.py",
        "direct104_original_complete_definition_reader",
        admission.FIXED["tests/typed_triangle_direct_layout_v1/reference_check.py"]["sha256"])
    unchanged = {}
    for filename, changed in (("reference_rows.py",{"read","main"}),
                              ("collect.py",{"main"}),("reference_custody.py",{"main"})):
        before = original_checker.definitions((admission.REFERENCE_DIR / filename).read_bytes())
        after = original_checker.definitions((HERE / filename).read_bytes())
        admission.need(set(before) == set(after)
                       and {name for name in before if before[name] != after[name]} == changed,
                       "exact original complete callable census and explicitly changed bodies")
        unchanged[filename] = {name:admission.byte_identity(before[name].encode())
                              for name in before if name not in changed}
    admission.recheck(initial,globals())
    proof.update(actual_current_preflight_source_and_CodeTypes=initial,
        exact_consumer_whole_source_edits=[len(row["edits"]) for row in ledger["whole_source_inverses"]],
        current_source_corruptions=rejected, actual_current_CodeType_controls=callables,
        unchanged_original_complete_definitions=unchanged,
        all_actual_original_inputs_and_current_consumers_unchanged=True)
    return json.loads(admission.canonical(proof))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False) + "\n")
    print(json.dumps({name:result[name] for name in
          ("status","cases","backwards","phases","actual_Torch_executed","native_executed")},
          sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
