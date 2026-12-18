#!/usr/bin/env python3
"""Prepare one explicit metadata fix and verify every complete observer inverse."""
import ast
import base64
import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
S = "tools/current_runtime/successor_admission"
BINDING = "tests/current_runtime_generator_binding.py"
LEDGER = S + "/derivations.json"
CONFIG = S + "/run-config.json"
CHANGED = (BINDING, LEDGER, CONFIG)
CANDIDATE = "/data/heptatorch-original35-8773-source33-r153-v2/candidate"
BASE_PIN = dict(bytes=19595331, sha256="afaa354f4b5dcbaea61ab846850d8884cc2b8abd1bbc365c5f6172db68f3e5f8")
INVENTORY_SHA = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
OLD_COLD = "2fd795e60486e028423539a06810badbc0049fc55626a31f0e9d8191af1e63b1"
NEW_COLD = "ab092969757969ec6b0179164dfdaf74c89d8cd54f3e0eb0231fda17c65fef7e"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def definitions(raw):
    text = raw.decode()
    tree = ast.parse(text)
    return {n.name: (ast.get_source_segment(text, n) + "\n").encode()
            for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}

def check_chains(files, ledger, registered):
    need(len(registered) == 206 and len(ledger["files"]) == 52, "all206 registered inputs and all52 derivation chains")
    need(set(ledger["files"]) <= set(registered), "every derived observer is registered")
    reports = {}
    for relative, row in sorted(ledger["files"].items()):
        actual = files[relative]
        restored = actual
        need(sha(restored) == row["derived_sha256"], "complete current observer: " + relative)
        for stage in reversed(row["stages"]):
            need(sha(restored) == stage["derived_sha256"], "complete stage output: " + relative)
            for edit in reversed(stage["replacements"]):
                before, after = edit["before"].encode(), edit["after"].encode()
                need(edit["count"] == 1 and restored.count(after) == 1, "one full inverse anchor: " + relative)
                restored = restored.replace(after, before, 1)
            need(sha(restored) == stage["original_sha256"], "whole stage inverse: " + relative)
        need(sha(restored) == row["original_sha256"] == registered[relative], "whole registered original: " + relative)
        forward = restored
        for stage in row["stages"]:
            need(sha(forward) == stage["original_sha256"], "complete forward stage input: " + relative)
            for edit in stage["replacements"]:
                before, after = edit["before"].encode(), edit["after"].encode()
                need(edit["count"] == 1 and forward.count(before) == 1, "one full forward anchor: " + relative)
                forward = forward.replace(before, after, 1)
            need(sha(forward) == stage["derived_sha256"], "complete forward stage output: " + relative)
        need(forward == actual, "all observer bytes roundtrip: " + relative)
        reports[relative] = dict(original_sha256=sha(restored), derived_sha256=row["derived_sha256"],
                                 stages=len(row["stages"]), all_original_stages_retained=True)
    return reports

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "isolated source-only preparation")
    base_raw = (HERE / "inputs/base-package.json").read_bytes()
    inventory_raw = (HERE / "inputs/original-inputs.json").read_bytes()
    need(pin(base_raw) == BASE_PIN and sha(inventory_raw) == INVENTORY_SHA, "complete frozen base and original205 registry")
    base = json.loads(base_raw)
    need(enc(base) == base_raw and base["schema"] == "heptatorch.original33-3398-complete-overlay.r153.v1", "exact canonical base package encoding")
    files = {name: base64.b64decode(value, validate=True) for name, value in base["files"].items()}
    need(len(files) == 188 and set(files) == set(base["pins"]), "complete188-file base census")
    need(all(pin(data) == base["pins"][name] for name, data in files.items()), "every full base file")
    original_files = dict(files)
    config = json.loads(files[CONFIG]); old_config = copy.deepcopy(config)
    ledger = json.loads(files[LEDGER]); old_ledger = copy.deepcopy(ledger)
    need(enc(config) == files[CONFIG] and enc(ledger) == files[LEDGER], "complete canonical ledger/config bytes")
    need(sha(files[LEDGER]) == config["derivations_sha256"], "whole old ledger identity")
    need(BINDING not in config["helper_inputs"], "caller is a registered observer, not a helper")
    need(config["helper_inputs"][S + "/cold_binding.py"] == sha(files[S + "/cold_binding.py"]) == NEW_COLD, "actual complete cold helper identity")
    inventory = json.loads(inventory_raw)
    registered = {**inventory["original_files"], **config["additional_original_inputs"]}
    need(len(inventory["original_files"]) == 205 and len(config["additional_original_inputs"]) == 1, "complete original registry205 plus fixed constructor")
    old_chains = check_chains(files, ledger, registered)
    need(old_chains == base["complete_preparation_report"]["complete_original_observer_inverses"], "complete old52-chain report independently reproduced")
    before = files[BINDING]
    old_line = ("    cold = loaded(cold_path, read(cold_path, inputs, '" + OLD_COLD
                + "'), 'generator131_actual_a38_cold_producer')\n").encode()
    new_line = old_line.replace(OLD_COLD.encode(), NEW_COLD.encode())
    need(before.count(old_line) == 1 and before.count(OLD_COLD.encode()) == 1, "exact one complete old caller line")
    after = before.replace(old_line, new_line, 1)
    need(after.count(new_line) == 1 and after.replace(new_line, old_line, 1) == before, "complete caller inverse and byte order")
    old_defs, new_defs = definitions(before), definitions(after)
    need(list(old_defs) == list(new_defs), "every definition and order unchanged")
    changed = [name for name in old_defs if old_defs[name] != new_defs[name]]
    need(changed == ["current_source"], "only one current_source identity literal")
    class Normalize(ast.NodeTransformer):
        def visit_Constant(self, node):
            if isinstance(node.value, str) and node.value == NEW_COLD:
                return ast.copy_location(ast.Constant(OLD_COLD), node)
            return node
    need(ast.dump(Normalize().visit(ast.parse(after)), include_attributes=False) ==
         ast.dump(ast.parse(before), include_attributes=False), "all original AST predicates and control flow preserved")
    edit = dict(label="bind unchanged original read to actual complete cold helper",
                before=old_line.decode(), after=new_line.decode(), count=1)
    proof = dict(schema="heptatorch.generator3398-cold-reader-identity-inverse.r154.v1",
                 original_sha256=sha(before), derived_sha256=sha(after),
                 replacements=[edit], changed_definitions=changed,
                 unchanged_definition_sha256={n: sha(old_defs[n]) for n in old_defs if n not in changed},
                 whole_file_inverse_exact=True, whole_round_trip_exact=True,
                 only_explicit_identity_count_or_dependency_literals_changed=True,
                 original_case_numeric_control_flow_and_family_predicates_changed=False,
                 original_case_or_expected_values_modified=False, native_execution_performed=False)
    row = ledger["files"][BINDING]
    need(row["derived_sha256"] == sha(before), "same complete prior chain endpoint")
    row["stages"].append(proof); row["derived_sha256"] = sha(after)
    files[BINDING] = after
    files[LEDGER] = enc(ledger)
    config["derivations_sha256"] = sha(files[LEDGER])
    files[CONFIG] = enc(config)
    need({k for k in config if config[k] != old_config[k]} == {"derivations_sha256"}, "config only updates complete ledger SHA")
    recovered_config = copy.deepcopy(config); recovered_config["derivations_sha256"] = old_config["derivations_sha256"]
    need(enc(recovered_config) == original_files[CONFIG], "whole old config bytes restored")
    recovered_ledger = copy.deepcopy(ledger)
    need(recovered_ledger["files"][BINDING]["stages"].pop() == proof, "one appended complete stage")
    recovered_ledger["files"][BINDING]["derived_sha256"] = sha(before)
    need(enc(recovered_ledger) == original_files[LEDGER], "whole old ledger bytes restored")
    need({n for n in files if files[n] != original_files[n]} == set(CHANGED), "only three declared files changed")
    need(all(files[n] == original_files[n] for n in files if n not in CHANGED), "all185 remaining complete files byte-identical")
    new_chains = check_chains(files, ledger, registered)
    need(all(new_chains[n] == old_chains[n] for n in old_chains if n != BINDING), "all51 other complete chains unchanged")
    need(new_chains[BINDING]["stages"] == old_chains[BINDING]["stages"] + 1 == 8, "exact eighth complete binding stage")
    pins = {name: pin(data) for name, data in sorted(files.items())}
    report = copy.deepcopy(base["complete_preparation_report"])
    report.update(candidate=CANDIDATE, files=pins,
                  complete_original_observer_inverses=new_chains,
                  metadata_whole_line_edits=report["metadata_whole_line_edits"] + 1)
    report["supplemental_generator_cold_reader_identity"] = dict(
        schema="heptatorch.original33.generator-cold-reader-supplement-report.r154.v1",
        base_package_raw=BASE_PIN, base_preparation_report=pin(enc(base["complete_preparation_report"])),
        previous_pins={n: base["pins"][n] for n in CHANGED}, new_pins={n: pins[n] for n in CHANGED},
        whole_file_inverse=proof, whole_previous_binding_base64=base64.b64encode(before).decode(),
        all52_complete_inverse_and_forward_roundtrips=True, registry_inputs=206,
        remaining185_complete_files_unchanged=True, unchanged51_chain_reports=True,
        run_config_only_ledger_sha_changed=True, inherited_FE_and_canonical_proofs_reexecuted=False,
        original33_executed=False, native_executed=False, Torch_executed=False, process_observer_executed=False,
        compiler_executed=False, linker_executed=False, original35_qualified=False,
        universal_family_noninterference_proved=False)
    need(report["original_33_stages_executed"] is False and report["original35_qualified"] is False
         and report["universal_family_noninterference_proved"] is False, "no execution or global qualification transfer")
    final = copy.deepcopy(base)
    final["candidate"] = CANDIDATE
    final["complete_preparation_report"] = report
    final["files"] = {name: base64.b64encode(data).decode() for name, data in sorted(files.items())}
    final["pins"] = pins
    final_raw = enc(final)
    reconstructed_base = copy.deepcopy(final)
    reconstructed_base["candidate"] = base["candidate"]
    reconstructed_base["complete_preparation_report"] = base["complete_preparation_report"]
    for n in CHANGED:
        reconstructed_base["files"][n] = base["files"][n]
        reconstructed_base["pins"][n] = base["pins"][n]
    need(enc(reconstructed_base) == base_raw, "entire19MB base package restored exactly")
    supplement = dict(schema="heptatorch.original33-3398-exact-final-overlay.r153.v2",
                      base_package_raw=BASE_PIN, candidate=CANDIDATE,
                      previous_pins={n: base["pins"][n] for n in CHANGED},
                      files={n: final["files"][n] for n in CHANGED},
                      pins={n: pins[n] for n in CHANGED},
                      complete_preparation_report=report, final_package_raw=pin(final_raw))
    supplement_raw = enc(supplement)
    applied = copy.deepcopy(base)
    need(set(supplement["files"]) == set(supplement["pins"]) == set(CHANGED), "only three whole supplement files")
    for n in CHANGED:
        need(applied["pins"][n] == supplement["previous_pins"][n], "exact base application pin")
        data = base64.b64decode(supplement["files"][n], validate=True)
        need(pin(data) == supplement["pins"][n], "complete supplement application file")
        applied["files"][n] = supplement["files"][n]; applied["pins"][n] = supplement["pins"][n]
    applied["candidate"] = supplement["candidate"]
    applied["complete_preparation_report"] = supplement["complete_preparation_report"]
    need(enc(applied) == final_raw, "independent complete supplement application")
    out = HERE / "out"; out.mkdir()
    compressed = gzip.compress(supplement_raw, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == supplement_raw, "complete deterministic supplement compression")
    final_compressed = gzip.compress(final_raw, compresslevel=9, mtime=0)
    need(gzip.decompress(final_compressed) == final_raw, "complete final package compression")
    outputs = {"supplement.json": supplement_raw, "supplement.json.gz": compressed,
               "supplement.json.gz.base64": base64.b64encode(compressed) + b"\n",
               "final-package.json": final_raw, "final-package.json.gz": final_compressed,
               "final-package.json.gz.base64": base64.b64encode(final_compressed) + b"\n",
               "complete-preparation-report.json": enc(report), "whole-binding-inverse.json": enc(proof)}
    for name, data in outputs.items():
        (out / name).write_bytes(data)
    for name in CHANGED:
        path = out / "overlay" / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(files[name])
    need((HERE / "inputs/base-package.json").read_bytes() == base_raw
         and (HERE / "inputs/original-inputs.json").read_bytes() == inventory_raw, "all complete frozen inputs unchanged")
    readback = dict(status="PASS_EXACT_GENERATOR_COLD_READER_SUPPLEMENT_AND_ALL52_CHAINS",
                    base_package_raw=BASE_PIN, final_package_raw=pin(final_raw),
                    outputs={n: pin(b) for n,b in outputs.items()},
                    previous_pins=supplement["previous_pins"], pins=supplement["pins"],
                    original_registered_inputs=206, original_observer_derivations=52,
                    unchanged_complete_files=185, all52_complete_inverse_and_forward_roundtrips=True,
                    entire_base_package_inverse_exact=True, entire_supplement_application_exact=True,
                    native_executed=False, Torch_executed=False, process_observer_executed=False,
                    original33_executed=False, original35_qualified=False, all_inputs_unchanged=True)
    for name, data in outputs.items():
        need((out / name).read_bytes() == data, "whole written output readback: " + name)
    (out / "complete-readback.json").write_bytes(enc(readback))
    print(json.dumps(readback))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
