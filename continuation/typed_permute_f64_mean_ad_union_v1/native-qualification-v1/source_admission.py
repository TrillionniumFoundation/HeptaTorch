#!/usr/bin/env python3
"""Exact CPython admission of the combined HIA source and both immutable parent routes."""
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


def validate_components(I, typed, mean, combined, delta):
    need(combined["typed_parent_component"] == I["typed_component"] and
         combined["mean_parent_component"] == I["mean_component"] and
         combined["base_source"] == I["base_source"] and
         combined["base_SOURCE_snapshot"] == I["base_SOURCE_snapshot"],
         "candidate is explicitly the union and binds both exact parents")
    need(delta["component"] == I["component"] and
         delta["typed_parent_route"]["component"] == I["typed_component"] and
         delta["mean_parent_route"]["component"] == I["mean_component"],
         "complete independent typed and mean parent routes")
    tc = {r["name"]: r for r in typed["changed_functions"]}
    mc = {r["name"]: r for r in mean["changed_functions"]}
    cc = {r["name"]: r for r in combined["changed_functions"]}
    need(len(tc) == len(typed["changed_functions"]) == 3 and
         len(mc) == len(mean["changed_functions"]) == 11 and
         len(cc) == len(combined["changed_functions"]) == 13 and
         set(cc) == set(tc) | set(mc) and set(tc) & set(mc) == {"sd_permute_tensor"},
         "exact two parent and union replacement populations")
    need(not typed["moves"] and not mean["moves"] and not combined["moves"] and
         not typed["added_functions"] and combined["added_functions"] == mean["added_functions"] and
         len(combined["added_functions"]) == 7, "all seven exact helpers preserved, no provider moves")
    for row in list(tc.values()) + list(mc.values()) + list(cc.values()):
        check_change(row)
    for name, row in cc.items():
        parent = mc.get(name, tc.get(name))
        need(row["unit"] == parent["unit"] and row["before"]["source"] == parent["before"]["source"],
             "exact baseline predecessor per cumulative function")
        if name != "sd_permute_tensor":
            need(row["after"]["source"] == parent["after"]["source"], "whole nonoverlapping successor retained")
    overlap = "sd_permute_tensor"
    need(tc[overlap]["before"]["source"] == mc[overlap]["before"]["source"] ==
         delta["original_function"]["source"], "one identical complete overlapping original")
    need(delta["typed_parent_function"]["source"] == tc[overlap]["after"]["source"] and
         delta["mean_parent_function"]["source"] == mc[overlap]["after"]["source"] and
         delta["union_function"]["source"] == cc[overlap]["after"]["source"],
         "all four overlapping whole functions")
    for route, parent, required, added in (
            ("typed_parent_route", tc, set(mc), mean["added_functions"]),
            ("mean_parent_route", mc, set(tc), [])):
        rows = delta[route]["changed_functions"]
        need(len(rows) == len(required) and {r["name"] for r in rows} == required and
             delta[route]["added_functions"] == added, "exact complete parent-route population")
        for row in rows:
            check_change(row)
            name = row["name"]
            original = parent[name]["after"] if name in parent else cc[name]["before"]
            need(row["before"]["source"] == original["source"] and
                 row["after"]["source"] == cc[name]["after"]["source"] and
                 row["unit"] == cc[name]["unit"], "exact parent/successor function route")
    return cc


def validate_population(I, S, U):
    rows = U["complete_units"]
    need(U["component"] == I["component"] and len(rows) == 64 and
         [r["name"] for r in rows] == [p["name"] for p in S["complete_units"]] and
         len({r["name"] for r in rows}) == 64, "one ordered complete 64-unit population")
    for row, baseline in zip(rows, S["complete_units"]):
        need(wanted(row["base"]) == wanted(baseline), "every original unit identity")
    need({r["name"] for r in rows if r["changed_from_mean"]} ==
         {"main_callforward_3908_v1_49", "main_callforward_3908_v1_54", "main_callforward_3908_v1_55"},
         "exact three current mean-parent successor units")
    return rows


def verify_union(root, input_pin, external_bind=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and
         sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 source admission")
    root = Path(root).absolute()
    read, inputs = checked_reader(root, external_bind)
    I = decode(read(input_pin))
    need(I["schema"] == "heptatorch.typed-permute-f64-mean-ad.source-admission-input.v1",
         "closed union source input schema")
    need(root / I["program"]["path"] == Path(__file__).resolve(), "exact executing source admission role")
    read(I["program"])
    def module(pin, name):
        raw = read(pin)
        mod = types.ModuleType(name)
        mod.__file__ = str(root / pin["path"])
        exec(compile(raw, mod.__file__, "exec", dont_inherit=True, optimize=0), mod.__dict__)
        return mod
    S, T, M, C, D, U, E, TP, MP = [decode(read(I[key])) for key in (
        "base_source", "typed_component", "mean_component", "component", "function_delta",
        "complete_unit_inputs", "construction", "typed_construction", "mean_construction")]
    replacements = validate_components(I, T, M, C, D)
    rows = validate_population(I, S, U)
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
                   for kind in ("base", "typed_parent", "mean_parent", "candidate")}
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
         len(core["mean_parent"]) == len(core["candidate"]) == 4012, "exact four core populations")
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
    orders = dict(base=order, typed_parent=order, mean_parent=order + extra, candidate=order + extra)
    aggregates = {kind: header + b"".join(core[kind][n] for n in orders[kind]) for kind in core}
    for kind, expected in (("base", S["complete_source_identity"]),
                           ("typed_parent", TP["candidate_source"]),
                           ("mean_parent", MP["candidate_source"]),
                           ("candidate", E["candidate_source"])):
        need(whole(aggregates[kind]) == wanted(expected), "whole exact " + kind + " aggregate")
    inverse_rows = []
    for kind, changes, added in (
            ("base", C["changed_functions"], additions),
            ("typed_parent", D["typed_parent_route"]["changed_functions"], additions),
            ("mean_parent", D["mean_parent_route"]["changed_functions"], [])):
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
    typed = module(I["typed_calls"], "union_original_4012_typed_calls")
    original_typed = read(S["typed_calls"])
    current_typed = read(I["typed_calls"])
    old_tail = b'    need(len(done) == 4033, "all4005+18+10 complete scoped functions")\n'
    new_tail = b'    need(len(done) == 4040, "all4012+18+10 complete scoped functions")\n'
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
    need(structure_count == len(calls) == 4040 and sum(r["calls"] for r in calls) == 45408,
         "all actual complete function structures and actual call/result ABIs")
    Q = module(S["probe_composer"], "union_original_probe_composer")
    adapter = types.SimpleNamespace(need=need, identity=lambda raw: {k: whole(raw)[k] for k in ("bytes", "sha256")})
    records = [dict(name=row["name"], path="units/" + row["name"] + ".hepta",
                    raw=r["raw"], parsed=r["parsed"]) for row, r in zip(rows, populations["candidate"])]
    packing = dict(functions=256, blocks=2560, instructions=8192)
    graph = Q.check_global(B, records, adapter, packing, 32768)
    need(graph["source_call_prediction"] == dict(all_calls=45408, external_calls=31837,
         strict_limit=32768, actual_ELF_rows_received=False) and len(graph["complete_provider_ABIs"]) == 4023,
         "complete union provider ABIs, graph and strict call budget")
    need(records[-1]["name"] == "owners" and B.sha(records[-1]["raw"]) == B.SUPPORT["owners"],
         "whole original production Owner retained")
    joint, joint_parsed, joint_inverse = Q.compose_sources(B, records[-1]["raw"], read(S["probe"]), adapter)
    Q.check_inverse(joint, joint_inverse, adapter)
    need(whole(joint) == wanted(S["owners_probe_storage"]) == wanted(E["probe"]["owner_probe"]),
         "whole original separate qualification Owner")
    probe = Q.check_global(B, records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                            raw=joint, parsed=joint_parsed)], adapter, packing, 32768)
    need(probe["source_call_prediction"] == dict(all_calls=45416, external_calls=31844,
         strict_limit=32768, actual_ELF_rows_received=False), "complete qualification graph")
    main = dict(core_functions=len(core["candidate"]), native_definitions=structure_count,
                global_exports=len(graph["complete_provider_ABIs"]),
                signatures=sum(len(r["parsed"]["signatures"]) for r in records),
                external_declarations=sum(len(r["parsed"]["imports"]) for r in records),
                all_calls=sum(r["calls"] for r in calls), external_calls=31837, objects=len(records))
    need(main == E["main"], "all exact independently derived construction counts")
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
    return dict(schema="heptatorch.typed-permute-f64-mean-ad.actual-parent-source-admission.v1",
                status="PASS_ACTUAL_CPYTHON_SOURCE_ONLY", actual_CPython=True,
                actual_compiler=False, actual_native=False, actual_Torch=False,
                candidate_component=I["component"], complete_function_delta=I["function_delta"],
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
    T, M, C, D = [decode(read(I[k])) for k in ("typed_component", "mean_component", "component", "function_delta")]
    S, U = [decode(read(I[k])) for k in ("base_source", "complete_unit_inputs")]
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
    refuses("union-cannot-claim-a-parent-component", lambda: validate_components(I, T, M, wrong, D))
    wrong = copy.deepcopy(C)
    wrong["changed_functions"].append(wrong["changed_functions"][0])
    refuses("duplicate-original-function-refused", lambda: validate_components(I, T, M, wrong, D))
    wrong = copy.deepcopy(C)
    wrong["added_functions"] = wrong["added_functions"][:-1]
    refuses("missing-preserved-helper-refused", lambda: validate_components(I, T, M, wrong, D))
    wrong_delta = copy.deepcopy(D)
    wrong_delta["typed_parent_route"], wrong_delta["mean_parent_route"] = (
        wrong_delta["mean_parent_route"], wrong_delta["typed_parent_route"])
    refuses("swapped-parent-routes-refused", lambda: validate_components(I, T, M, C, wrong_delta))
    wrong_delta = copy.deepcopy(D)
    wrong_delta["mean_parent_route"]["changed_functions"][1]["literal_edits"][0]["offset"] += 1
    refuses("shifted-overlap-edit-refused", lambda: validate_components(I, T, M, C, wrong_delta))
    wrong = copy.deepcopy(C)
    changed = next(r for r in wrong["changed_functions"] if r["name"] == "sd_permute_tensor")
    changed["after"] = copy.deepcopy(next(r for r in M["changed_functions"] if r["name"] == "sd_permute_tensor")["after"])
    refuses("dropping-typed-successor-refused", lambda: validate_components(I, T, M, wrong, D))
    wrong_units = copy.deepcopy(U)
    wrong_units["complete_units"].pop()
    refuses("missing-whole-unit-refused", lambda: validate_population(I, S, wrong_units))
    wrong_units = copy.deepcopy(U)
    next(r for r in wrong_units["complete_units"] if r["name"].endswith("_55"))["changed_from_mean"] = False
    refuses("hidden-command-unit-change-refused", lambda: validate_population(I, S, wrong_units))
    report["source_rejection_controls"] = controls
    report["source_rejection_control_count"] = len(controls)
    need(len(controls) == 8, "all eight semantic source rejection controls")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "fresh source report output")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(encode(report))
    print(json.dumps(dict(status=report["status"], checked_functions=report["main"]["native_definitions"],
                          checked_calls=report["main"]["all_calls"], rejection_controls=len(controls),
                          actual_native=False, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
