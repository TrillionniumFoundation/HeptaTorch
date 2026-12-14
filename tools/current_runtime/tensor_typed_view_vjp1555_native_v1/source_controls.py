#!/usr/bin/env python3
"""Finite source identity controls on complete real ancestor bodies; no Tensor execution."""
import ast
import copy
import hashlib
import admission_io as io
import authority
import candidate_admission as candidate
import vjp_cases as cases
import reference_records_v4 as reference

need = io.need

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def inverse(before, after, edits):
    value = before
    for row in edits:
        need(row["count"] == 1 and value.count(row["before"]) == 1,
             "one complete declared forward edit")
        value = value.replace(row["before"], row["after"], 1)
    need(value == after, "whole forward equality")
    for row in reversed(edits):
        need(value.count(row["after"]) == 1, "one complete declared inverse edit")
        value = value.replace(row["after"], row["before"], 1)
    need(value == before, "whole original body restored")
    return True

def run(root, contract, inputs):
    bodies = {name: local(root, contract, name, inputs) for name in contract["files"]}
    python = []
    for name, raw in bodies.items():
        if name.endswith(".py"):
            tree = ast.parse(raw, filename=name)
            compile(tree, name, "exec", dont_inherit=True, optimize=0)
            python.append(name)
    core = io.parse(bodies["producer-core-contract.json"])
    need(core["status"] == "INACTIVE_COMPLETE_CORE_REQUIRES_ACTUAL_ADMISSION"
         and set(core["files"]) == set(contract["retained_core_files"]) - {"producer-core-contract.json"},
         "the complete frozen25 core is retained independently of future actual bindings")
    for name, expected in core["files"].items():
        need(io.identity(bodies[name]) == expected, ("whole frozen core body", name))
    provenance = io.parse(bodies["whole-provenance.json"])
    parent_sets = (provenance["whole_original_parent_sources"], provenance["whole_original_reference_sources"])
    for row in core["whole_retained_files"]:
        before = next((group[row["before_path"]] for group in parent_sets
                       if row["before_path"] in group), None)
        need(before is not None and before["text"].encode() == bodies[row["after_path"]]
             and io.identity(bodies[row["after_path"]]) == row["before_identity"] == row["after_identity"],
             ("whole original capture/observer/decoder body", row["after_path"]))
    derivation = io.parse(bodies["whole-reference-binding-derivation.json"])
    targets = ("reference_records_v4.py", "vjp_cases.py", "vjp_gate.py")
    need(len(derivation["records"]) == 3, "all three complete reference-schema adapters")
    for row, target in zip(derivation["records"], targets):
        before, after = row["before"], row["after"]
        need(io.identity(before["text"].encode()) == {key: before[key] for key in
             ("bytes", "sha256", "git_blob_sha1")} and
             io.identity(after["text"].encode()) == {key: after[key] for key in
             ("bytes", "sha256", "git_blob_sha1")} and after["text"].encode() == bodies[target],
             "complete module endpoints are the frozen original bodies")
        inverse(before["text"], after["text"], row["edits"])
    auth = io.parse(bodies["whole-authority-derivation.json"])
    need(io.identity(auth["before_parent_text"].encode()) == auth["before_parent_pin"]
         and auth["before_parent_text"].count(auth["before_function"]) == 1
         and io.identity(auth["before_function"].encode()) == auth["before_function_pin"]
         and io.identity(auth["after_function"].encode()) == auth["after_function_pin"],
         "whole original authority parent and function")
    inverse(auth["before_function"], auth["after_function"], auth["edits"])
    need((auth["prefix"]+auth["after_function"]+auth["suffix"]).encode() == bodies["authority.py"],
         "whole authority wrapper retains the original complete stream predicates")
    recipes_raw = bodies["frozen-recipes24.jsonl"]
    plan = cases.plan(recipes_raw)
    static_rows = []
    for row in plan["cases"]:
        static_rows.append(dict(index=row["index"], kind=row["kind"], domain=row["domain"],
            base_rank=row["rank_base"], view_rank=row["rank_view"], dtype=row["dtype"],
            release_order=row["native_release_order"],
            planned_public_snapshot_counts=row["public_snapshot_counts"],
            planned_snapshots=row["snapshot_positions"], planned_frames=row["planned_exchange_frames"],
            planned_owners=row["planned_owner_observations"], planned_events=row["planned_ordered_events"],
            planned_created=row["tensors_created"], planned_export=row["planned_exported_gradients"],
            planned_domain_refusal=row["planned_domain_refusals"],
            planned_late_rollback=row["planned_late_vjp_rollbacks"]))
    t = plan["totals"]
    static_totals = dict(planned_snapshots=t["snapshot_positions"],
        planned_frames=t["planned_exchange_frames"], planned_owners=t["planned_owner_observations"],
        planned_events=t["planned_ordered_events"], planned_created=t["tensors_created"],
        planned_export=t["planned_exported_gradients"], planned_domain_refusal=t["planned_domain_refusals"],
        planned_late_rollback=t["planned_late_vjp_rollbacks"], planned_snapshot_fields=t["snapshot_fields"])
    projected = dict(schema="heptatorch.typed-vjp1555.static-protocol-enumeration.v1",
        status="V8_STATIC_SMALL_INTEGER_ENUMERATION_ONLY", recipe_pin=io.identity(recipes_raw),
        whole_recipe_bytes_preserved=True, I64_shape_stride_roundtrip_performed=False,
        case_count=24, cases=static_rows, totals=static_totals, actual_NATIVE=None, actual_reference=None,
        derivation="Only index/domain/release/dtype/rank fields are used; full original Python JSON integers will be parsed from original recipes, never this projection.")
    need(projected == io.parse(bodies["planned-protocol.json"]),
         "complete original static protocol via explicit full field-name mapping")
    need(plan["totals"]["snapshot_positions"] == 264 and plan["totals"]["snapshot_fields"] == 4488
         and plan["totals"]["planned_exchange_frames"] == 324
         and plan["totals"]["planned_owner_observations"] == 1128
         and plan["totals"]["planned_ordered_events"] == 1452
         and plan["totals"]["tensors_created"] == plan["totals"]["tensors_released"] == 84
         and plan["totals"]["planned_domain_refusals"] == 12
         and plan["totals"]["planned_late_vjp_rollbacks"] == 12
         and plan["totals"]["planned_exported_gradients"] == 12,
         "all fixed declared producer denominators without running its protocol")
    need(reference.source_identity(recipes_raw) == io.parse(bodies["reference-source-contract.json"])["recipes"]
         and reference.identity(recipes_raw) == reference.RECIPE_ID,
         "actual reference uses three-field identity; original recipe two-field identity stays unchanged")
    fixed = io.parse(bodies["candidate-binding.json"])
    def obj(name):
        return io.parse(bodies["evidence/candidate-"+name+".json"])
    planned, inventory = obj("cold-planned-inputs"), obj("cold-inventory")
    build, own, admission = obj("cold-build"), obj("own-report"), obj("cold-admission")
    config, source_build = obj("cold-config"), obj("source-build-contract")
    partition = source_build["expected_manifest"]
    candidate.inventory_set(planned, inventory, fixed)
    candidate.build_semantics(build, own, admission, config, source_build, partition, fixed)
    cold_H = obj("cold-H"); cold_request = obj("cold-intent")["request"]
    authority.admit(bodies["evidence/candidate-cold-H.json"], cold_request, fixed["cold_job"])
    native_origin_raw = bodies["history/original-native16970-H.json"]
    native_origin = io.parse(native_origin_raw)
    authority.admit(native_origin_raw, native_origin["request"], "1a2730e7c66-10ced-16970")
    native_request = native_origin["request"]
    need(contract["native_resources"] == dict(
        timeout_seconds=native_request["timeout_seconds"],
        cpu_quota_percent=native_request["cpu_quota_percent"],
        memory_max_bytes=native_request["memory_max_bytes"],
        env=native_request["env"], Session_timeout_seconds=120)
        == dict(timeout_seconds=7200, cpu_quota_percent=100,
                memory_max_bytes=8*(1 << 30), env={}, Session_timeout_seconds=120),
        "whole original native request resources retained without numerical credit")
    rejected = []
    def reject(label, invoke):
        try:
            invoke()
        except ValueError as error:
            rejected.append(dict(label=label, error_type="ValueError", message=str(error)))
        else:
            need(False, ("source refusal was not raised", label))
    first = sorted(inventory)[0]
    for label, operation in (
        ("inventory-missing", lambda value: value.pop(first)),
        ("inventory-extra", lambda value: value.__setitem__(first+".extra", copy.deepcopy(value[first]))),
        ("inventory-path-replaced", lambda value: value.__setitem__(first+".moved", value.pop(first))),
        ("inventory-mode", lambda value: value[first].__setitem__("mode", value[first]["mode"] ^ 0o100)),
        ("inventory-SHA", lambda value: value[first].__setitem__("sha256", "0"*64))):
        changed = copy.deepcopy(inventory); operation(changed)
        reject(label, lambda changed=changed: candidate.inventory_set(planned, changed, fixed))
    mutations = (
        ("cold-object-reuse", lambda value: value.__setitem__("objects_reused", True)),
        ("cold-missing-tool", lambda value: value["processes"].pop()),
        ("cold-tool-stderr", lambda value: value["processes"][0].__setitem__("stderr_bytes", 1)),
        ("cold-function-count", lambda value: value.__setitem__("functions", 1554)),
        ("cold-ELF-SHA", lambda value: value.__setitem__("native_sha256", "0"*64)),
        ("cold-stack-accounting", lambda value: value["stack"].__setitem__("required_stack_bytes", 1)))
    for label, operation in mutations:
        changed = copy.deepcopy(build); operation(changed)
        reject(label, lambda changed=changed: candidate.build_semantics(
            changed, own, admission, config, source_build, partition, fixed))
    changed = copy.deepcopy(cold_H); changed["request"]["timeout_seconds"] += 1
    reject("authority-request-drift", lambda: authority.admit(io.encode(changed), cold_request, fixed["cold_job"]))
    changed = copy.deepcopy(cold_H); terminal = io.parse(changed["terminal_raw"]); terminal["exit_code"] = 1
    changed["terminal_raw"] = io.encode(terminal).decode()
    reject("authority-nonzero-exit", lambda: authority.admit(io.encode(changed), cold_request, fixed["cold_job"]))
    changed = copy.deepcopy(cold_H); page = io.parse(changed["output_pages_raw"][0])
    page["stdout"]["bytes_hex"] = page["stdout"]["bytes_hex"][:-2]
    changed["output_pages_raw"][0] = io.encode(page).decode()
    reject("authority-incomplete-raw-stream", lambda: authority.admit(io.encode(changed), cold_request, fixed["cold_job"]))
    need(len(rejected) == 14 and len({row["label"] for row in rejected}) == 14,
         "all14 distinct actual-source admission refusals")
    return dict(schema="heptatorch.typed-vjp1555.producer-source-controls.v1",
        status="PASS_COMPLETE_CODE_AND_ACTUAL_IDENTITY_SOURCE_CONTROLS_ONLY",
        python_modules=len(python), python_files=python,
        complete_retained_core_files=25, complete_original_capture_observer_files=14,
        whole_reference_adapter_inverses=3, whole_authority_function_inverse=1,
        actual_candidate_inventory_positive=True, actual_build_positive=True,
        actual_original_cold_H_positive=True, complete_original_recipe_plan_positive=True,
        rejection_count=14, rejections=rejected, planned_protocol=plan,
        Tensor_executed=False, Torch_executed=False, compiler_executed=False,
        original_reference_reexecuted=False, old_qualification_transferred=False)
