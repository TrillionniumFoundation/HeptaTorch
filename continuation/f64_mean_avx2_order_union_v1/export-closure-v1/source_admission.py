#!/usr/bin/env python3
"""Exact CPython admission of the fixed AVX2 mean successor and all four complete parent routes."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IDENTITY = ("blob_sha", "bytes", "sha256")


def need(ok, message):
    if not ok:
        raise ValueError("union source admission: " + message)


def whole(raw):
    need(type(raw) is bytes, "whole input must be bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in IDENTITY}


def decode(raw):
    def unique(rows):
        out = {}
        for key, value in rows:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def checked_reader(root, external=None):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical source root")
    rows = {}
    def read(pin):
        rel = PurePosixPath(pin["path"])
        need(not rel.is_absolute() and ".." not in rel.parts and str(rel) == pin["path"],
             "normalized fixed source path")
        path = root / rel
        need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical source file")
        if external is not None:
            raw = external(pin)
        else:
            with path.open("rb") as stream:
                before = os.fstat(stream.fileno())
                need(stat.S_ISREG(before.st_mode), "regular complete source file")
                raw = stream.read()
                after = os.fstat(stream.fileno())
            need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
                 (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                 "source stayed stable during full read")
        need(whole(raw) == wanted(pin), "whole fixed byte/Git/SHA256 identity " + pin["path"])
        old = rows.setdefault(pin["path"], dict(pin))
        need(wanted(old) == wanted(pin), "one fixed identity per source path")
        return raw
    return read, rows


def edit_forward(raw, edits):
    for edit in edits:
        at, before, after = edit["offset"], edit["before"].encode(), edit["after"].encode()
        need(type(at) is int and at >= 0 and raw[at:at + len(before)] == before, "exact forward edit span")
        raw = raw[:at] + after + raw[at + len(before):]
    return raw


def edit_inverse(raw, edits):
    for edit in reversed(edits):
        at, before, after = edit["offset"], edit["before"].encode(), edit["after"].encode()
        need(type(at) is int and at >= 0 and raw[at:at + len(after)] == after, "exact inverse edit span")
        raw = raw[:at] + before + raw[at + len(after):]
    return raw


def check_change(row):
    before, after = row["before"]["source"].encode(), row["after"]["source"].encode()
    need(whole(before) == wanted(row["before"]) and whole(after) == wanted(row["after"]),
         "complete changed-function identities")
    edits = row.get("literal_edits", [row["literal_edit"]] if "literal_edit" in row else [])
    need(edits and edit_forward(before, edits) == after and edit_inverse(after, edits) == before,
         "whole function exact forward and inverse")
    return before, after


FIXED = json.loads("{\"parent_union_source_input\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/source-input.json\",\"blob_sha\":\"b633308523fa71ee0b394da79cfc2a36a05b5f21\",\"bytes\":4817,\"sha256\":\"1ddfb18cfd376a065d53c2fd1b8bca636e33ced42b43300c973191a09d411f24\"},\"parent_union_source_program\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/source_admission.py\",\"blob_sha\":\"0e11b1d33a351f4b68dd7940ccbd7f1366e8d226\",\"bytes\":25535,\"sha256\":\"383f744d99ee44a38a062503c3782fe9fc1532591f034c2cb6be6b58ef404a2d\"},\"parent_union_component\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/complete-component.json\",\"blob_sha\":\"e5207ffe766aa087ae8cd138072044e3f84db116\",\"bytes\":361985,\"sha256\":\"c26841136024b51d834d1e97a53269cfd2c255c9a4ff59248793472ddc62d0ff\"},\"parent_union_function_delta\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/complete-function-forward-inverse.json\",\"blob_sha\":\"9c1952a56cc22d0a280acd58da9c3c2b682be667\",\"bytes\":443179,\"sha256\":\"b618aa464ade3f359d6ce36480c73b44e80dee6726adcf79cbfdf6cca5f44aae\"},\"parent_union_complete_unit_inputs\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/complete-64-unit-inputs.json\",\"blob_sha\":\"4192ae54b414b6be4f55407f1f765605c7f03613\",\"bytes\":101288,\"sha256\":\"730538369bc8dbeeb1222c145a3ec3988ed7d8e5a5ee56905318c8bdc32aabf8\"},\"parent_union_construction\":{\"path\":\"continuation/typed_permute_f64_mean_ad_union_v1/construction.json\",\"blob_sha\":\"ef534450713d07c94f992529bfa833fa79584437\",\"bytes\":267518,\"sha256\":\"4cf006ef6f109af2704ce59dc3a947bfeebca41740043780a613759de043bde5\"},\"numerical_bundle\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/reduction-bundle.json\",\"blob_sha\":\"35f1745c1c24c2ff132d734d58de3dc59480690f\",\"bytes\":44478,\"sha256\":\"b61058db27b874018d6f0002c671b9e72d2e3c167fe2cd9b88c72e991ec15d4d\"},\"source_ancestor_report\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/decoded-report.json\",\"blob_sha\":\"17c28b5f97c18ef3b1b4373b897541fe810c9bab\",\"bytes\":34470,\"sha256\":\"0969091efc15f6ec2987cb7cf028688e4cd1fb50481b6b2b288d1174405b7c39\"},\"component\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json\",\"blob_sha\":\"0b16e21ffcbddcf08bb391baf3e460676bf3abdd\",\"bytes\":476708,\"sha256\":\"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844\"},\"function_delta\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-function-forward-inverse.json\",\"blob_sha\":\"f35b6150af45e4a46170cc474177964717836c15\",\"bytes\":953223,\"sha256\":\"20afb139f80c70ae79afbb6c11f2c7f9fc7ef5489cd81b3efa1f9af53cf4d040\"},\"complete_unit_inputs\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"638f87aedf5d2df45785e81ba50bb8ac40079c8b\",\"bytes\":126272,\"sha256\":\"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583\"},\"construction\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json\",\"blob_sha\":\"089d9b1a8dab05379b73262a33ea444ebd80582a\",\"bytes\":338149,\"sha256\":\"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277\"},\"typed_calls\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed_calls.py\",\"blob_sha\":\"73ecc1fbd1e38512084668c93a6cd7876a83dd65\",\"bytes\":3731,\"sha256\":\"133ae54dbbbd3661a6753332ca3a2df334301c5a76b97b89c742dce1d9dc82c2\"},\"portable_source_controls\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/portable_source_controls.py\",\"blob_sha\":\"7a22378852b351a56fcf9587a21de6dceba9ff3d\",\"bytes\":19659,\"sha256\":\"c0658164991f39f5e6d52dbfc859e1e534b85411645ccf94546a61702028529e\"},\"export_closure_derivation\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/export-closure-derivation.json\",\"blob_sha\":\"8379495fe66e156591045adca6c22593c0557e21\",\"bytes\":105904,\"sha256\":\"e22b095b7f3dc0786a23755e0ea0fc3b77db4323812b11ddf3f0ce7202a064d0\"},\"export_closure_parent_source_input\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source-input.json\",\"blob_sha\":\"0d40370696778600a8792d6c1c7d19d5185fca64\",\"bytes\":7221,\"sha256\":\"6b5682e7a4415b565254b49b795786128c0f90cc47480743617f7421cad38649\"},\"export_closure_parent_source_program\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source_admission.py\",\"blob_sha\":\"bde813795aadb9d9850de5debce3cba097ee7d11\",\"bytes\":43875,\"sha256\":\"04e04bb04974861a51e5558aae48b51a6eca478b077614de121b509d8fe16ead\"}}")
FIXED_HELPERS = json.loads("{\"f64mean_avx2_layout_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_layout_v1.hepta\",\"blob_sha\":\"2b405208c4c8f221d8236221876942c7ee845b3d\",\"bytes\":7884,\"sha256\":\"6eb14f81a563a3606672496d3f5c33f22624adf4bfc7294e1369729b43b2bbee\"},\"f64mean_avx2_load_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_load_v1.hepta\",\"blob_sha\":\"43417c54004b0130e570aaef1bec9056166d8d9a\",\"bytes\":4812,\"sha256\":\"b225d68e499c8441a560613e8636781ac3b6a8d3ab665808e36d028603c84411\"},\"f64mean_avx2_partial_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_partial_v1.hepta\",\"blob_sha\":\"2a57e90dd67fd4f581dc835c958fad6e870ec257\",\"bytes\":4173,\"sha256\":\"1748c30f8d35053b411173253e05cc1577b246fdbe0da78f88cbf8c7dc454716\"},\"f64mean_avx2_scalar_row_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_scalar_row_v1.hepta\",\"blob_sha\":\"15ab70a811c60fe0eafded7751165a7a8c0bc6a7\",\"bytes\":2212,\"sha256\":\"5d4e5b0f4af1eb409dfa13c0a17e06236f2aa9f1ed3afe72bec991db4a725acf\"},\"f64mean_avx2_vector_lane_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_vector_lane_v1.hepta\",\"blob_sha\":\"df55746414b6681438b60bddb444bea844bcbfaf\",\"bytes\":2422,\"sha256\":\"7a0152a049802482f032801d74ccb4ebead802f048b0fa2f82640d756b40d83d\"},\"f64mean_avx2_vector_row_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_vector_row_v1.hepta\",\"blob_sha\":\"3eec9596ddd01236e7da57f5f5c8945b7ffdc4e6\",\"bytes\":1912,\"sha256\":\"cf5ddd868529ee9622185fd6d357f34e9fd23358b276c56d3910c7dd1dc8363f\"},\"f64mean_avx2_sum_v1\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/functions/f64mean_avx2_sum_v1.hepta\",\"blob_sha\":\"c78256c30709b6cb31da5d6cd37017a5a561c0b9\",\"bytes\":9780,\"sha256\":\"dc571a61b5f7d1e3489e20878e292157718370fd7725fdedcbe89eb02ff0cfa2\"}}")
EXPECTED_MAIN = json.loads("{\"core_functions\":4019,\"native_definitions\":4047,\"global_exports\":4030,\"signatures\":9771,\"external_declarations\":5724,\"all_calls\":45456,\"external_calls\":31867,\"objects\":64}")
EXPECTED_PROBE = json.loads("{\"all_calls\":45464,\"external_calls\":31874,\"native_definitions\":4048,\"owner_probe\":{\"blob_sha\":\"d644a804b8fbf269936b80ca5a434d4832ca6135\",\"bytes\":28887,\"sha256\":\"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d\"}}")


def validate_numerical_bundle(I, N, read):
    need(I["numerical_bundle"] == FIXED["numerical_bundle"] and
         N["schema"] == "heptatorch.f64-mean.fixed-avx2-reduction-function-bundle.v1" and
         N["status"] == "SOURCE_CANDIDATE_PENDING_FULL64_AND_ACTUAL_NATIVE",
         "one complete fixed-source numerical repair bundle")
    expected = ["f64mean_avx2_layout_v1", "f64mean_avx2_load_v1", "f64mean_avx2_partial_v1",
                "f64mean_avx2_scalar_row_v1", "f64mean_avx2_vector_lane_v1",
                "f64mean_avx2_vector_row_v1", "f64mean_avx2_sum_v1"]
    need(N["helper_order"] == expected and set(N["helpers"]) == set(expected), "seven exact helpers")
    helpers = {name: read(N["helpers"][name]) for name in expected}
    for key in ("generator", "original_failure_projection", "original_function_provider_unit58",
                "proposed_new_provider_unit57"):
        read(N[key])
    reference = N["fixed_reference"]
    need(reference["repository"] == "pytorch/pytorch" and
         reference["source_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
         reference["CPU_CAPABILITY"] == "AVX2" and
         len(reference["sources"]) == len({r["path"] for r in reference["sources"]}) == 11,
         "complete fixed wheel CPU AVX2 source basis")
    for row in reference["sources"]:
        raw = read(row["whole_copy"])
        need(row["repository"] == reference["repository"] and row["commit"] == reference["source_commit"] and
             whole(raw) == wanted(row["upstream_identity"]), "entire immutable upstream file")
    replacements = {}
    for row in N["replacements"]:
        before, after = read(row["before"]), read(row["after"])
        need(before == row["before_source"].encode() and after == row["after_source"].encode() and
             before.splitlines()[0] == after.splitlines()[0], "complete reducer endpoints and unchanged ABI")
        edits = [dict(offset=e["offset_bytes"], before=e["before"], after=e["after"]) for e in row["edits"]]
        need(len(edits) == 2 and edit_forward(before, edits) == after and edit_inverse(after, edits) == before,
             "both exact reducer literal inverses")
        name = before.split(b"(", 1)[0].split()[1].decode()
        need(name not in replacements, "distinct numerical reducer roles")
        replacements[name] = dict(before=before, after=after, edits=edits)
    need(set(replacements) == {"f64mean_noad_reduce_v1", "f64mean_ad_reduce_v1"},
         "tracked and untracked mean share the repair")
    return helpers, replacements


def check_source_ancestors(I, read):
    need(I["source_ancestor_reports"] == [FIXED["source_ancestor_report"]],
         "exact retained original source-only report")
    report = decode(read(I["source_ancestor_reports"][0]))
    need(report["status"] == "PASS_ACTUAL_COMPLETE_UNION_PIPELINE_SOURCE_ONLY" and
         report["actual_CPython"] is True and report["HIA_compiler_executed"] is False and
         report["native_executed"] is False and report["Torch_executed"] is False and
         report["numerical_tensor_math_performed"] is False and report["full_PyTorch_qualification"] is False and
         report["passed"] == len(report["checks"]) == 8 and
         len(report["compiled"]) == 7 and len(report["imported"]) == 6 and
         all(row["status"] == "PASS" for row in report["checks"]),
         "ancestor evidence retains its actual compile/import-only scope")
    return dict(report=I["source_ancestor_reports"][0], role="ancestor_source_only",
                transferred_to_current_source_or_native_qualification=False)


def validate_components(I, T, M, P, C, D, parent_I, parent_D, old, helpers, numerical):
    old.validate_components(parent_I, T, M, P, parent_D)
    need(C["typed_parent_component"] == I["typed_component"] and
         C["mean_parent_component"] == I["mean_component"] and
         C["parent_union_component"] == I["parent_union_component"] and
         C["parent_union_construction"] == I["parent_union_construction"] and
         C["base_source"] == I["base_source"] and C["base_SOURCE_snapshot"] == I["base_SOURCE_snapshot"],
         "exact original typed/mean/union/base source ancestry")
    need(D["component"] == I["component"] and set(D["routes"]) ==
         {"base", "typed_parent", "mean_parent", "parent_union"}, "four complete successor routes")
    def unique(rows, label):
        result = {row["name"]: row for row in rows}
        need(len(result) == len(rows), "distinct " + label)
        return result
    previous = unique(P["changed_functions"], "parent original replacements")
    changes = unique(C["changed_functions"], "current original replacements")
    need(set(changes) == set(previous) and len(changes) == 13 and
         not C["moves"] and not P["moves"], "all thirteen original replacements, no provider moves")
    for name, row in changes.items():
        before, after = check_change(row)
        ancestor = previous[name]
        need(row["unit"] == ancestor["unit"] and
             before == ancestor["before"]["source"].encode() and
             after == ancestor["after"]["source"].encode(),
             "each original replacement retained byte-for-byte")
    original_additions = unique(P["added_functions"], "original seven additions")
    additions = unique(C["added_functions"], "current cumulative additions")
    changed_math = unique(C["numerical_changes"], "two repaired forward functions")
    new_helpers = unique(C["new_helpers"], "seven newly authored helpers")
    need(len(original_additions) == 7 and len(additions) == 14 and
         set(additions) == set(original_additions) | set(helpers) and
         set(changed_math) == set(numerical) and set(new_helpers) == set(helpers),
         "exact seven retained helpers plus seven new helpers and two repaired bodies")
    for name, row in additions.items():
        raw = row["raw"].encode()
        need(whole(raw) == wanted(row), "entire cumulative added-function identity")
        if name in numerical:
            before, after = check_change(changed_math[name])
            need(row["unit"] == changed_math[name]["unit"] == original_additions[name]["unit"] ==
                 "main_callforward_3908_v1_58" and before == numerical[name]["before"] ==
                 original_additions[name]["raw"].encode() and after == numerical[name]["after"] == raw,
                 "both repaired wrappers use exact authored endpoints")
            actual_edits = [{k: e[k] for k in ("offset", "before", "after")}
                            for e in changed_math[name]["literal_edits"]]
            need(actual_edits == numerical[name]["edits"], "the two exact authored loop edits")
        elif name in original_additions:
            need(row["unit"] == original_additions[name]["unit"] and
                 raw == original_additions[name]["raw"].encode(), "every other old helper unchanged")
        else:
            new = new_helpers[name]
            need(row["unit"] == new["unit"] == "main_callforward_3908_v1_57" and
                 raw == helpers[name] == new["raw"].encode() and whole(raw) == wanted(new) and
                 row["exported"] is new["exported"] is True and
                 new["source"] == FIXED_HELPERS[name],
                 "exact helper body/provider/export/whole authored source")
    need([r["name"] for r in C["added_functions"]] ==
         [r["name"] for r in P["added_functions"]] + list(FIXED_HELPERS),
         "unchanged original append order followed by exact new helper order")
    expected_changes = {
        "base": C["changed_functions"],
        "typed_parent": parent_D["typed_parent_route"]["changed_functions"],
        "mean_parent": parent_D["mean_parent_route"]["changed_functions"] + C["numerical_changes"],
        "parent_union": C["numerical_changes"],
    }
    expected_additions = {
        "base": C["added_functions"], "typed_parent": C["added_functions"],
        "mean_parent": [additions[name] for name in FIXED_HELPERS],
        "parent_union": [additions[name] for name in FIXED_HELPERS],
    }
    for role, required_changes in expected_changes.items():
        route = D["routes"][role]
        actual = unique(route["changes"], role + " changes")
        expected = unique(required_changes, role + " expected changes")
        need(set(actual) == set(expected), "every exact parent-route change")
        for name, row in actual.items():
            before, after = check_change(row)
            reference = expected[name]
            need(row["unit"] == reference["unit"] and
                 before == reference["before"]["source"].encode() and
                 after == reference["after"]["source"].encode(), "exact complete route endpoints")
        actual_additions = unique(route["additions"], role + " additions")
        required = unique(expected_additions[role], role + " expected additions")
        need(set(actual_additions) == set(required), "exact complete route additions")
        for name, row in actual_additions.items():
            reference = required[name]
            need(row["unit"] == reference["unit"] and row["raw"] == reference["raw"] and
                 wanted(row) == wanted(reference), "entire exact parent-route added body")
    return changes


def validate_population(I, S, U, parent_units):
    rows = U["complete_units"]
    ancestors = parent_units["complete_units"]
    need(U["component"] == I["component"] and parent_units["component"] == I["parent_union_component"] and
         len(rows) == len(ancestors) == 64 and len({r["name"] for r in rows}) == 64 and
         [r["name"] for r in rows] == [r["name"] for r in ancestors] ==
         [p["name"] for p in S["complete_units"]], "one ordered complete five-population 64-unit roster")
    for row, ancestor, baseline in zip(rows, ancestors, S["complete_units"]):
        need(wanted(row["base"]) == wanted(baseline), "every exact original unit")
        for role in ("base", "typed_parent", "mean_parent"):
            need(wanted(row[role]) == wanted(ancestor[role]), "every complete original parent unit")
        need(wanted(row["parent_union"]) == wanted(ancestor["candidate"]), "every exact prior union unit")
        for flag, role in (("changed_from_union", "parent_union"),
                           ("changed_from_typed", "typed_parent"), ("changed_from_mean", "mean_parent")):
            changed = wanted(row["candidate"]) != wanted(row[role])
            need(type(row[flag]) is bool and row[flag] is changed, "truthful whole-unit delta flags")
    need({r["name"] for r in rows if r["changed_from_union"]} ==
         {"main_callforward_3908_v1_57", "main_callforward_3908_v1_58"},
         "only the helper provider and both forward wrappers change from prior union")
    return rows


def verify_union(root, input_pin, external_bind=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and
         sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 source admission")
    root = Path(root).absolute()
    read, inputs = checked_reader(root, external_bind)
    I = decode(read(input_pin))
    need(I["schema"] == "heptatorch.f64-mean-avx2-order-union.export-closure-source-admission-input.v1",
         "closed union source input schema")
    need(root / I["program"]["path"] == Path(__file__).resolve(), "exact executing source admission role")
    read(I["program"])
    for key, pin in FIXED.items():
        if key != "source_ancestor_report":
            need(I[key] == pin, "exact fixed input role " + key)
    ancestor_report = check_source_ancestors(I, read)
    def module(pin, name):
        raw = read(pin)
        mod = types.ModuleType(name)
        mod.__file__ = str(root / pin["path"])
        exec(compile(raw, mod.__file__, "exec", dont_inherit=True, optimize=0), mod.__dict__)
        return mod
    S, T, M, P, C, D, U, E, TP, MP, UP, PU, PD, PI, N = [decode(read(I[key])) for key in (
        "base_source", "typed_component", "mean_component", "parent_union_component",
        "component", "function_delta", "complete_unit_inputs", "construction",
        "typed_construction", "mean_construction", "parent_union_construction",
        "parent_union_complete_unit_inputs", "parent_union_function_delta",
        "parent_union_source_input", "numerical_bundle")]
    need(PI["program"] == I["parent_union_source_program"] and
         PI["component"] == I["parent_union_component"] and
         PI["function_delta"] == I["parent_union_function_delta"] and
         PI["complete_unit_inputs"] == I["parent_union_complete_unit_inputs"] and
         PI["construction"] == I["parent_union_construction"], "complete original union input ancestry")
    for key in ("base_SOURCE_snapshot", "base_source", "typed_component", "mean_component",
                "typed_construction", "mean_construction", "supervisor", "original_supervisor_input",
                "supervisor_actual13_report", "parent_suites"):
        need(I[key] == PI[key], "unchanged original source/suite/supervisor role " + key)
    read(PI["typed_calls"])
    old = module(I["parent_union_source_program"], "retained_original_union_source_admission")
    helpers, numerical = validate_numerical_bundle(I, N, read)
    authored = decode(read(C["authored_fix"]))
    need(authored["authored_bundle"] == I["numerical_bundle"], "normalized plan binds complete authored fix")
    replacements = validate_components(I, T, M, P, C, D, PI, PD, old, helpers, numerical)
    rows = validate_population(I, S, U, PU)
    need(E["component"] == I["component"] and E["complete_unit_inputs"] == I["complete_unit_inputs"] and
         E["parent_union_component"] == I["parent_union_component"] and
         E["parent_union_construction"] == I["parent_union_construction"] and
         E["parent_union_source_admission"] == I["parent_union_source_input"] and
         E["complete_function_forward_inverse"] == I["function_delta"] and
         D["parent_union_component"] == I["parent_union_component"] and
         D["parent_union_function_routes"] == I["parent_union_function_delta"] and
         U["parent_union_inputs"] == I["parent_union_complete_unit_inputs"] and
         C["authored_fix"] == D["authored_fix"] == E["authored_fix"],
         "complete independently generated successor construction and all four source routes")
    B = module(S["original_builder"], "union_original_source_builder")
    PM = decode(read(S["complete_plan_manifest"]))
    plan_raw = b"".join(read(p) for p in PM["complete_ordered_parts"])
    need(whole(plan_raw) == wanted(S["complete_plan_identity"]), "whole original aggregate-order plan")
    order = decode(plan_raw)["whole_current_aggregate_definition_order"]
    need(len(order) == len(set(order)) == 4005, "exact original aggregate definition order")
    parsed_cache, raw_cache = {}, {}
    def record(pin):
        raw = read(pin)
        sha = pin["blob_sha"]
        if sha not in parsed_cache:
            raw_cache[sha], parsed_cache[sha] = raw, B.parse_source(raw, unit=True)
        return dict(pin=pin, raw=raw_cache[sha], parsed=parsed_cache[sha])
    populations = {kind: [record(row[kind]) for row in rows]
                   for kind in ("base", "typed_parent", "mean_parent", "parent_union", "candidate")}
    core = {}
    for kind, records in populations.items():
        current = {}
        for row, record_row in zip(rows, records):
            if row["name"] not in B.SUPPORT:
                for name, body in record_row["parsed"]["definitions"].items():
                    need(name not in current, "one complete core function")
                    current[name] = body
        core[kind] = current
    need(len(core["base"]) == len(core["typed_parent"]) == 4005 and
         len(core["mean_parent"]) == len(core["parent_union"]) == 4012 and
         len(core["candidate"]) == EXPECTED_MAIN["core_functions"] == 4019,
         "exact five complete core populations")
    for row, previous, current in zip(rows, populations["parent_union"], populations["candidate"]):
        expected_exports = set(previous["parsed"]["exports"])
        if row["name"] == "main_callforward_3908_v1_57":
            expected_exports.update(FIXED_HELPERS)
        need(set(current["parsed"]["exports"]) == expected_exports,
             "all original exports retained and all seven added core helpers exported")
        if row["name"] not in B.SUPPORT:
            need(set(current["parsed"]["exports"]) == current["parsed"]["definitions"].keys(),
                 "every complete core definition is exported")
    for row in rows:
        name = row["name"]
        tp = next(p for p in TP["complete_unit_inverses"] if p["name"] == name)
        mp = next(p for p in MP["complete_unit_inverses"] if p["name"] == name)
        need(wanted(tp["after"]) == wanted(row["typed_parent"]) and
             wanted(mp["after"]) == wanted(row["mean_parent"]), "both exact parent unit constructions")
    for name, body in core["base"].items():
        if name in replacements:
            need(body == replacements[name]["before"]["source"].encode() and
                 core["candidate"][name] == replacements[name]["after"]["source"].encode(),
                 "whole reviewed original and combined replacement")
        else:
            need(core["candidate"][name] == body, "every untouched original function")
    additions = C["added_functions"]
    for row in additions:
        need(row["name"] not in core["base"] and core["candidate"][row["name"]] == row["raw"].encode() and
             whole(row["raw"].encode()) == wanted(row), "whole preserved added helper")
    need(set(core["candidate"]) == set(core["base"]) | {r["name"] for r in additions},
         "complete candidate function set")
    header = S["complete_aggregate_reconstruction_descriptor"]["fixed_header"].encode("ascii")
    extra = [r["name"] for r in additions]
    old_extra = [r["name"] for r in P["added_functions"]]
    orders = dict(base=order, typed_parent=order, mean_parent=order + old_extra,
                  parent_union=order + old_extra, candidate=order + extra)
    aggregates = {kind: header + b"".join(core[kind][n] for n in orders[kind]) for kind in core}
    for kind, expected in (("base", S["complete_source_identity"]),
                           ("typed_parent", TP["candidate_source"]),
                           ("mean_parent", MP["candidate_source"]),
                           ("parent_union", UP["candidate_source"]),
                           ("candidate", E["candidate_source"])):
        need(whole(aggregates[kind]) == wanted(expected), "whole exact " + kind + " aggregate")
    inverse_rows = []
    for kind in ("base", "typed_parent", "mean_parent", "parent_union"):
        changes, added = D["routes"][kind]["changes"], D["routes"][kind]["additions"]
        restored = dict(core["candidate"])
        for change in changes:
            need(core[kind][change["name"]] == change["before"]["source"].encode() and
                 restored[change["name"]] == change["after"]["source"].encode(),
                 "complete parent route original/successor")
            restored[change["name"]] = change["before"]["source"].encode()
        for added_row in added:
            del restored[added_row["name"]]
        need(set(restored) == set(core[kind]) and header + b"".join(restored[n] for n in orders[kind]) ==
             aggregates[kind], "whole aggregate inverse to " + kind)
        for row, before, after in zip(rows, populations[kind], populations["candidate"]):
            name, old, new = row["name"], before["parsed"]["definitions"], after["parsed"]["definitions"]
            forward, inverse = dict(old), dict(new)
            for change in changes:
                if change["unit"] == name:
                    need(forward[change["name"]] == change["before"]["source"].encode() and
                         inverse[change["name"]] == change["after"]["source"].encode(),
                         "whole per-unit changed function route")
                    forward[change["name"]] = change["after"]["source"].encode()
                    inverse[change["name"]] = change["before"]["source"].encode()
            for added_row in added:
                if added_row["unit"] == name:
                    need(added_row["name"] not in forward, "new helper absent from exact parent")
                    forward[added_row["name"]] = added_row["raw"].encode()
                    del inverse[added_row["name"]]
            need(set(forward) == set(new) and set(inverse) == set(old), "whole route definition sets")
            first_old, first_new = next(iter(old.values())), next(iter(new.values()))
            recovered = before["raw"][:before["raw"].index(first_old)] + b"".join(inverse[n] for n in old)
            advanced = after["raw"][:after["raw"].index(first_new)] + b"".join(forward[n] for n in new)
            need(recovered == before["raw"] and advanced == after["raw"],
                 "complete unit forward and inverse to " + kind + "/" + name)
            inverse_rows.append(dict(parent=kind, name=name, before=whole(recovered), after=whole(advanced)))
    actual = B.parse_source(aggregates["candidate"])
    structure = module(S["structure"], "union_original_structure")
    slots = module(S["SSA"], "union_original_ssa")
    typed = module(I["typed_calls"], "union_original_4019_typed_calls")
    original_typed = read(S["typed_calls"])
    current_typed = read(I["typed_calls"])
    old_tail = b'    need(len(done) == 4033, "all4005+18+10 complete scoped functions")\n'
    new_tail = b'    need(len(done) == 4047, "all4019+18+10 complete scoped functions")\n'
    need(original_typed.count(old_tail) == current_typed.count(new_tail) == 1 and
         original_typed.replace(old_tail, new_tail, 1) == current_typed and
         current_typed.replace(new_tail, old_tail, 1) == original_typed,
         "whole original typed-call checker with its sole population-line delta")
    modules = dict(aggregate=actual)
    for row, record_row in zip(rows, populations["candidate"]):
        if row["name"] in B.SUPPORT:
            modules[row["name"]] = record_row["parsed"]
    structure_count = 0
    for scope, parsed in modules.items():
        for name, body in parsed["definitions"].items():
            structure.check_function(name, body)
            h = B.HEADER.match(body)
            need(h is not None and h[1] == name.encode() and h[5].startswith(b"entry("),
                 "complete exact function header")
            prefix = b"block " + h[5][6:-1] + b"("
            entry = [line for line in body.splitlines() if line.startswith(prefix) and line.endswith(b")")]
            need(len(entry) == 1 and entry[0][len(prefix):-1] == h[2], "exact header and entry parameters")
            need(slots.highest_slot(body) <= 2047, "original per-function SSA slot bound")
            structure_count += 1
    calls = typed.scoped_calls(modules)
    need(structure_count == len(calls) == EXPECTED_MAIN["native_definitions"] and
         sum(r["calls"] for r in calls) == EXPECTED_MAIN["all_calls"],
         "all actual complete function structures and actual call/result ABIs")
    Q = module(S["probe_composer"], "union_original_probe_composer")
    adapter = types.SimpleNamespace(need=need, identity=lambda raw: {k: whole(raw)[k] for k in ("bytes", "sha256")})
    records = [dict(name=row["name"], path="units/" + row["name"] + ".hepta",
                    raw=r["raw"], parsed=r["parsed"]) for row, r in zip(rows, populations["candidate"])]
    packing = dict(functions=256, blocks=2560, instructions=8192)
    graph = Q.check_global(B, records, adapter, packing, 32768)
    need(graph["source_call_prediction"] == dict(all_calls=EXPECTED_MAIN["all_calls"],
         external_calls=EXPECTED_MAIN["external_calls"], strict_limit=32768, actual_ELF_rows_received=False) and
         len(graph["complete_provider_ABIs"]) == EXPECTED_MAIN["global_exports"],
         "complete successor provider ABIs, graph and unchanged strict call budget")
    need(records[-1]["name"] == "owners" and B.sha(records[-1]["raw"]) == B.SUPPORT["owners"],
         "whole original production Owner retained")
    joint, joint_parsed, joint_inverse = Q.compose_sources(B, records[-1]["raw"], read(S["probe"]), adapter)
    Q.check_inverse(joint, joint_inverse, adapter)
    need(whole(joint) == wanted(S["owners_probe_storage"]) == wanted(E["probe"]["owner_probe"]),
         "whole original separate qualification Owner")
    probe = Q.check_global(B, records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                            raw=joint, parsed=joint_parsed)], adapter, packing, 32768)
    need(probe["source_call_prediction"] == dict(all_calls=EXPECTED_PROBE["all_calls"],
         external_calls=EXPECTED_PROBE["external_calls"], strict_limit=32768, actual_ELF_rows_received=False) and
         E["probe"] == EXPECTED_PROBE, "complete unchanged-bound qualification graph")
    main = dict(core_functions=len(core["candidate"]), native_definitions=structure_count,
                global_exports=len(graph["complete_provider_ABIs"]),
                signatures=sum(len(r["parsed"]["signatures"]) for r in records),
                external_declarations=sum(len(r["parsed"]["imports"]) for r in records),
                all_calls=sum(r["calls"] for r in calls),
                external_calls=graph["source_call_prediction"]["external_calls"], objects=len(records))
    need(main == E["main"] == EXPECTED_MAIN, "all exact independently derived construction counts")
    portable_checker = module(I["portable_source_controls"], "actual_original_portable_export_controls")
    need(portable_checker.FIXED["construction"] == I["construction"] and
         portable_checker.FIXED["unit_inputs"] == I["complete_unit_inputs"] and
         portable_checker.FIXED["derivation"] == I["export_closure_derivation"],
         "one complete export-closure SOURCE component and unchanged original portable checker")
    previous_input = decode(read(I["export_closure_parent_source_input"]))
    read(I["export_closure_parent_source_program"])
    need(previous_input["program"] == I["export_closure_parent_source_program"] and
         previous_input["construction"] == portable_checker.FIXED["parent_construction"] and
         previous_input["complete_unit_inputs"] == portable_checker.FIXED["parent_unit_inputs"],
         "whole original4019 SOURCE route retained as the export-only parent")
    portable_report = portable_checker.verify(root, controls=False, external_bind=read)
    need(portable_report["status"] == "PASS_ACTUAL_ORIGINAL_PORTABLE_SOURCE_ONLY" and
         portable_report["aggregate"] == E["candidate_source"] and
         portable_report["complete_original_positive_check"]["complete_original_result"]["global_exports"] == 4030 and
         portable_report["complete_original_positive_check"]["complete_original_result"]["complete_core_bodies_matched"] == 4019 and
         portable_report["missing_export_rejection_control_count"] == 0,
         "actual complete original portable same-body/signature/acyclic checks before any compiler")
    outer = decode(read(I["original_supervisor_input"]))
    outer_report = decode(read(I["supervisor_actual13_report"]))
    read(I["supervisor"])
    read(outer["original_process"])
    need(outer["wrapper"] == I["supervisor"] and outer["limits"] ==
         dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60) and
         outer_report["input_identity"] == wanted(I["original_supervisor_input"]) and
         outer_report["complete_fixed_input"] == outer and outer_report["passed"] == 13 and
         len(outer_report["controls"]) == 13 and all(r["status"] == "PASS" for r in outer_report["controls"]) and
         outer_report["status"] == "PASS_ACTUAL_BOUNDED_PROCESS_SOURCE_CONTROLS_ONLY" and
         outer_report["actual_CPython"] is True and outer_report["actual_native"] is False and
         outer_report["actual_Torch"] is False, "the exact actual13-tested unchanged outer supervisor")
    suites = {}
    for key, pair, controls in (("mean", 71, 14), ("typed", 70, 15)):
        fixture = decode(read(I["parent_suites"][key]["fixture"]))
        plan = decode(read(fixture["plan"]))
        read(fixture["programs"]["driver"])
        read(fixture["programs"]["suite"])
        read(fixture["programs"]["native_adapter"])
        need(fixture["paired_cases"] == pair and fixture["native_only_controls"] == controls and
             fixture["per_child_timeout_seconds"] == 600, "whole unchanged parent suite counts")
        suites[key] = dict(fixture=I["parent_suites"][key]["fixture"], plan=fixture["plan"],
                           driver=fixture["programs"]["driver"], suite=fixture["programs"]["suite"],
                           native_adapter=fixture["programs"]["native_adapter"],
                           paired_cases=pair, native_only_controls=controls,
                           comparator_and_tolerances_unchanged=True)
    for pin in list(inputs.values()):
        read(pin)
    return dict(schema="heptatorch.f64-mean-avx2-order-union.export-closure-actual-parent-source-admission.v1",
                status="PASS_ACTUAL_CPYTHON_SOURCE_ONLY", actual_CPython=True,
                actual_compiler=False, actual_native=False, actual_Torch=False,
                candidate_component=I["component"], complete_function_delta=I["function_delta"],
                numerical_bundle=I["numerical_bundle"], retained_source_ancestor=ancestor_report,
                complete_original_portable_source_check=portable_report,
                export_closure_parent_source_input=I["export_closure_parent_source_input"],
                exact_new_helper_pins=FIXED_HELPERS, current_source_qualification_recomputed=True,
                candidate_source=whole(aggregates["candidate"]), main=main,
                probe=probe["source_call_prediction"], whole_parent_routes=inverse_rows,
                parent_aggregates={kind: whole(raw) for kind, raw in aggregates.items() if kind != "candidate"},
                original_Owner_unchanged=True, supervisor_actual13=I["supervisor_actual13_report"],
                original_suites=suites, complete_input_pins=list(inputs.values()),
                full_PyTorch_qualification=False, native_qualification_transferred=False)



def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    input_path = HERE / "source-input.json"
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "exact caller source input")
    pin = dict(path=input_path.relative_to(ROOT).as_posix(), **whole(raw))
    report = verify_union(ROOT, pin)
    I = decode(raw)
    read, unused = checked_reader(ROOT)
    S, T, M, P, C, D, U, PU, PD, PI, N = [decode(read(I[key])) for key in (
        "base_source", "typed_component", "mean_component", "parent_union_component",
        "component", "function_delta", "complete_unit_inputs", "parent_union_complete_unit_inputs",
        "parent_union_function_delta", "parent_union_source_input", "numerical_bundle")]
    old = types.ModuleType("source_control_original_union_admission")
    old.__file__ = str(ROOT / I["parent_union_source_program"]["path"])
    exec(compile(read(I["parent_union_source_program"]), old.__file__, "exec",
                 dont_inherit=True, optimize=0), old.__dict__)
    helpers, numerical = validate_numerical_bundle(I, N, read)
    def validate(candidate=C, delta=D):
        return validate_components(I, T, M, P, candidate, delta, PI, PD, old, helpers, numerical)
    controls = []
    def refuses(name, fn):
        try:
            fn()
        except ValueError as error:
            controls.append(dict(name=name, status="PASS", refused=str(error)))
        else:
            raise ValueError("control did not refuse: " + name)
    wrong = copy.deepcopy(C)
    wrong["mean_parent_component"] = I["typed_component"]
    refuses("union-cannot-claim-a-parent-component", lambda: validate(wrong))
    wrong = copy.deepcopy(C)
    wrong["changed_functions"].append(wrong["changed_functions"][0])
    refuses("duplicate-original-function-refused", lambda: validate(wrong))
    wrong = copy.deepcopy(C)
    wrong["added_functions"] = [r for r in wrong["added_functions"] if r["name"] != "f64permute_seed_v1"]
    refuses("missing-preserved-helper-refused", lambda: validate(wrong))
    wrong_delta = copy.deepcopy(D)
    wrong_delta["routes"]["typed_parent"], wrong_delta["routes"]["mean_parent"] = (
        wrong_delta["routes"]["mean_parent"], wrong_delta["routes"]["typed_parent"])
    refuses("swapped-parent-routes-refused", lambda: validate(delta=wrong_delta))
    wrong_delta = copy.deepcopy(D)
    changed = next(r for r in wrong_delta["routes"]["mean_parent"]["changes"]
                   if r["name"] == "sd_permute_tensor")
    changed["literal_edits"][0]["offset"] += 1
    refuses("shifted-overlap-edit-refused", lambda: validate(delta=wrong_delta))
    wrong = copy.deepcopy(C)
    changed = next(r for r in wrong["changed_functions"] if r["name"] == "sd_permute_tensor")
    changed["after"] = copy.deepcopy(next(r for r in M["changed_functions"]
                                         if r["name"] == "sd_permute_tensor")["after"])
    refuses("dropping-typed-successor-refused", lambda: validate(wrong))
    wrong_units = copy.deepcopy(U)
    wrong_units["complete_units"].pop()
    refuses("missing-whole-unit-refused", lambda: validate_population(I, S, wrong_units, PU))
    wrong_units = copy.deepcopy(U)
    next(r for r in wrong_units["complete_units"] if r["name"].endswith("_55"))["changed_from_mean"] = False
    refuses("hidden-command-unit-change-refused", lambda: validate_population(I, S, wrong_units, PU))
    wrong = copy.deepcopy(C)
    wrong["new_helpers"].pop()
    refuses("missing-new-reduction-helper-refused", lambda: validate(wrong))
    wrong_units = copy.deepcopy(U)
    next(r for r in wrong_units["complete_units"] if r["name"].endswith("_57"))["changed_from_union"] = False
    refuses("hidden-new-helper-provider-refused", lambda: validate_population(I, S, wrong_units, PU))
    wrong_delta = copy.deepcopy(D)
    wrong_delta["routes"]["parent_union"]["changes"][0]["literal_edits"][0]["offset"] += 1
    refuses("shifted-numerical-edit-refused", lambda: validate(delta=wrong_delta))
    wrong = copy.deepcopy(C)
    tracked = next(r for r in wrong["numerical_changes"] if r["name"] == "f64mean_ad_reduce_v1")
    untracked = next(r for r in wrong["numerical_changes"] if r["name"] == "f64mean_noad_reduce_v1")
    tracked["after"] = copy.deepcopy(untracked["after"])
    refuses("tracked-reducer-endpoint-substitution-refused", lambda: validate(wrong))
    wrong = copy.deepcopy(C)
    next(r for r in wrong["new_helpers"] if r["name"] == "f64mean_avx2_layout_v1")["exported"] = False
    refuses("required-core-helper-export-refused", lambda: validate(wrong))
    need(len(controls) == 13, "twelve retained semantic controls and one versioned core-export control")
    portable = types.ModuleType("source_control_complete_original_portable")
    portable.__file__ = str(ROOT / I["portable_source_controls"]["path"])
    exec(compile(read(I["portable_source_controls"]), portable.__file__, "exec",
                 dont_inherit=True, optimize=0), portable.__dict__)
    portable_report = portable.verify(ROOT, controls=True, external_bind=read)
    scoped = {"complete_missing_export_controls", "missing_export_rejection_control_count"}
    need({k: v for k, v in portable_report.items() if k not in scoped} ==
         {k: v for k, v in report["complete_original_portable_source_check"].items() if k not in scoped},
         "whole repeated positive original-portable result is unchanged during six real refusals")
    need(portable_report["missing_export_rejection_control_count"] ==
         len(portable_report["complete_missing_export_controls"]) == 6,
         "all six independent missing exports rejected by the original checker")
    report["complete_original_portable_source_check"] = portable_report
    for row in portable_report["complete_missing_export_controls"]:
        controls.append(dict(name=row["name"], status=row["status"],
                             refused=row["complete_original_checker"]["complete_error"]))
    report["source_rejection_controls"] = controls
    report["source_rejection_control_count"] = len(controls)
    report["retained_semantic_controls"] = 12
    report["versioned_core_export_semantic_controls"] = 1
    report["actual_original_portable_export_rejection_controls"] = 6
    report["export_policy_control_migration"] = dict(
        parent="private-helper-export-refused", current="required-core-helper-export-refused",
        original_portable_guard_preserved=True, old_control_claimed_passed=False)
    need(len(controls) == 19, "all13 semantic and6 actual original-portable export rejection controls")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "fresh source report output")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"], checked_functions=report["main"]["native_definitions"],
                          checked_calls=report["main"]["all_calls"], rejection_controls=len(controls),
                          actual_native=False, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
