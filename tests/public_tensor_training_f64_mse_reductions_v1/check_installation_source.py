#!/usr/bin/env python3
"""Check the exact3997 installation sources after the unchanged3991 public SOURCE gate."""
import argparse
import ast
import hashlib
from pathlib import Path
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_common = (HERE / "installation_common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1":
    raise ValueError("whole3997 installation SOURCE common")
C = types.ModuleType("training3997_installation_source_common")
C.__file__ = str(HERE / "installation_common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)

PUBLIC = "tools/public_tensor_training_f64_mse_reductions_v1"
TESTS = "tests/public_tensor_training_f64_mse_reductions_v1"
SOURCE = {"bytes":13248048,"sha256":"5e08f99b2ff3d9f6d178d4aee277f7730eb490fc3a29e00c6c6ef16783d53fa2"}
COUNTS = {"core_functions":3997,"native_definitions":4025,"global_exports":4008,"all_calls":45063,"external_calls":32397,"objects":64,"changed_units":1,"whole_unchanged_units":63}
PROBE = {"all_calls":45071,"core_functions":3997,"external_calls":32404,"global_exports":4009,"native_definitions":4026,"objects":64}
PARENT_CONTRACT_SHA = "18bb292e42d80d2b1c01cd30b8d8e23100b9f06fde81b6ff531d6cb45a7d42ba"
PARENT_CHECKER_SHA = "2001e5eda992558051f696e016ec19046bbe0bf69806e6ed3285b81691f53b2c"
PARENT_STATUS = "PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY"
CHANGED_PACKAGE = {
    "heptatorch/_optimizer/runtime.py", "heptatorch/_training_admit.py",
    "heptatorch/tensors.py", "heptatorch/nn.py",
    "heptatorch/profiles/training-source-spec.json",
    "heptatorch/profiles/training-runtime.json",
    "heptatorch/profiles/training-native-source-contract.json"}
PARENT_OBLIGATION_KEYS = (
    "population_order", "populations", "actual_gate", "MSE_actual_gate",
    "cumsum126_gate", "typed_policy", "clone_contract", "new_training_default_policy")


def pair(pin):
    return {"bytes": pin["bytes"], "sha256": pin["sha256"]}


def git_identity(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def read(inputs, pin):
    raw = inputs.read(C.relative(ROOT, pin["path"]), pin)
    if "blob_sha" in pin:
        C.need(git_identity(raw) == pin["blob_sha"], "whole physical Git SOURCE identity")
    return raw


def whole_text(row):
    raw = row["complete_utf8"].encode("utf-8")
    C.need(C.identity(raw) == pair(row) and git_identity(raw) == row["blob_sha"],
           "complete embedded before/after identity")
    return row["complete_utf8"]


def literal_assignment(raw, name):
    tree = ast.parse(raw)
    matches = [node.value for node in tree.body if isinstance(node, ast.Assign)
               and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id == name]
    C.need(len(matches) == 1, "one actual top-level literal assignment: " + name)
    return ast.literal_eval(matches[0])


def literal_packing(raw):
    tree = ast.parse(raw)
    matches = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Compare) and len(node.ops) == 1
                and isinstance(node.ops[0], ast.Eq) and len(node.comparators) == 1):
            continue
        left = node.left
        if (isinstance(left, ast.Subscript) and isinstance(left.value, ast.Name)
                and left.value.id == "spec" and isinstance(left.slice, ast.Constant)
                and left.slice.value == "packing_strategy"):
            matches.append(node.comparators[0])
    C.need(len(matches) == 1, "one actual complete admit packing predicate")
    return ast.literal_eval(matches[0])


def check_bindings(package, public, native):
    source_raw = package["heptatorch/profiles/training-source-spec.json"]
    source = C.decode(source_raw)
    pending = C.decode(package["heptatorch/profiles/training-runtime.json"])
    runtime = package["heptatorch/tensors.py"]
    admit = package["heptatorch/_training_admit.py"]
    C.need(literal_assignment(runtime, "_SPEC") == C.identity(source_raw),
           "RUNTIME_SPEC_WHOLE_IDENTITY")
    C.need(pending["spec"] == C.identity(source_raw), "PENDING_SPEC_WHOLE_IDENTITY")
    C.need(literal_packing(admit) == native["packing_strategy"], "ADMIT_PARENT_PACKING_IDENTITY")
    C.need(source["packing_strategy"] == public["packing_strategy"] == native["packing_strategy"],
           "complete current packing dictionary")
    C.need(source["source"] == public["candidate_source"] == native["candidate_source"] == SOURCE,
           "all3997 complete source identities")
    C.need(source["new_population"] == dict(COUNTS, probe_all_calls=PROBE["all_calls"],
                                           probe_external_calls=PROBE["external_calls"]),
           "all exact current and Owner-probe counts")
    C.need(source["profile"] == pending["profile"] == public["runtime_source_profile"]
           == native["profile"] == "main3908-unified-f64-mse-reduction-loan-native-v1",
           "one current immutable native profile")
    C.need(source["schema"] == "heptatorch.public.training3997.source-spec.v1"
           and pending["schema"] == "heptatorch.public.training3997.runtime-profile.v1"
           and source["source_only"] is True and source["native_image"] is None
           and pending["activation"] is None and pending["native"] is None
           and native["native_execution_enabled"] is False
           and native["actual_source_qualification"] is None
           and native["actual_native_image"] is None,
           "SOURCE/pending/template remain unqualified")
    helpers = []
    for role, row in source["helper_sources"].items():
        name = "heptatorch/" + row["path"]
        C.need(name in package and C.identity(package[name]) == row["identity"],
               "exact whole Spec helper: " + role)
        helpers.append({"role": role, "name": name, "identity": row["identity"]})
    for name, expected in source["optimizer_sources"].items():
        C.need(C.identity(package["heptatorch/" + name]) == expected,
               "every exact optimizer source: " + name)
    optimizer = package["heptatorch/_optimizer/runtime.py"]
    C.need(literal_assignment(optimizer, "_SOURCE") == SOURCE
           and literal_assignment(optimizer, "_PUBLIC_PROFILE") == source["optimizer_public_profile"],
           "optimizer source and public profile")
    C.need(source["module_source"] == C.identity(package["heptatorch/nn.py"]),
           "complete nn implementation identity")
    template_name = "heptatorch/" + source["native_contract_template"]["path"]
    C.need(C.identity(package[template_name]) == source["native_contract_template"]["identity"]
           and C.decode(package[template_name]) == native,
           "complete immutable native template")
    for field, constant in (("f64_mse_mean", "_MSE_FUNCTION_COMPONENT"),
                            ("f64_mse_reductions", "_MSE_REDUCTIONS_COMPONENT")):
        profile = source[field]
        C.need(profile == public[field] and profile["source"] == SOURCE
               and profile["function_component"] == literal_assignment(runtime, constant)
               and profile["effective_sum_lanes"] == 4 and profile["reference_threads"] == 1
               and profile["public_wire_lane_argument"] is False,
               "exact compiled MSE profile: " + field)
    C.need(source["f64_mse_mean"]["opcode"] == 16
           and source["f64_mse_reductions"]["opcode"] == 60121
           and source["f64_mse_reductions"]["reductions"] == {"none": 0, "sum": 2}
           and source["f64_mse_reductions"]["node_modes"] == {"mean": 0, "none": 1, "sum": 2},
           "original mean and strict new reduction wire modes")
    C.need(source["original_limits"]["strict_external_calls"] == 32768
           and source["original_limits"]["objects"] == 64
           and source["original_limits"]["stack_bytes"] == 8388608
           and source["original_limits"]["image_bytes"] == 16777216,
           "unchanged hard public/native limits")
    return {"complete_Spec": C.identity(source_raw), "complete_helpers": helpers,
            "optimizer_sources": source["optimizer_sources"], "source": SOURCE,
            "main_counts": COUNTS, "probe_counts": PROBE,
            "packing_strategy": native["packing_strategy"],
            "actual_native": False, "actual_Torch": False, "qualification_granted": False}


def validate(public, parent, mapping, source, native):
    C.need(public["candidate_source"] == SOURCE and public["source_population"] == COUNTS
           and public["qualification_only_counts"] == PROBE
           and mapping["source"] == source["source"] == native["candidate_source"] == SOURCE
           and mapping["complete_counts"] == source["complete_counts"] == COUNTS
           and mapping["qualification_only_counts"] == source["qualification_only_counts"] == PROBE,
           "complete current SOURCE/native metadata")
    C.need(public["native_execution_enabled"] is False
           and public["actual_native_qualification"] is None
           and public["actual_Torch_qualification"] is None
           and public["old_image_qualification_transferred"] is False
           and public["full_training_qualified"] is False
           and public["full_Module_qualified"] is False
           and public["full_Optimizer_qualified"] is False,
           "no source declaration promotes actual qualification")
    C.need(public["parent_SOURCE_gate"]["contract"]["sha256"] == PARENT_CONTRACT_SHA
           and public["parent_SOURCE_gate"]["checker"]["sha256"] == PARENT_CHECKER_SHA
           and public["parent_SOURCE_gate"]["entry"] == "check"
           and public["parent_SOURCE_gate"]["expected_status"] == PARENT_STATUS,
           "unchanged actual parent SOURCE entry")
    C.need(public["complete_original_dtype_files"] == parent["complete_original_dtype_files"]
           and public["original_init"] == parent["original_init"]
           and len(public["complete_original_dtype_files"]) == 15,
           "all original dtype installation prerequisites")
    C.need(public["preserved_parent_obligations"] ==
           {key: parent[key] for key in PARENT_OBLIGATION_KEYS},
           "original135/126/21/shared populations and gates preserved")
    C.need(public["new_image_actual_gates_pending"] is True
           and public["SOURCE_gate_grants_native_or_Torch"] is False,
           "parent SOURCE cannot transfer image qualification")
    C.need(set(public["installed_package"]) == set(parent["installed_package"])
           and len(public["installed_package"]) == 23,
           "exact original23 installation names")
    C.need(public["native_contract"] == mapping["native_contract"]
           and public["source_contract"] == mapping["source_contract"]
           and public["complete_lowlevel_interface"] == mapping["source_interface"]
           and public["packing_strategy"] == native["packing_strategy"] == source["packing_strategy"],
           "complete exact current native/source dependencies")


def read_R2_after(inputs, public, pin):
    """Read the declared R2 original from one fixed physical path; never try a fallback."""
    original = public["R2_original_afterimages"]
    C.need(set(original) == set(["tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-native-source-contract.json","tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-runtime.json","tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py"]),
           "exact four R2 historical afterimages")
    if pin["path"] in original:
        row = original[pin["path"]]
        C.need(row["original"] == {key: pin[key] for key in ("path", "blob_sha", "bytes", "sha256")}
               and row["physical"]["path"] != pin["path"]
               and {key: row["physical"][key] for key in ("blob_sha", "bytes", "sha256")} ==
                   {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
               "exact physical R2 history identity without source substitution")
        return read(inputs, row["physical"])
    C.need(public["production_files"][pin["path"]]["blob_sha"] == pin["blob_sha"],
           "unchanged R2 current afterimage")
    return read(inputs, pin)


def replay_reference_identity_successor(inputs, public, packet):
    C.need(packet["schema"] == "heptatorch.public3997.strict-reference-identity-successor.v1"
           and packet["status"] == "SOURCE_ONLY"
           and len(packet["complete_files"]) == 4 and packet["literal_edit_count"] == 7
           and packet["R2_original_afterimages"] == public["R2_original_afterimages"]
           and packet["complete_R2"] == public["installation_derivation"]
           and packet["native_after"] == public["native_contract"]
           and packet["map_after"] == public["source_native_consumer_map"]
           and packet["actual_CPython"] is False and packet["actual_native"] is False
           and packet["actual_Torch"] is False,
           "exact separate reference-role identity successor")
    parent = C.decode(read(inputs, packet["parent_public_contract"]))
    old_map = C.decode(read(inputs, packet["map_before"]))
    C.need(parent["native_contract"] == packet["native_before"]
           and old_map["native_contract"] == packet["native_before"]
           and pair(parent["source_native_consumer_map"]) == pair(packet["map_before"])
           and parent["source_native_consumer_map"]["blob_sha"] == packet["map_before"]["blob_sha"],
           "complete original R2 declaration and immutable native/map beforeimages")
    for field in ("candidate_source", "source_population", "qualification_only_counts",
                  "packing_strategy", "parent_SOURCE_gate", "installation_derivation",
                  "original_init", "complete_original_dtype_files", "scope", "original_limits",
                  "preserved_parent_obligations", "f64_mse_mean", "f64_mse_reductions"):
        C.need(parent[field] == public[field], "complete unchanged R2 semantic declaration: " + field)
    rows = []
    seen = set()
    for row in packet["complete_files"]:
        before = whole_text(row["before"])
        after = whole_text(row["after"])
        path = row["after"]["path"]
        C.need(path not in seen and path == row["before"]["path"]
               and path in public["R2_original_afterimages"]
               and read_R2_after(inputs, public, row["before"]) == before.encode("utf-8"),
               "whole R2 original source before explicit identity successor")
        seen.add(path)
        current = before
        for edit in row["literal_edits"]:
            C.need(type(edit["occurrences"]) is int and edit["occurrences"] > 0
                   and current.count(edit["before"]) == edit["occurrences"],
                   "reference successor exact literal before multiplicity")
            current = current.replace(edit["before"], edit["after"])
        C.need(current == after, "reference successor complete forward")
        for edit in reversed(row["literal_edits"]):
            C.need(current.count(edit["after"]) == edit["occurrences"],
                   "reference successor exact literal after multiplicity")
            current = current.replace(edit["after"], edit["before"])
        C.need(current == before and read(inputs, row["after"]) == after.encode("utf-8")
               and public["production_files"][path]["blob_sha"] == row["after"]["blob_sha"],
               "reference successor full inverse and exact current production body")
        if row["name"] == "heptatorch/profiles/training-native-source-contract.json":
            old_native, new_native = C.decode(before.encode("utf-8")), C.decode(after.encode("utf-8"))
            patched = dict(old_native, local_inputs=dict(old_native["local_inputs"]))
            patched["local_inputs"]["state_copy_join.py"] = new_native["local_inputs"]["state_copy_join.py"]
            C.need(patched == new_native, "only exact native reference-role local input changes")
        rows.append({"name": row["name"], "before": pair(row["before"]), "after": pair(row["after"]),
                     "literal_edits": len(row["literal_edits"]), "whole_forward": True, "whole_inverse": True})
    C.need(seen == set(public["R2_original_afterimages"])
           and sum(row["literal_edits"] for row in rows) == 7,
           "all four exact reference dependency successors and seven literal edits")
    return {"complete_successor": public["public_identity_successor"],
            "complete_parent_public_contract": packet["parent_public_contract"],
            "complete_original_R2_afterimages": public["R2_original_afterimages"],
            "complete_four_body_derivations": rows, "actual_native": False, "actual_Torch": False}


def replay_R2(inputs, public, packet):
    C.need(packet["schema"] == "heptatorch.mse-reductions3997.public-installation-binding-candidates.v1"
           and len(packet["files"]) == 5 and len(packet["candidate_body_roster"]) == 9
           and packet["actual_CPython"] is False and packet["actual_native"] is False,
           "fixed complete SOURCE R2 candidate")
    rows = []
    for row in packet["files"]:
        before = whole_text(row["before"])
        after = whole_text(row["after"])
        C.need(read(inputs, row["before"]) == before.encode("utf-8"),
               "actual complete R2 beforeimage")
        current = before
        for edit in row["literal_edits"]:
            C.need(type(edit["occurrences"]) is int and edit["occurrences"] > 0
                   and current.count(edit["before"]) == edit["occurrences"],
                   "exact R2 literal before multiplicity")
            current = current.replace(edit["before"], edit["after"])
        C.need(current == after, "complete R2 forward")
        current = after
        for edit in reversed(row["literal_edits"]):
            C.need(current.count(edit["after"]) == edit["occurrences"],
                   "exact R2 literal after multiplicity")
            current = current.replace(edit["after"], edit["before"])
        C.need(current == before and read_R2_after(inputs, public, row["after"]) == after.encode("utf-8"),
               "complete R2 inverse and actual new body")
        rows.append({"path": row["path"], "before": pair(row["before"]),
                     "after": pair(row["after"]), "edits": len(row["literal_edits"]),
                     "whole_forward": True, "whole_inverse": True})
    C.need(sum(row["edits"] for row in rows) == 34, "all34 exact R2 literal edits")
    source_row = packet["new_spec"]
    C.need(read(inputs, source_row["before"]) == source_row["complete_before"].encode("utf-8")
           and read_R2_after(inputs, public, source_row["after"]) == source_row["complete_after"].encode("utf-8"),
           "complete Spec before and after")
    pending_row = packet["new_pending_profile"]
    C.need(read_R2_after(inputs, public, pending_row["after"]) == pending_row["complete_after"].encode("utf-8"),
           "complete pending profile")
    for pin in packet["candidate_body_roster"]:
        read_R2_after(inputs, public, pin)
    return rows


def regression_controls(package, public, native, parent):
    """Only the two confirmed old binding defects; never import or execute Runtime/admit."""
    results = []
    runtime = package["heptatorch/tensors.py"]
    old_pair = pair(parent["installed_package"]["heptatorch/profiles/training-source-spec.json"])
    lines = runtime.decode("utf-8").splitlines(keepends=True)
    selected = [index for index, line in enumerate(lines) if line.startswith("_SPEC = ")]
    C.need(len(selected) == 1, "exact original runtime assignment line")
    lines[selected[0]] = "_SPEC = " + repr(old_pair) + "\n"
    wrong_runtime = dict(package)
    wrong_runtime["heptatorch/tensors.py"] = "".join(lines).encode("utf-8")
    admit = package["heptatorch/_training_admit.py"]
    right_name = b"preserve3991-homes-local-dependency-first-mse-reductions-v1"
    wrong_name = b"preserve3997-homes-local-dependency-first-mse-reductions-v1"
    C.need(admit.count(right_name) == 1 and wrong_name not in admit,
           "one exact complete parent packing name")
    wrong_admit = dict(package)
    wrong_admit["heptatorch/_training_admit.py"] = admit.replace(right_name, wrong_name)
    for label, candidate, expected in (
            ("original-stale-SPEC", wrong_runtime, "RUNTIME_SPEC_WHOLE_IDENTITY"),
            ("original-wrong-parent-packing-name", wrong_admit, "ADMIT_PARENT_PACKING_IDENTITY")):
        try:
            check_bindings(candidate, public, native)
        except ValueError as error:
            C.need(str(error) == "Unified training source: " + expected,
                   "the original defect must fail its own actual binding predicate")
            results.append({"label": label, "classification": "EXPLICIT_NON_NATIVE_SOURCE",
                            "error_type": type(error).__name__, "complete_error": str(error),
                            "refused": True, "Runtime_or_admit_executed": False})
        else:
            raise ValueError("missing precise binding refusal: " + label)
    return results



def check_complete_parent_return(original_return, saved_raw, encode_original, retain_complete):
    """Compare all bytes from the pinned parent writer; retain before parsing or equality."""
    returned_raw = encode_original(original_return)
    retain_complete(returned_raw)
    saved_value = C.decode(saved_raw)
    C.need(type(original_return) is dict and type(saved_value) is dict
           and type(returned_raw) is bytes and returned_raw == saved_raw
           and original_return["schema"] == "heptatorch.training-unified.public-source-interface.v1"
           and original_return["status"] == PARENT_STATUS
           and original_return["actual_Python_SOURCE"] is True
           and original_return["actual_compiler"] is False
           and original_return["actual_Owner_started"] is False
           and original_return["actual_native"] is False
           and original_return["actual_Torch"] is False
           and original_return["old_image_qualification_transferred"] is False,
           "complete actual original parent encoded return equals its saved report")
    return {"comparison": "entire original parent encoder UTF8 bytes",
            "complete_return_identity": C.identity(returned_raw),
            "complete_saved_report_identity": C.identity(saved_raw),
            "strict_JSON_decode": True, "original_return_not_mutated": True}


def parent_return_serialization_controls(encode_original):
    """Finite NON_NATIVE controls of the actual comparison and pinned parent encoder."""
    original = dict(schema="heptatorch.training-unified.public-source-interface.v1",
        status=PARENT_STATUS, actual_Python_SOURCE=True, actual_compiler=False,
        actual_Owner_started=False, actual_native=False, actual_Torch=False,
        old_image_qualification_transferred=False,
        complete_boundary_controls={"complete_cases": [
            {"label": "F32", "complete_before": {"shape": (2, 2), "strides": (2, 1)},
             "exchanges": [[(18, 11)]]}]})
    raw = encode_original(original)
    decoded = C.decode(raw)
    C.need(decoded != original
           and type(original["complete_boundary_controls"]["complete_cases"][0]
                    ["complete_before"]["shape"]) is tuple,
           "actual parent boundary tuple-to-JSON-list counterexample")
    changed = C.decode(raw)
    changed["complete_boundary_controls"]["complete_cases"][0]["complete_before"]["shape"][0] = 3
    bad_flag = dict(original, actual_native=True)
    cases = [
        ("original-boundary-tuples", original, raw, False),
        ("JSON-native-container-input", decoded, encode_original(decoded), False),
        ("one-nested-field-changed", original, encode_original(changed), True),
        ("matching-bytes-with-native-flag", bad_flag, encode_original(bad_flag), True),
        ("duplicate-JSON-field", original, b'{"duplicate":1,"duplicate":2}\n', True),
        ("malformed-saved-JSON", original, b"{", True),
        ("same-value-different-complete-bytes", original, b" " + raw, True)]
    rows = []
    for label, value, saved, refusal in cases:
        retained = []
        error = None
        result = None
        try:
            result = check_complete_parent_return(value, saved, encode_original, retained.append)
        except ValueError as caught:
            error = {"type": type(caught).__name__, "message": str(caught),
                     "complete_traceback": traceback.format_exc()}
        C.need(len(retained) == 1 and retained[0] == encode_original(value),
               "complete encoded return retained before comparison/refusal")
        C.need((error is not None) is refusal, "exact parent serialization control outcome: " + label)
        rows.append({"label": label, "classification": "NON_NATIVE_SOURCE_SERIALIZATION",
                     "expected_refusal": refusal, "complete_original_encoded_utf8": retained[0].decode("utf-8"),
                     "complete_saved_utf8": saved.decode("utf-8"),
                     "comparison_result": result, "complete_error": error})
    C.need(type(original["complete_boundary_controls"]["complete_cases"][0]
                ["complete_before"]["shape"]) is tuple,
           "original parent-style tuple object remains unmodified")
    return {"schema": "heptatorch.public3997.parent-return-serialization-controls.v1",
            "status": "PASS_EXPLICIT_NON_NATIVE_SOURCE_SERIALIZATION", "cases": len(rows),
            "complete_cases": rows, "old_decoded_equality_counterexample_reproduced": True,
            "actual_native": False, "actual_Torch": False, "actual_Owner_started": False}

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

def check_original_loan(args, public, inputs, module_inputs):
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "new complete3997 SOURCE output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.public-installation-source.v1", "status": "FAIL",
              "actual_Python_SOURCE": True, "actual_compiler": False, "actual_native": False,
              "actual_Torch": False, "actual_Owner_started": False, "installation_executed": False,
              "native_qualification_granted": False, "old_image_qualification_transferred": False,
              "full_training_qualified": False}
    primary = None
    try:
        parent_pin = public["parent_SOURCE_gate"]["contract"]
        parent_raw = read(inputs, parent_pin)
        parent = C.decode(parent_raw)
        checker_pin = public["parent_SOURCE_gate"]["checker"]
        P = module_inputs.module(C.relative(ROOT, checker_pin["path"]), checker_pin,
                          "training3997_unchanged_parent3991_SOURCE")
        parent_output = output / "complete-parent3991-public-source"
        report["parent_SOURCE_attempted"] = {"contract": parent_pin, "checker": checker_pin,
                                             "output": str(parent_output), "returned": False}
        original_return = P.check(types.SimpleNamespace(
            contract_sha256=parent_pin["sha256"], output=parent_output))
        report["parent_SOURCE_attempted"]["returned"] = True
        original_return_raw = P.C.encode(original_return)
        report["complete_parent_original_return_before_report_read"] = {
            "identity": C.identity(original_return_raw),
            "complete_utf8": original_return_raw.decode("utf-8")}
        parent_report_path = parent_output / "source.json"
        parent_report_raw = inputs.read(parent_report_path)
        report["complete_parent_SOURCE_report"] = {
            "path": str(parent_report_path), "identity": C.identity(parent_report_raw)}
        def retain_parent_return(raw):
            path = output / "complete-parent3991-original-return.json"
            report["complete_parent_original_return"] = {
                "path": str(path), "identity": C.identity(raw),
                "encoder": public["basis_files"]["tests/public_tensor_training_f64_mse_main3908_v1/common.py"]}
            try:
                P.C.write_bytes(path, raw)
                del report["complete_parent_original_return_before_report_read"]
            except BaseException:
                report["complete_parent_original_return"]["complete_utf8_before_persistence_failure"] = raw.decode("utf-8")
                raise
        report["complete_parent_return_comparison"] = check_complete_parent_return(
            original_return, parent_report_raw, P.C.encode, retain_parent_return)
        report["parent_original_return_equals_complete_saved_report"] = True
        report["complete_parent_return_serialization_controls"] = parent_return_serialization_controls(P.C.encode)

        mapping = C.decode(read(inputs, public["source_native_consumer_map"]))
        source = C.decode(read(inputs, public["source_contract"]))
        package = {name: read(inputs, pin) for name, pin in public["installed_package"].items()}
        native = C.decode(package["heptatorch/profiles/training-native-source-contract.json"])
        validate(public, parent, mapping, source, native)
        compiled = []
        for path, pin in public["production_files"].items():
            if path.endswith(".py"):
                raw = read(inputs, pin)
                compile(raw, str(C.relative(ROOT, path)), "exec", dont_inherit=True, optimize=0)
                compiled.append({"path": path, "identity": C.identity(raw)})
        C.need(len(compiled) == 23, "all20 package Python plus installer/common/checker compiled")
        loan_packet = C.decode(read(inputs, public["loan_identity_successor"]))
        ancestor, historical, old_package, old_native, historical_reads = load_loan_ancestor(inputs, public, loan_packet)
        packet = C.decode(read(historical, ancestor["installation_derivation"]))
        derivations = replay_R2(historical, ancestor, packet)
        dependency_packet = C.decode(read(historical, ancestor["public_identity_successor"]))
        dependency_derivations = replay_reference_identity_successor(historical, ancestor, dependency_packet)
        loan_derivations = replay_loan_identity_successor(inputs, public, loan_packet, ancestor, historical)
        copied = []
        for name, pin in public["installed_package"].items():
            C.need(pin["path"] == PUBLIC + "/package/" + name, "new exact package path")
            if name not in CHANGED_PACKAGE:
                old_pin = parent["installed_package"][name]
                C.need(read(inputs, old_pin) == package[name]
                       and pair(old_pin) == pair(pin) and old_pin["blob_sha"] == pin["blob_sha"],
                       "complete unchanged parent package source")
                copied.append({"name": name, "before": old_pin, "after": pin})
        C.need(len(copied) == 16, "all16 whole unchanged package files")
        binding = check_bindings(package, public, native)
        installer_raw = read(inputs, public["production_files"][PUBLIC + "/install.py"])
        report["complete_installer_native_path"] = check_installer_native_path(installer_raw, public)
        report["complete_installer_path_refusal"] = installer_native_path_controls(installer_raw, public, ancestor)
        negative_controls = regression_controls(old_package, ancestor, old_native, parent)
        current_negative_controls = loan_binding_controls(package, public, native, ancestor)
        report.update(
            status="PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY",
            source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json", args.contract_identity)),
            source=SOURCE, source_population=COUNTS, probe_population=PROBE,
            complete_compiled_sources=compiled, complete_R2_derivations=derivations,
            complete_reference_identity_successor=dependency_derivations,
            complete_loan_identity_successor=loan_derivations,
            complete_historical_source_reads=historical_reads,
            complete_loan_binding_refusals=current_negative_controls,
            complete_unchanged_package_sources=copied, complete_binding_checks=binding,
            complete_binding_refusals=negative_controls,
            preserved_parent_obligations=public["preserved_parent_obligations"],
            new_image_actual_gates_pending=True,
            complete_inputs_after=inputs.recheck())
        return report
    except BaseException as error:
        primary = error
        report["complete_error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "source.json", report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("complete3997 SOURCE report persistence also failed: " + repr(secondary))
            else:
                raise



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

def check_scalar_bindings(package, public, native):
    SOURCE = public["candidate_source"]
    COUNTS = public["source_population"]
    PROBE = public["qualification_only_counts"]
    source_raw = package["heptatorch/profiles/training-source-spec.json"]
    source = C.decode(source_raw)
    pending = C.decode(package["heptatorch/profiles/training-runtime.json"])
    runtime = package["heptatorch/tensors.py"]
    admit = package["heptatorch/_training_admit.py"]
    C.need(literal_assignment(runtime, "_SPEC") == C.identity(source_raw),
           "RUNTIME_SPEC_WHOLE_IDENTITY")
    C.need(pending["spec"] == C.identity(source_raw), "PENDING_SPEC_WHOLE_IDENTITY")
    C.need(literal_packing(admit) == native["packing_strategy"], "ADMIT_PARENT_PACKING_IDENTITY")
    C.need(source["packing_strategy"] == public["packing_strategy"] == native["packing_strategy"],
           "complete current packing dictionary")
    C.need(source["source"] == public["candidate_source"] == native["candidate_source"] == SOURCE,
           "all3997 complete source identities")
    C.need(source["new_population"] == dict(COUNTS, probe_all_calls=PROBE["all_calls"],
                                           probe_external_calls=PROBE["external_calls"]),
           "all exact current and Owner-probe counts")
    C.need(source["profile"] == pending["profile"] == public["runtime_source_profile"]
           == native["profile"],
           "one current immutable native profile")
    C.need(source["schema"] == "heptatorch.public.training3997.source-spec.v1"
           and pending["schema"] == "heptatorch.public.training3997.runtime-profile.v1"
           and source["source_only"] is True and source["native_image"] is None
           and pending["activation"] is None and pending["native"] is None
           and native["native_execution_enabled"] is False
           and native["actual_source_qualification"] is None
           and native["actual_native_image"] is None,
           "SOURCE/pending/template remain unqualified")
    helpers = []
    for role, row in source["helper_sources"].items():
        name = "heptatorch/" + row["path"]
        C.need(name in package and C.identity(package[name]) == row["identity"],
               "exact whole Spec helper: " + role)
        helpers.append({"role": role, "name": name, "identity": row["identity"]})
    for name, expected in source["optimizer_sources"].items():
        C.need(C.identity(package["heptatorch/" + name]) == expected,
               "every exact optimizer source: " + name)
    optimizer = package["heptatorch/_optimizer/runtime.py"]
    C.need(literal_assignment(optimizer, "_SOURCE") == SOURCE
           and literal_assignment(optimizer, "_PUBLIC_PROFILE") == source["optimizer_public_profile"],
           "optimizer source and public profile")
    C.need(source["module_source"] == C.identity(package["heptatorch/nn.py"]),
           "complete nn implementation identity")
    template_name = "heptatorch/" + source["native_contract_template"]["path"]
    C.need(C.identity(package[template_name]) == source["native_contract_template"]["identity"]
           and C.decode(package[template_name]) == native,
           "complete immutable native template")
    for field, constant in (("f64_mse_mean", "_MSE_FUNCTION_COMPONENT"),
                            ("f64_mse_reductions", "_MSE_REDUCTIONS_COMPONENT"),
                            ("f64_mse_scalar_broadcast", "_MSE_SCALAR_BROADCAST_COMPONENT")):
        profile = source[field]
        C.need(profile == public[field] and profile["source"] == SOURCE
               and profile["function_component"] == literal_assignment(runtime, constant)
               and profile["effective_sum_lanes"] == 4 and profile["reference_threads"] == 1
               and profile["public_wire_lane_argument"] is False,
               "exact compiled MSE profile: " + field)
    C.need(source["f64_mse_mean"]["opcode"] == 16
           and source["f64_mse_reductions"]["opcode"] == 60121
           and source["f64_mse_reductions"]["reductions"] == {"none": 0, "sum": 2}
           and source["f64_mse_reductions"]["node_modes"] == {"mean": 0, "none": 1, "sum": 2},
           "original mean and strict new reduction wire modes")
    C.need(source["original_limits"]["strict_external_calls"] == 32768
           and source["original_limits"]["objects"] == 64
           and source["original_limits"]["stack_bytes"] == 8388608
           and source["original_limits"]["image_bytes"] == 16777216,
           "unchanged hard public/native limits")
    return {"complete_Spec": C.identity(source_raw), "complete_helpers": helpers,
            "optimizer_sources": source["optimizer_sources"], "source": SOURCE,
            "main_counts": COUNTS, "probe_counts": PROBE,
            "packing_strategy": native["packing_strategy"],
            "actual_native": False, "actual_Torch": False, "qualification_granted": False}



def validate_scalar(public, parent, mapping, source, native):
    SOURCE = public["candidate_source"]
    COUNTS = public["source_population"]
    PROBE = public["qualification_only_counts"]
    C.need(public["candidate_source"] == SOURCE and public["source_population"] == COUNTS
           and public["qualification_only_counts"] == PROBE
           and mapping["source"] == source["source"] == native["candidate_source"] == SOURCE
           and mapping["complete_counts"] == source["complete_counts"] == COUNTS
           and mapping["qualification_only_counts"] == source["qualification_only_counts"] == PROBE,
           "complete current SOURCE/native metadata")
    C.need(public["native_execution_enabled"] is False
           and public["actual_native_qualification"] is None
           and public["actual_Torch_qualification"] is None
           and public["old_image_qualification_transferred"] is False
           and public["full_training_qualified"] is False
           and public["full_Module_qualified"] is False
           and public["full_Optimizer_qualified"] is False,
           "no source declaration promotes actual qualification")
    C.need(public["parent_SOURCE_gate"]["contract"]["sha256"] == PARENT_CONTRACT_SHA
           and public["parent_SOURCE_gate"]["checker"]["sha256"] == PARENT_CHECKER_SHA
           and public["parent_SOURCE_gate"]["entry"] == "check"
           and public["parent_SOURCE_gate"]["expected_status"] == PARENT_STATUS,
           "unchanged actual parent SOURCE entry")
    C.need(public["complete_original_dtype_files"] == parent["complete_original_dtype_files"]
           and public["original_init"] == parent["original_init"]
           and len(public["complete_original_dtype_files"]) == 15,
           "all original dtype installation prerequisites")
    C.need(public["preserved_parent_obligations"] ==
           {key: parent[key] for key in PARENT_OBLIGATION_KEYS},
           "original135/126/21/shared populations and gates preserved")
    C.need(public["new_image_actual_gates_pending"] is True
           and public["SOURCE_gate_grants_native_or_Torch"] is False,
           "parent SOURCE cannot transfer image qualification")
    C.need(set(public["installed_package"]) == set(parent["installed_package"])
           and len(public["installed_package"]) == 23,
           "exact original23 installation names")
    C.need(public["native_contract"] == mapping["native_contract"]
           and public["source_contract"] == mapping["source_contract"]
           and public["complete_lowlevel_interface"] == mapping["source_interface"]
           and public["packing_strategy"] == native["packing_strategy"] == source["packing_strategy"],
           "complete exact current native/source dependencies")



def scalar_binding_controls(package, public, native, ancestor):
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
            check_scalar_bindings(candidate, public, native)
        except ValueError as error:
            C.need(str(error) == "Unified training source: " + expected,
                   "exact current predicate rejects the substituted binding")
            rows.append({"label": label, "classification": "EXPLICIT_NON_NATIVE_SOURCE",
                         "error_type": type(error).__name__, "complete_error": str(error),
                         "refused": True, "Runtime_or_admit_executed": False})
        else:
            raise ValueError("missing exact loan binding refusal: " + label)
    return rows





def check_scalar_profile(package, public):
    source = C.decode(package["heptatorch/profiles/training-source-spec.json"])
    profile = source["f64_mse_scalar_broadcast"]
    C.need(profile == public["f64_mse_scalar_broadcast"]
           and profile["schema"] == "heptatorch.f64-mse.scalar-broadcast-profile.v1"
           and profile["source"] == public["candidate_source"]
           and profile["function_component"] == literal_assignment(
               package["heptatorch/tensors.py"], "_MSE_SCALAR_BROADCAST_COMPONENT")
           and profile["profile_id"] == "x86-avx2-f64-mse-scalar-broadcast-ilp4-serial-v1"
           and profile["effective_sum_lanes"] == 4 and profile["reference_threads"] == 1
           and profile["dtype_code"] == 4 and profile["dtype_width"] == 8
           and profile["ranks"] == [0, 1, 2, 3, 4]
           and profile["contiguous"] is True and profile["max_numel"] == 16777216
           and profile["opcodes"] == {"mean": 16, "none_sum": 60121}
           and profile["node_kind"] == 63292
           and profile["node_modes"] == {"mean": 0, "none": 1, "sum": 2}
           and profile["scalar_gradient"] == "direct-expanded-MSE-gradient-then-fixed-sum"
           and profile["public_wire_lane_argument"] is False,
           "SCALAR_BROADCAST_EXACT_COMPILED_PROFILE")
    C.need(source["scope"] == public["scope"], "whole new scalar scope matches Spec")
    return {"complete_profile": profile, "Python_tensor_arithmetic": False,
            "general_nonscalar_broadcasting": False, "actual_native": False,
            "actual_Torch": False, "qualification_granted": False}


def scalar_profile_controls(package, public):
    import copy
    import json
    original = C.decode(package["heptatorch/profiles/training-source-spec.json"])
    rows = []
    for label, mutate in (
            ("scalar-profile-stale-source", lambda value: value["f64_mse_scalar_broadcast"].update(source=SOURCE)),
            ("scalar-profile-wrong-node-modes", lambda value: value["f64_mse_scalar_broadcast"].update(
                node_modes={"mean": 1, "none": 0, "sum": 2}))):
        spec = copy.deepcopy(original)
        mutate(spec)
        candidate = dict(package)
        candidate["heptatorch/profiles/training-source-spec.json"] = (
            json.dumps(spec, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        try:
            check_scalar_profile(candidate, public)
        except ValueError as error:
            C.need(str(error) == "Unified training source: SCALAR_BROADCAST_EXACT_COMPILED_PROFILE",
                   "exact scalar profile predicate refuses the substituted declaration")
            rows.append({"label": label, "classification": "EXPLICIT_NON_NATIVE_SOURCE",
                         "complete_error": str(error), "refused": True,
                         "Runtime_or_admit_executed": False})
        else:
            raise ValueError("missing scalar profile refusal: " + label)
    return rows


def check_original_scalar(args, public, inputs):
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "new complete scalar public SOURCE output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.public-installation-source.v1", "status": "FAIL",
              "actual_Python_SOURCE": True, "actual_compiler": False, "actual_native": False,
              "actual_Torch": False, "actual_Owner_started": False, "installation_executed": False,
              "native_qualification_granted": False, "old_image_qualification_transferred": False,
              "full_training_qualified": False}
    primary = None
    try:
        packet = C.decode(read(inputs, public["scalar_identity_successor"]))
        ancestor, historical, backing, redirects = load_scalar_ancestor(inputs, public, packet)
        parent_output = output / "complete-parent-loan-public-source"
        report["parent_loan_SOURCE_attempted"] = {
            "complete_original_contract": packet["parent_public_contract"],
            "complete_original_checker": public["scalar_original_afterimages"][
                TESTS + "/check_installation_source.py"],
            "entry": "check_original_loan", "output": str(parent_output), "returned": False,
            "history_adapter_executes_modules": False}
        original_return = check_original_loan(types.SimpleNamespace(
            output=parent_output, contract_identity=packet["parent_public_contract"]["original"]),
            ancestor, historical, backing)
        report["parent_loan_SOURCE_attempted"]["returned"] = True
        original_return_raw = C.encode(original_return)
        report["complete_parent_loan_original_return_before_persistence"] = {
            "identity": C.identity(original_return_raw),
            "complete_utf8": original_return_raw.decode("utf-8")}
        original_path = output / "complete-parent-loan-original-return.json"
        report["complete_parent_loan_original_return"] = {
            "path": str(original_path), "identity": C.identity(original_return_raw)}
        C.write_bytes(original_path, original_return_raw)
        del report["complete_parent_loan_original_return_before_persistence"]
        saved_path = parent_output / "source.json"
        saved_raw = backing.read(saved_path)
        C.decode(saved_raw)
        report["complete_parent_loan_SOURCE_report"] = {
            "path": str(saved_path), "identity": C.identity(saved_raw)}
        C.need(saved_raw == original_return_raw, "whole original encoded loan SOURCE return equals saved report")
        frozen_return = C.decode(original_return_raw)
        C.need(frozen_return["status"] == "PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY"
               and frozen_return["source"] == ancestor["candidate_source"]
               and frozen_return["native_qualification_granted"] is False
               and frozen_return["actual_native"] is False,
               "complete original loan SOURCE succeeded without image qualification")
        report["parent_original_return_equals_complete_saved_report"] = True
        derivations = replay_scalar_identity_successor(inputs, public, packet, ancestor, historical)
        mapping = C.decode(read(inputs, public["source_native_consumer_map"]))
        source = C.decode(read(inputs, public["source_contract"]))
        parent = C.decode(read(inputs, public["parent_SOURCE_gate"]["contract"]))
        package = {name: read(inputs, pin) for name, pin in public["installed_package"].items()}
        native = C.decode(package["heptatorch/profiles/training-native-source-contract.json"])
        validate_scalar(public, parent, mapping, source, native)
        compiled = []
        for path, pin in public["production_files"].items():
            if path.endswith(".py"):
                raw = read(inputs, pin)
                compile(raw, str(C.relative(ROOT, path)), "exec", dont_inherit=True, optimize=0)
                compiled.append({"path": path, "identity": C.identity(raw)})
        C.need(len(compiled) == 23, "all current20 package Python plus installer/common/checker compiled")
        binding = check_scalar_bindings(package, public, native)
        scalar_profile = check_scalar_profile(package, public)
        installer_raw = read(inputs, public["production_files"][PUBLIC + "/install.py"])
        report["complete_installer_native_path"] = check_installer_native_path(installer_raw, public)
        report["complete_installer_path_refusal"] = installer_native_path_controls(installer_raw, public, ancestor)
        current_refusals = scalar_binding_controls(package, public, native, ancestor)
        profile_refusals = scalar_profile_controls(package, public)
        report.update(
            status="PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY",
            source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json", args.contract_identity)),
            source=public["candidate_source"], source_population=public["source_population"],
            probe_population=public["qualification_only_counts"],
            complete_compiled_sources=compiled, complete_scalar_identity_successor=derivations,
            complete_scalar_binding_checks=binding, complete_scalar_profile=scalar_profile,
            complete_scalar_binding_refusals=current_refusals,
            complete_scalar_profile_refusals=profile_refusals,
            complete_historical_source_reads=redirects,
            complete_historical_inputs_after=backing.recheck(),
            preserved_parent_obligations=public["preserved_parent_obligations"],
            new_image_actual_gates_pending=True, complete_inputs_after=inputs.recheck())
        return report
    except BaseException as error:
        primary = error
        report["complete_error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "source.json", report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("complete scalar public SOURCE report persistence also failed: " + repr(secondary))
            else:
                raise



def load_view44_ancestor(inputs, public, packet):
    """Read exact historical bytes from declared physical aliases; execute no adapter module."""
    C.need(packet["schema"] == "heptatorch.mse-scalar-view44.public-identity-successor.v1"
           and packet["actual_CPython"] is False and packet["actual_native"] is False
           and packet["actual_Torch"] is False, "exact scalar SOURCE-only identity successor")
    parent = packet["parent_public_contract"]
    C.need(parent["original"]["path"] == PUBLIC + "/contract.json"
           and parent["physical"]["path"] != parent["original"]["path"]
           and all(parent["physical"][key] == parent["original"][key]
                   for key in ("blob_sha", "bytes", "sha256")),
           "complete scalar parent contract alias")
    ancestor = C.decode(read(inputs, parent["physical"]))
    aliases = public["view44_original_afterimages"]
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
    class ExactView44AncestorInputs:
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
            raise ValueError("view44 historical SOURCE adapter cannot execute modules")
        def recheck(self):
            return backing.recheck()
    historical = ExactView44AncestorInputs()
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


def permute_runtime_functional_inverse(inputs, public, packet, core, before, row):
    """Verify the fixed six functional edits and preserve the five original identity edits."""
    import json
    expected_profile = json.loads(r'''{"schema":"heptatorch.public.permute-source-profile.v1","runtime_component":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/complete-runtime-functional-component.json","blob_sha":"6419c9b89bd641bd552d940abc7ea2393569400a","bytes":261627,"sha256":"8d8f89baef9482a416f4bb08f8db40ce7daf91f5216797e5734cd94a1d8f8acb"},"HIA_component":{"path":"continuation/f64_permute_v1/r8-source-rebase-v1/rebased-function-component.json","blob_sha":"7ae3ccb310372dc6c1bd2b383052c59956ff43d9","bytes":81427,"sha256":"7d7d1a0a81ab81a6702605c930163cc8603189759e4462f4e504b51196613d07"},"source":{"bytes":13330061,"sha256":"d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1"},"source_snapshot":"1ebef4628e0cc59b9d06803c79077cc79edc4188","opcode":116,"info_opcode":93,"dtype_codes":[0,4],"ranks":[0,1,2,3,4],"actual_native":false,"actual_Torch":false,"qualification":false}''')
    profile_pin = json.loads(r'''{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/profile.json","blob_sha":"bd9de22d10cd5cb36829c7a21084393c6696debe","bytes":1043,"sha256":"a75cd3c20843ced1e1eee060005197fdeec5984376c431d1f98bd0f668230786"}''')
    expected_edits = json.loads(r'''[{"label":"Tensor.permute","offset":12519,"kind":"whole-method-insertion","before":{"blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"after":{"blob_sha":"39a745add1341f20d4374283619089754a28c385","bytes":169,"sha256":"7ea4fbf92ebbca4ebf3956fcd4596d094ed16bd0c2a337b979e114c780b384ee"}},{"label":"Runtime._permute","offset":76366,"kind":"whole-method-insertion","before":{"blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"after":{"blob_sha":"baac0635060715fbd65a76aa3cabda7fe7d0c095","bytes":1856,"sha256":"874f5c8cb2f9d862f730a379a43757663c1df14ab6a762b227b89cd83888c41c"}},{"label":"Tensor._permute_grad-slot","offset":5680,"kind":"unique-literal-marker","before":{"blob_sha":"247c5a77531f54a12a6453e61abb802642979fe6","bytes":53,"sha256":"343b21b1e90873f481d9b70f1c666375d9a022baed1f03846a80226b736ea58e"},"after":{"blob_sha":"573ec8d579c15e442d07d0f683b12eec184160de","bytes":70,"sha256":"5aa835716e48280c7da5a51d7758491036936aa6f102e74a34acd20d09d1b569"}},{"label":"Tensor._permute_grad-default-false","offset":6213,"kind":"unique-literal-marker","before":{"blob_sha":"0f79260879ad1708b56f217c5030880e61dee09a","bytes":58,"sha256":"a3cafe778e7eb3eb60b861acb69bf12dfcfcbecb59a1d9aa5124490e86717350"},"after":{"blob_sha":"ff6232be9e79cd32407fdf09778b465715291cea","bytes":85,"sha256":"bcb90cbd7c9f27039a4b1fc41527987e46aba490e8427d49c64761740e923ad1"}},{"label":"Runtime._retain_grad-admission","offset":51183,"kind":"unique-literal-marker","before":{"blob_sha":"d87ae6fae360f221fd20bf6d66579a8ec923664c","bytes":62,"sha256":"69d11e1fa92eafae35c0fbaeed77cbce63afa3ad32aaadea710738b10b1e57e3"},"after":{"blob_sha":"c3b274cf2bb0f3b329b53bc933f846cac850ca34","bytes":110,"sha256":"c2b54f0ca3a96cf7ac7247c196ac478234ea784d52c1f9aaa1d83f818c12bc36"}},{"label":"Runtime._permute-grad-mark","offset":77843,"kind":"unique-literal-marker","before":{"blob_sha":"01970a7dd734a6db853c3354b53cfbc712940dfc","bytes":167,"sha256":"07b3a30fe1b6ee69627a07f03d8472e4e4e6c847b1c469fa6bfe20e71a9e7928"},"after":{"blob_sha":"e5f389e56b7a5db66eeb860cecce0084a26fc131","bytes":267,"sha256":"049d85313a092a95af95a73cfc4e6b6a817ff2ab856fdfb9f6691b77c808b199"}}]''')
    original_literals = json.loads(r'''["_SPEC = {\"bytes\":21144,\"sha256\":\"545367cf07144fd0cdfc39da9876272df279695722e1a172a57c18f7645aee0a\"}","spec[\"profile\"] == \"main3908-unified-f64-mse-scalar-broadcast-native-v1\"","spec[\"source\"] == {\"bytes\":13271231,\"sha256\":\"2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e\"}","self._proof[\"actual_ELF_relocation_rows_per_cold\"] == 32455","self._proof[\"all_source_call_sites\"] == 45141"]''')
    before_identity = json.loads(r'''{"blob_sha":"6205fabaee6be9c4ce015424640de128fce3c664","bytes":121265,"sha256":"f8966021f1b913417296e9a931bef3c7c9a2442a43592d7cd85f602e288b1895"}''')
    after_identity = json.loads(r'''{"blob_sha":"8545393982785a26be8a4e437047f57e2a0419f7","bytes":123482,"sha256":"79b07059f5b6222fe0ec41c21d914c1ad61434b3c2beaf592a4bde8c01570731"}''')
    C.need(public.get("permute_profile") == expected_profile
           and packet.get("permute_profile") == expected_profile
           and core.get("permute_profile") == expected_profile
           and packet.get("Runtime_numerical_methods_changed") is True,
           "one fixed explicit public/core/packet permute SOURCE profile")
    C.need(core.get("permute_profile_declaration") == profile_pin
           and public["basis_files"].get(profile_pin["path"]) == profile_pin
           and C.decode(read(inputs, profile_pin)) == expected_profile,
           "whole fixed physical permute profile declaration")
    component_pin = expected_profile["runtime_component"]
    hia_pin = expected_profile["HIA_component"]
    C.need(row["role"] == "runtime"
           and row["method"] == "permute-functional-then-literal"
           and row["before"]["path"] == PUBLIC + "/package/heptatorch/tensors.py"
           and row["after"]["path"] == row["before"]["path"]
           and row.get("functional_component") == component_pin
           and public["basis_files"].get(component_pin["path"]) == component_pin
           and public["basis_files"].get(hia_pin["path"]) == hia_pin,
           "explicit Runtime role and both complete fixed functional components")
    source = C.decode(read(inputs, public["source_contract"]))
    C.need(source["source"] == public["candidate_source"] == expected_profile["source"]
           and source["permute_component"] == hia_pin,
           "actual complete current SOURCE and authored HIA permute component join")
    hia = C.decode(read(inputs, hia_pin))
    C.need(hia["schema"] == "heptatorch.native-permute.complete-function-component.v1"
           and hia["source_only"] is True and hia["public_opcode"] == 116
           and len(hia["complete_replacements"]) == 6
           and hia["complete_additions"] == [] and hia["moves"] == [],
           "whole six-function HIA component without additions or moves")
    component = C.decode(read(inputs, component_pin))
    C.need(component["schema"] == "heptatorch.public.permute-runtime-functional-component.v1"
           and component["source_only"] is True
           and component["actual_CPython"] is False and component["actual_native"] is False
           and component["actual_Torch"] is False and component["qualification"] is False
           and component["source_runtime_path"] == row["before"]["path"]
           and component["HIA_component"] == hia_pin
           and component["source_snapshot"] == expected_profile["source_snapshot"]
           and component["complete_identity_and_functional_commutation"] is True,
           "exact SOURCE-only frontend functional component and complete commutation")
    def exact(text, identity, label):
        C.need(type(text) is str and type(identity) is dict
               and set(identity) == {"blob_sha", "bytes", "sha256"},
               "complete text and three-field identity: " + label)
        raw = text.encode("utf-8")
        C.need(C.identity(raw) == pair(identity)
               and git_identity(raw) == identity["blob_sha"],
               "whole fixed frontend bytes: " + label)
    C.need(component["before"] == before
           and component["before_identity"] == before_identity
           and component["after_identity"] == after_identity
           and row.get("functional_after") == after_identity,
           "whole scalar Runtime before and separate functional intermediate")
    exact(before, before_identity, "scalar Runtime before")
    exact(component["after"], after_identity, "six-edit functional intermediate")
    edits = component["edits"]
    C.need(type(edits) is list and len(edits) == 6, "exact six declared Runtime functional edits")
    current = before
    for edit, expected in zip(edits, expected_edits):
        C.need(type(edit) is dict
               and set(edit) == {"label", "offset", "before", "after", "kind"}
               and edit["label"] == expected["label"]
               and type(edit["offset"]) is int and edit["offset"] == expected["offset"]
               and edit["kind"] == expected["kind"],
               "fixed six-edit Runtime role, order, offset and kind")
        exact(edit["before"], expected["before"], edit["label"] + " before")
        exact(edit["after"], expected["after"], edit["label"] + " after")
        start = edit["offset"]
        C.need(0 <= start <= len(current)
               and current[start:start + len(edit["before"])] == edit["before"]
               and (not edit["before"] or current.count(edit["before"]) == 1),
               "exact whole Runtime functional before span")
        current = current[:start] + edit["after"] + current[start + len(edit["before"]):]
    C.need(current == component["after"], "whole six-edit functional Runtime forward equality")
    inverse = current
    for edit in reversed(edits):
        start = edit["offset"]
        C.need(inverse[start:start + len(edit["after"])] == edit["after"]
               and inverse.count(edit["after"]) == 1,
               "exact whole Runtime functional inverse span")
        inverse = inverse[:start] + edit["before"] + inverse[start + len(edit["after"]):]
    C.need(inverse == before, "complete original scalar Runtime inverse after all six edits")
    literals = row["literal_edits"]
    C.need(type(literals) is list and len(literals) == 5,
           "exact five original Runtime identity and admission edits")
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    spec = public["installed_package"]["heptatorch/profiles/training-source-spec.json"]
    expected_after = [
        "_SPEC = " + compact(pair(spec)),
        'spec["profile"] == ' + compact(public["runtime_source_profile"]),
        'spec["source"] == ' + compact(public["candidate_source"]),
        'self._proof["actual_ELF_relocation_rows_per_cold"] == ' + str(public["source_population"]["external_calls"]),
        'self._proof["all_source_call_sites"] == ' + str(public["source_population"]["all_calls"])]
    for edit, old, new in zip(literals, original_literals, expected_after):
        C.need(type(edit) is dict and set(edit) == {"before", "after", "occurrences"}
               and type(edit["occurrences"]) is int and edit["occurrences"] == 1
               and edit["before"] == old and edit["after"] == new,
               "only original five exact current identity and admission replacements")
    return current


def owner_event_retention_inverse(inputs, public, packet, core, after, row):
    """Verify the one terminal-history producer repair before replaying all original derivations."""
    import json
    expected_pin = json.loads(r'''{"path":"continuation/terminal_event_readback_v1/r9-producer-fix-v1/complete-producer-component.json","blob_sha":"d9eb9010685c15e49b88bf9a5b05fe0933db823f","bytes":268156,"sha256":"0714970f4117fd55837d94a58253410342dbb558589e968d55e66dff9fe9341e"}''')
    expected_before = json.loads(r'''{"blob_sha":"5d6cc8a6ac7b5b23e36173f5656c37974866fb8b","bytes":123479,"sha256":"100279bf08f18ce174c55a939d890b7339199ab568a615b4f925fd9162500d51"}''')
    expected_after = json.loads(r'''{"blob_sha":"49f9113ece098da52cabaa15c5c8dd61de3b093d","bytes":123475,"sha256":"09527f7bc985d8b6b9ca862d332d9bbbe98c4249f10a82845e030c474c1438b2"}''')
    C.need(public.get("owner_event_retention_component") == expected_pin
           and packet.get("owner_event_retention_component") == expected_pin
           and core.get("owner_event_retention_component") == expected_pin
           and row.get("owner_event_retention_component") == expected_pin
           and public["basis_files"].get(expected_pin["path"]) == expected_pin,
           "one fixed complete event-history producer component across all declarations")
    C.need(row["role"] == "runtime"
           and row["method"] == "permute-functional-then-literal-then-owner-event-retention"
           and row["after"]["path"] == row["before"]["path"] == PUBLIC + "/package/heptatorch/tensors.py",
           "only the explicit Runtime terminal-history derivation")
    component = C.decode(read(inputs, expected_pin))
    C.need(component["schema"] == "heptatorch.public.runtime.complete-terminal-event-readback-component.v1"
           and component["canonical_parent_commit"] == "733e7584fff786672a54113f47311aba4a550fc0"
           and component["intended_production_path"] == row["after"]["path"]
           and component["before"] == expected_before and component["after"] == expected_after
           and component["actual_CPython"] is False and component["actual_native"] is False
           and component["actual_Torch"] is False and component["numeric_qualification"] is False,
           "fixed complete original producer repair and its unexecuted qualification")
    old = 'events = proof.pop("complete_request_events")'
    new = 'events = proof["complete_request_events"]'
    parent = component["complete_before"]
    C.need(type(parent) is str and type(after) is str
           and component["complete_after"] == after
           and C.identity(parent.encode("utf-8")) == pair(expected_before)
           and git_identity(parent.encode("utf-8")) == expected_before["blob_sha"]
           and C.identity(after.encode("utf-8")) == pair(expected_after)
           and git_identity(after.encode("utf-8")) == expected_after["blob_sha"],
           "whole fixed Runtime parent and repaired source bytes")
    C.need(component["unique_literal_edits"] == [
               {"before": old, "after": new, "count": 1, "source_byte_offset": 28923}]
           and parent.count(old) == 1 and after.count(new) == 1
           and parent.encode("utf-8").find(old.encode("utf-8")) == 28923
           and parent.replace(old, new) == after
           and after.replace(new, old) == parent,
           "only the one exact destructive-pop to nondestructive-index producer repair")
    C.need(component["original_journal_bytes_and_history_validation_unchanged"] is True
           and component["original_consumer_complete_object_equality_unchanged"] is True
           and component["all_source_native_image_and_numerical_commands_unchanged"] is True,
           "existing event-history, image-admission and numerical predicates retained")
    parent_row = dict(row)
    parent_row.pop("owner_event_retention_component")
    parent_row["method"] = "permute-functional-then-literal"
    parent_row["after"] = dict(path=row["after"]["path"], complete_utf8=parent, **expected_before)
    return parent, parent_row


def source_import_order_identity_inverse(inputs, public, packet, core, after, row):
    """Reverse the one fixed SPEC identity change before the unchanged producer and permute proofs."""
    import json
    expected_pin = json.loads(r'''{"path":"continuation/f64_permute_v1/import-order-correction-v1/public-identity-v1/complete-runtime-source-identity-component.json","blob_sha":"e9d169cb257b3651fb0650e6c9f15a4054874f31","bytes":327228,"sha256":"889b6d88e3abd997b71bb3226f7b8da6b0b2ebea2dd6e316ab2ce36d17839bd6"}''')
    expected_before = json.loads(r'''{"blob_sha":"49f9113ece098da52cabaa15c5c8dd61de3b093d","bytes":123475,"sha256":"09527f7bc985d8b6b9ca862d332d9bbbe98c4249f10a82845e030c474c1438b2"}''')
    expected_spec_before = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"93edd16cd314cc5ddd1fd4d71d70bb9171f11e81","bytes":28872,"sha256":"12b94899a3ae81d9df9bc7a5059c3efd00447092d12849ffc0bdd8094272da44"}''')
    expected_source = json.loads(r'''{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"}''')
    expected_snapshot = "a24b1caec67232f57cc04624359bfe0aac4e1707"
    field = "source_import_order_identity_component"
    method = "permute-functional-then-literal-then-owner-event-retention-then-source-identity"
    C.need(public.get(field) == packet.get(field) == core.get(field) == row.get(field) == expected_pin
           and public["basis_files"].get(expected_pin["path"]) == expected_pin,
           "one fixed complete source identity component across every declaration")
    C.need(row["role"] == "runtime" and row["method"] == method
           and row["after"]["path"] == row["before"]["path"] == PUBLIC + "/package/heptatorch/tensors.py",
           "only the explicitly declared Runtime SPEC identity tail")
    component = C.decode(read(inputs, expected_pin))
    C.need(component["schema"] == "heptatorch.public.runtime.source-import-order-identity-component.v1"
           and component["canonical_parent_commit"] == "6db683cf0d09b29b0ae16fd56ebdf4c7956c7868"
           and component["SOURCE_snapshot"] == expected_snapshot
           and component["source_after"] == expected_source == public["source_contract"]
           and component["native_after"] == public["native_contract"]
           and component["map_after"] == public["source_native_consumer_map"]
           and component["before"] == expected_before
           and component["spec_before"] == expected_spec_before
           and component["actual_CPython"] is False and component["actual_native"] is False
           and component["actual_Torch"] is False and component["qualification"] is False,
           "exact source snapshot and immutable pure identity component")
    spec_pin = public["installed_package"]["heptatorch/profiles/training-source-spec.json"]
    C.need(component["spec_after"] == spec_pin
           and component["after"] == {k:row["after"][k] for k in ("blob_sha","bytes","sha256")},
           "complete current Runtime and installed specification identities")
    def exact(text, pin, label):
        C.need(type(text) is str and C.identity(text.encode("utf-8")) == pair(pin)
               and git_identity(text.encode("utf-8")) == pin["blob_sha"],
               "complete fixed identity bytes: " + label)
    parent = component["complete_before"]
    exact(parent, expected_before, "original event-retaining Runtime")
    exact(after, component["after"], "current Runtime")
    C.need(component["complete_after"] == after, "whole current Runtime equals fixed component")
    old_spec_raw, new_spec_raw = component["complete_spec_before"], component["complete_spec_after"]
    exact(old_spec_raw, expected_spec_before, "original installed specification")
    exact(new_spec_raw, spec_pin, "current installed specification")
    C.need(read(inputs, spec_pin) == new_spec_raw.encode("utf-8"),
           "current complete specification is physically read")
    old_spec, new_spec = C.decode(old_spec_raw.encode("utf-8")), C.decode(new_spec_raw.encode("utf-8"))
    expected_paths = [
        ["native_contract_template", "identity"],
        ["complete_lowlevel_interface"],
        ["publication", "own_MSE_source_contract"],
        ["publication", "view44_SOURCE", "complete_interface"],
        ["publication", "view44_SOURCE", "source_interface"]]
    expected_values = [pair(public["native_template"]), public["source_native_consumer_map"],
        public["source_contract"], public["source_native_consumer_map"], public["complete_lowlevel_interface"]]
    edits = component["complete_spec_field_edits"]
    C.need(type(edits) is list and [e["path"] for e in edits] == expected_paths
           and old_spec["source"] == new_spec["source"] == component["unchanged_source"]
               == public["candidate_source"],
           "only five fixed specification identity fields and unchanged HIA source")
    json_text = lambda value: json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    C.need(json_text(old_spec) == old_spec_raw, "whole original specification writer")
    value = C.decode(old_spec_raw.encode("utf-8"))
    for edit, wanted in zip(edits, expected_values):
        parent_value = value
        for key in edit["path"][:-1]:
            C.need(type(parent_value) is dict and key in parent_value, "existing specification parent")
            parent_value = parent_value[key]
        key = edit["path"][-1]
        C.need(type(parent_value) is dict and key in parent_value
               and parent_value[key] == edit["before"] and edit["after"] == wanted,
               "exact specification identity before and current binding")
        parent_value[key] = edit["after"]
    C.need(json_text(value) == new_spec_raw, "complete specification forward with no other changes")
    for edit in reversed(edits):
        parent_value = value
        for key in edit["path"][:-1]:
            parent_value = parent_value[key]
        key = edit["path"][-1]
        C.need(parent_value[key] == edit["after"], "exact specification inverse after")
        parent_value[key] = edit["before"]
    C.need(json_text(value) == old_spec_raw, "whole specification identity inverse")
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    old, new = "_SPEC = " + compact(pair(expected_spec_before)), "_SPEC = " + compact(pair(spec_pin))
    literal = component["unique_literal_edits"]
    offset = parent.encode("utf-8").find(old.encode("utf-8"))
    C.need(literal == [dict(before=old, after=new, occurrences=1, source_byte_offset=offset)]
           and type(literal[0]["occurrences"]) is int and type(literal[0]["source_byte_offset"]) is int
           and offset >= 0 and parent.count(old) == 1 and after.count(new) == 1
           and parent.replace(old, new, 1) == after and after.replace(new, old, 1) == parent,
           "only one precise SPEC constant update; additional method or SPEC edits are rejected")
    parent_row = dict(row)
    parent_row.pop(field)
    parent_row["method"] = "permute-functional-then-literal-then-owner-event-retention"
    parent_row["after"] = dict(path=row["after"]["path"], complete_utf8=parent, **expected_before)
    # Restore only the fixed SPEC declaration for the five-edit historical inverse.
    parent_public = dict(public)
    parent_public["installed_package"] = dict(public["installed_package"])
    parent_public["installed_package"]["heptatorch/profiles/training-source-spec.json"] = expected_spec_before
    spec_key = "heptatorch/profiles/training-source-spec.json"
    C.need({k:v for k,v in parent_public.items() if k != "installed_package"}
               == {k:v for k,v in public.items() if k != "installed_package"}
           and dict(parent_public["installed_package"], **{spec_key:spec_pin}) == public["installed_package"]
           and parent_public["installed_package"][spec_key] == expected_spec_before,
           "historical inverse view restores exactly the fixed original SPEC identity and nothing else")
    return parent, parent_row, parent_public


def replay_view44_identity_successor(inputs, public, packet, ancestor, historical):
    import json
    allowed = {"candidate_source", "source_population", "qualification_only_counts", "packing_strategy",
               "runtime_source_profile", "source_native_consumer_map", "complete_lowlevel_interface",
               "source_contract", "native_contract", "native_template", "runtime_source",
               "installed_package", "production_files", "basis_files", "source_parents",
               "f64_mse_mean", "f64_mse_reductions", "optimizer_sources", "current_SOURCE_interface",
               "f64_mse_scalar_broadcast", "view44_identity_successor",
               "view44_original_afterimages", "permute_profile", "owner_event_retention_component",
               "source_import_order_identity_component"}
    C.need({key:value for key,value in ancestor.items() if key not in allowed}
           == {key:value for key,value in public.items() if key not in allowed},
           "all previous numerical populations and other obligations remain unchanged")
    for key in ("f64_mse_mean", "f64_mse_reductions", "f64_mse_scalar_broadcast"):
        C.need(dict(ancestor[key], source=public["candidate_source"]) == public[key],
               "original fixed MSE component remains exact: " + key)
    core = C.decode(read(inputs, packet["core_component"]))
    checker = C.decode(read(inputs, packet["checker_component"]))
    C.need(core["schema"] == "heptatorch.mse-scalar-view44.public-core-successor.v1"
           and core["actual_CPython"] is False and core["actual_native"] is False
           and core["actual_Torch"] is False and core["qualification"] is False
           and len(core["complete_files"]) == 7,
           "complete seven-source bound scalar core")
    C.need(checker["schema"] == "heptatorch.mse-scalar-view44.public-checker-successor.v1"
           and len(checker["complete_files"]) == 1,
           "one complete checker successor")
    C.need(core["source"] == public["candidate_source"]
           and core["source_population"] == public["source_population"]
           and core["probe_population"] == public["qualification_only_counts"]
           and core["native_contract"] == public["native_contract"]
           and core["source_contract"] == public["source_contract"]
           and core["consumer_map"] == public["source_native_consumer_map"],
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
               and path in public["view44_original_afterimages"]
               and read(historical, row["before"]) == before.encode("utf-8")
               and read(inputs, row["after"]) == after.encode("utf-8")
               and public["production_files"][path]["blob_sha"] == row["after"]["blob_sha"],
               "complete scalar original and current physical source")
        seen.add(path)
        method = row["method"]
        if method == "literal":
            scalar_literal_forward_inverse(before, after, row["literal_edits"])
        elif method == "functional-runtime-then-literal":
            raise ValueError("view44 identity successor cannot change Runtime numerical methods")
        elif method == "permute-functional-then-literal":
            middle = permute_runtime_functional_inverse(inputs, public, packet, core, before, row)
            scalar_literal_forward_inverse(middle, after, row["literal_edits"])
        elif method == "permute-functional-then-literal-then-owner-event-retention":
            parent, parent_row = owner_event_retention_inverse(inputs, public, packet, core, after, row)
            middle = permute_runtime_functional_inverse(inputs, public, packet, core, before, parent_row)
            scalar_literal_forward_inverse(middle, parent, row["literal_edits"])
        elif method == "permute-functional-then-literal-then-owner-event-retention-then-source-identity":
            parent, parent_row, parent_public = source_import_order_identity_inverse(
                inputs, public, packet, core, after, row)
            intermediate, intermediate_row = owner_event_retention_inverse(
                inputs, parent_public, packet, core, parent, parent_row)
            middle = permute_runtime_functional_inverse(
                inputs, parent_public, packet, core, before, intermediate_row)
            scalar_literal_forward_inverse(middle, intermediate, intermediate_row["literal_edits"])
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
    C.need(seen == set(public["view44_original_afterimages"]), "all eight scalar source successors")
    identity_rows = [row for row in core["complete_files"] + checker["complete_files"]
                     if row["method"] == "permute-functional-then-literal-then-owner-event-retention-then-source-identity"]
    if "source_import_order_identity_component" in public:
        C.need(len(identity_rows) == 1 and identity_rows[0]["role"] == "runtime"
               and public["source_import_order_identity_component"] == core.get("source_import_order_identity_component")
               == packet.get("source_import_order_identity_component") == identity_rows[0].get("source_import_order_identity_component"),
               "one complete explicitly declared source identity Runtime tail")
    else:
        C.need(not identity_rows and "source_import_order_identity_component" not in core
               and "source_import_order_identity_component" not in packet,
               "older Runtime derivations have no undeclared source identity tail")
    event_rows = [row for row in core["complete_files"] + checker["complete_files"]
                  if row["method"] in ("permute-functional-then-literal-then-owner-event-retention",
                                       "permute-functional-then-literal-then-owner-event-retention-then-source-identity")]
    if "owner_event_retention_component" in public:
        C.need(len(event_rows) == 1 and event_rows[0]["role"] == "runtime"
               and public["owner_event_retention_component"] == core.get("owner_event_retention_component")
               == packet.get("owner_event_retention_component") == event_rows[0].get("owner_event_retention_component"),
               "one complete explicitly declared event-history Runtime repair")
    else:
        C.need(not event_rows and "owner_event_retention_component" not in core
               and "owner_event_retention_component" not in packet,
               "original Runtime derivation has no undeclared event-history repair")
    permute_rows = [row for row in core["complete_files"] + checker["complete_files"]
                    if row["method"] in ("permute-functional-then-literal",
                                         "permute-functional-then-literal-then-owner-event-retention",
                                         "permute-functional-then-literal-then-owner-event-retention-then-source-identity")]
    if "permute_profile" in public:
        C.need(len(permute_rows) == 1 and permute_rows[0]["role"] == "runtime"
               and public["permute_profile"] == core.get("permute_profile") == packet.get("permute_profile")
               and packet.get("Runtime_numerical_methods_changed") is True,
               "one complete explicitly declared permute Runtime derivation")
    else:
        C.need(not permute_rows and "permute_profile" not in core and "permute_profile" not in packet
               and packet.get("Runtime_numerical_methods_changed") is False,
               "original identity-only successor retains its numerical-method refusal")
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
    return {"complete_successor": public["view44_identity_successor"],
            "complete_parent_public_contract": packet["parent_public_contract"],
            "complete_eight_body_derivations": rows,
            "complete_seventeen_unchanged_members": unchanged,
            "actual_native": False, "actual_Torch": False}

def check(args):
    public, inputs = C.sources(args.contract_sha256)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "new complete view44 public SOURCE output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.public-installation-source.v1", "status": "FAIL",
              "actual_Python_SOURCE": True, "actual_compiler": False, "actual_native": False,
              "actual_Torch": False, "actual_Owner_started": False, "installation_executed": False,
              "native_qualification_granted": False, "old_image_qualification_transferred": False,
              "full_training_qualified": False}
    primary = None
    try:
        packet = C.decode(read(inputs, public["view44_identity_successor"]))
        ancestor, historical, backing, redirects = load_view44_ancestor(inputs, public, packet)
        parent_output = output / "complete-parent-scalar-public-source"
        report["parent_scalar_SOURCE_attempted"] = {
            "complete_original_contract": packet["parent_public_contract"],
            "complete_original_checker": public["view44_original_afterimages"][
                TESTS + "/check_installation_source.py"],
            "entry": "check_original_scalar", "output": str(parent_output), "returned": False,
            "history_adapter_executes_modules": False}
        original_return = check_original_scalar(types.SimpleNamespace(
            output=parent_output, contract_identity=packet["parent_public_contract"]["original"]),
            ancestor, historical)
        report["parent_scalar_SOURCE_attempted"]["returned"] = True
        original_return_raw = C.encode(original_return)
        report["complete_parent_scalar_original_return_before_persistence"] = {
            "identity": C.identity(original_return_raw),
            "complete_utf8": original_return_raw.decode("utf-8")}
        original_path = output / "complete-parent-scalar-original-return.json"
        report["complete_parent_scalar_original_return"] = {
            "path": str(original_path), "identity": C.identity(original_return_raw)}
        C.write_bytes(original_path, original_return_raw)
        del report["complete_parent_scalar_original_return_before_persistence"]
        saved_path = parent_output / "source.json"
        saved_raw = backing.read(saved_path)
        C.decode(saved_raw)
        report["complete_parent_scalar_SOURCE_report"] = {
            "path": str(saved_path), "identity": C.identity(saved_raw)}
        C.need(saved_raw == original_return_raw, "whole original encoded scalar SOURCE return equals saved report")
        frozen_return = C.decode(original_return_raw)
        C.need(frozen_return["status"] == "PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY"
               and frozen_return["source"] == ancestor["candidate_source"]
               and frozen_return["native_qualification_granted"] is False
               and frozen_return["actual_native"] is False,
               "complete original scalar SOURCE succeeded without image qualification")
        report["parent_original_return_equals_complete_saved_report"] = True
        derivations = replay_view44_identity_successor(inputs, public, packet, ancestor, historical)
        mapping = C.decode(read(inputs, public["source_native_consumer_map"]))
        source = C.decode(read(inputs, public["source_contract"]))
        parent = C.decode(read(inputs, public["parent_SOURCE_gate"]["contract"]))
        package = {name: read(inputs, pin) for name, pin in public["installed_package"].items()}
        native = C.decode(package["heptatorch/profiles/training-native-source-contract.json"])
        validate_scalar(public, parent, mapping, source, native)
        compiled = []
        for path, pin in public["production_files"].items():
            if path.endswith(".py"):
                raw = read(inputs, pin)
                compile(raw, str(C.relative(ROOT, path)), "exec", dont_inherit=True, optimize=0)
                compiled.append({"path": path, "identity": C.identity(raw)})
        C.need(len(compiled) == 23, "all current20 package Python plus installer/common/checker compiled")
        binding = check_scalar_bindings(package, public, native)
        scalar_profile = check_scalar_profile(package, public)
        installer_raw = read(inputs, public["production_files"][PUBLIC + "/install.py"])
        report["complete_installer_native_path"] = check_installer_native_path(installer_raw, public)
        report["complete_installer_path_refusal"] = installer_native_path_controls(installer_raw, public, ancestor)
        current_refusals = scalar_binding_controls(package, public, native, ancestor)
        profile_refusals = scalar_profile_controls(package, public)
        report.update(
            status="PASS_COMPLETE_UNIFIED3997_PUBLIC_INSTALLATION_SOURCE_ONLY",
            source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json")),
            source=public["candidate_source"], source_population=public["source_population"],
            probe_population=public["qualification_only_counts"],
            complete_compiled_sources=compiled, complete_view44_identity_successor=derivations,
            complete_scalar_binding_checks=binding, complete_scalar_profile=scalar_profile,
            complete_scalar_binding_refusals=current_refusals,
            complete_scalar_profile_refusals=profile_refusals,
            complete_historical_source_reads=redirects,
            complete_historical_inputs_after=backing.recheck(),
            preserved_parent_obligations=public["preserved_parent_obligations"],
            new_image_actual_gates_pending=True, complete_inputs_after=inputs.recheck())
        return report
    except BaseException as error:
        primary = error
        report["complete_error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "source.json", report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("complete view44 public SOURCE report persistence also failed: " + repr(secondary))
            else:
                raise




def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
