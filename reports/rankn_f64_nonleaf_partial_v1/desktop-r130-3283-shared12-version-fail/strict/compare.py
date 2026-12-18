#!/usr/bin/env python3
"""Compare complete actual rank-N observations with their independently executed fixed reference."""
import argparse
import hashlib
import gzip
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
    need(B == Path("/data/heptatorch-native-gap-r5-partial3283-r127-v1/cold3283") and B.is_absolute(),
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
    diagnostic_path = Path("/data/heptatorch-native-gap-r5-partial3283-integration-map-r130-v1/fill-failures.json")
    diagnostic = obj(diagnostic_path)
    need(pin(get(diagnostic_path)) == dict(bytes=835056, sha256="79004b5644115b95e4395f12c962c881cb567c747345a1acf48c17d0f200cae3") and
         diagnostic["status"] == "OBSERVED_EIGHT_PUBLIC_FILL_REFUSALS_BEFORE_PARTIAL58" and
         diagnostic["source"] == obs["source"] and diagnostic["image"] == obs["native"],
         "complete independently read actual pre58 fill failure diagnosis")
    failed_names = [r["name"] for r in obs["rows"] if r["spec"]["mode"] == "version6"]
    need(ns["observation_status"] == obs["status"] == "FAIL_OBSERVATION" and len(failed_names) == 8 and
         ns["observation_failed"] == obs["observation_failed"] == diagnostic["failed_case_names"] == failed_names and
         ns["observation_report"] == diagnostic["observation"] == pin(get(N / "partial20/actual/report.json")) and
         dict(bytes=97813, sha256="5d074a34e4784f0448e8b96db593530ea329dfeaa4c55e496db2c17916ff049d") == pin(get(B / "report.json")),
         "all eight native fill failures stay explicit and both complete native reports are bound")
    t = ns["actual_process"]
    need(t == obj(N / "native-process/terminal.json") and
         t["exit_code"] == 1 and t["stdout_EOF"] and t["stderr_EOF"] and
         t["stderr_bytes"] == 0 and not t["running_descendants_after_cleanup"] and
         not t.get("timed_out"), "complete original native observation terminal")
    for channel in ("stdout", "stderr"):
        need(pin(get(N / "native-process" / ("runner." + channel))) ==
             dict(bytes=t[channel + "_bytes"], sha256=t[channel + "_sha256"]),
             "whole original outer native observation stream")
    outer = B.parent / "processes/paired-cold3283"
    terminal = obj(outer / "terminal.json")
    need(terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and
         terminal["stderr_bytes"] == 0 and not terminal["running_descendants_after_cleanup"] and
         not terminal.get("timed_out"), "whole original supervised paired-cold process")
    for channel in ("stdout", "stderr"):
        need(pin(get(outer / ("runner." + channel))) ==
             dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
             "whole original paired cold process stream")
    phases = ("compose", "partition", "native-first", "native-second")
    need([r["stage"] for r in cs["processes"]] == list(phases),
         "every original separate cold-build stage in order")
    for phase, evidence in zip(phases, cs["processes"], strict=True):
        directory = B / "processes" / phase
        terminal = obj(directory / "process.json")
        need(terminal == evidence and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr"]["bytes"] == 0 and
             not terminal["timed_out"], "whole original cold-build process " + phase)
        for channel in ("stdout", "stderr"):
            need(pin(get(directory / (channel + ".bin"))) == terminal[channel],
                 "whole original cold-build stream " + phase + "/" + channel)
    need(cs["status"] == "PASS_RANKN_F64_NONLEAF_PARTIAL3283_PAIRED_COLD_BUILD_ONLY" and
         pin(get(B / "composed/source-admission.json")) ==
         dict(bytes=24034, sha256="d964ee8bf0206d43037548536c0972e9978590d82e294b03a5fc670612d9dc4a"),
         "exact complete source admission and actual paired build report")
    for name, wanted in cs["inputs"].items():
        need(pin(get(Path(name))) == wanted, "each complete original paired-build input")
    for label, wanted in cs["child_reports"].items():
        need(pin(get(Path(wanted["path"]))) == {k:wanted[k] for k in ("bytes", "sha256")},
             "each complete original child report " + label)
    source_index = obj(N / "source-index.json")
    need(source_index == obs["inputs"] and pin(get(N / "source-index.json")) == ns["source_index"],
         "whole frozen native observer inventory")
    for name, wanted in source_index.items():
        need(pin(get(N / "source/tests/rankn_nonleaf_f64_probe_v1" / name)) == wanted,
             "whole frozen native observer source " + name)
    need(cs["builds"]["native-first"]["artifacts"] == cs["builds"]["native-second"]["artifacts"] and
         all(cs["builds"][label]["units"] == 63 and len(cs["builds"][label]["artifacts"]) == 196
             for label in ("native-first", "native-second")),
         "every independently built product inventory and complete 63 units")
    for label in ("native-first", "native-second"):
        need(pin(get(B / label / "build.json")) == {k:cs["child_reports"][label][k] for k in ("bytes", "sha256")},
             "entire separate build metadata identity")
        for name, wanted in cs["builds"][label]["artifacts"].items():
            relative = Path(name)
            need(not relative.is_absolute() and ".." not in relative.parts, "ordinary product path")
            product = B / label / relative
            need(pin(get(product)) == wanted,
                 "each complete original build product " + label + "/" + name)
    it = obj(N / "partial20/terminal.json")
    need(it["exit_code"] == 1 and it["stdout_EOF"] and it["stderr_EOF"] and it["stderr_bytes"] == 0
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
         len(reference["rows"]) == 20, "whole frozen literal20 population")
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
             and native["status"] == ("PASS_COMPLETE_OBSERVATION_ONLY" if spec["mode"] == "shared" else "FAIL_OBSERVATION") and native["native_exit_code"] == 0,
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
        need(completed == (spec["mode"] == "shared"), "twelve shared graphs complete; eight fill errors precede partial58")
        if not completed:
            entry = next(x for x in diagnostic["failures"] if x["index"] == index)
            need(entry["name"] == name and entry["partial58_reached"] is False and
                 entry["row"] == pin(get(N / "partial20/actual" / ("%03d" % index) / "report.json")) and
                 native["backward"] is None and "first_error" not in native,
                 "each incomplete case is its actual original pre58 failure")
            frame_path = N / "partial20/actual" / ("%03d" % index) / "frames.json"
            frames = obj(frame_path)
            need(pin(get(frame_path)) == entry["frames"], "entire original failed-case frame sequence")
            fills = [frame for frame in frames if frame["label"] == "opcode-201"]
            need(len(fills) == 1 and fills[0] == entry["fill_frame"] and fills[0]["status"] == 9 and
                 fills[0]["before"] == fills[0]["after"] and entry["complete_fill_Owner_equal"],
                 "original public fill status9 with every Owner mapping unchanged")
            for side in ("before", "after"):
                record = fills[0][side]
                compressed = get(Path(record["archive"]["path"]))
                need(pin(compressed) == {k:record["archive"][k] for k in ("bytes", "sha256")} and
                     pin(gzip.decompress(compressed)) == record["raw"],
                     "every archived Owner byte of the refused fill")
            need(entry["complete_cleanup_lifetime"] and entry["native_exit_code"] == 0,
                 "original full lifetime finish was actually checked after cleanup")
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
        rows.append(dict(name=name,forward_and_backward_completed=completed,
                         differing_fields=sum(d["name"] == name for d in differences)))
    complete = [r["name"] for r in rows if r["forward_and_backward_completed"]]
    incomplete = [r["name"] for r in rows if not r["forward_and_backward_completed"]]
    need(len(complete) == 12 and incomplete == obs["functionality_incomplete"] == failed_names,
         "all twelve completed shared graphs and eight original fill gaps remain explicit")
    for filename, wanted in bound.items():
        need(pin(read(Path(filename))) == wanted, "every complete joined original input unchanged")
    report = dict(schema="heptatorch.rankn-partial58-shared12-with-version6-fill-gaps.strict-fixed20-join.v1",
        status="PASS_SHARED12_WITH_EIGHT_PRE58_FILL_REFUSALS" if not differences else "FAIL_STRICT_NUMERICS",
        functions=a.functions,source_sha256=a.source_sha256,native_sha256=a.native_sha256,
        reference_sha256=a.reference_sha256,cases_observed=20,completed_cases=len(complete),
        numerically_qualified_cases=complete if not differences else [],
        functionality_incomplete=incomplete,comparison_fields=list(FIELDS),
        tensor_snapshots=sum(r["tensor"] for r in comparisons),
        field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),differences=differences,
        rows=rows,comparisons=comparisons,inputs=bound,all_inputs_unchanged=True,
        frozen_literal20_cases_unchanged=True, version6_cases_qualified=False, pre58_fill_refusals=8,all_original_native_ownership_assertions_retained=True,
        original_11_and_full_custody_verified=True,native_retained_second_backward_tested=True, native_after_free_complete_rollback_tested=True,
        partial3283_independent_original_execution=True, frozen3268_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","completed_cases","tensor_snapshots","field_comparisons",
          "absent_gradients","numerically_qualified_cases","functionality_incomplete","differences")}),flush=True)
    return int(bool(differences))
if __name__ == "__main__":
    raise SystemExit(main())
