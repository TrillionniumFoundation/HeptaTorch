#!/usr/bin/env python3
"""Compare complete actual rank-N observations with their independently executed fixed reference."""
import argparse
import hashlib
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
    for name in ("native", "reference", "reference-source", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("source-sha256", "native-sha256", "reference-sha256"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--functions", type=int, required=True)
    p.add_argument("--build-label", default="cold3238")
    a = p.parse_args()
    N, R, S = a.native, a.reference, a.reference_source
    B = Path(a.build_label)
    need(B == Path("/data/heptatorch-native-gap-r5-partial3334-cold-r131-v2-after-fenced3d2a/cold3334") and B.is_absolute(),
         "exact independent original partial3283 cold-build directory")
    bound = {}
    def get(path):
        raw = read(path)
        bound[str(path)] = pin(raw)
        return raw
    def obj(path):
        return json.loads(get(path))
    get(Path(__file__))
    ns = obj(N / "actual-observation-summary.json")
    cs = obj(B / "report.json")
    obs = obj(N / "partial20/actual/report.json")
    need(ns["observation_status"] == obs["status"] == "PASS_COMPLETE_OBSERVATION_ONLY"
         and not ns["observation_failed"] and not obs["observation_failed"]
         and ns["observation_report"] == pin(get(N / "partial20/actual/report.json"))
         and dict(bytes=98279, sha256="e01fe7575ce8d1950e9f004e8170cc61c29fc39304c61ab7abb4d5be2f993f9f") == pin(get(B / "report.json")),
         "complete original native observation and cold reports")
    t = ns["actual_process"]
    need(t == obj(N / "native-process/terminal.json") and
         t["exit_code"] == 0 and t["stdout_EOF"] and t["stderr_EOF"] and
         t["stderr_bytes"] == 0 and not t["running_descendants_after_cleanup"] and
         not t.get("timed_out"), "complete original native observation terminal")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "native-process" / ("runner." + channel))) ==
             dict(bytes=t[channel + "_bytes"], sha256=t[channel + "_sha256"]),
             "whole original outer native observation stream")
    outer = obj(B.parent / "cold-build-summary.json")
    terminal = obj(B.parent / "cold-build-process/terminal.json")
    need(outer["status"] == "PASS_PAIRED_COLD_BUILD_ONLY" and
         outer["whole_paired_report"] == pin(get(B / "report.json")) and
         terminal == outer["actual_process"] and terminal["exit_code"] == 0 and
         terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
         not terminal["running_descendants_after_cleanup"] and not terminal.get("timed_out"),
         "entire actual paired builder terminal and complete report")
    for channel in ("stdout", "stderr"):
        need(pin(get(B.parent / "cold-build-process" / ("runner." + channel))) ==
             dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
             "complete paired builder stream " + channel)
    phases = ("compose", "partition", "native-first", "native-second")
    need([r["stage"] for r in cs["processes"]] == list(phases),
         "every original independent paired build phase in order")
    for phase, evidence in zip(phases, cs["processes"], strict=True):
        directory = B / "processes" / phase
        terminal = obj(directory / "process.json")
        need(terminal == evidence and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and
             terminal["stderr"]["bytes"] == 0 and not terminal["timed_out"],
             "every entire actual paired phase terminal " + phase)
        for channel in ("stdout", "stderr"):
            need(pin(get(directory / (channel + ".bin"))) == terminal[channel],
                 "every entire actual paired phase stream " + phase + "/" + channel)
    for filename, expected in cs["inputs"].items():
        need(pin(get(Path(filename))) == expected, "each complete original paired build input")
    for label, expected in cs["child_reports"].items():
        need(pin(get(Path(expected["path"]))) == {k:expected[k] for k in ("bytes", "sha256")},
             "each complete original paired child report " + label)
    admission = obj(B / "composed/source-admission.json")
    need(cs["status"] == "PASS_RANKN_F64_NONLEAF_PARTIAL3334_PAIRED_COLD_BUILD_ONLY" and
         pin(get(B / "composed/source-admission.json")) ==
         dict(bytes=60833, sha256="095ab8eb75b47a540f9f69f466c82b9b5237bf28479f292296f884a5ca71b3ef") and
         admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and admission["complete_parent_inverse"] and
         admission["all_inputs_unchanged"] and admission["all_new_and_changed_SSA_checked"] and
         admission["all_call_arities_and_DAG_checked"] and admission["untouched_functions"] == 3319,
         "entire source admission with complete parent inverse and native code gates")
    inverse = obj(B / "composed/whole-parent-inverse.json")
    need(pin(get(B / "composed/whole-parent-inverse.json")) == admission["whole_parent_inverse"] and
         pin(get(B / "composed/complete-delta.hepta")) == admission["whole_delta"] and
         inverse["complete_parent_inverse"] and inverse["parent"] == inverse["restored_parent"] ==
         admission["parent"], "entire exact delta and whole original parent inverse")
    need(pin(get(B.parent / "source3334/source-index.json")) == admission["source_index"] and
         obj(B.parent / "source3334/source-index.json") == admission["source_inputs"],
         "complete frozen private Version producer inventory")
    for name, wanted in admission["source_inputs"]["files"].items():
        need(pin(get(B.parent / "source3334" / name)) == wanted,
             "each complete original private Version producer input")
    compose_argv = cs["processes"][0]["argv"]
    need(compose_argv.count("--parent") == 1, "one exact complete original parent argument")
    parent_path = Path(compose_argv[compose_argv.index("--parent") + 1])
    need(pin(get(parent_path)) == admission["parent"], "whole original source parent")
    source_index = obj(N / "source-index.json")
    need(source_index == obs["inputs"] and pin(get(N / "source-index.json")) == ns["source_index"],
         "whole frozen native observer inventory")
    for name, wanted in source_index.items():
        need(pin(get(N / "source/tests/rankn_nonleaf_f64_probe_v1" / name)) == wanted,
             "whole frozen native observer source " + name)
    need(cs["builds"]["native-first"]["artifacts"] == cs["builds"]["native-second"]["artifacts"] and
         all(cs["builds"][label]["units"] == 63 and
             len(cs["builds"][label]["artifacts"]) == 196
             for label in ("native-first", "native-second")),
         "each independent full cold product inventory and all native units")
    for label in ("native-first", "native-second"):
        need(pin(get(B / label / "build.json")) ==
             {k:cs["child_reports"][label][k] for k in ("bytes", "sha256")},
             "entire independent build metadata identity")
        for name, wanted in cs["builds"][label]["artifacts"].items():
            relative = Path(name)
            need(not relative.is_absolute() and ".." not in relative.parts, "ordinary complete product path")
            need(pin(get(B / label / relative)) == wanted,
                 "each complete independent cold product " + label + "/" + name)
    it = obj(N / "partial20/terminal.json")
    need(it["exit_code"] == 0 and it["stdout_EOF"] and it["stderr_EOF"] and it["stderr_bytes"] == 0
         and not it["running_descendants_after_cleanup"] and not it.get("timed_out"),
         "original whole16 inner native process")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "partial20/process" / ("runner." + channel))) ==
             dict(bytes=it[channel + "_bytes"], sha256=it[channel + "_sha256"]),
             "whole original16 native stream " + channel)
    need(cs["complete_products_identical"] and cs["all_inputs_unchanged"]
         and cs["functions"] == a.functions and cs["native_sha256"] == a.native_sha256
         and cs["source"]["sha256"] == a.source_sha256,
         "explicit selected complete cold build subject")
    for label in ("native-first", "native-second"):
        directory = B / label
        build = obj(directory / "build.json")
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and not build["objects_reused"]
             and build["all_inputs_unchanged"] and build["functions"] == a.functions,
             "complete separate cold native build")
        need(pin(get(directory / "heptatorch"))["sha256"] ==
             build["native_sha256"] == a.native_sha256 and
             pin(get(directory / "runtime.hepta"))["sha256"] ==
             build["source_sha256"] == a.source_sha256, "exact independently built image and source")
    need(obs["source"]["sha256"] == a.source_sha256 and obs["native"]["sha256"] == a.native_sha256,
         "actual observation belongs to the exact chosen image")
    rs = obj(R / "summary.json")
    suite = obj(R / "actual/report.json")
    worker = obj(R / "actual/actual-provenance/rankn-partial-shared-version-fixed20-report.json")
    eleven = obj(R / "actual/actual-provenance/report.json")
    reference_raw = get(R / "actual/actual-provenance/native-reference.json")
    reference = json.loads(reference_raw)
    need(pin(reference_raw)["sha256"] == a.reference_sha256 and
         pin(reference_raw) == rs["reference"] == suite["actual_native_reference"] == worker["native_reference"],
         "entire separately fixed actual reference bytes")
    need(rs["status"] == suite["status"] == "PASS_COMPLETE_FIXED_TORCH20_PARTIAL_SHARED_VERSION_AND_FULL_CUSTODY"
         and worker["status"] == "OBSERVED_ALL20_ACTUAL_FIXED_TORCH_PARTIAL_SHARED_VERSION_CASES"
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
    plan_raw = get(N / "source/tests/rankn_nonleaf_f64_probe_v1/cases.json")
    need(plan_raw == get(S / "cases.json") and pin(plan_raw) == reference["case_source"] == obs["plan"],
         "every original literal case byte unchanged")
    plan = json.loads(plan_raw)
    need(len(plan["cases"]) == obs["cases"] == reference["cases"] == len(obs["rows"]) ==
         len(reference["rows"]) == 20 and sum(c["mode"] == "shared" for c in plan["cases"]) == 12 and
         sum(c["mode"] == "version6" for c in plan["cases"]) == 8, "whole frozen literal20 population")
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
        need(native == obj(N / "partial20/actual" / ("%03d" % index) / "report.json"),
             "whole aggregate native row equals its original individual report")
        need(native["name"] == target["name"] == spec["name"] and native["spec"] == target["spec"] == spec
             and native["status"] == "PASS_COMPLETE_OBSERVATION_ONLY" and native["native_exit_code"] == 0
             and target["status"] == "OBSERVED_ACTUAL_FIXED_TORCH_PARTIAL20_CASE",
             "complete original same-name and same-case native observation")
        name = spec["name"]
        for key in spec["inputs"]:
            compare(name, "input/" + key, native["inputs"][key], target["inputs"][key])
        compare(name, "seed", native["seed"], target["seed"])
        if spec["mode"] == "version6":
            compare(name, "root-seed", native["root_seed"], target["root_seed"])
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
        need(completed, "every original partial3334 case reached the declared partial58 path")
        if spec["mode"] == "version6":
            need(native["mutation"]["operation"] == spec["mutation"] and
                 set(native["inputs_after_mutation"]) == set(target["inputs_after_mutation"]) == set(spec["inputs"]),
                 "same actual no-grad fill and complete mutated input population")
            for key in spec["inputs"]:
                compare(name, "after-mutation/" + key, native["inputs_after_mutation"][key],
                        target["inputs_after_mutation"][key])
            child = spec["operations"][-1]
            child_kind = 25 if child["kind"] == "matmul" else child["operation"]
            expected = [6, 2, 1, 25] if child["kind"] == "matmul" else [6, 1, 0, 25]
            first, early, second = (native[key] for key in ("first_error", "root_error", "second_error"))
            need(first["status"] == 0 and first["value"] == 6 and first["payload"] == expected and
                 native["backward"]["value"] == 6,
                 "earlier ready nodes and leaves commit before the actual later SavedVersion failure")
            need(early["status"] == 0 and early["value"] == 6 and early["payload"] == [6, 0, 0, 25] and
                 early["complete_Owner_equal"] and early["before"] == early["after"],
                 "early root SavedVersion failure preserves every native Owner byte")
            if spec["partial_retain"]:
                need(second["status"] == 0 and second["value"] == 6 and second["payload"] == expected,
                     "retained ready nodes and earlier leaves execute again before version6")
            else:
                need(second["status"] == 0 and second["value"] == 10 and
                     second["payload"] == [10, 0, 0, child_kind] and
                     second["complete_Owner_equal"] and second["before"] == second["after"],
                     "released child fails before visiting any node and preserves every Owner byte")
            for phase in ("first_error", "root_error", "second_error"):
                exception = target[phase]["exception"]
                expected_message = ("Trying to backward through the graph a second time"
                    if phase == "second_error" and not spec["partial_retain"] else
                    "modified by an inplace operation")
                need(exception and exception["type"] == "RuntimeError" and
                     expected_message in exception["message"], "unchanged actual PyTorch exception " + phase)
                need(set(native[phase]["gradients"]) == set(target[phase]["gradients"]) ==
                     {key for key,value in spec["inputs"].items() if value["requires"]},
                     "complete committed leaf-gradient census after " + phase)
                for key in native[phase]["gradients"]:
                    compare(name, phase + "-gradient/" + key, native[phase]["gradients"][key],
                            target[phase]["gradients"][key])
            compare(name, "seed-after", native["seed_after"], target["seed_after"])
            compare(name, "root-seed-after", native["root_seed_after"], target["root_seed_after"])
            root_name, child_name = spec["held_root"], child["name"]
            original_root = native["before_partial"]["nodes"][root_name]
            need(original_root["kind"] == 25 and original_root["incoming"] > 0 and
                 original_root["saved_left"] and original_root["saved_right"] and original_root["released"] == 0,
                 "the actual held root retains its original Saved operands after mutation")
            for phase in ("after_first_error", "after_second_error"):
                graph = native[phase]["nodes"]
                need(graph[root_name]["complete_words"] == original_root["complete_words"] and
                     graph[root_name]["node"] == original_root["node"] and
                     graph[child_name]["released"] == 1 - spec["partial_retain"],
                     "failing root and visited child retain the complete declared lifecycle after " + phase)
            need(native["final_lifetime"] and not native.get("cleanup_errors") and
                 not native.get("finish_error"), "complete original cleanup and lifetime observer succeeded")
        if completed and spec["mode"] == "shared":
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
            for phase in ("backward", "second_backward"):
                need(native[phase]["status"] == native[phase]["value"] == 0 and
                     native[phase]["payload"] == expected,
                     "both partial58 rounds visit every distinct required node and leaf exactly once")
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
            need(native["after_free"]["status"] == 0 and native["after_free"]["value"] == 10 and
                 native["after_free"]["payload"] == [10, 0, 0, kind] and
                 native["after_free"]["before"] == native["after_free"]["after"] and
                 native["after_free"]["complete_Owner_equal"] and
                 target["after_free_exception"]["type"] == "RuntimeError",
                 "actual freed-graph partial58 errors and complete unchanged native Owner")
            need(native["transactional_after_free"]["status"] == 7 and
                 native["transactional_after_free"]["before"] == native["transactional_after_free"]["after"] and
                 native["transactional_after_free"]["complete_Owner_rollback_verified"],
                 "existing ordinary57 after-free ABI remains unchanged")
        rows.append(dict(name=name,mode=spec["mode"],forward_and_backward_completed=completed,
                         differing_fields=sum(d["name"] == name for d in differences)))
    complete = [r["name"] for r in rows if r["forward_and_backward_completed"]]
    incomplete = [r["name"] for r in rows if not r["forward_and_backward_completed"]]
    need(len(complete) == 20 and not incomplete and incomplete == obs["functionality_incomplete"],
         "all original twenty scenarios were actually observed through partial58")
    for filename, wanted in bound.items():
        need(pin(read(Path(filename))) == wanted, "every complete joined original input unchanged")
    report = dict(schema="heptatorch.partial3334.partial58-shared12-version8.strict-fixed20-join.v1",
        status="PASS_EXACT_COMPLETED_SCOPES_WITH_EXPLICIT_GAPS" if not differences else "FAIL_STRICT_NUMERICS",
        functions=a.functions,source_sha256=a.source_sha256,native_sha256=a.native_sha256,
        reference_sha256=a.reference_sha256,cases_observed=20,completed_cases=len(complete),
        numerically_qualified_cases=complete if not differences else [],
        functionality_incomplete=incomplete,comparison_fields=list(FIELDS),
        tensor_snapshots=sum(r["tensor"] for r in comparisons),
        field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),differences=differences,
        rows=rows,comparisons=comparisons,inputs=bound,all_inputs_unchanged=True,
        original_20_cases_unchanged=True,all_original_native_ownership_assertions_retained=True,
        version6_cases_observed=8, version6_cases_qualified=all(not r["differing_fields"] for r in rows if r["mode"] == "version6"),
        shared_cases_observed=12, individually_exact_cases=[r["name"] for r in rows if not r["differing_fields"]],
        original_11_and_full_custody_verified=True,native_retained_second_backward_tested=True, native_after_free_complete_rollback_tested=True,
        partial3334_independent_original_execution=True, frozen3268_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","completed_cases","tensor_snapshots","field_comparisons",
          "absent_gradients","numerically_qualified_cases","functionality_incomplete","differences")}),flush=True)
    return int(bool(differences))
if __name__ == "__main__":
    raise SystemExit(main())
