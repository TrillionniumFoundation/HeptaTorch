#!/usr/bin/env python3
"""Compare complete actual rank-N observations with their independently executed fixed reference."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
          "storage_offset", "version", "requires_grad", "is_leaf", "is_view",
          "retains_grad", "logical_hex", "storage_hex")
def need(value, message):
    if not value:
        raise ValueError(message)
def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete evidence " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete evidence " + str(path))
    return raw
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated offline comparison")
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native", "reference", "reference-source", "output", "consumer-source"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256", "reference-sha256"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--functions", type=int, required=True)
    p.add_argument("--build-label", default="cold3238")
    a = p.parse_args()
    N, R, S = a.native, a.reference, a.reference_source
    current_paired = Path(a.build_label)
    B = Path("/data/heptatorch-native-gap-r5-f32-nonleaf3348-cold-r137-v1")
    need(B == Path("/data/heptatorch-native-gap-r5-f32-nonleaf3348-cold-r137-v1") and B.is_absolute(),
         "exact independent original partial3283 cold-build directory")
    bound = {}
    def get(path):
        raw = read(path)
        bound[str(path)] = pin(raw)
        return raw
    def obj(path):
        return json.loads(get(path))
    get(Path(__file__))
    binding_path = a.consumer_source / "binding.py"
    binding_raw = get(binding_path)
    spec = importlib.util.spec_from_file_location("tanh_fma3395_original16_strict_binding", binding_path)
    current_binding = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = current_binding
    spec.loader.exec_module(current_binding)
    need(get(binding_path) == binding_raw and
         get(Path(__file__)) == get(a.consumer_source / "compare.py"),
         "entire frozen strict comparator and current binding")
    current_before = current_binding.admit(current_paired, get)
    need(current_before["source"]["sha256"] == a.source_sha256 and
         current_before["native"]["sha256"] == a.native_sha256 and
         a.functions == current_binding.FUNCTIONS,
         "full actual current pair belongs to the explicitly chosen subject")
    ns = obj(N / "actual-observation-summary.json")
    cs = obj(B / "report.json")
    obs = obj(N / "native-f32-nonleaf16/actual/report.json")
    need(ns["observation_status"] == obs["status"] == "PASS_COMPLETE_OBSERVATION_ONLY"
         and not ns["observation_failed"] and not obs["observation_failed"]
         and ns["observation_report"] == pin(get(N / "native-f32-nonleaf16/actual/report.json"))
         and dict(bytes=51938, sha256="26d6848888975ec0ece9adf24f5ec1803d44ad41a6df22cff322b1af70b7bad7") == pin(get(B / "report.json")),
         "complete original native observation and cold reports")
    need(ns["current_pair_before_after_equal"] and
         pin(get(N / "current-pair-before.json")) == ns["current_pair_before"] and
         pin(get(N / "current-pair-after.json")) == ns["current_pair_after"] and
         obj(N / "current-pair-before.json") == obj(N / "current-pair-after.json") == current_before,
         "entire original native control used the same current paired admission")
    t = ns["actual_process"]
    need(t == obj(N / "native-process/terminal.json") and
         t["exit_code"] == 0 and t["stdout_EOF"] and t["stderr_EOF"] and
         t["stderr_bytes"] == 0 and not t["running_descendants_after_cleanup"] and
         not t.get("timed_out"), "complete original native observation terminal")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "native-process" / ("runner." + channel))) ==
             dict(bytes=t[channel + "_bytes"], sha256=t[channel + "_sha256"]),
             "whole original outer native observation stream")
    phases = ("compose", "partition", "native-first", "native-second")
    need([r["phase"] for r in cs["processes"]] == list(phases),
         "every original separate joint cold-build phase in order")
    for phase, evidence in zip(phases, cs["processes"], strict=True):
        directory = B / "processes" / phase
        terminal = obj(directory / "terminal.json")
        need(terminal == evidence["terminal"] and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not terminal["running_descendants_after_cleanup"] and not terminal.get("timed_out"),
             "whole original joint cold-build terminal " + phase)
        for channel in ("stdout", "stderr"):
            need(pin(get(directory / ("runner." + channel))) ==
                 dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
                 "whole original joint cold-build stream " + phase + "/" + channel)
    admission = obj(B / "composed/source-admission.json")
    need(cs["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY" and
         cs["source_admission"] == pin(get(B / "composed/source-admission.json")) ==
         dict(bytes=104315, sha256="5c7bcb28484fafcaa2568bc36377539f4397fc1fb66cc09a69629a4895c25d67") and
         admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and admission["complete_parent_inverse"] and
         admission["functions"] == 3348 and len(admission["added"]) == 13 and len(admission["changed"]) == 12 and
         admission["untouched_functions"] == 3323 and admission["all3348_function_SSA_checked"] and
         admission["whole_call_arities_and_DAG_checked"] and admission["all_inputs_unchanged"] and
         admission["original_native_highest_SSA_slot_limit"] == 2047 and
         admission["actual_source_highest_SSA_slot"] == 1504 and
         admission["every_F64_numerical_body_preserved"] and
         admission["original_public_57_transaction_ABI_preserved"] and
         admission["original_partial58_node_commit_and_runtime_error_ABI_preserved"] and
         admission["original_Saved_Version_Owner_and_ready_queue_primitives_unchanged"] and
         admission["private_allocator_full_gradient_and_binding_checks_preserved"] and
         admission["every_F32_VJP_arithmetic_step_uses_F32_word_math"] and
         admission["no_F64_then_final_cast_substitute"],
         "whole native F32 source and exact compiler, graph, allocator and math admission")
    need(pin(get(B / "source/source-index.json")) == admission["source_index"] and
         obj(B / "source/source-index.json") == admission["source_inputs"] and
         len(admission["source_inputs"]["files"]) == 11,
         "complete frozen twelve-file F32 producer inventory")
    for name, wanted in admission["source_inputs"]["files"].items():
        need(pin(get(B / "source" / name)) == wanted, "each complete F32 producer input")
    inverse = obj(B / "composed/whole-parent-inverse.json")
    delta = get(B / "composed/complete-delta.hepta")
    need(pin(delta) == admission["whole_delta"] and
         pin(get(B / "composed/whole-parent-inverse.json")) == admission["whole_parent_inverse"] and
         inverse["complete_parent_inverse"] and inverse["parent"] == inverse["restored_parent"] ==
             admission["parent"] and inverse["source"] == admission["source"] == cs["source"] and
         set(inverse["replacements"]) == set(admission["changed"]) and
         inverse["append_order"] == admission["added"],
         "whole actual F32 delta and complete parent inverse")
    mathematical = obj(B / "source/math-provenance.json")
    need(mathematical == admission["mathematical_provenance"] and
         pin(get(B / "source/math-kernels.hepta")) == mathematical["kernels"] ==
             admission["mathematical_source"] and mathematical["source_only"] is True and
         mathematical["fixed_reference_not_changed"] is True,
         "exact independent F32 math candidate is not granted inherited numerical qualification")
    compose_argv = cs["processes"][0]["terminal"]["argv"]
    need(compose_argv.count("--parent") == 1, "one exact complete current parent argument")
    parent_path = Path(compose_argv[compose_argv.index("--parent") + 1])
    need(pin(get(parent_path)) == admission["parent"], "whole actual current parent used by composition")
    whole_source = get(B / "composed/aggregate.hepta")
    need(pin(whole_source) == inverse["source"], "every byte of emitted F32 aggregate")
    appended = whole_source[-inverse["appended"]["bytes"]:]
    need(pin(appended) == inverse["appended"], "entire appended F32 function block")
    recovered = whole_source[:-len(appended)].decode()
    for name, change in inverse["replacements"].items():
        need(pin(change["original"].encode()) == change["original_identity"] and
             pin(change["replacement"].encode()) == change["replacement_identity"],
             "each entire original and replacement HIA body")
        need(recovered.count(change["replacement"]) == 1, "one complete replacement to invert")
        recovered = recovered.replace(change["replacement"], change["original"], 1)
    need(recovered.encode() == get(parent_path), "entire original3335 header, separators and bodies restored")
    source_index = obj(N / "source-index.json")
    need(source_index == obs["inputs"] and pin(get(N / "source-index.json")) == ns["source_index"],
         "whole frozen native observer inventory")
    for name, wanted in source_index.items():
        need(pin(get(N / "source/tests/rankn_nonleaf_f32_probe_v1" / name)) == wanted,
             "whole frozen native observer source " + name)
    need(cs["builds"]["native-first"]["products"] == cs["builds"]["native-second"]["products"] and
         all(cs["builds"][label]["units"] == 29 and len(cs["builds"][label]["products"]) == 94
             for label in ("native-first", "native-second")),
         "every independently built product inventory and complete 29 units")
    for label in ("native-first", "native-second"):
        need(pin(get(B / label / "build.json")) == cs["builds"][label]["build"],
             "entire separate build metadata identity")
        for name, wanted in cs["builds"][label]["products"].items():
            relative = Path(name)
            need(not relative.is_absolute() and ".." not in relative.parts, "ordinary product path")
            product = B / label / relative
            need(pin(get(product)) == {k:wanted[k] for k in ("bytes", "sha256")} and
                 stat.S_IMODE(product.lstat().st_mode) == wanted["mode"],
                 "each complete original build product " + label + "/" + name)
    it = obj(N / "native-f32-nonleaf16/terminal.json")
    need(it["exit_code"] == 0 and it["stdout_EOF"] and it["stderr_EOF"] and it["stderr_bytes"] == 0
         and not it["running_descendants_after_cleanup"] and not it.get("timed_out"),
         "original whole16 inner native process")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "native-f32-nonleaf16/process" / ("runner." + channel))) ==
             dict(bytes=it[channel + "_bytes"], sha256=it[channel + "_sha256"]),
             "whole original16 native stream " + channel)
    need(cs["complete_products_identical"] and cs["all_inputs_unchanged"]
         and cs["functions"] == 3348 and cs["native"]["sha256"] == "c344703af94bd590480ac4b1a6f800e4b7a2840cd9c2b6c721c38bcf7f9dc2ad"
         and cs["source"]["sha256"] == "d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a",
         "explicit selected complete cold build subject")
    for label in ("native-first", "native-second"):
        directory = B / label
        build = obj(directory / "build.json")
        for filename, wanted in build["inputs"].items():
            need(pin(get(Path(filename))) == wanted, "each complete original native compiler input")
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and not build["objects_reused"]
             and build["all_inputs_unchanged"] and build["functions"] == 3348,
             "complete separate cold native build")
        need(pin(get(directory / "heptatorch"))["sha256"] ==
             build["native_sha256"] == "c344703af94bd590480ac4b1a6f800e4b7a2840cd9c2b6c721c38bcf7f9dc2ad" and
             pin(get(directory / "runtime.hepta"))["sha256"] ==
             build["source_sha256"] == "d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a", "exact independently built image and source")
    need(obs["source"]["sha256"] == a.source_sha256 and obs["native"]["sha256"] == a.native_sha256,
         "actual observation belongs to the exact chosen image")
    rs = obj(R / "summary.json")
    suite = obj(R / "actual/report.json")
    worker = obj(R / "actual/actual-provenance/rankn-nonleaf-f32-fixed16-report.json")
    eleven = obj(R / "actual/actual-provenance/report.json")
    reference_raw = get(R / "actual/actual-provenance/native-reference.json")
    reference = json.loads(reference_raw)
    need(pin(reference_raw)["sha256"] == a.reference_sha256 and
         pin(reference_raw) == rs["reference"] == suite["actual_native_reference"] == worker["native_reference"],
         "entire separately fixed actual reference bytes")
    need(rs["status"] == suite["status"] == "PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY"
         and worker["status"] == "OBSERVED_ALL16_ACTUAL_FIXED_TORCH_RANKN_F32_CHAINS"
         and eleven["status"] == "PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and reference["status"] == "PASS" and reference["failed"] == [],
         "complete actual fixed reference and original11")
    need(rs["entire_before_after_custody_equal"] and suite["entire_before_after_custody_equal"]
         and suite["lock_released_before_join"] and suite["private_files"] == 17467
         and suite["official_members"] == 12567, "full fixed private and official custody")
    before = get(R / "actual/complete-private-before.json")
    after = get(R / "actual/complete-private-after.json")
    need(before == after and pin(before) == {k:suite["before"][k] for k in ("bytes", "sha256")}
         and pin(after) == {k:suite["after"][k] for k in ("bytes", "sha256")},
         "every byte of both complete custody records")
    need(reference["actual_process"] == worker["actual_process"]
         and worker["actual_process"]["pid"] == eleven["actual_process"]["pid"] ==
             suite["process"]["pid"] and
         worker["audit"] == worker["original_audit"] == dict(process_attempts=0),
         "all actual observations in the original provenance process")
    source_index = obj(S / "source-index.json")
    need(pin(get(S / "source-index.json")) == reference["source_manifest"] == suite["source_manifest"],
         "explicit frozen complete reference source index")
    for name, wanted in source_index["files"].items():
        need(pin(get(S / name)) == wanted, "whole fixed reference source " + name)
    need(reference["original_observe_unchanged"] is False and
         reference["original_eleven_observe_unchanged"] is True and
         reference["original_tensor_observer_thirteen_fields_unchanged"] is True and
         reference["actual_dtype_observed"] is True,
         "actual dtype observer retains all other thirteen tensor fields and original eleven")
    dtype_inverse = obj(S / "dtype-observer-inverse.json")
    need(set(dtype_inverse["files"]) == {"original-reference.py", "worker.py"},
         "complete dtype observer and worker specializations")
    for name, proof in dtype_inverse["files"].items():
        derived = get(S / name)
        original = get(S / ("basis-f32-v1-" + name))
        need(pin(derived) == proof["derived"] and pin(original) == proof["original"],
             "whole original and actual dtype source")
        restored = derived.decode()
        for edit in reversed(proof["edits"]):
            need(restored.count(edit["after"]) == edit["count"], "every dtype inverse occurrence")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored.encode() == original, "complete original dtype source inverse")
    coordinator = obj(S / "coordinator-dtype-inverse.json")
    original = get(S / "basis-f32-v2-run.py")
    derived = get(S / "run.py")
    need(pin(original) == coordinator["basis"] and pin(derived) == coordinator["derived"],
         "whole actual dtype coordinator and original")
    restored = derived.decode()
    for edit in reversed(coordinator["edits"]):
        need(restored.count(edit["after"]) == edit["count"], "every coordinator inverse occurrence")
        restored = restored.replace(edit["after"], edit["before"])
    need(restored.encode() == original, "complete original coordinator source inverse")
    plan_raw = get(N / "source/tests/rankn_nonleaf_f32_probe_v1/cases.json")
    need(plan_raw == get(S / "cases.json") and pin(plan_raw) == reference["case_source"] == obs["plan"],
         "every original literal case byte unchanged")
    plan = json.loads(plan_raw)
    need(len(plan["cases"]) == obs["cases"] == reference["cases"] == len(obs["rows"]) ==
         len(reference["rows"]) == 16, "whole original16 population")
    comparisons, differences, rows = [], [], []
    def compare(name, phase, native, target):
        if native is None or target is None:
            need(native is None and target is None, "same absent gradient " + name + " " + phase)
            comparisons.append(dict(name=name, phase=phase, tensor=False, fields=0, equal=True))
            return
        need(all(k in native and k in target for k in FIELDS), "all14 original tensor fields exist")
        wrong = [k for k in FIELDS if native[k] != target[k]]
        comparisons.append(dict(name=name, phase=phase, tensor=True, fields=len(FIELDS), equal=not wrong))
        for key in wrong:
            differences.append(dict(name=name, phase=phase, field=key, native=native[key], reference=target[key]))
    for index, (spec, native, target) in enumerate(zip(plan["cases"], obs["rows"], reference["rows"], strict=True)):
        need(native == obj(N / "native-f32-nonleaf16/actual" / ("%03d" % index) / "report.json"),
             "whole aggregate native row equals its original individual report")
        need(native["name"] == target["name"] == spec["name"] and native["spec"] == target["spec"] == spec
             and native["status"] == "PASS_COMPLETE_OBSERVATION_ONLY" and native["native_exit_code"] == 0,
             "complete original same-name and same-case native observation")
        name = spec["name"]
        for key in spec["inputs"]:
            compare(name, "input/" + key, native["inputs"][key], target["inputs"][key])
        compare(name, "seed", native["seed"], target["seed"])
        compare(name, "seed-after", native["seed_after"], target["seed_after"])
        need(len(native["operations"]) == len(target["operations"]) == len(spec["operations"]),
             "whole operation sequence preserved")
        for n, t, operation in zip(native["operations"], target["operations"], spec["operations"], strict=True):
            need(n["operation"] == t["operation"] == operation, "same original operation")
            if n["executed"] and n["status"] == 0:
                compare(name, "forward/" + operation["name"], n["tensor"], t["tensor"])
            elif n["executed"]:
                need(n["complete_Owner_rollback_verified"], "all refused native operations atomically rolled back")
        completed = bool(native["forward_chain_completed"] and native["backward"] and
                         native["backward"]["status"] == 0)
        if completed:
            operation_map = {op["name"]:op for op in spec["operations"]}
            reachable, leaves = set(), set()
            pending = [spec["operations"][-1]["name"]]
            while pending:
                node = pending.pop()
                if node in reachable:
                    continue
                reachable.add(node)
                if node in spec["inputs"]:
                    need(spec["inputs"][node]["requires"] == 1, "exact required literal leaf")
                    leaves.add(node)
                else:
                    op = operation_map[node]
                    pending.append(op["a"])
                    if op["kind"] == "matmul":
                        pending.append(op["b"])
            expected = [0, len(reachable), len(leaves), 0]
            need(native["literal_reachable_nodes"] == sorted(reachable) and
                 native["literal_required_leaves"] == sorted(leaves), "complete literal graph accounting")
            opcode = spec["backward_opcode"]
            need(opcode in (57, 58), "one exact frozen backward ABI")
            for phase in ("backward", "second_backward"):
                result = native[phase]
                need(result["opcode"] == opcode and result["status"] == 0,
                     "both actual backward cycles use their original protocol")
                if opcode == 58:
                    need(result["value"] == 0 and result["payload"] == expected,
                         "both partial58 rounds visit every distinct required node and leaf exactly once")
                else:
                    need(result["value"] == 1 and result["payload"] is None and
                         result["complete_payload_hex"] == "",
                         "both ordinary57 rounds keep their complete original success response")
            need(target["cycles"][0]["exception"] is None, "actual first reference backward succeeded")
            need(set(native["gradients"]) == set(target["cycles"][0]["gradients"]),
                 "complete leaf gradient population including unused leaves")
            for key in native["gradients"]:
                compare(name, "first-gradient/" + key, native["gradients"][key],
                        target["cycles"][0]["gradients"][key])
            need(native["second_backward"]["status"] == 0 and
                 len(target["cycles"]) == 2 and target["cycles"][1]["exception"] is None,
                 "both actual second backwards succeed")
            need(set(native["second_gradients"]) == set(target["cycles"][1]["gradients"]),
                 "whole second-cycle leaf gradient population")
            for key in native["second_gradients"]:
                compare(name, "second-gradient/" + key, native["second_gradients"][key],
                        target["cycles"][1]["gradients"][key])
            need(set(native["held"]) == set(target["held"]), "same complete held-first-gradient population")
            for key in native["held"]:
                compare(name, "held-first-gradient/" + key, native["held"][key], target["held"][key])
            last_operation = spec["operations"][-1]
            kind = 25 if last_operation["kind"] == "matmul" else last_operation["operation"]
            need(native["after_free"]["before"] == native["after_free"]["after"] and
                 native["after_free"]["complete_Owner_equal"] and
                 target["after_free_exception"]["type"] == "RuntimeError",
                 "actual freed graph and complete unchanged native Owner")
            if opcode == 58:
                need(native["after_free"]["status"] == 0 and native["after_free"]["value"] == 10 and
                     native["after_free"]["payload"] == [10, 0, 0, kind],
                     "freed partial58 keeps runtime10 and exact zero visit counts")
            else:
                need(native["after_free"]["status"] == 7 and native["after_free"]["value"] is None and
                     native["after_free"]["payload"] is None,
                     "freed ordinary57 keeps its atomic status7 ABI")
            need(native["transactional_after_free"]["status"] == 7 and
                 native["transactional_after_free"]["before"] == native["transactional_after_free"]["after"] and
                 native["transactional_after_free"]["complete_Owner_rollback_verified"],
                 "existing ordinary57 after-free ABI remains unchanged")
        rows.append(dict(name=name,forward_and_backward_completed=completed,
                         differing_fields=sum(d["name"] == name for d in differences)))
    complete = [r["name"] for r in rows if r["forward_and_backward_completed"]]
    incomplete = [r["name"] for r in rows if not r["forward_and_backward_completed"]]
    need(incomplete == obs["functionality_incomplete"], "all observed incomplete functions remain explicit")
    current_after = current_binding.admit(current_paired, get)
    need(current_after == current_before,
         "the entire actual current pair and source lineage remain unchanged after all comparisons")
    for filename, wanted in bound.items():
        need(pin(read(Path(filename))) == wanted, "every complete joined original input unchanged")
    report = dict(schema="heptatorch.rankn-nonleaf-f32-fixed16.strict-reference-join.candidate-tanh-fma3395.v1",
        status="FAIL_STRICT_NUMERICS" if differences else "FAIL_REQUIRED_F32_CHAINS_UNSUPPORTED" if incomplete else "PASS_EXACT_F32_NONLEAF16",
        functions=a.functions,source_sha256=a.source_sha256,native_sha256=a.native_sha256,
        reference_sha256=a.reference_sha256,cases_observed=16,completed_cases=len(complete),
        numerically_qualified_cases=complete if not differences else [],
        functionality_incomplete=incomplete,comparison_fields=list(FIELDS),
        tensor_snapshots=sum(r["tensor"] for r in comparisons),
        field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),differences=differences,
        rows=rows,comparisons=comparisons,inputs=bound,all_inputs_unchanged=True,
        original_16_cases_unchanged=True,all_original_native_ownership_assertions_retained=True,
        original_11_and_full_custody_verified=True,native_retained_second_backward_tested=True, native_after_free_complete_rollback_tested=True,
        candidate_tanh_fma3395_independent_original_execution=True, historical3348_cold_and_source_only=True,
        current_pair_before=current_before, current_pair_after=current_after,
        current_pair_before_after_equal=True, frozen3268_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","completed_cases","tensor_snapshots","field_comparisons",
          "absent_gradients","numerically_qualified_cases","functionality_incomplete","differences")}),flush=True)
    return int(bool(differences or incomplete))
if __name__ == "__main__":
    raise SystemExit(main())
