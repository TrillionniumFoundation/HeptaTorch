
def load_scalar_ancestor(inputs, public, packet):
    """Read exact historical bytes from declared physical aliases; execute no adapter module."""
    C.need(packet["schema"] == "heptatorch.mse-scalar-broadcast.public-identity-successor.v1"
           and packet["actual_CPython"] is False and packet["actual_native"] is False
           and packet["actual_Torch"] is False, "exact scalar SOURCE-only identity successor")
    parent = packet["parent_public_contract"]
    C.need(parent["original"]["path"] == PUBLIC + "/contract.json"
           and parent["physical"]["path"] != parent["original"]["path"]
           and all(parent["physical"][key] == parent["original"][key]
                   for key in ("blob_sha", "bytes", "sha256")),
           "complete scalar parent contract alias")
    ancestor = C.decode(read(inputs, parent["physical"]))
    aliases = public["scalar_original_afterimages"]
    C.need(aliases == packet["complete_original_afterimages"] and len(aliases) == 8,
           "eight exact original package/installer/checker afterimages")
    bindings = dict(aliases)
    C.need(parent["original"]["path"] not in bindings, "parent contract is a separate historical role")
    bindings[parent["original"]["path"]] = parent
    for name, row in bindings.items():
        C.need(row["original"]["path"] == name and row["physical"]["path"] != name
               and all(row["original"][key] == row["physical"][key]
                       for key in ("blob_sha", "bytes", "sha256")),
               "complete physical scalar ancestor alias")
        read(inputs, row["physical"])
    backing = C.Inputs()
    redirects = []
    class ExactScalarAncestorInputs:
        def __init__(self):
            self.rows = backing.rows
        def read(self, path, expected=None):
            for name, row in bindings.items():
                if Path(path) == C.relative(ROOT, name):
                    C.need(type(expected) is dict
                           and all(expected.get(key) == row["original"][key]
                                   for key in ("blob_sha", "bytes", "sha256")),
                           "scalar history requires an exact original identity")
                    redirects.append({"requested_original": row["original"],
                                      "actual_physical_read": row["physical"],
                                      "fresh_current_path_read": False})
                    return backing.read(C.relative(ROOT, row["physical"]["path"]), row["physical"])
            return backing.read(path, expected)
        def module(self, *args, **kwargs):
            raise ValueError("scalar historical SOURCE adapter cannot execute modules")
        def recheck(self):
            return backing.recheck()
    historical = ExactScalarAncestorInputs()
    C.need(read(historical, parent["original"]) == read(inputs, parent["physical"]),
           "whole parent declaration is the exact original")
    for field in ("production_files", "basis_files"):
        for path, pin in ancestor[field].items():
            C.need(path == pin["path"], "whole original declared role")
            read(historical, pin)
    C.need(ancestor["current_SOURCE_interface"]["checker"] ==
           aliases[TESTS + "/check_installation_source.py"]["original"],
           "exact original complete checker")
    C.need(public["native_contract"]["path"] not in public["production_files"]
           and public["native_contract"]["path"] not in public["basis_files"],
           "SOURCE never binds the mutable active native contract")
    return ancestor, historical, backing, redirects


def scalar_literal_forward_inverse(before, after, edits):
    current = before
    for edit in edits:
        C.need(type(edit["occurrences"]) is int and edit["occurrences"] > 0
               and current.count(edit["before"]) == edit["occurrences"],
               "scalar literal exact forward multiplicity")
        current = current.replace(edit["before"], edit["after"])
    C.need(current == after, "whole scalar literal forward")
    for edit in reversed(edits):
        C.need(current.count(edit["after"]) == edit["occurrences"],
               "scalar literal exact inverse multiplicity")
        current = current.replace(edit["after"], edit["before"])
    C.need(current == before, "whole scalar literal inverse")


def scalar_runtime_functional_inverse(inputs, public, before, row):
    functional = C.decode(read(inputs, public["scalar_runtime_component"]))
    C.need(functional["schema"] == "heptatorch.f64-mse-scalar-broadcast.public-component.v1"
           and functional["before"] == before and len(functional["edits"]) == 7,
           "complete published seven-edit functional Runtime")
    current = before
    for edit in functional["edits"]:
        offset, old, new = edit["offset"], edit["before"], edit["after"]
        C.need(type(offset) is int and offset >= 0 and current[offset:offset+len(old)] == old,
               "complete Runtime functional offset")
        current = current[:offset] + new + current[offset+len(old):]
    C.need(current == functional["after"]
           and C.identity(current.encode("utf-8")) == pair(row["functional_after"])
           and git_identity(current.encode("utf-8")) == row["functional_after"]["blob_sha"],
           "whole published functional Runtime intermediate")
    functional_after = current
    for edit in reversed(functional["edits"]):
        offset, old, new = edit["offset"], edit["before"], edit["after"]
        C.need(current[offset:offset+len(new)] == new, "exact functional inverse offset")
        current = current[:offset] + old + current[offset+len(new):]
    C.need(current == before, "whole original Runtime functional inverse")
    return functional_after


def replay_scalar_identity_successor(inputs, public, packet, ancestor, historical):
    import json
    allowed = {"candidate_source", "source_population", "qualification_only_counts", "packing_strategy",
               "runtime_source_profile", "source_native_consumer_map", "complete_lowlevel_interface",
               "source_contract", "native_contract", "native_template", "runtime_source",
               "installed_package", "production_files", "basis_files", "source_parents",
               "f64_mse_mean", "f64_mse_reductions", "optimizer_sources", "current_SOURCE_interface",
               "scope", "f64_mse_scalar_broadcast", "scalar_identity_successor",
               "scalar_original_afterimages", "scalar_runtime_component"}
    C.need({key:value for key,value in ancestor.items() if key not in allowed}
           == {key:value for key,value in public.items() if key not in allowed},
           "all previous numerical populations and other obligations remain unchanged")
    for key in ("f64_mse_mean", "f64_mse_reductions"):
        C.need(dict(ancestor[key], source=public["candidate_source"]) == public[key],
               "original fixed MSE component remains exact: " + key)
    core = C.decode(read(inputs, packet["core_component"]))
    checker = C.decode(read(inputs, packet["checker_component"]))
    C.need(core["schema"] == "heptatorch.mse-scalar-broadcast.public-core-candidate.v1"
           and core["actual_CPython"] is False and core["actual_native"] is False
           and core["actual_Torch"] is False and core["qualification"] is False
           and len(core["complete_files"]) == 7,
           "complete seven-source bound scalar core")
    C.need(checker["schema"] == "heptatorch.mse-scalar-broadcast.public-checker-successor.v1"
           and len(checker["complete_files"]) == 1,
           "one complete checker successor")
    C.need(core["source"] == public["candidate_source"]
           and core["source_population"] == public["source_population"]
           and core["probe_population"] == public["qualification_only_counts"]
           and core["native_contract"] == public["native_contract"]
           and core["source_contract"] == public["source_contract"]
           and core["consumer_map"] == public["source_native_consumer_map"]
           and core["scalar_profile"] == public["f64_mse_scalar_broadcast"],
           "exact core/public/current source joins")
    def json_text(value):
        return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    def edit_field(value, path, present, expected, replacement, remove=False):
        C.need(type(path) is list and path, "nonempty exact scalar JSON path")
        parent = value
        for key in path[:-1]:
            C.need(type(parent) is dict and key in parent, "existing scalar JSON parent")
            parent = parent[key]
        key = path[-1]
        C.need(type(parent) is dict and (key in parent) == present
               and (not present or parent[key] == expected), "exact scalar JSON before value")
        if remove:
            del parent[key]
        else:
            parent[key] = replacement
    rows, seen = [], set()
    for row in core["complete_files"] + checker["complete_files"]:
        before, after = whole_text(row["before"]), whole_text(row["after"])
        path = row["after"]["path"]
        C.need(path == row["before"]["path"] and path not in seen
               and path in public["scalar_original_afterimages"]
               and read(historical, row["before"]) == before.encode("utf-8")
               and read(inputs, row["after"]) == after.encode("utf-8")
               and public["production_files"][path]["blob_sha"] == row["after"]["blob_sha"],
               "complete scalar original and current physical source")
        seen.add(path)
        method = row["method"]
        if method == "literal":
            scalar_literal_forward_inverse(before, after, row["literal_edits"])
        elif method == "functional-runtime-then-literal":
            functional_after = scalar_runtime_functional_inverse(inputs, public, before, row)
            scalar_literal_forward_inverse(functional_after, after, row["literal_edits"])
        elif method == "JSON-fields":
            value = C.decode(before.encode("utf-8"))
            C.need(json_text(value) == before, "exact scalar JSON original writer")
            for edit in row["field_edits"]:
                edit_field(value, edit["path"], edit["before_present"], edit["before"], edit["after"])
            C.need(json_text(value) == after, "only declared scalar JSON changes")
            for edit in reversed(row["field_edits"]):
                edit_field(value, edit["path"], True, edit["after"], edit["before"],
                           remove=not edit["before_present"])
            C.need(json_text(value) == before, "whole original scalar JSON inverse")
        elif method == "whole-native-template-copy":
            C.need(row["before_source"] == ancestor["native_contract"]
                   and row["after_source"] == public["native_contract"]
                   and pair(ancestor["native_template"]) == pair(row["before_source"])
                   and ancestor["native_template"]["blob_sha"] == row["before_source"]["blob_sha"]
                   and pair(public["native_template"]) == pair(row["after_source"])
                   and public["native_template"]["blob_sha"] == row["after_source"]["blob_sha"]
                   and read(historical, ancestor["native_template"]) == before.encode("utf-8")
                   and read(inputs, public["native_template"]) == after.encode("utf-8"),
                   "immutable exact new template without active canonical SOURCE read")
        else:
            raise ValueError("undeclared scalar public derivation method")
        rows.append({"path": path, "before": pair(row["before"]), "after": pair(row["after"]),
                     "method": method, "whole_forward": True, "whole_inverse": True})
    C.need(seen == set(public["scalar_original_afterimages"]), "all eight scalar source successors")
    C.need(set(public["installed_package"]) == set(ancestor["installed_package"]),
           "same complete installation member set")
    unchanged = []
    for name, pin in public["installed_package"].items():
        if pin["path"] not in seen:
            old = ancestor["installed_package"][name]
            C.need(pair(old) == pair(pin) and old["blob_sha"] == pin["blob_sha"]
                   and read(inputs, pin) == read(historical, old),
                   "whole unchanged scalar installed member: " + name)
            unchanged.append({"name": name, "before": old, "after": pin})
    C.need(len(unchanged) == 17, "all seventeen untouched installed members")
    return {"complete_successor": public["scalar_identity_successor"],
            "complete_parent_public_contract": packet["parent_public_contract"],
            "complete_eight_body_derivations": rows,
            "complete_seventeen_unchanged_members": unchanged,
            "actual_native": False, "actual_Torch": False}
