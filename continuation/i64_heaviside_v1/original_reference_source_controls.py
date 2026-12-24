#!/usr/bin/env python3
"""Execute reference planning, exact metadata and original-custody API SOURCE controls.

No Torch import or HIA process is used by these interface controls.
"""
import argparse
import copy
import hashlib
import inspect
import json
import math
from pathlib import Path
import struct
import sys
import types

REFERENCE = json.loads("{\"path\":\"continuation/private_reference_cache_v1/reference.py\",\"blob_sha\":\"7f2f6810236c63e16cf3a86b78c6b8b17e78e951\",\"bytes\":50378,\"sha256\":\"4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc\"}")


def run(args):
    root, path = Path(args.repository).absolute(), Path(args.input).absolute()
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("whole reference SOURCE input SHA")
    initial = json.loads(raw)
    if initial["programs"]["reference"] != REFERENCE:
        raise ValueError("complete frozen reference implementation")
    source = (root / REFERENCE["path"]).read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest(),
                  bytes=len(source), sha256=hashlib.sha256(source).hexdigest())
    if actual != {key: REFERENCE[key] for key in actual}:
        raise ValueError("whole reference SOURCE module")
    R = types.ModuleType("i64_actual_reference_interface_SOURCE")
    R.__file__ = str(root / REFERENCE["path"])
    exec(compile(source, R.__file__, "exec", dont_inherit=True, optimize=0), R.__dict__)
    A, custody, I, root, modules, bodies = R.bootstrap(root, path, args.input_sha256)
    own = I["programs"]["reference_source_controls"]
    A.need(root / own["path"] == Path(__file__).absolute(), "complete actual control program")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink() and not output.is_relative_to(root),
           "fresh SOURCE-only output outside checkout")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-incremental.reference-interface-SOURCE.v1",
                  status="ENTERED_ONCE", actual_Torch=False, actual_HIA=False,
                  full_PyTorch_qualification=False, original_private_custody_executed=False,
                  actual_original_custody_adapter_loaded=False, controls=[], primary=None)
    try:
        A.need("torch" not in sys.modules, "SOURCE does not import Torch")
        plan = R.case_plan(A, modules)
        seen, expected, positive_metadata, large = set(), set(), 0, []
        saved_cases, source_models = {}, {}
        representative = None
        for family in ("shift", "divrem"):
            module = modules[family + "_cases"]
            rows = module.cases()
            A.need(A.same(A.decode(A.encode(rows)), rows), "all original JSON integers roundtrip exactly in CPython")
            saved_cases[family] = A.put(output / (family + "-complete-cases.json"), A.encode(rows))
            outcomes = []
            for row in rows:
                for action in row["actions"]:
                    expected.add((family, row["id"], action))
                    try:
                        result = R.expected_success(A, module, row, action)
                    except (ValueError, ZeroDivisionError) as error:
                        A.need(row["expected_error"] is not None, "only original declared model exceptions")
                        if row["expected_error"] == "zero_division":
                            A.need(type(error) is ZeroDivisionError, "exact per-element Python zero-model boundary")
                        else:
                            A.need(type(error) is ValueError, "exact original broadcast-domain rejection")
                        outcomes.append(dict(case=row["id"], action=action, kind=type(error).__name__))
                    else:
                        A.need(row["expected_error"] is None and type(result) is dict
                               and set(result) == {"shape", "logical_hex"}
                               and len(bytes.fromhex(result["logical_hex"])) == 8 * math.prod(result["shape"]),
                               "complete declared success output byte count")
                        outcomes.append(dict(case=row["id"], action=action, result=result))
                for side in ("left", "right"):
                    desc = row[side]
                    value = dict(dtype=2, width=8, shape=desc["shape"], strides=desc["strides"],
                                 offset=desc["offset"], storage_bytes=desc["storage_elements"] * 8,
                                 numel=math.prod(desc["shape"]), physical_hex=desc["physical_hex"],
                                 logical_hex=b"".join(struct.pack("<q", word)
                                     for word in R.logical_values(A, desc, desc["shape"])).hex())
                    R.check_input(A, value, desc)
                    positive_metadata += 1
                    if family == "divrem" and row["id"] == "same-handle-rank-05":
                        representative = (copy.deepcopy(value), copy.deepcopy(desc))
                    for key in ("shape", "strides"):
                        for index, number in enumerate(desc[key]):
                            if abs(number) > (1 << 53):
                                large.append(dict(family=family, case=row["id"], side=side,
                                                  field=key, index=index, decimal=str(number)))
            source_models[family] = A.put(output / (family + "-complete-interface-models.json"), A.encode(outcomes))
        for child in plan:
            for selected in child["selections"]:
                for action in selected["actions"]:
                    item = (child["family"], selected["case_id"], action)
                    A.need(item not in seen, "no duplicate actual-reference planned operation")
                    seen.add(item)
        A.need(seen == expected and len(seen) == 318 and positive_metadata == 154,
               "all77 original rows/318 operations/154 complete operand descriptors")
        A.need(len(plan) == 11 and all(len(row["selections"]) == 1
               and len(row["selections"][0]["actions"]) == 1 for row in plan[2:]),
               "nine boundaries are independent complete process selections")
        report["controls"].append("all77_complete_cases_and318_original_actions")
        report["controls"].append("all154_positive_whole_metadata_predicates")
        report["controls"].append("all9_independent_boundary_process_plans")
        report["complete_cases"] = saved_cases
        report["complete_interface_models"] = source_models
        report["exact_large_layout_integer_samples"] = large
        A.need(representative is not None and large, "real high-stride control operands")
        original, desc = representative
        mutations = []
        for key in ("dtype", "width", "offset", "storage_bytes", "numel"):
            changed = copy.deepcopy(original)
            changed[key] = float(changed[key])
            mutations.append((key + "-same-value-float", changed))
        for key in ("shape", "strides"):
            changed = copy.deepcopy(original)
            changed[key][0] = float(changed[key][0])
            mutations.append((key + "-same-value-float", changed))
        changed = copy.deepcopy(original)
        changed["shape"][0] = True
        mutations.append(("bool-is-not-shape-int", changed))
        changed = copy.deepcopy(original)
        changed["unexpected"] = 1
        mutations.append(("extra-snapshot-key", changed))
        changed = copy.deepcopy(original)
        changed["physical_hex"] = changed["physical_hex"][:-2]
        mutations.append(("truncated-whole-Storage", changed))
        changed = copy.deepcopy(original)
        changed["logical_hex"] = "00" + changed["logical_hex"][2:]
        if changed["logical_hex"] == original["logical_hex"]:
            changed["logical_hex"] = "01" + changed["logical_hex"][2:]
        mutations.append(("changed-logical-byte", changed))
        for name, changed in mutations:
            refused = False
            try:
                R.check_input(A, changed, desc)
            except ValueError:
                refused = True
            A.need(refused, "real complete metadata predicate must reject " + name)
            report["controls"].append(name)
        # These controls call the same real loader used by every private child;
        # begin/finish (which import Torch and need installed wheel entities) remain pending.
        env, original_private = R.original_boundary(A, custody, root, bodies)
        original_private.C.environment(torch=False)
        original_custody = original_private.C.module(env, root / R.FIXED["custody"]["path"],
                                                    "SOURCE_real_original_custody")
        A.need(original_custody.BASE_ENVIRONMENT == R.BASE_ENV
               and original_custody.PIN == R.SOURCE_COMMIT
               and original_custody.WHEEL_BYTES == R.WHEEL["bytes"]
               and original_custody.WHEEL_SHA256 == R.WHEEL["sha256"],
               "complete original private custody is actually loaded with unchanged fixed constants")
        A.need(str(inspect.signature(original_private.begin)) == "(env, output, script)"
               and str(inspect.signature(original_private.finish)) == "(state)"
               and str(inspect.signature(original_private.read)) ==
                   "(env, output, process_directory, process, argv, timeout)",
               "all three original library caller signatures")
        for name in ("begin", "finish", "read"):
            A.need(Path(getattr(original_private, name).__code__.co_filename) ==
                   root / R.FIXED["private_boundary"]["path"], "original complete function source location")
        report["actual_original_custody_adapter_loaded"] = True
        report["controls"].append("actual_original_private_loader_and_three_API_signatures")
        A.need("torch" not in sys.modules, "SOURCE adapter did not execute Torch")
        custody.stable()
        report.update(status="PASS_I64_REFERENCE_INTERFACE_SOURCE_ONLY",
                      reference_program=REFERENCE, planned_actual_children=11,
                      planned_actual_Torch_operations=318, complete_original_cases=77,
                      complete_operand_snapshots=154, actual_metadata_mutant_refusals=11,
                      original_begin_finish_and_read_execution_pending=True,
                      native_qualification=False, source_target_equivalence_qualification=False,
                      complete_input_custody=custody.files)
    except BaseException as error:
        import traceback
        report.update(status="FAIL_I64_REFERENCE_INTERFACE_SOURCE",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        A.put(output / "report.json", A.encode(report))
        raise
    pin = A.put(output / "report.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, actual_Torch=False, actual_HIA=False),
                     sort_keys=True), flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("repository", "input", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
