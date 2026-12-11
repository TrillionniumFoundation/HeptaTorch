#!/usr/bin/env python3
"""Prepare three complete Expm1 gates for the one common1217 candidate; never execute native."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / "tools/current_runtime"
SOURCE = "00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
FUNCTIONS = 1217
CANDIDATE = "tools/current_runtime/integrated_activation1217_common_inputs_v2"
BASIS_NAME = "basis.json"
BASIS_SHA256 = "7787a5517058b2f62dae09152f021c16bfb35739266a542d788464f3b5a19768"

PROTOCOL_ADAPTER_SUFFIX = "\n\nCOMMON1217_SOURCE = \"00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084\"\n\n\ndef adapt_common1217(result, source_sha256, functions):\n    \"\"\"Add only the legacy false-credit spelling required by the frozen profile.\"\"\"\n    if not (source_sha256 == COMMON1217_SOURCE and type(functions) is int and functions == 1217):\n        raise AssertionError(\"only the one explicitly bound common1217 proof schema\")\n    if type(result) is not tuple or len(result) != 2:\n        raise AssertionError(\"the complete actual two-tuple is retained\")\n    canonical, proof = result\n    if not isinstance(canonical, bytes) or hashlib.sha256(canonical).hexdigest() != CANONICAL:\n        raise AssertionError(\"the original complete canonical800 bytes are retained\")\n    if type(proof) is not dict:\n        raise AssertionError(\"the actual whole source proof dictionary\")\n    if (\"numerical_qualification_transferred\" in proof\n            or \"native_qualification_transferred\" not in proof\n            or proof[\"native_qualification_transferred\"] is not False):\n        raise AssertionError(\"one actual false native-credit declaration without a conflicting legacy key\")\n    adapted_proof = dict(proof)\n    adapted_proof[\"numerical_qualification_transferred\"] = proof[\"native_qualification_transferred\"]\n    adapted = (canonical, adapted_proof)\n    validate(adapted, source_sha256, functions)\n    if not (adapted[0] is result[0]\n            and set(adapted_proof) == set(proof) | {\"numerical_qualification_transferred\"}\n            and all(adapted_proof[key] is proof[key] for key in proof)\n            and \"numerical_qualification_transferred\" not in proof):\n        raise AssertionError(\"every original proof field and canonical byte object remain intact\")\n    return adapted\n\n\ndef common_adapter_refusal_controls(result, source_sha256, functions):\n    import copy\n    original_snapshot = copy.deepcopy(result[1])\n    adapted = adapt_common1217(result, source_sha256, functions)\n    if result[1] != original_snapshot or validate(adapted, source_sha256, functions) is not adapted:\n        raise AssertionError(\"the actual original proof is unchanged and the original validator still returns its input\")\n    canonical, proof = result\n    malformed = []\n    for key, value, label in (\n            (\"native_qualification_transferred\", True, \"native-credit-true\"),\n            (\"native_qualification_transferred\", 0, \"native-credit-integer-zero\"),\n            (\"native_qualification_transferred\", None, \"native-credit-null\"),\n            (\"native_qualification_transferred\", \"false\", \"native-credit-string\"),\n            (\"numerical_qualification_transferred\", False, \"duplicate-legacy-false\"),\n            (\"numerical_qualification_transferred\", True, \"conflicting-legacy-true\"),\n            (\"source_sha256\", \"0\" * 64, \"wrong-proof-source\"),\n            (\"functions\", functions + 1, \"wrong-proof-functions\"),\n            (\"functions\", True, \"boolean-proof-functions\"),\n            (\"whole_actual_to_original800_source_chain_verified\", False, \"missing-whole-inverse\")):\n        changed = dict(proof)\n        changed[key] = value\n        malformed.append((label, (canonical, changed), source_sha256, functions))\n    deleted = dict(proof)\n    del deleted[\"native_qualification_transferred\"]\n    malformed.append((\"missing-native-credit-key\", (canonical, deleted), source_sha256, functions))\n    malformed.extend([\n        (\"wrong-expected-source\", result, \"0\" * 64, functions),\n        (\"wrong-expected-functions\", result, source_sha256, functions + 1),\n        (\"boolean-expected-functions\", result, source_sha256, True)])\n    refused = []\n    for label, changed, expected_source, expected_functions in malformed:\n        try:\n            adapt_common1217(changed, expected_source, expected_functions)\n        except (AssertionError, KeyError, TypeError):\n            refused.append(dict(name=label, rejected=True))\n        else:\n            raise AssertionError(\"source proof adapter admitted corruption: \" + label)\n    if result[1] != original_snapshot or len(refused) != 14:\n        raise AssertionError(\"all fourteen adapter refusals and original proof preservation\")\n    return dict(status=\"PASS_ACTUAL_COMMON_PROOF_FLAG_ADAPTER_AND14_REFUSALS_ONLY\",\n                source_sha256=source_sha256, functions=functions, refusals=refused,\n                original_proof_fields_preserved=True, original_proof_not_mutated=True,\n                canonical800_bytes_unchanged=True, only_legacy_false_credit_alias_added=True,\n                original_source_validator_unchanged=True, native_executed=False,\n                numerical_qualification_transferred=False)\n"

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path, pin=None):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "complete actual regular single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda st: (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
    need(key(before) == key(after) and len(raw) == before.st_size
         and (pin is None or sha(raw) == pin), "stable complete pinned source: " + str(path))
    return raw

def module(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def load_basis():
    result = json.loads(read(HERE / BASIS_NAME, BASIS_SHA256))
    need(result["schema"] == "heptatorch.common1217.expm-source-binding-basis.v1"
         and result["candidate_source_sha256"] == SOURCE
         and result["candidate_functions"] == FUNCTIONS
         and result["candidate_directory"] == CANDIDATE
         and set(result["groups"]) == {"main", "target", "resources"},
         "one complete unqualified common1217 source basis")
    return result

def original_files(basis):
    result = {}
    for role, group in basis["groups"].items():
        directory = TOOLS / group["original_directory"]
        raw = read(directory / "source-contract.json", group["original_contract_sha256"])
        contract = json.loads(raw)
        need(contract == group["original_contract"], "whole original declaration including every unknown field")
        files = {"source-contract.json": raw}
        for relative, pin in contract["local_inputs"].items():
            path = PurePosixPath(relative)
            need(not path.is_absolute() and ".." not in path.parts, "bounded complete input path")
            files[relative] = read(directory / relative, pin)
        result[role] = files
    return result

def inverse_text(raw, edits):
    text = raw.decode("utf-8")
    for edit in reversed(edits):
        need(set(edit) == {"before", "after", "count"} and type(edit["count"]) is int
             and edit["count"] > 0 and text.count(edit["after"]) == edit["count"],
             "exact inverse count for every declared identity substitution")
        text = text.replace(edit["after"], edit["before"], edit["count"])
    return text.encode()

def change(raw, substitutions):
    original = raw
    text = raw.decode("utf-8")
    edits = []
    for before, after, count in substitutions:
        need(type(count) is int and count > 0 and before != after
             and text.count(before) == count, "exact forward identity substitution")
        text = text.replace(before, after, count)
        edits.append(dict(before=before, after=after, count=count))
    result = text.encode()
    need(inverse_text(result, edits) == original, "all original file bytes recovered")
    if result.startswith(b"#!") or result.lstrip().startswith((b"import ", b"from ")):
        ast.parse(result)
    return result, edits

def row(original_path, before, after, edits):
    need(inverse_text(after, edits) == before, "complete independent identity inverse")
    return dict(original_path=str(original_path), original_sha256=sha(before),
                derived_sha256=sha(after), original_bytes=len(before), derived_bytes=len(after),
                complete_file_inverse=True, edits=edits)

def contract_change(raw, expected_old, updates, local_inputs=None):
    original = json.loads(raw)
    need(original == expected_old, "all original contract fields")
    result = copy.deepcopy(original)
    for name, value in updates.items():
        need(name in result, "only an existing explicit identity field may change")
        result[name] = value
    if local_inputs is not None:
        need(set(local_inputs) == set(original["local_inputs"]), "same complete production input roles")
        result["local_inputs"] = local_inputs
    restored = copy.deepcopy(result)
    for name in updates:
        restored[name] = original[name]
    if local_inputs is not None:
        restored["local_inputs"] = original["local_inputs"]
    need(restored == original and set(result) == set(original),
         "every other original contract field including policies remains exact")
    return encode(result)

def preserve_descendant_inverse(derived_raw, proof_row, new_edits):
    result = copy.deepcopy(proof_row)
    result["edits"].extend(new_edits)
    result["derived_sha256"] = sha(derived_raw)
    text = derived_raw.decode()
    for edit in reversed(result["edits"]):
        need(text.count(edit["after"]) == edit.get("count", 1), "complete ancestral inverse count")
        text = text.replace(edit["after"], edit["before"], edit.get("count", 1))
    need(sha(text.encode()) == result["original_sha256"]
         and text.encode() == read(Path(result["original_path"]), result["original_sha256"]),
         "entire original ancestor file including all numerical predicates recovered")
    return result

def build_payload(basis, originals, project_sha256, contract_sha256):
    groups = basis["groups"]
    oldmain = groups["main"]["original_contract"]
    oldsource = oldmain["candidate_source_sha256"]
    oldproject = oldmain["candidate_project_sha256"]
    oldcontract = oldmain["candidate_contract_sha256"]
    oldmainhash = groups["main"]["original_contract_sha256"]
    oldmaindir = groups["main"]["original_directory"]
    newmaindir = groups["main"]["derived_directory"]
    payload = {role: dict(files) for role, files in originals.items()}
    proofs = {role: {} for role in groups}
    def put(role, name, raw, edits):
        before = originals[role][name]
        path = TOOLS / groups[role]["original_directory"] / name
        proofs[role][name] = row(path, before, raw, edits)
        payload[role][name] = raw
    def transformed(role, name, substitutions):
        raw, edits = change(originals[role][name], substitutions)
        put(role, name, raw, edits)
        return edits
    def json_file(role, name, value):
        raw = encode(value)
        before = originals[role][name].decode()
        after = raw.decode()
        put(role, name, raw, [] if before == after else [dict(before=before, after=after, count=1)])

    old_protocol = originals["main"]["source_protocol.py"]
    protocol_raw, protocol_edits = change(old_protocol, [(old_protocol.decode(),
        old_protocol.decode() + PROTOCOL_ADAPTER_SUFFIX, 1)])
    put("main", "source_protocol.py", protocol_raw, protocol_edits)
    transformed("main", "project.py", [
        (oldmain["local_inputs"]["source_protocol.py"], sha(protocol_raw), 1),
        ("return protocol.validate(result,c[\"candidate_source_sha256\"],c[\"candidate_functions\"])",
         "return protocol.validate(protocol.adapt_common1217(result,c[\"candidate_source_sha256\"],c[\"candidate_functions\"]),c[\"candidate_source_sha256\"],c[\"candidate_functions\"])", 1)])

    main_contract = contract_change(originals["main"]["source-contract.json"], oldmain, {
        "candidate_directory": CANDIDATE,
        "candidate_source_sha256": SOURCE, "candidate_project_sha256": project_sha256,
        "candidate_contract_sha256": contract_sha256, "candidate_functions": FUNCTIONS},
        {name: sha(payload["main"][name]) for name in oldmain["local_inputs"]})
    json_file("main", "source-contract.json", json.loads(main_contract))
    mainhash = sha(main_contract)
    need(all(payload["main"][name] == originals["main"][name]
             for name in oldmain["local_inputs"] if name not in {"project.py", "source_protocol.py"}),
         "all seventeen numerical and reference main files are byte-identical")

    target_substitutions = [(oldmaindir, newmaindir, 1), (oldmainhash, mainhash, 1),
                            (oldsource, SOURCE, 1)]
    for name in ("qualify.py", "read_record.py"):
        transformed("target", name, target_substitutions)
    transformed("target", "source_controls.py", target_substitutions + [
        (oldproject, project_sha256, 1), (oldcontract, contract_sha256, 1),
        ("candidate_functions=1104,", "candidate_functions=1217,", 1)])
    targetproof = copy.deepcopy(json.loads(originals["target"]["reader-derivation.json"]))
    need(len(targetproof["edits"]) == 16, "retain all sixteen original reader derivation roles")
    found = 0
    for edit in targetproof["edits"]:
        if oldmaindir in edit["after"]:
            need(all(edit["after"].count(old) == count for old, new, count in target_substitutions),
                 "all target reader identities occur in one original insertion")
            for old, new, count in target_substitutions:
                edit["after"] = edit["after"].replace(old, new, count)
            found += 1
    need(found == 1, "exactly one declared reader identity insertion changed")
    targetproof["derived_sha256"] = sha(payload["target"]["read_record.py"])
    targetraw = inverse_text(payload["target"]["read_record.py"], targetproof["edits"])
    need(targetraw == originals["main"]["read_record.py"]
         and sha(targetraw) == targetproof["original_sha256"],
         "all original main reader bytes recovered through the original sixteen edits")
    json_file("target", "reader-derivation.json", targetproof)
    oldtarget = groups["target"]["original_contract"]
    targetcontract = contract_change(originals["target"]["source-contract.json"], oldtarget, {
        "candidate_source_sha256": SOURCE, "candidate_project_sha256": project_sha256,
        "candidate_contract_sha256": contract_sha256, "candidate_functions": FUNCTIONS,
        "original_full_qualification_contract_sha256": mainhash},
        {name: sha(payload["target"][name]) for name in oldtarget["local_inputs"]})
    json_file("target", "source-contract.json", json.loads(targetcontract))

    capacity_edits = transformed("resources", "capacity.py", [
        (oldsource, SOURCE, 1), ("1104", "1217", 4)])
    framework_edits = {}
    framework_edits["support.py"] = transformed("resources", "support.py", [
        (oldsource, SOURCE, 1), ("FUNCTIONS=1104", "FUNCTIONS=1217", 1),
        (oldmaindir, newmaindir, 1), (oldmainhash, mainhash, 1)])
    framework_edits["qualify.py"] = transformed("resources", "qualify.py", [
        ("1104", "1217", 3)])
    framework_edits["read_record.py"] = transformed("resources", "read_record.py", [
        ("1104", "1217", 2)])
    framework_edits["source_controls.py"] = []

    initial = copy.deepcopy(json.loads(originals["resources"]["derivation.json"]))
    need(len(initial["files"]) == 3, "all three original resource derivation roles")
    for index, proof in enumerate(initial["files"]):
        if proof["derived"] == "capacity.py":
            initial["files"][index] = preserve_descendant_inverse(
                payload["resources"]["capacity.py"], proof, capacity_edits)
        else:
            preserve_descendant_inverse(payload["resources"][proof["derived"]], proof, [])
    json_file("resources", "derivation.json", initial)
    framework = copy.deepcopy(json.loads(originals["resources"]["framework-derivation.json"]))
    need(set(framework["files"]) == set(framework_edits), "all four original framework inverses")
    for name, edits in framework_edits.items():
        framework["files"][name] = preserve_descendant_inverse(
            payload["resources"][name], framework["files"][name], edits)
    json_file("resources", "framework-derivation.json", framework)

    # This input contract records the original fixed reference execution, whose source bytes
    # are still present at their original paths. Actual new code is separately and completely
    # pinned by the new execution source contract. Do not pretend the old reference ran new code.
    fixed_input = json.loads(originals["resources"]["input-contract.json"])
    for name, pin in fixed_input["local_inputs"].items():
        need(sha(originals["resources"][name]) == pin,
             "all original premeasurement helper identities physically preserved")
    oldresource = groups["resources"]["original_contract"]
    resourcecontract = contract_change(originals["resources"]["source-contract.json"], oldresource, {
        "native_source_sha256": SOURCE, "functions": FUNCTIONS},
        {name: sha(payload["resources"][name]) for name in oldresource["local_inputs"]})
    json_file("resources", "source-contract.json", json.loads(resourcecontract))

    for role, files in payload.items():
        need(set(files) == set(originals[role]), "same complete file inventory per gate")
        for name, raw in files.items():
            if name not in proofs[role]:
                put(role, name, raw, [])
            if name.endswith(".py"):
                ast.parse(raw)
        need(json.loads(files["source-contract.json"])["local_inputs"]
             == {name: sha(files[name]) for name in groups[role]["original_contract"]["local_inputs"]},
             "actual complete derived production inputs, not historical helper identities")
    return payload, proofs

def review_original_basis(basis, originals):
    """Read and check the real old gates without manufacturing candidate contract pins."""
    checks = []
    oldmain = basis["groups"]["main"]["original_contract"]
    oldsource = oldmain["candidate_source_sha256"]
    olddirectory = basis["groups"]["main"]["original_directory"]
    oldhash = basis["groups"]["main"]["original_contract_sha256"]
    for name in ("qualify.py", "read_record.py", "source_controls.py"):
        raw = originals["target"][name]
        for old in (oldsource, olddirectory, oldhash):
            need(raw.count(old.encode()) == 1, "one actual target identity site: " + name)
        checks.append("target-exact-identity-sites:" + name)
    targetproof = json.loads(originals["target"]["reader-derivation.json"])
    need(len(targetproof["edits"]) == 16
         and inverse_text(originals["target"]["read_record.py"], targetproof["edits"])
         == originals["main"]["read_record.py"], "entire old scoped reader still recovers the main reader")
    checks.append("entire-original-target-reader-inverse")
    for name, count in (("capacity.py", 4), ("qualify.py", 3), ("read_record.py", 2)):
        need(originals["resources"][name].count(b"1104") == count, "exact actual identity count: " + name)
        checks.append("resource-exact-identity-sites:" + name)
    initial = json.loads(originals["resources"]["derivation.json"])
    for proof in initial["files"]:
        preserve_descendant_inverse(originals["resources"][proof["derived"]], proof, [])
        checks.append("complete-three-file-ancestor:" + proof["derived"])
    framework = json.loads(originals["resources"]["framework-derivation.json"])
    for name, proof in framework["files"].items():
        preserve_descendant_inverse(originals["resources"][name], proof, [])
        checks.append("complete-four-file-ancestor:" + name)
    for role, files in originals.items():
        for name, raw in files.items():
            if name.endswith(".py"):
                ast.parse(raw)
    original_input = json.loads(originals["resources"]["input-contract.json"])
    need(original_input["capacity_policy"] ==
         "VmSize + page_up(object_size(actual_slots,actual_pool)+16) + page_up(5056+16) + 65536"
         and original_input["fixed_margin_bytes"] == 65536
         and original_input["original_pressure_loop_maximum"] == 128
         and original_input["successful_pressure_allocation_required"] is True
         and original_input["budget_adaptive_retries_allowed"] is False
         and original_input["window_override_allowed"] is False,
         "all original fixed resource policy values")
    for name, pin in original_input["local_inputs"].items():
        need(sha(originals["resources"][name]) == pin, "original reference helper bytes")
    checks.append("original-four-resource-input-policy-and-helper-identities")
    for name in ("cases.py", "reference.py", "gate.py", "read_record.py", "qualify.py"):
        need(sha(originals["main"][name]) == oldmain["local_inputs"][name], "original full numerical gate")
    checks.append("original-6394-and42-complete-source-identities")
    return checks

def candidate_identity(args):
    for name in ("candidate_project_sha256", "candidate_contract_sha256"):
        value = getattr(args, name)
        need(type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value),
             "actual external complete candidate pin: " + name)
    directory = ROOT / CANDIDATE
    raw_project = read(directory / "project.py", args.candidate_project_sha256)
    raw_contract = read(directory / "source-contract.json", args.candidate_contract_sha256)
    declaration = json.loads(raw_contract)
    need(declaration["source_sha256"] == SOURCE and declaration["functions"] == FUNCTIONS
         and type(declaration["functions"]) is int, "the actual declared common1217 source")
    source = read(args.source, SOURCE)
    ast.parse(raw_project)
    return dict(directory=str(directory), source_path=str(args.source), source_sha256=SOURCE,
                functions=FUNCTIONS, project_sha256=sha(raw_project), contract_sha256=sha(raw_contract),
                source_bytes=len(source), native_sha256=None, native_executed=False,
                whole800_executed_by_this_preparer=False)

def write_new(path, raw, mode=0o600):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.lstat().st_mode) == mode,
         "whole physical create-only source readback")

def main(args):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__
         and "torch" not in sys.modules, "fixed isolated pure-source preparation")
    basis = load_basis()
    originals = original_files(basis)
    checks = review_original_basis(basis, originals)
    need(not args.output.exists(), "fresh source preparation evidence directory")
    if args.action == "review":
        need(args.candidate_project_sha256 is None and args.candidate_contract_sha256 is None
             and args.source is None, "review performs no unbound candidate declaration")
        args.output.mkdir(parents=True)
        report = dict(schema="heptatorch.common1217.expm-identity-preparation-review.v1",
            status="PASS_OLD_WHOLE_BYTE_INVERSES_AND_IDENTITY_ANCHORS_ONLY",
            source_sha256=SOURCE, candidate_functions=FUNCTIONS, checks=checks,
            original_contracts={k: g["original_contract_sha256"] for k, g in basis["groups"].items()},
            files={role: {name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in files.items()}
                   for role, files in originals.items()},
            candidate_contract_sealed=False, derived_candidate_source_validated=False,
            native_executed=False, Torch_executed=False, cold_started=False,
            numerical_qualification_transferred=False)
        write_new(args.output / "report.json", encode(report))
        print(json.dumps(dict(status=report["status"], checks=len(checks),
              report_sha256=sha(encode(report))), sort_keys=True), flush=True)
        return
    need(args.action == "install" and args.source is not None, "explicit actual source binding only")
    identity = candidate_identity(args)
    payload, proofs = build_payload(basis, originals, args.candidate_project_sha256,
                                   args.candidate_contract_sha256)
    targets = {role: TOOLS / g["derived_directory"] for role, g in basis["groups"].items()}
    need(all(not directory.exists() for directory in targets.values()), "all three new source directories are fresh")
    args.output.mkdir(parents=True)
    for role, files in payload.items():
        for name, raw in files.items():
            need(inverse_text(raw, proofs[role][name]["edits"]) == originals[role][name],
                 "all complete original files recovered before publication")
    for role, files in payload.items():
        targets[role].mkdir()
        for name, raw in files.items():
            mode = stat.S_IMODE((TOOLS / basis["groups"][role]["original_directory"] / name).lstat().st_mode)
            write_new(targets[role] / name, raw, mode)
    proof = dict(schema="heptatorch.common1217.expm-three-gate-whole-identity-inverse.v1",
        candidate=identity, original_basis_sha256=BASIS_SHA256, complete_original_files=proofs,
        all_original_cases_and_numerical_predicates_unchanged=True,
        original_main_files_unchanged=17, target_original_reader_edits=16,
        only_common_proof_false_credit_alias_added=True, original_source_validator_whole_prefix_preserved=True,
        all_three_original_resource_file_inverses_preserved=True,
        all_four_original_framework_inverses_preserved=True,
        fixed_premeasurement_input_contract_is_historical_and_unchanged=True,
        actual_execution_helpers_bound_by_new_local_inputs=True,
        original_resource_budget_and_Owner_predicates_unchanged=True,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    write_new(args.output / "whole-file-identity-derivation.json", encode(proof))
    report = dict(schema="heptatorch.common1217.expm-three-gate-source-installation.v1",
        status="PASS_COMPLETE_IDENTITY_DERIVATION_AND_SOURCE_INSTALLATION_ONLY",
        candidate=identity, whole_file_identity_derivation_sha256=sha(encode(proof)),
        contracts={role: sha(files["source-contract.json"]) for role, files in payload.items()},
        directories={role: str(directory) for role, directory in targets.items()},
        files={role: {name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in files.items()}
               for role, files in payload.items()},
        remaining_source_controls=["target38", "resource99", "complete-common800", "source-tuple11"],
        unique_common_cold_required=True, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False)
    write_new(args.output / "report.json", encode(report))
    print(json.dumps(dict(status=report["status"], contracts=report["contracts"],
          report_sha256=sha(encode(report))), sort_keys=True), flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("review", "install"))
    parser.add_argument("--candidate-project-sha256")
    parser.add_argument("--candidate-contract-sha256")
    parser.add_argument("--source", type=lambda s: Path(s).resolve())
    parser.add_argument("--output", type=lambda s: Path(s).resolve(), required=True)
    main(parser.parse_args())
