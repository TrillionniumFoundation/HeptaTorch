#!/usr/bin/env python3
"""Derive a separate complete client14 exposing existing I64 unary HIA routes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import traceback
import types

PREFIX = "continuation/i64_unary_import_v1/"
COMMON = {
    "path": "continuation/client14_canonical_import_v1/apply_client.py",
    "blob_sha": "8632f679fc6c1bf076ee46461991a76bec541e80",
    "bytes": 14981,
    "sha256": "175fda69ee0afb80d6c7cefaec13e56edff5e96690ce7fe3851b08327598a311",
}


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete unary input path")
    raw = path.read_bytes()
    if len(raw) > (1 << 20) or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound whole unary input")
    file = root / COMMON["path"]
    body = file.read_bytes()
    actual = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                  blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if any(type(actual[key]) is not type(COMMON[key]) or actual[key] != COMMON[key] for key in actual):
        raise ValueError("complete fixed original custody utility")
    A = types.ModuleType("fixed_i64_unary_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current repository")
    custody.read(file, COMMON, 1 << 20)
    value = A.decode(custody.read(path, limit=1 << 20))
    A.need(A.identity(raw)["sha256"] == digest and A.same(A.decode(raw), value),
           "whole strict caller-bound input")
    A.need(value["schema"] == "heptatorch.i64-unary-public.input.v1"
           and A.same(value["common"], COMMON), "fixed unary SOURCE input and utility")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed actual program path")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value


def whole_function(raw, name):
    text = raw.decode("utf-8", errors="strict")
    matches = list(re.finditer(r"^fn " + re.escape(name)
                              + r"\([^\n]*\) entry\([^\n]*\)$", text, flags=re.M))
    if len(matches) != 1:
        raise ValueError("one complete defined HIA function")
    start = matches[0].start()
    end = text.find("\nend\n", start)
    if end < 0:
        raise ValueError("complete HIA function terminator")
    return text[start:end + 5].encode()


def read_original_hia(A, custody, root, I):
    contract = I["hia_contract"]
    A.need(type(contract) is dict and set(contract["units"]) == {"scan3920v1_13", "scan3920v1_22"},
           "two fixed whole original HIA source units")
    units, unit_facts = {}, {}
    for name, pin in contract["units"].items():
        path = A.relative(root, pin["path"])
        units[name] = custody.read(path, pin, 1 << 20)
        unit_facts[name] = A.decode(A.encode(custody.files[str(path)]))
    functions = []
    for row in contract["functions"]:
        A.need(set(row) == {"name", "original_unit", "identity"}
               and row["original_unit"] in units, "fixed defined HIA function identity")
        body = whole_function(units[row["original_unit"]], row["name"])
        A.need(A.same(A.identity(body), row["identity"]), "complete original unary HIA function")
        functions.append(dict(name=row["name"], original_unit=row["original_unit"],
                              identity=A.identity(body)))
    A.need([row["name"] for row in functions] == [
        "rankn_i64_unary_command", "rankn_i64_unary_tensor", "rankn_i64_unary_fill",
        "rankn_i64_unary_value", "rankn_i64_unary_emit_response", "rankn_i64_binary_admit",
        "rankn_i64_bitwise_previous_command"], "exact seven original callee and dispatch functions")
    pin = I["original_unary_routes"]
    origin = A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))
    A.need(origin["schema"] == "heptatorch.i64-unary.exact-original-route-functions.v1"
           and origin["status"] == "COMPLETE_ORIGINAL_FUNCTION_BYTES_ONLY"
           and len(origin["functions"]) == 9, "complete nine-function original route extraction")
    for row in origin["functions"]:
        A.need(type(row["raw"]) is str
               and A.same(A.identity(row["raw"].encode()), row["function_identity"]),
               "entire embedded original function identity")
        name = Path(row["original_unit"]["path"]).stem
        if name in units:
            A.need(A.same(A.identity(units[name]), {key: row["original_unit"][key]
                                                  for key in ("blob_sha", "bytes", "sha256")})
                   and whole_function(units[name], row["name"]) == row["raw"].encode(),
                   "embedded extraction equals the complete physical original unit")
    return dict(schema="heptatorch.i64-unary-public.original-hia-readback.v1",
                status="PASS_COMPLETE_RETAINED_UNARY_SOURCE_BYTES_ONLY",
                complete_original_units=unit_facts, complete_functions=functions,
                original_nine_function_route_extraction=pin,
                existing_low_rank_neg_abs_retained=True,
                changed_HIA_functions=0, actual_HIA_execution=False,
                binary_qualification=False, full_PyTorch_qualification=False)


def derive_unary_client(A, custody, repository, I, before14):
    root = Path(repository).absolute()
    dp = I["delta"]
    plan = A.decode(custody.read(A.relative(root, dp["path"]), dp, 1 << 20))
    A.need(plan["schema"] == "heptatorch.i64-unary-public.complete-literal-delta.v1",
           "fixed complete unary delta schema")
    pp = I["parent_delta"]
    parent_delta = A.decode(custody.read(A.relative(root, pp["path"]), pp, 1 << 20))
    A.need(parent_delta["schema"] == "heptatorch.i64-rankn-arithmetic-client.literal-delta.v1"
           and A.same(parent_delta["after"], plan["before"])
           and A.same(plan["parent_delta"], pp), "exact latest rank-N arithmetic parent")
    A.need(type(before14) is dict and set(before14) == set(plan["before"]) == set(plan["after"])
           and len(before14) == 14, "exact complete before/after client14")
    for name, raw in before14.items():
        A.need(type(raw) is bytes and A.same(A.identity(raw), plan["before"][name]),
               "whole current parent client " + name)
    after14 = dict(before14)
    A.need(type(plan["files"]) is list and [row["path"] for row in plan["files"]] == [
        "heptatorch/_tensor.py", "heptatorch/_functional_ops.py", "heptatorch/__init__.py"],
        "exact ordered three changed client files")
    groups = 0
    for row in plan["files"]:
        name, current = row["path"], before14[row["path"]]
        A.need(A.same(row["before"], I["source_files"][name])
               and A.same(row["after"], I["candidate_files"][name]), "exact before/after carriers")
        for edit in row["literal_edits"]:
            A.need(type(edit) is dict and set(edit) == {"before", "after"}
                   and type(edit["before"]) is str and type(edit["after"]) is str,
                   "exact complete literal group")
            old, new = edit["before"].encode(), edit["after"].encode()
            A.need(old and new and current.count(old) == 1, "one complete original literal")
            current = current.replace(old, new, 1)
            groups += 1
        after14[name] = current
        carrier = custody.read(A.relative(root, row["after"]["path"]), row["after"], 1 << 20)
        A.need(carrier == current and A.same(A.identity(current), plan["after"][name]),
               "entire derived candidate equals whole carrier")
        for edit in reversed(row["literal_edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            A.need(current.count(new) == 1, "one complete inverse literal")
            current = current.replace(new, old, 1)
        A.need(current == before14[name], "entire original client source inverse")
    A.need(groups == 6 and A.same({name: A.identity(raw) for name, raw in after14.items()}, plan["after"]),
           "all six whole literal groups and complete final fourteen identities")
    modules = {}
    for role in ("parent_controls", "arithmetic_controls", "controls"):
        pin = I[role]
        path = A.relative(root, pin["path"])
        modules[role] = A.load_module(custody.read(path, pin, 1 << 20), path,
                                      "fixed_i64_unary_" + role)
    source = modules["controls"].verify(modules["parent_controls"], modules["arithmetic_controls"],
                                        before14, after14, plan)
    A.need(source["status"] == "PASS_COMPLETE_I64_UNARY_PUBLIC_SOURCE_ONLY"
           and source["original_eight_binary_SOURCE"]["all_controls"] == 396
           and source["current_arithmetic_SOURCE"]["controls"] == 101
           and source["original_unary_SOURCE"]["controls"] == 166
           and source["current_unary_SOURCE"]["controls"] == 361
           and source["exact_low_rank_unchanged_controls"] == 80
           and len(source["targeted_mutation_refusals"]) == 16
           and source["all16_target_mutations_rejected"] is True
           and source["actual_HIA_execution"] is False and source["actual_Torch"] is False,
           "all original/current actual SOURCE control populations and qualification scope")
    hia = read_original_hia(A, custody, root, I)
    custody.stable()
    return after14, A.decode(A.encode(source)), hia


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh complete SOURCE output")
    A.need(output != root and root not in output.parents and output not in root.parents,
           "SOURCE output and fixed repository roots cannot overlap")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-unary-public.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False, actual_Torch=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False)
    failure = None
    try:
        A.need(type(I["source_files"]) is dict and len(I["source_files"]) == 14,
               "fourteen complete fixed parent source carriers")
        before14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                    for name, pin in I["source_files"].items()}
        after14, source, hia = derive_unary_client(A, custody, root, I, before14)
        output_pins = {name: A.put(A.relative(output / "client14", name), raw)
                       for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14), "exact emitted client14 tree")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in output_pins.items()}
        A.need(reread == after14, "all fourteen complete output files reread")
        custody.stable()
        report.update(status="PASS_ACTUAL_I64_UNARY_PUBLIC_SOURCE_ONLY",
                      complete_controls=source, original_HIA_source=hia,
                      complete_client14=output_pins, all14_originals_and_candidates_compiled=True,
                      low_rank_legacy_unary_calls_and_metadata_reads_unchanged=True,
                      original_eight_binary_and_rankn_arithmetic_SOURCE_equal=True,
                      complete_input_custody=A.decode(A.encode(custody.files)),
                      new_or_modified_HIA_functions=0)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_I64_UNARY_PUBLIC_SOURCE",
                      error=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
    pin = A.put(output / "report.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
