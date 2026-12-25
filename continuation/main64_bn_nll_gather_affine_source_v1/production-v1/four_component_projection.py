"""Exact four-component whole-source projection with complete reverse.

This consumes fixed complete component derivations and real parent bytes.
It does not invoke historical capsule executables, replace their scope maps,
infer machine frames, or grant compiler/native/effect qualification.
"""
import copy
import re

SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
U19 = SOURCE + "units/scan3920v1_19.hepta"
ALPHA = SOURCE + "units/alpha_view_partition_r40_v1_extra_1.hepta"
NAME = rb"[A-Za-z_][A-Za-z0-9_]*"


def need(ok, message):
    if not ok:
        raise ValueError("four-component projection: " + message)


def one(raw, before, after, label):
    need(type(raw) is bytes and type(before) is bytes and type(after) is bytes
         and before and before != after, "nontrivial whole literal " + label)
    need(raw.count(before) == 1, "unique complete preimage " + label)
    out = raw.replace(before, after, 1)
    need(out.count(after) == 1 and out.replace(after, before, 1) == raw,
         "complete unique inverse " + label)
    return out


def function_name(body):
    m = re.match(rb"^fn (" + NAME + rb")\(", body)
    need(m is not None, "complete function name")
    return m[1].decode("ascii")


def project_components(B, R, before, CD, take, identity, manifest_suffix):
    need(type(before) is dict and len(before) == 82
         and set(CD) == {"bn", "nll", "gather", "affine"}, "whole parent and four components")
    units = {U19: before[U19], ALPHA: before[ALPHA]}
    runtime = before[RUNTIME]
    unit_ops, aggregate_ops, stages = [], [], []

    def replace(path, old, new, stage):
        nonlocal runtime
        need(path in units, "only two fixed original owners")
        old, new = old.encode("ascii"), new.encode("ascii")
        units[path] = one(units[path], old, new, stage + " unit")
        op = {"kind": "replace", "stage": stage, "path": path,
              "before": old, "after": new}
        unit_ops.append(op)
        if old.startswith(b"fn "):
            need(function_name(old) == function_name(new), "unchanged original name")
            runtime = one(runtime, old, new, stage + " aggregate")
            aggregate_ops.append(op)

    def append(path, text, stage):
        nonlocal runtime
        body = text.encode("ascii")
        name = function_name(body)
        need(path == U19 and units[path].endswith(b"end\n")
             and runtime.endswith(b"end\n") and body.endswith(b"end\n"),
             "whole unit19 helper append")
        pattern = rb"^fn " + re.escape(name.encode("ascii")) + rb"\("
        need(re.search(pattern, units[path], re.M) is None
             and re.search(pattern, runtime, re.M) is None,
             "new helper absent before actual append")
        units[path] += body
        runtime += body
        op = {"kind": "append", "stage": stage, "path": path,
              "name": name, "body": body}
        unit_ops.append(op)
        aggregate_ops.append(op)

    def stage_unit(path, pin, label):
        fixed = take(pin)
        need(units[path] == fixed, "entire original component endpoint " + label)
        stages.append({"stage": label, "source_path": path, "pin": pin,
                       "complete_identity": identity(fixed)})

    bn = CD["bn"]
    route = bn["application"]["complete_function_replacement"]
    need(before[U19] == take(bn["complete_source_files"]["before_unit"]),
         "real complete SOURCE4397 BN unit")
    text = route["before"].encode("ascii")
    need(len(bn["complete_literal_edits"]) == 7, "all original seven BN literals")
    for edit in bn["complete_literal_edits"]:
        text = one(text, edit["before"].encode("ascii"), edit["after"].encode("ascii"),
                   "BN seven-literal")
    need(text == route["after"].encode("ascii"), "complete BN result")
    replace(U19, route["before"], route["after"], "BN-dead-parameters")
    stage_unit(U19, bn["complete_source_files"]["after_unit"], "BN-after-unit")

    nll = CD["nll"]
    files = nll["complete_source_files"]
    need(units[U19] == take(files["before/units/scan3920v1_19.hepta"])
         and units[ALPHA] == take(files["before/units/alpha_view_partition_r40_v1_extra_1.hepta"]),
         "NLL real BN-composed two-unit prestate")
    for edit in nll["complete_forward_edits"]:
        path = SOURCE + "units/" + edit["owner"] + ".hepta"
        need(path in (U19, ALPHA), "NLL unchanged actual function owner")
        if edit["kind"] == "append_complete_function_to_final_LF":
            append(path, edit["body"], "NLL-helper")
        else:
            need(edit["kind"] in ("unique_complete_function_replacement",
                                 "unique_complete_exports_line_replacement"),
                 "known complete NLL edit")
            replace(path, edit["before"], edit["after"],
                    "NLL-" + edit.get("name", "exports"))
    stage_unit(U19, files["after/units/scan3920v1_19.hepta"], "NLL-after-unit19")
    stage_unit(ALPHA, files["after/units/alpha_view_partition_r40_v1_extra_1.hepta"],
               "NLL-after-alpha")

    gather = CD["gather"]
    need(units[U19] == take(gather["complete_units"]["before"]),
         "Gather real NLL plus BN prestate")
    for edit in gather["full_forward_literals"]:
        replace(U19, edit["before"], edit["after"], "Gather-" + edit["name"])
    append(U19, gather["helper_append"]["raw"], "Gather-helper")
    stage_unit(U19, gather["complete_units"]["after"], "Gather-after-unit19")

    affine = CD["affine"]
    need(units[U19] == take(affine["complete_units"]["before"]),
         "Affine real Gather plus NLL plus BN prestate")
    for edit in affine["complete_unit_literal_edits"]:
        replace(U19, edit["before"], edit["after"], "Affine-" + edit["role"])
    append(U19, affine["complete_helper_append"], "Affine-helper")
    stage_unit(U19, affine["complete_units"]["after"], "Affine-after-unit19")

    def reverse(raw, operations, label):
        for edit in reversed(operations):
            if edit["kind"] == "append":
                need(raw.endswith(edit["body"]) and raw.count(edit["body"]) == 1,
                     "whole final helper inverse " + label)
                raw = raw[:-len(edit["body"])]
            else:
                raw = one(raw, edit["after"], edit["before"], "whole inverse " + label)
        return raw

    for path in (U19, ALPHA):
        need(reverse(units[path], [e for e in unit_ops if e["path"] == path], path)
             == before[path], "entire original unit reverse")
    need(reverse(runtime, aggregate_ops, "runtime") == before[RUNTIME],
         "entire original aggregate reverse")
    old, new = B.parse_source(before[RUNTIME]), B.parse_source(runtime)
    added = [e["name"] for e in aggregate_ops if e["kind"] == "append"]
    changed = sorted({function_name(e["before"]) for e in aggregate_ops
                      if e["kind"] == "replace"})
    need(len(changed) == 10 and len(added) == 3
         and list(new["definitions"]) == list(old["definitions"]) + added,
         "exact ten original functions and ordered three helpers")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        need(old["signatures"][name] == new["signatures"][name]
             and body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
             "every original complete ABI and effect header")
        need((body != following) == (name in changed), "every original core body")

    need(manifest_suffix == "-bn-nll-gather-affine-v1", "fixed manifest succession")
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    need(R.encode(manifest) == before[MANIFEST], "canonical complete parent manifest")
    manifest["name"] += manifest_suffix
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = new[key]
    manifest["runtime"]["sha256"] = identity(runtime)["sha256"]
    for unit in manifest["units"]:
        path = SOURCE + unit["path"]
        unit["sha256"] = identity(units.get(path, before[path]))["sha256"]
    after = dict(before)
    after.update(units)
    after[RUNTIME], after[MANIFEST] = runtime, R.encode(manifest)
    need(sorted(p for p in before if before[p] != after[p])
         == sorted((U19, ALPHA, RUNTIME, MANIFEST)), "only four physical source paths")
    inverse = dict(after)
    inverse.update({path: reverse(units[path], [e for e in unit_ops if e["path"] == path],
                                   path) for path in (U19, ALPHA)})
    inverse[RUNTIME] = reverse(runtime, aggregate_ops, "runtime")
    im = copy.deepcopy(R.decode(after[MANIFEST]))
    need(im["name"].endswith(manifest_suffix), "complete manifest suffix inverse")
    im["name"] = im["name"][:-len(manifest_suffix)]
    for key in ("functions", "blocks", "instructions"):
        im["runtime"][key] = old[key]
    im["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in im["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(im)
    need(inverse == before, "all82 whole-file inverse")

    def text_op(op):
        return {k: (v.decode("ascii") if type(v) is bytes else v)
                for k, v in op.items()}

    return after, {"whole_unit_operations": [text_op(e) for e in unit_ops],
                   "whole_aggregate_operations": [text_op(e) for e in aggregate_ops],
                   "component_stages": stages, "changed_functions": changed,
                   "added_functions": added, "whole82_reverse_equal": True,
                   "frozen_builder_assignment_census": True,
                   "historical_scope_maps_substituted": False,
                   "historical_opaque_or_typed_engines_executed": False,
                   "machine_frames_or_native_qualification_inferred": False}
