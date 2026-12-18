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
    obs = obj(N / "held8/actual/report.json")
    need(ns["observation_status"] == obs["status"] == "PASS_COMPLETE_OBSERVATION_ONLY"
         and not ns["observation_failed"] and not obs["observation_failed"]
         and ns["observation_report"] == pin(get(N / "held8/actual/report.json"))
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
    it = obj(N / "held8/terminal.json")
    need(it["exit_code"] == 0 and it["stdout_EOF"] and it["stderr_EOF"] and it["stderr_bytes"] == 0
         and not it["running_descendants_after_cleanup"] and not it.get("timed_out"),
         "original whole16 inner native process")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "held8/process" / ("runner." + channel))) ==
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
    worker = obj(R / "actual/actual-provenance/rankn-held-partial58-fixed8-report.json")
    eleven = obj(R / "actual/actual-provenance/report.json")
    reference_raw = get(R / "actual/actual-provenance/native-reference.json")
    reference = json.loads(reference_raw)
    need(pin(reference_raw)["sha256"] == a.reference_sha256 and
         pin(reference_raw) == rs["reference"] == suite["actual_native_reference"] == worker["native_reference"],
         "entire separately fixed actual reference bytes")
    need(rs["status"] == suite["status"] == "PASS_COMPLETE_FIXED_TORCH8_HELD58_CASES_AND_FULL_CUSTODY"
         and worker["status"] == "OBSERVED_ALL8_ACTUAL_FIXED_TORCH_HELD58_CASES"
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
         len(reference["rows"]) == 8, "whole frozen held58 eight-case population")
    comparisons, differences, rows = [], [], []
    def compare(name, phase, native, target):
        if native is None or target is None:
            equal = native is None and target is None
            if native is not None:
                need(all(k in native for k in FIELDS), "all native fields retained for presence difference")
            if target is not None:
                need(all(k in target for k in FIELDS), "all reference fields retained for presence difference")
            comparisons.append(dict(name=name, phase=phase, tensor=False, fields=0, equal=equal,
                                    native_present=native is not None, reference_present=target is not None))
            if not equal:
                differences.append(dict(name=name, phase=phase, field="gradient_presence",
                                        native=native, reference=target))
            return
        need(all(k in native and k in target for k in FIELDS), "all14 original tensor fields exist")
        wrong = [k for k in FIELDS if native[k] != target[k]]
        comparisons.append(dict(name=name, phase=phase, tensor=True, fields=len(FIELDS), equal=not wrong))
        for key in wrong:
            differences.append(dict(name=name, phase=phase, field=key, native=native[key], reference=target[key]))
    for index, (spec, native, target) in enumerate(zip(plan["cases"], obs["rows"], reference["rows"], strict=True)):
        need(native == obj(N / "held8/actual" / ("%03d" % index) / "report.json"),
             "whole aggregate native row equals its original individual report")
        need(native["name"] == target["name"] == spec["name"] and native["spec"] == target["spec"] == spec
             and native["status"] == "PASS_COMPLETE_OBSERVATION_ONLY" and native["native_exit_code"] == 0,
             "complete original same-name and same-case native observation")
        name = spec["name"]
        for key in spec["inputs"]:
            compare(name, "input/" + key, native["inputs"][key], target["inputs"][key])
        compare(name, "seed", native["seed"], target["seed"])
        for key in ("root_seed", "root_seed_after", "seed_after"):
            compare(name, key, native[key], target[key])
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
            first = native["first_partial"]
            need(first["status"] == first["value"] == 0 and first["payload"] == [0, 3, 2, 0] and
                 target["first_partial"]["exception"] is None,
                 "actual held direct matmul58 commits exactly three visited nodes and two leaves")
            root_name = spec["held_root"]
            original = native["before_partial"]["nodes"][root_name]
            after = native["after_partial"]["nodes"][root_name]
            need(original["kind"] == 25 and original["incoming"] > 0 and original["released"] == 0 and
                 original["saved_left"] and original["saved_right"] and
                 (original["node"], original["incarnation"], original["incoming"]) ==
                 (after["node"], after["incarnation"], after["incoming"]),
                 "actual same held matmul identity and incoming child edge")
            need(after["released"] == 1 - spec["partial_retain"] and
                 (after["saved_left"], after["saved_right"]) ==
                 ((original["saved_left"], original["saved_right"]) if spec["partial_retain"] else (0, 0)),
                 "all original Saved handles follow the explicit retain flag")
            child = native["child_backward"]
            child_is_matmul = spec["operations"][-1]["kind"] == "matmul"
            child_kind = 25 if child_is_matmul else spec["operations"][-1]["operation"]
            if spec["partial_retain"]:
                expected = [0, 5, 3, 0] if child_is_matmul else [0, 4, 2, 0]
                need(child["status"] == child["value"] == 0 and child["payload"] == expected and
                     target["child_backward"]["exception"] is None,
                     "actual child partial58 visits every required node and leaf")
            else:
                expected = [10, 2, 1, 25] if child_is_matmul else [10, 1, 0, 25]
                need(child["status"] == 0 and child["value"] == 10 and child["payload"] == expected and
                     child["before"] != child["after"] and not child["complete_Owner_equal"] and
                     target["child_backward"]["exception"]["type"] == "RuntimeError",
                     "child partial58 retains earlier visited Saved releases and leaves before runtime10")
            freed = native["after_free_root"]
            need(freed["status"] == 0 and freed["value"] == 10 and freed["payload"] == [10, 0, 0, 25] and
                 freed["complete_Owner_equal"] and freed["before"] == freed["after"] and
                 target["after_free_root"]["exception"]["type"] == "RuntimeError",
                 "runtime10 after-freed held partial58 visits no nodes and keeps every Owner byte")
            child = native["after_free_child"]
            need(child["status"] == 0 and child["value"] == 10 and child["payload"] == [10, 0, 0, child_kind] and
                 child["before"] == child["after"] and child["complete_Owner_equal"] and
                 target["after_free_child"]["exception"]["type"] == "RuntimeError",
                 "after-freed child partial58 keeps every Owner byte and reports its actual kind")
            for phase in ("first_partial", "child_backward", "after_free_root", "after_free_child"):
                need(set(native[phase]["gradients"]) == set(target[phase]["gradients"]) ==
                     {k for k,v in spec["inputs"].items() if v["requires"]},
                     "complete same leaf gradient population at every phase")
                for key in native[phase]["gradients"]:
                    compare(name, phase + "/gradient/" + key, native[phase]["gradients"][key],
                            target[phase]["gradients"][key])
        rows.append(dict(name=name,forward_and_backward_completed=completed,
                         differing_fields=sum(d["name"] == name for d in differences)))
    complete = [r["name"] for r in rows if r["forward_and_backward_completed"]]
    incomplete = [r["name"] for r in rows if not r["forward_and_backward_completed"]]
    need(incomplete == obs["functionality_incomplete"], "all observed incomplete functions remain explicit")
    for filename, wanted in bound.items():
        need(pin(read(Path(filename))) == wanted, "every complete joined original input unchanged")
    report = dict(schema="heptatorch.rankn-held-partial58.ready-queue-child.strict-fixed8-reference-join.v1",
        status="PASS_EXACT_COMPLETED_SCOPES_WITH_EXPLICIT_GAPS" if not differences else "FAIL_STRICT_NUMERICS",
        functions=a.functions,source_sha256=a.source_sha256,native_sha256=a.native_sha256,
        reference_sha256=a.reference_sha256,cases_observed=8,completed_cases=len(complete),
        numerically_qualified_cases=[r["name"] for r in rows if r["forward_and_backward_completed"] and r["differing_fields"] == 0],
        functionality_incomplete=incomplete,comparison_fields=list(FIELDS),
        tensor_snapshots=sum(r["tensor"] for r in comparisons),
        field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),differences=differences,
        rows=rows,comparisons=comparisons,inputs=bound,all_inputs_unchanged=True,
        literal_held8_cases_unchanged=True,all_original_native_ownership_assertions_retained=True,
        original_11_and_full_custody_verified=True,held_root_partial58_counts_Saved_and_Owner_tested=True, all_four_gradient_phases_observed=True, child_ready_queue_partial58_tested=True,
        partial3334_independent_original_execution=True, frozen3268_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","completed_cases","tensor_snapshots","field_comparisons",
          "absent_gradients","numerically_qualified_cases","functionality_incomplete","differences")}),flush=True)
    return int(bool(differences))
if __name__ == "__main__":
    raise SystemExit(main())
