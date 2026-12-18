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
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated read-only diagnostic")
    N,S,B,O=map(Path,["/tmp/HeptaTorch-lowrank-f32-double3395-native24-v1","/tmp/HeptaTorch-lowrank-f32-double3395-baseline24-source-v1/prepared/reference","/tmp/HeptaTorch-f32-double3395-native-H-v1/build","/tmp/HeptaTorch-lowrank-f32-double3395-value-comparison-v1"])
    bound={}
    def get(path):
        raw=read(path);bound[str(path)]=pin(raw);return raw
    def obj(path):return json.loads(get(path))
    get(Path(__file__))
    manifest=obj(S/"source-index.json")
    need(pin(get(S/"source-index.json"))==dict(bytes=4213,sha256="166ad07d33123307baa08c9c48630e5b2c665467719d3973e19891b9f7359cc5"),"original whole reference source manifest")
    for name,wanted in manifest["files"].items():need(pin(get(S/name))==wanted,"all frozen30 double16 reference source bytes")
    ns=obj(N/"actual-observation-summary.json");obs=obj(N/"native-lowrank24/actual/report.json")
    need(ns["actual_process"]==obj(N/"native-process/terminal.json") and ns["actual_process"]["exit_code"]==0 and
         ns["actual_process"]["stdout_EOF"] and ns["actual_process"]["stderr_EOF"] and ns["actual_process"]["stderr_bytes"]==0 and
         not ns["actual_process"]["running_descendants_after_cleanup"] and not ns["actual_process"].get("timed_out"),"complete original observer terminal")
    for ch in ("stdout","stderr"):
        need(pin(get(N/"native-process"/("runner."+ch)))==dict(bytes=ns["actual_process"][ch+"_bytes"],sha256=ns["actual_process"][ch+"_sha256"]),"complete original observer stream")
    need(pin(get(N/"native-lowrank24/actual/report.json"))==ns["observation_report"] and
         obs["source"]==ns["identity"]["source"]==pin(get(B/"native-first/runtime.hepta")) and
         obs["native"]==ns["identity"]["native"]==pin(get(B/"native-first/heptatorch")),"whole actual observation and exact image")
    reference_raw=get(Path("/tmp/HeptaTorch-lowrank-f32-double3395-fixed24-reference-v1/reference/actual-provenance/native-reference.json"))
    need(pin(reference_raw)==dict(bytes=323714,sha256="9ccc441153fe9061651ba3c5a743a588ee8ee3b0f861389e02267dd5d70fe685"),"entire actual fixed-v3 reference")
    reference=json.loads(reference_raw)
    need(reference["status"]=="PASS" and not reference["failed"] and not obs["observation_failed"] and not obs["functionality_incomplete"],"complete actual16 populations")
    plan_raw = get(Path("/tmp/HeptaTorch-lowrank-f32-double3395-baseline24-source-v1/prepared/native/cases.json"))
    need(plan_raw == get(S / "cases.json") and pin(plan_raw) == reference["case_source"] == obs["plan"],
         "every original literal case byte unchanged")
    plan = json.loads(plan_raw)
    need(len(plan["cases"]) == obs["cases"] == reference["cases"] == len(obs["rows"]) ==
         len(reference["rows"]) == 24, "whole new lowrank24 population")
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
        need(native == obj(N / "native-lowrank24/actual" / ("%03d" % index) / "report.json"),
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
    for filename, wanted in bound.items():
        need(pin(read(Path(filename))) == wanted, "every complete joined original input unchanged")
    report=dict(schema="heptatorch.lowrank-f32-double3395.original14-fields-and-lifecycle.v1",
        status="FAIL_STRICT_NUMERICS" if differences else "PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY",
        cases=24,tensor_snapshots=sum(r["tensor"] for r in comparisons),field_comparisons=sum(r["fields"] for r in comparisons),
        absent_gradients=sum(not r["tensor"] for r in comparisons),differences=differences,rows=rows,comparisons=comparisons,inputs=bound,
        original_numeric_and_lifecycle_comparator_block_unchanged=True,full_cold_and_custody_join_completed=False,numerically_qualified=False,
        fixed_reference_not_reexecuted=True,full_pytorch_rewrite_complete=False)
    O.mkdir(parents=True,exist_ok=False);(O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","cases","tensor_snapshots","field_comparisons","differences")}),flush=True)
    return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())
