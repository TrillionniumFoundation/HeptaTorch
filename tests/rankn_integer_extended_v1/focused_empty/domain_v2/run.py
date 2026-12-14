#!/usr/bin/env python3
"""Explicit1646 constructor-domain regression; historical1396 failure remains frozen."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "run.py"
_raw = PARENT.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "bf7da620e23fded89c9b0c4809e6cf611a6da59ddd68cbb3d652f6cf701a760a":
    raise AssertionError("fixed historical1396 adapter")
_spec = importlib.util.spec_from_file_location("historical1396_adapter", PARENT)
f = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(PARENT), "exec"), f.__dict__)
a = f.a
def sources():
    result = f.sources()
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in (".py", ".json"):
            result[str(path.relative_to(a.ROOT))] = a.sha(a.read(path))
    return result


CONSTRUCTOR_BRANCH = b'''            left_recipe = row["input"]
            if row["construction_status"] == "error":
                need(name == "F-trailing-zero-reverse", "one fixed Torch constructor error")
                active.one(active.create_command(left_recipe), error=2,
                           label=name + "-constructor-rejection")
                final = observer.Memory(active.owner(name + "-constructor-rejected")["bytes"])
                need(final.live_tensor_count() == 0 and not final.geometry_holds(),
                     "rejected construction leaves no public or geometry owners")
                report["cases"].append(dict(id=name, input=left_recipe, actions=[],
                    input_constructor_status=2, torch_input_construction_status="error",
                    classification="matching_torch_constructor_rejection",
                    complete_owner_rollback=True,
                    torch_error=dict(type=row["exception_type"], message=row["message"])))
                continue
'''

READER_CONSTRUCTOR_BRANCH = b'''        elif command[0] == 147 and status:
            need(not parent and status == 2 and not records and command[:3] == (147, 1, 1)
                 and not any(command[7:]), "exact refused successor constructor request")
            desc = wire.geometry(request, command, len(commands))
            desc["physical"] = wire.payload(request, command[5], command[6], len(commands))
            ref = by_key[key(desc)]
            need(ref["id"] == "F-trailing-zero-reverse" and ref["construction_status"] == "error"
                 and not reader.live, "same actual fixed Torch construction error")
            product, first_overflow = 1, None
            for axis, extent in enumerate(desc["shape"]):
                if extent and product > ((1 << 63) - 1) // extent:
                    first_overflow = axis
                    break
                product *= extent
            need(first_overflow == 3 and desc["shape"][4] == 0,
                 "ordered signed64 prefix multiplication fails before the trailing zero")
            before = by_label[receipt["label"] + "-before"]
            after = by_label[receipt["label"] + "-after"]
            need(before["pointer"] == after["pointer"]
                 and before["bytes"] == after["bytes"]
                 and owners[before["sha256"]] == owners[after["sha256"]],
                 "entire committed Owner is identical after constructor refusal")
            constructor_errors += 1
            constructor_rollback_bytes += before["bytes"]
        else:
            need(status == 0 and command[0] == 147, "only successful original Tensor operations otherwise")
            reader.success(request, commands, records)
'''

def prepare(replay, binder):
    path, _, original, prepared, inherited = f.prepare(replay, binder)
    if not replay:
        changes = [
            (b'            left_recipe = row["input"]\n', CONSTRUCTOR_BRANCH),
            (b'"PASS_NATIVE_HUGE_EMPTY_CORRECTION"', b'"PASS_NATIVE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN"'),
            (b'constructor_domain_differences=1,', b'constructor_domain_differences=0, matched_constructor_errors=1,'),
        ]
    else:
        changes = [
            (b'"PASS_NATIVE_HUGE_EMPTY_CORRECTION"', b'"PASS_NATIVE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN"'),
            (b'(93 if parent else 111)', b'(93 if parent else 92)'),
            (b'    seen, operations, rejected, physical = [], 0, 0, 0\n',
             b'    seen, operations, rejected, physical = [], 0, 0, 0\n    constructor_errors, constructor_rollback_bytes = 0, 0\n'),
            (b'        else:\n            need(status == 0 and command[0] == 147, "only successful original Tensor operations otherwise")\n            reader.success(request, commands, records)\n',
             READER_CONSTRUCTOR_BRANCH),
            (b'[(row["id"], action) for row in refs for action in (1, 2, 3)]',
             b'[(row["id"], action) for row in refs if row["construction_status"] == "success" for action in (1, 2, 3)]'),
            (b'not reader.live and operations == (9 if parent else 15) and rejected == (9 if parent else 3)',
             b'not reader.live and operations == (9 if parent else 12) and rejected == (9 if parent else 3) and constructor_errors == 1'),
            (b'"PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY"', b'"PASS_COMPLETE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN_REPLAY"'),
            (b'frames=len(requests), operations=operations, rejected_transactions=rejected,',
             b'frames=len(requests), operations=operations, rejected_transactions=rejected,\n                  matching_constructor_errors=constructor_errors, constructor_rollback_bytes=constructor_rollback_bytes,'),
        ]
    for before, after in changes:
        a.need(prepared.count(before) == 1 and after not in prepared, "one explicit documented domain adaptation")
        prepared = prepared.replace(before, after, 1)
    all_changes = inherited + changes
    inverse = prepared
    for before, after in reversed(all_changes):
        a.need(inverse.count(after) == 1, "one exact complete inverse")
        inverse = inverse.replace(after, before, 1)
    a.need(inverse == original and a.bodies(prepared) == a.bodies(original),
           "whole original program restored; all helper/class bodies unchanged")
    ns = dict(__name__="explicit1646_constructor_domain", __file__=str(path), SUCCESSOR_BINDER=binder)
    exec(compile(prepared, str(path), "exec"), ns)
    return path, ns, original, prepared, all_changes

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    parser.add_argument("--execution", type=Path)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "Python -I -S -B with assertions")
    replay = args.mode == "replay"
    a.need((args.execution is not None) == replay, "one exact prior native result for replay")
    for name in ("binary", "build_report", "reference"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.resolve()
    a.need(not args.output.exists(), "fresh explicit domain-regression output")
    captured = sources()
    reference = a.fixed_reference("default_binary_huge_empty", args.reference)
    binder = a.binding(args.profile)
    build = binder.bind_build(args.build_report, args.binary)
    path, ns, original, prepared, changes = prepare(replay, binder)
    if replay:
        args.execution = args.execution.resolve(strict=True)
        prior_raw = a.read(args.execution / "report.json")
        prior = json.loads(prior_raw)
        old = json.loads(a.read(args.execution / "adapter.json"))
        a.need(prior["status"] == "PASS_NATIVE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN" and prior["parent_control"] is False
               and old["status"] == "PASS_EXPLICIT1646_CONSTRUCTOR_DOMAIN_NATIVE"
               and old["build"] == prior["build"] == build, "exact completed successor native execution")
        a.need(old["source_files"] == captured and old["reference"] == reference
               and old["result_sha256"] == a.sha(prior_raw), "same frozen sources/reference/report")
        _, _, old_original, old_prepared, _ = prepare(False, binder)
        a.need(a.read(args.execution / "controller.original.py") == old_original
               and a.read(args.execution / "controller.executed.py") == old_prepared, "exact reversible original producer")
    receipt = dict(schema="heptatorch.integer-extended.explicit1646-constructor-domain.v2",
        status="PREPARED_NOT_EXECUTED", build=build, reference=reference, source_files=captured,
        original_source_sha256=a.sha(original), executed_source_sha256=a.sha(prepared),
        complete_original_source_inverse=True, unchanged_helper_and_class_bodies=a.bodies(original),
        substitutions=[dict(before=x.decode(), after=y.decode()) for x,y in changes],
        cases_A_through_E_numeric_and_owner_predicates_unchanged=True,
        historical1396_failure_preserved=True, historical1396_predicate_relabelled_as_passing=False,
        domain_change=dict(case="F-trailing-zero-reverse", old_native_constructor_expectation=0,
                           actual_fixed_torch_construction="error", successor_expected_native_status=2,
                           complete_owner_rollback_required=True),
        parent_native_acceptance_inherited=False, full_pytorch_rewrite_complete=False)
    argv = [str(path), "--reference", str(args.reference), "--output", str(args.output)]
    argv += ["--native", str(args.execution)] if replay else ["--binary", str(args.binary), "--build-report", str(args.build_report)]
    old_argv = sys.argv
    sys.argv = argv

    try:
        ns["main"]()
        result_path = args.output if replay else args.output / "report.json"
        result = json.loads(a.read(result_path))
        a.need(result["status"] == ("PASS_COMPLETE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN_REPLAY" if replay else "PASS_NATIVE_HUGE_EMPTY_CONSTRUCTOR_DOMAIN")
               and result["parent_control"] is False and result["frames"] == 92, "complete explicitly revised population")
        if replay:
            a.need(result["operations"] == 12 and result["rejected_transactions"] == 3
                   and result["matching_constructor_errors"] == 1 and result["constructor_rollback_bytes"] > 0
                   and result["all_frames_and_owners_replayed"] is True,
                   "all original A-E operations and independent F rejection/rollback verified")
        else:
            a.need(len(result["cases"]) == 6 and result["matching_operations"] == 12
                   and result["both_reject_operations"] == 3 and result["narrower_domain_operations"] == 0
                   and result["constructor_domain_differences"] == 0 and result["matched_constructor_errors"] == 1
                   and result["output_owners_reclaimed"] == 12, "full explicit constructor-domain census")
            last = result["cases"][-1]
            a.need(last["id"] == "F-trailing-zero-reverse" and last["actions"] == []
                   and last["input_constructor_status"] == 2 and last["complete_owner_rollback"] is True,
                   "F construction is rejected before any output operation")
        a.need(binder.bind_build(args.build_report, args.binary) == build and sources() == captured,
               "complete source and build unchanged")
        a.need(a.fixed_reference("default_binary_huge_empty", args.reference) == reference, "all original reference bytes unchanged")
        receipt.update(status="PASS_EXPLICIT1646_CONSTRUCTOR_DOMAIN_REPLAY" if replay else "PASS_EXPLICIT1646_CONSTRUCTOR_DOMAIN_NATIVE",
                       native_executed_here=not replay, torch_executed_here=False, frames=92,
                       result_sha256=a.sha(a.read(result_path)))
    except BaseException:
        receipt.update(status="FAIL_EXPLICIT1646_CONSTRUCTOR_DOMAIN", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = old_argv
        if not replay and args.output.is_dir():
            for name, value in (("controller.original.py", original), ("controller.executed.py", prepared)):
                with (args.output / name).open("xb") as stream:
                    stream.write(value)
            f.write(args.output / "adapter.json", receipt)
        else:
            f.write(args.output.with_name(args.output.name + ".adapter.json"), receipt)
    print(json.dumps(dict(status=receipt["status"], frames=92)), flush=True)


if __name__ == "__main__":
    main()
