"""Exact NLL public API projection of the complete physical SOURCE4400.

The component's original donor bytes and complete current parent are authorities.
Each changed unit and the aggregate are built by reversible literal operations.
The historical thirteen SOURCE client copies and current fourteen clients have
separate identities. No compiler, native, numerical or compatibility result is
inferred by this source transformation.
"""
import copy
import re

SOURCE = "tools/current_runtime/source/"
RUNTIME = SOURCE + "runtime.hepta"
MANIFEST = SOURCE + "manifest.json"
LAYER = "layernorm_interface_r46_v1"
TARGETS = ("classnll3410_backward_check",
           "layernorm_dispatch_saved_failure_r46_v1",
           "publicinspect_typed_body_v1")
HELPERS = ("nll_saved_failure_owner32_r46_v1",
           "nll_saved_metadata32_r46_v1",
           "nll_saved_weight_metadata32_r46_v1")
OWNERS = dict(zip(TARGETS, ("scan3920v1_15", LAYER, "scan3920v1_27")))
CLIENTS = ("heptatorch/_functional.py", "heptatorch/_tensor.py", "heptatorch/nn.py")


def need(ok, message):
    if not ok:
        raise ValueError("NLL public projection: " + message)


def one(raw, before, after, label):
    need(type(raw) is bytes and type(before) is bytes and type(after) is bytes
         and before and before != after and raw.count(before) == 1,
         "one complete preimage " + label)
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         "one complete inverse " + label)
    return result


def client_literals(raw, operations, reverse=False):
    need(type(raw) is bytes and type(operations) is list and type(reverse) is bool,
         "whole client and explicit operation direction")
    result = raw
    for row in reversed(operations) if reverse else operations:
        need(set(row) == {"kind", "before", "after"}
             and type(row["before"]) is str and type(row["after"]) is str
             and row["after"], "complete client operation")
        before, after = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        if row["kind"] == "append-original-donor-body-to-current-EOF":
            need(not before, "fixed append has empty preimage")
            if reverse:
                need(result.endswith(after) and result.count(after) == 1,
                     "whole client suffix inverse")
                result = result[:-len(after)]
            else:
                need(after not in result, "new complete client suffix")
                result += after
        else:
            need(row["kind"] == "unique-complete-literal", "known client literal")
            result = one(result, after if reverse else before,
                         before if reverse else after, "client literal")
    return result


def project_components(B, R, before, current_client, CD, take, identity, manifest_suffix):
    need(type(before) is dict and len(before) == 82
         and type(current_client) is dict and len(current_client) == 14,
         "complete physical parent82 and current14")
    need(manifest_suffix == "-nll-public-api-v1"
         and CD["new_native_helpers"] == list(HELPERS)
         and [r["name"] for r in CD["native_functions"]] == list(TARGETS + HELPERS)
         and [r["path"] for r in CD["clients"]] == list(CLIENTS),
         "fixed exact NLL native and public client domains")
    original = CD["original_sources"]
    donor = lambda name, suffix: take(original["SUA:NLL:main:nll/" + name + "." + suffix + ".hepta"])
    before_runtime = before[RUNTIME]
    old_runtime = B.parse_source(before_runtime)
    units = {SOURCE + "units/" + name + ".hepta": before[SOURCE + "units/" + name + ".hepta"]
             for name in dict.fromkeys(OWNERS.values())}
    parsed = {name: B.parse_source(units[SOURCE + "units/" + name + ".hepta"], unit=True)
              for name in dict.fromkeys(OWNERS.values())}
    native_rows = {row["name"]: row for row in CD["native_functions"]}
    changed, new_helpers = {}, {}
    for name in TARGETS:
        old = parsed[OWNERS[name]]["definitions"][name]
        need(old == old_runtime["definitions"][name]
             and identity(old) == native_rows[name]["before"], "actual current whole function " + name)
        if name != "publicinspect_typed_body_v1":
            need(old == donor(name, "before"), "whole exact donor preimage " + name)
            following = donor(name, "after")
        else:
            region = CD["publicinspect"]
            need(region["whole_donor_after_used"] is False
                 and region["complete_changed_region"] == "gradfn_metadata_validate"
                 and region["added_blocks"] == ["gradfn_nll_gate_r46",
                                              "gradfn_nll_parent_r46", "gradfn_nll_class_r46"]
                 and identity(old) == region["current_before"], "regional current publicinspect authority")
            old_region = region["before_region"].encode("ascii")
            new_region = region["after_region"].encode("ascii")
            appended = region["added_complete_regions"].encode("ascii")
            need(appended and old.endswith(b"\nend\n") and appended not in old,
                 "complete original appended NLL regions")
            following = one(old, old_region, new_region, "current publicinspect region")
            following = following[:-4] + appended + b"end\n"
            need(following.endswith(appended + b"end\n"), "complete publicinspect suffix")
            inverse = following[:-len(appended + b"end\n")] + b"end\n"
            need(one(inverse, new_region, old_region, "publicinspect region inverse") == old,
                 "complete current publicinspect inverse")
            donor_before, donor_after = donor(name, "before"), donor(name, "after")
            expected_donor = one(donor_before, old_region, new_region, "original donor region")
            expected_donor = expected_donor[:-4] + appended + b"end\n"
            need(expected_donor == donor_after and following != donor_after,
                 "original donor splice and actual divergent current function remain distinct")
        need(identity(following) == native_rows[name]["after"]
             and old.split(b"\n", 1)[0] == following.split(b"\n", 1)[0],
             "exact candidate and unchanged ABI/effect header " + name)
        changed[name] = following
    for name in HELPERS:
        need(name not in old_runtime["signatures"], "helper absent from complete parent aggregate")
        body = donor(name, "new")
        need(identity(body) == native_rows[name]["after"]
             and body.startswith(("fn " + name + "(").encode("ascii"))
             and body.endswith(b"end\n"), "complete fixed helper " + name)
        new_helpers[name] = body

    unit_operations, aggregate_operations = [], []
    runtime = before_runtime

    def replace_unit(path, old, new, label):
        units[path] = one(units[path], old, new, label)
        unit_operations.append({"kind": "replace", "path": path,
                                "before": old, "after": new, "label": label})

    for name in TARGETS:
        path = SOURCE + "units/" + OWNERS[name] + ".hepta"
        old = parsed[OWNERS[name]]["definitions"][name]
        replace_unit(path, old, changed[name], name)
        runtime = one(runtime, old, changed[name], "aggregate " + name)
        aggregate_operations.append({"kind": "replace", "before": old,
                                     "after": changed[name], "name": name})
    layer_path = SOURCE + "units/" + LAYER + ".hepta"
    exports_before = ("exports(" + ",".join(parsed[LAYER]["exports"]) + ")\n").encode("ascii")
    exports_after = ("exports(" + ",".join(parsed[LAYER]["exports"] + list(HELPERS)) + ")\n").encode("ascii")
    replace_unit(layer_path, exports_before, exports_after, "exact ordered helper exports")
    imports = CD["import_additions"]
    need([r["name"] for r in imports] == [
        "normalization_cast_guard_reference_counts_r46_v1",
        "to_view_base_node", "tversion", "private_hold"],
        "fixed four actual import declarations")
    for row in imports:
        need(row["name"] not in parsed[LAYER]["signatures"]
             and row["exact_header"].startswith("fn " + row["name"] + "(")
             and row["exact_header"].endswith(" external()\n"),
             "new exact imported ABI")
        owner = B.parse_source(before[SOURCE + "units/" + row["owner"] + ".hepta"], unit=True)
        need(row["name"] in owner["exports"]
             and row["name"] in owner["definitions"], "actual exported provider")
        header = owner["definitions"][row["name"]].split(b"\n", 1)[0] + b"\n"
        external = re.sub(rb"entry\([^)]*\)\n$", b"external()\n", header)
        need(external == row["exact_header"].encode("ascii"), "exact current provider ABI/effect header")
    first_body = next(iter(parsed[LAYER]["definitions"].values()))
    anchor = first_body.split(b"\n", 1)[0] + b"\n"
    import_text = "".join(r["exact_header"] for r in imports).encode("ascii")
    replace_unit(layer_path, anchor, import_text + anchor, "four imports before first definition")
    for name in HELPERS:
        body = new_helpers[name]
        need(body not in units[layer_path] and body not in runtime
             and units[layer_path].endswith(b"end\n") and runtime.endswith(b"end\n"),
             "new whole helper at actual EOF")
        units[layer_path] += body
        runtime += body
        unit_operations.append({"kind": "append", "path": layer_path, "body": body, "name": name})
        aggregate_operations.append({"kind": "append", "body": body, "name": name})

    def reverse(raw, operations):
        for row in reversed(operations):
            if row["kind"] == "append":
                need(raw.endswith(row["body"]) and raw.count(row["body"]) == 1,
                     "one final complete helper inverse")
                raw = raw[:-len(row["body"])]
            else:
                raw = one(raw, row["after"], row["before"], "complete reverse")
        return raw

    verified_unit_inverse = {}
    for path, body in units.items():
        reversed_body = reverse(body, [r for r in unit_operations if r["path"] == path])
        need(reversed_body == before[path], "every changed whole unit inverse")
        verified_unit_inverse[path] = reversed_body
    reversed_runtime = reverse(runtime, aggregate_operations)
    need(reversed_runtime == before_runtime, "complete aggregate inverse")
    new_runtime = B.parse_source(runtime)
    need(list(new_runtime["definitions"]) == list(old_runtime["definitions"]) + list(HELPERS),
         "all original aggregate definitions and ordered three additions")
    for name, body in old_runtime["definitions"].items():
        following = new_runtime["definitions"][name]
        need(old_runtime["signatures"][name] == new_runtime["signatures"][name]
             and ((body != following) == (name in TARGETS)), "every original ABI and complete body")

    after = dict(before)
    after.update(units)
    after[RUNTIME] = runtime
    manifest = copy.deepcopy(R.decode(before[MANIFEST]))
    need(R.encode(manifest) == before[MANIFEST], "canonical entire original manifest")
    manifest["name"] += manifest_suffix
    for key in ("functions", "blocks", "instructions"):
        manifest["runtime"][key] = new_runtime[key]
    manifest["runtime"]["sha256"] = identity(runtime)["sha256"]
    for unit in manifest["units"]:
        unit["sha256"] = identity(after[SOURCE + unit["path"]])["sha256"]
    after[MANIFEST] = R.encode(manifest)

    client = dict(current_client)
    for row in CD["clients"]:
        path = row["path"]
        need(identity(current_client[path]) == row["before"], "whole current client preimage")
        client[path] = client_literals(current_client[path], row["operations"])
        need(identity(client[path]) == row["after"]
             and client_literals(client[path], row["operations"], reverse=True) == current_client[path],
             "whole current client result and inverse")
    need(sum(current_client[n] == client[n] for n in client) == 11
         and {n: identity(v) for n, v in client.items()} == CD["complete_client14_after"],
         "actual complete new14 and eleven unchanged files")
    source_clients = sorted(n for n in before if n.startswith("client/heptatorch/"))
    need(len(source_clients) == 13
         and all(n == "client/heptatorch/" + n.rsplit("/", 1)[-1] for n in source_clients),
         "exact historical thirteen source copies")
    old_inputs = R.decode(before["CLIENT_INPUTS.json"])
    expected_old_inputs = {
        n.rsplit("/", 1)[-1]: {k: identity(before[n])[k] for k in ("bytes", "sha256")}
        for n in source_clients}
    need(old_inputs == expected_old_inputs and R.encode(old_inputs) == before["CLIENT_INPUTS.json"],
         "original thirteen-key CLIENT_INPUTS exactly describes the historical copies")
    for name in CLIENTS:
        after["client/" + name] = client[name]
    inputs = {
        n.rsplit("/", 1)[-1]: {k: identity(after[n])[k] for k in ("bytes", "sha256")}
        for n in source_clients}
    after["CLIENT_INPUTS.json"] = R.encode(inputs)
    changed_paths = sorted([RUNTIME, MANIFEST, "CLIENT_INPUTS.json", *units,
                            *("client/" + name for name in CLIENTS)])
    need(sorted(n for n in before if before[n] != after[n]) == changed_paths
         and len(changed_paths) == 9 and sum(before[n] == after[n] for n in before) == 73,
         "exact nine changed SOURCE paths and seventy-three preserved")

    inverse = dict(after)
    for path in units:
        inverse[path] = verified_unit_inverse[path]
    inverse[RUNTIME] = reversed_runtime
    prior_manifest = copy.deepcopy(R.decode(after[MANIFEST]))
    need(prior_manifest["name"].endswith(manifest_suffix), "manifest suffix inverse")
    prior_manifest["name"] = prior_manifest["name"][:-len(manifest_suffix)]
    for key in ("functions", "blocks", "instructions"):
        prior_manifest["runtime"][key] = old_runtime[key]
    prior_manifest["runtime"]["sha256"] = identity(inverse[RUNTIME])["sha256"]
    for unit in prior_manifest["units"]:
        unit["sha256"] = identity(inverse[SOURCE + unit["path"]])["sha256"]
    inverse[MANIFEST] = R.encode(prior_manifest)
    for name in CLIENTS:
        inverse["client/" + name] = before["client/" + name]
    inverse["CLIENT_INPUTS.json"] = R.encode(expected_old_inputs)
    need(inverse == before, "entire source82 inverse including historical13 copies")

    def text_operation(row):
        return {k: v.decode("ascii") if type(v) is bytes else v for k, v in row.items()}

    return after, client, {
        "changed_functions": list(TARGETS), "added_functions": list(HELPERS),
        "whole_unit_operations": [text_operation(row) for row in unit_operations],
        "whole_aggregate_operations": [text_operation(row) for row in aggregate_operations],
        "complete_import_additions": imports, "changed_source_paths": changed_paths,
        "changed_client_paths": list(CLIENTS), "unchanged_current_client_count": 11,
        "historical_source_client_count": 13, "unchanged_historical_source_client_count": 10,
        "whole82_reverse_equal": True, "whole14_reverse_equal": True,
        "whole_donor_publicinspect_substituted": False,
        "historical_scope_or_opaque_engines_executed": False,
        "qualification_transferred": False}
