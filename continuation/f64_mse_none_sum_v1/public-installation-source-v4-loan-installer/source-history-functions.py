def load_loan_ancestor(inputs, public, packet):
    """Only exact physical ancestor aliases are admitted to pure SOURCE inverse readers."""
    C.need(packet["schema"] == "heptatorch.public3997.loan-identity-successor.v1"
           and packet["actual_native"] is False and packet["actual_Torch"] is False
           and packet["actual_CPython"] is False, "complete SOURCE-only loan identity derivation")
    ancestor = C.decode(read(inputs, packet["parent_public_contract"]))
    C.need(packet["parent_public_contract"]["path"] != PUBLIC + "/contract.json"
           and packet["parent_source_checker"]["path"] != TESTS + "/check_installation_source.py",
           "explicit physical declaration and checker history")
    read(inputs, packet["parent_source_checker"])
    aliases = public["loan_original_afterimages"]
    C.need(aliases == packet["complete_original_afterimages"]
           and len(aliases) == len(packet["complete_files"]) == 7, "exact seven historical source afterimages")
    for path, row in aliases.items():
        C.need(row["original"]["path"] == path and row["physical"]["path"] != path
               and all(row["original"][key] == row["physical"][key]
                       for key in ("blob_sha", "bytes", "sha256")), "exact physical original alias")
        read(inputs, row["physical"])
    redirects = []
    class ExactAncestorInputs:
        def __init__(self):
            self.rows = inputs.rows
        def read(self, path, expected=None):
            for name, row in aliases.items():
                if Path(path) == C.relative(ROOT, name):
                    C.need(type(expected) is dict
                           and all(expected.get(key) == row["original"][key]
                                   for key in ("blob_sha", "bytes", "sha256")),
                           "historical reader requires exact complete original identity")
                    redirects.append({"requested_original": row["original"],
                                      "actual_physical_read": row["physical"],
                                      "fresh_current_path_read": False})
                    return inputs.read(C.relative(ROOT, row["physical"]["path"]), row["physical"])
            return inputs.read(path, expected)
        def module(self, *args, **kwargs):
            raise ValueError("historical SOURCE adapter cannot execute modules")
        def recheck(self):
            return inputs.recheck()
    historical = ExactAncestorInputs()
    package = {name: read(historical, pin) for name, pin in ancestor["installed_package"].items()}
    native = C.decode(package["heptatorch/profiles/training-native-source-contract.json"])
    for key in ("public_identity_successor", "R2_original_afterimages",
                "installation_derivation", "parent_SOURCE_gate"):
        C.need(ancestor[key] == public[key], "whole unchanged previous SOURCE obligation: " + key)
    return ancestor, historical, package, native, redirects


def replay_loan_identity_successor(inputs, public, packet, ancestor, historical):
    """Whole original and new sources; identity edits cannot remove a previous obligation."""
    for key in ("native", "source", "map"):
        field = {"native": "native_contract", "source": "source_contract",
                 "map": "source_native_consumer_map"}[key]
        C.need(packet[key + "_after"] == public[field]
               and packet[key + "_before"] == ancestor[field], "exact old/new " + key + " declaration")
    allowed = {"candidate_source", "source_population", "qualification_only_counts", "packing_strategy",
        "runtime_source_profile", "source_native_consumer_map", "complete_lowlevel_interface",
        "source_contract", "native_contract", "native_template", "runtime_source",
        "installed_package", "production_files", "basis_files", "source_parents",
        "f64_mse_mean", "f64_mse_reductions", "optimizer_sources", "current_SOURCE_interface",
        "loan_identity_successor", "loan_original_afterimages"}
    C.need({k: v for k, v in ancestor.items() if k not in allowed}
           == {k: v for k, v in public.items() if k not in allowed},
           "all other original public fields and numerical obligations are unchanged")
    for key in ("f64_mse_mean", "f64_mse_reductions"):
        C.need(dict(ancestor[key], source=public["candidate_source"]) == public[key],
               "original numerical function component and profile: " + key)
    def assign(value, path, expected, replacement):
        C.need(type(path) is list and path, "explicit JSON identity path")
        parent = value
        for key in path[:-1]:
            C.need(type(parent) is dict and key in parent, "existing JSON identity parent")
            parent = parent[key]
        C.need(type(parent) is dict and path[-1] in parent and parent[path[-1]] == expected,
               "exact original JSON identity value")
        parent[path[-1]] = replacement
    rows, seen = [], set()
    for row in packet["complete_files"]:
        before, after = whole_text(row["before"]), whole_text(row["after"])
        path = row["after"]["path"]
        C.need(path == row["before"]["path"] and path not in seen
               and path in public["loan_original_afterimages"]
               and read(historical, row["before"]) == before.encode("utf-8")
               and read(inputs, row["after"]) == after.encode("utf-8")
               and public["production_files"][path]["blob_sha"] == row["after"]["blob_sha"],
               "whole original and actual loan source")
        seen.add(path)
        method = row["method"]
        if method == "literal":
            current = before
            for edit in row["literal_edits"]:
                C.need(type(edit["occurrences"]) is int and edit["occurrences"] > 0
                       and current.count(edit["before"]) == edit["occurrences"],
                       "exact literal forward cardinality")
                current = current.replace(edit["before"], edit["after"])
            C.need(current == after, "complete literal forward")
            for edit in reversed(row["literal_edits"]):
                C.need(current.count(edit["after"]) == edit["occurrences"], "exact inverse cardinality")
                current = current.replace(edit["after"], edit["before"])
            C.need(current == before, "complete original literal inverse")
        elif method == "JSON-fields":
            import json
            def original_json(value):
                return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
            current = C.decode(before.encode("utf-8"))
            C.need(original_json(current) == before, "whole original JSON writer")
            for edit in row["field_edits"]:
                assign(current, edit["path"], edit["before"], edit["after"])
            C.need(original_json(current) == after, "only exact declared JSON fields")
            for edit in reversed(row["field_edits"]):
                assign(current, edit["path"], edit["after"], edit["before"])
            C.need(original_json(current) == before, "whole original JSON inverse")
        elif method == "whole-native-template-copy":
            C.need(row["before_source"] == ancestor["native_contract"]
                   and row["after_source"] == public["native_contract"]
                   and pair(ancestor["native_template"]) == pair(row["before_source"])
                   and ancestor["native_template"]["blob_sha"] == row["before_source"]["blob_sha"]
                   and pair(public["native_template"]) == pair(row["after_source"])
                   and public["native_template"]["blob_sha"] == row["after_source"]["blob_sha"]
                   and read(historical, ancestor["native_template"]) == before.encode("utf-8")
                   and read(inputs, public["native_template"]) == after.encode("utf-8"),
                   "both entire native templates equal their exact physical sources")
        else:
            raise ValueError("undeclared identity derivation method")
        rows.append({"path": path, "before": pair(row["before"]), "after": pair(row["after"]),
                     "method": method, "whole_forward": True, "whole_inverse": True})
    C.need(seen == set(public["loan_original_afterimages"]), "all seven loan source successors")
    C.need(set(public["installed_package"]) == set(ancestor["installed_package"]),
           "same complete installed member set")
    unchanged = []
    for name, pin in public["installed_package"].items():
        if pin["path"] not in seen:
            old = ancestor["installed_package"][name]
            C.need(pair(old) == pair(pin) and old["blob_sha"] == pin["blob_sha"]
                   and read(inputs, pin) == read(historical, old), "whole unchanged installed member: " + name)
            unchanged.append({"name": name, "before": old, "after": pin})
    C.need(len(unchanged) == 17, "all seventeen unchanged members")
    return {"complete_successor": public["loan_identity_successor"],
            "complete_parent_public_contract": packet["parent_public_contract"],
            "complete_parent_source_checker": packet["parent_source_checker"],
            "complete_seven_source_derivations": rows,
            "complete_seventeen_unchanged_members": unchanged,
            "actual_native": False, "actual_Torch": False}


def loan_binding_controls(package, public, native, ancestor):
    """The original two defect classes checked against the exact current loan package."""
    wrong_runtime = dict(package)
    lines = package["heptatorch/tensors.py"].decode("utf-8").splitlines(keepends=True)
    chosen = [i for i, line in enumerate(lines) if line.startswith("_SPEC = ")]
    C.need(len(chosen) == 1, "one current Runtime Spec assignment")
    old = ancestor["installed_package"]["heptatorch/profiles/training-source-spec.json"]
    lines[chosen[0]] = "_SPEC = " + repr(pair(old)) + "\n"
    wrong_runtime["heptatorch/tensors.py"] = "".join(lines).encode("utf-8")
    admit = package["heptatorch/_training_admit.py"]
    name = native["packing_strategy"]["name"].encode("utf-8")
    C.need(admit.count(name) == 1, "one current loan packing name")
    wrong_admit = dict(package)
    wrong_admit["heptatorch/_training_admit.py"] = admit.replace(
        name, b"UNBOUND_PACKING_SUBSTITUTION_EXPLICIT_NON_NATIVE")
    rows = []
    for label, candidate, expected in (
            ("loan-stale-SPEC", wrong_runtime, "RUNTIME_SPEC_WHOLE_IDENTITY"),
            ("loan-wrong-packing-name", wrong_admit, "ADMIT_PARENT_PACKING_IDENTITY")):
        try:
            check_bindings(candidate, public, native)
        except ValueError as error:
            C.need(str(error) == "Unified training source: " + expected,
                   "exact current predicate rejects the substituted binding")
            rows.append({"label": label, "classification": "EXPLICIT_NON_NATIVE_SOURCE",
                         "error_type": type(error).__name__, "complete_error": str(error),
                         "refused": True, "Runtime_or_admit_executed": False})
        else:
            raise ValueError("missing exact loan binding refusal: " + label)
    return rows



def check_installer_native_path(raw, public):
    """Check the complete actual installer assignment AST, without running installation."""
    tree = ast.parse(raw)
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "install"]
    C.need(len(functions) == 1, "one actual installation entry")
    assignments = [node.value for node in ast.walk(functions[0])
                   if isinstance(node, ast.Assign) and len(node.targets) == 1
                   and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == "native_path"]
    C.need(len(assignments) == 1, "one actual active native path assignment")
    expected = ast.parse("a.repository.resolve(strict=True)/"
                         + repr(public["native_contract"]["path"]), mode="eval").body
    C.need(ast.dump(assignments[0], include_attributes=False)
           == ast.dump(expected, include_attributes=False),
           "INSTALLER_ACTIVE_NATIVE_PATH_IDENTITY")
    return {"complete_installer": C.identity(raw),
            "active_repository_role": "a.repository.resolve(strict=True)",
            "native_contract_path": public["native_contract"]["path"],
            "entire_assignment_AST_equal": True, "installer_executed": False}


def installer_native_path_controls(raw, public, ancestor):
    old = ancestor["native_contract"]["path"].encode("utf-8")
    current = public["native_contract"]["path"].encode("utf-8")
    C.need(old != current and raw.count(current) == 1,
           "one explicit current installer native path")
    candidate = raw.replace(current, old)
    try:
        check_installer_native_path(candidate, public)
    except ValueError as error:
        C.need(str(error) == "Unified training source: INSTALLER_ACTIVE_NATIVE_PATH_IDENTITY",
               "the original stale installer fails its exact active-path predicate")
        return {"label": "original-stale-installer-native-path",
                "classification": "EXPLICIT_NON_NATIVE_SOURCE_AST",
                "complete_original_path": old.decode("utf-8"),
                "current_path": current.decode("utf-8"),
                "complete_candidate_identity": C.identity(candidate),
                "complete_error": str(error), "refused": True,
                "installer_or_native_executed": False}
    raise ValueError("missing exact original installer path refusal")
