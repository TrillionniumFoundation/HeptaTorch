#!/usr/bin/env python3
"""Create a complete independent CI SOURCE derivation from one reviewed actual witness."""
import argparse
import ast
import copy
import hashlib
from pathlib import Path
import os
import sys
import types

_COMMON_SHA = "0d734d24f8f7f56bfe4efdcf12b5c5612331fc107256a2708998e998150f95f3"
_common_path = Path(__file__).with_name("ci_common.py")
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(_common_raw, str(_common_path), "exec"), C.__dict__)
OLD_PYTHON_SHA = "4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"
FROZEN_INPUTS_SHA = "e8f6dd489495f8cb022c5a6586b6fb6d2024a9b9cb33734c0defc93e4a17ea73"
BASE = "/home/qq/heptatorch-work/20261210-96be4b2d"

def functions(text):
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    return {node.name: "".join(lines[node.lineno-1:node.end_lineno])
            for node in tree.body if isinstance(node, ast.FunctionDef)}

def text_row(original, text):
    raw = text.encode()
    row = dict(original)
    row.update(text=text, **C.pin(raw))
    return row

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("frozen", "config", "payload", "intent", "environment", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--environment-sha256", required=True,
                        help="ROOT-reviewed complete actual after/result.json SHA256")
    args = parser.parse_args()
    os.umask(0o077)
    frozen_raw, _ = C.regular(args.frozen, {"sha256": FROZEN_INPUTS_SHA}, keep=True)
    frozen = C.decode(frozen_raw)
    config_raw, _ = C.regular(args.config, C.content_projection(frozen["source-stdin-config.json"]), keep=True)
    payload_raw, _ = C.regular(args.payload, C.content_projection(frozen["source-payload.json"]), keep=True)
    intent_raw, _ = C.regular(args.intent, C.content_projection(frozen["exact-source-intent.json"]), keep=True)
    env_raw, env_pin = C.regular(args.environment, {"sha256": args.environment_sha256}, keep=True)
    config, payload, intent, environment = map(C.decode, (config_raw, payload_raw, intent_raw, env_raw))
    C.need(intent["request"] == frozen["original_source_request"]
           and intent["request_canonical_sha256"] == frozen["original_request_canonical_sha256"],
           "entire unmodified product v3 SOURCE request retained")
    C.need(frozen["product_revision"] == "dual-closure-v3", "product v3 correction already applied separately")
    old_request = frozen["original_source_request"]
    C.need(old_request["cwd"] == BASE and old_request["env"] == {}
           and old_request["timeout_seconds"] == 600 and old_request["cpu_quota_percent"] == 100
           and old_request["memory_max_bytes"] == 4294967296, "original SOURCE limits")
    C.need(environment["schema"] == "heptatorch.own1565.repaired-runtime-observation.v1"
           and environment["label"] == "first"
           and environment["status"] == "PASS_COMPLETE_REPAIRED_RUNTIME_OBSERVATION_ONLY"
           and environment["product_executed"] is False and environment["tools_executed"] is False
           and environment["mapped_library_set_complete_to_actual_EOF"] is True
           and environment["original_product_conclusion"] == "failure"
           and environment["disk"]["minimum_free_bytes"] == C.MIN_FREE_BYTES
           and environment["disk"]["passed"], "complete actually passed EOF repair environment")
    runtime = environment["runtime"]
    compatibility = runtime["compatibility"]
    C.need(C.sha(C.encoded(compatibility)) == runtime["compatibility_sha256"],
           "whole content-based independent environment identity")
    stdlib_raw, _ = C.regular(args.environment.parent / "python-stdlib.json",
                             C.content_projection(runtime["stdlib"]), keep=True)
    C.need(C.sha(stdlib_raw) == compatibility["stdlib_sha256"], "complete actual stdlib witness")
    python = runtime["python"]
    python_path = python["resolved_path"]
    python_sha = python["identity"]["sha256"]
    C.need(Path(python_path).is_absolute() and len(python_sha) == 64
           and all(c in "0123456789abcdef" for c in python_sha)
           and compatibility["python"]["version"][:2] == [3, 12]
           and compatibility["python"]["implementation"] == "CPython",
           "actual independent CPython3.12 identity")
    for label, expected in (("compiler", frozen["compiler_sha256"]), ("linker", frozen["linker_sha256"])):
        C.need(environment["compiler_and_linker"][label]["sha256"] == expected,
               "same pinned complete native tool image")
    original_controller = payload["auxiliary_files"]["source-controller.py"]["text"]
    original_derivation = payload["auxiliary_files"]["source-controller-derivation.json"]["text"]
    controller_path = next(row["path"] for row in frozen["original_four_C"] if row["kind"] == "controller")
    C.need(old_request["args"] == ["-I", "-S", "-B", controller_path, C.sha(config_raw)]
           and old_request["stdin"].encode() == config_raw, "whole original v3 real-file argv/stdin")
    before = 'read(Path(sys.executable),"' + OLD_PYTHON_SHA + '")'
    after = 'read(Path(sys.executable),"' + python_sha + '")'
    edit = {"before": before, "after": after}
    C.need(original_controller.count(before) == 1, "single Python environment binding site")
    derived_controller = C.apply_edits(original_controller, [edit])
    C.need(C.apply_edits(derived_controller, [edit], reverse=True) == original_controller,
           "complete original controller inverse")
    old_functions, new_functions = functions(original_controller), functions(derived_controller)
    C.need(set(old_functions) == set(new_functions) and len(old_functions) == 10,
           "complete original controller functions")
    differences = [name for name in old_functions if old_functions[name] != new_functions[name]]
    C.need(differences == (["main"] if python_sha != OLD_PYTHON_SHA else []),
           "environment-only main literal; nine helpers unchanged")
    compile(derived_controller, "<independent-ci-source-controller>", "exec", dont_inherit=True, optimize=0)
    derivation = C.decode(original_derivation)
    C.need(derivation["after_text"] == original_controller
           and C.apply_edits(derivation["before_text"], derivation["edits"]) == original_controller
           and C.apply_edits(original_controller, derivation["edits"], reverse=True) == derivation["before_text"],
           "whole frozen actual174c5-to-own1565 inverse")
    derived_derivation = copy.deepcopy(derivation)
    derived_derivation["after_text"] = derived_controller
    derived_derivation["after"] = C.pin(derived_controller.encode())
    derived_derivation["edits"].append(edit)
    derived_derivation["independent_CI_environment"] = dict(
        actual_witness=C.content_projection(env_pin),
        actual_runtime_compatibility_sha256=runtime["compatibility_sha256"],
        controller_before=C.pin(original_controller.encode()),
        controller_after=C.pin(derived_controller.encode()),
        complete_environment_edit=edit, original_H_replayed=False,
        original_functional_assertions_changed=False, production261_changed=False)
    derived_derivation_text = C.encoded(derived_derivation).decode()
    C.need(C.apply_edits(derived_derivation["before_text"], derived_derivation["edits"]) == derived_controller
           and C.apply_edits(derived_controller, derived_derivation["edits"], reverse=True)
               == derivation["before_text"], "entire composed original-controller inverse")
    derived_payload = copy.deepcopy(payload)
    derived_payload["auxiliary_files"]["source-controller.py"] = text_row(
        payload["auxiliary_files"]["source-controller.py"], derived_controller)
    derived_payload["auxiliary_files"]["source-controller-derivation.json"] = text_row(
        payload["auxiliary_files"]["source-controller-derivation.json"], derived_derivation_text)
    C.need(derived_payload["inline_files"] == payload["inline_files"]
           and len(derived_payload["inline_files"]) == 30 and len(derived_payload["auxiliary_files"]) == 9,
           "all30 production inline bodies and nine auxiliary roles retained")
    changed_aux = [name for name in payload["auxiliary_files"]
                   if payload["auxiliary_files"][name] != derived_payload["auxiliary_files"][name]]
    C.need(set(changed_aux) <= {"source-controller.py", "source-controller-derivation.json"},
           "only two explicit environmental auxiliary roles may differ")
    for name in set(payload["auxiliary_files"]) - set(changed_aux):
        C.need(payload["auxiliary_files"][name] == derived_payload["auxiliary_files"][name],
               "whole unchanged original auxiliary")
    derived_payload_raw = C.encoded(derived_payload)
    C.need(len(derived_payload_raw) <= 4194304, "unchanged original bounded payload gate")
    derived_config = copy.deepcopy(config)
    derived_config["materialization"].update(C.pin(derived_payload_raw))
    C.need(set(derived_config) == set(config)
           and all(derived_config[key] == config[key] for key in config if key != "materialization")
           and all(derived_config["materialization"][key] == config["materialization"][key]
                   for key in config["materialization"] if key not in ("bytes", "sha256", "git_blob_sha1")),
           "only complete payload bytes/SHA/Git binding changes in original configuration")
    derived_config_raw = C.encoded(derived_config)
    C.need(len(derived_config_raw) <= 1048576, "unchanged original stdin bound")
    command = dict(schema="heptatorch.own1565.independent-ci-source-command.v1",
                   executable=python_path,
                   args=["-I", "-S", "-B", controller_path, C.sha(derived_config_raw)],
                   cwd=BASE, stdin=derived_config_raw.decode(), env={},
                   timeout_seconds=600, cpu_quota_percent=100, memory_max_bytes=4294967296,
                   authority="GitHub Actions process evidence; never an ai395 H SDK",
                   original_request_canonical_sha256=frozen["original_request_canonical_sha256"])
    output = C.fresh_directory(args.output)
    bodies = {
        "frozen-original-inputs.json": frozen_raw, "original/source-config.json": config_raw,
        "original/source-payload.json": payload_raw, "original/exact-source-intent.json": intent_raw,
        "original/source-controller.py": original_controller.encode(),
        "original/source-controller-derivation.json": original_derivation.encode(),
        "actual-environment.json": env_raw, "actual-python-stdlib.json": stdlib_raw,
        "derived/source-controller.py": derived_controller.encode(),
        "derived/source-controller-derivation.json": derived_derivation_text.encode(),
        "derived/source-config.json": derived_config_raw,
        "derived/source-payload.json": derived_payload_raw,
        "derived/source-command.json": C.encoded(command)}
    manifest = {}
    for name, raw in bodies.items():
        physical = C.put(output, name, raw)
        manifest[name] = C.identity_projection(physical)
    result = dict(schema="heptatorch.own1565.independent-ci-environment-derivation.v2",
                  product_revision="dual-closure-v3",
                  product_v2_to_v3_already_applied=True,
                  manifest_identity_scope="content and mode only; current physical metadata is captured by the stage runner",
                  status="DERIVED_SOURCE_NOT_EXECUTED", files=manifest,
                  generator=C.content_projection(C.regular(Path(__file__).resolve())),
                  original_controller_edit=edit, actual_environment=C.content_projection(env_pin),
                  runtime_compatibility_sha256=runtime["compatibility_sha256"],
                  production_source_files=261, production_source_changes=0,
                  copy_inputs=231, inline_inputs=30, auxiliary_files=9,
                  allowed_auxiliary_changes=sorted(changed_aux),
                  permitted_config_fields=["materialization.bytes", "materialization.sha256",
                                           "materialization.git_blob_sha1"],
                  permitted_command_differences=["executable", "args[4]", "stdin"],
                  whole_original_parent_inverse=True, fixed_limits=frozen["limits"],
                  source_counts=frozen["source_counts"], cold_budget=frozen["cold_budget"],
                  actual_CI_SOURCE=None, actual_CI_cold=None, actual_CI_native=None,
                  original_ai395_qualification_transferred=False)
    C.save(output, "derivation.json", result)
    print(C.encoded(result).decode(), end="")

if __name__ == "__main__":
    main()
