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

def check(args):
    public, inputs = C.sources(args.contract_sha256)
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
        P = inputs.module(C.relative(ROOT, checker_pin["path"]), checker_pin,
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
            source_contract=C.identity(inputs.read(ROOT / PUBLIC / "contract.json")),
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


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
