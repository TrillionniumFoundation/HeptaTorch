#!/usr/bin/env python3
"""Join the three unchanged complete2043 gates with both full physical build bindings."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

SOURCE = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE = "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
ENTRIES = (("combined216",22,2),("inherited212",12,12),("inherited213",16,8),
           ("inherited214",16,8),("inherited215",14,10))

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete observation")
    raw = path.read_bytes()
    keys = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(keys(before) == keys(path.lstat()) and len(raw) == before.st_size, "stable whole observation")
    return raw

def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def image(report):
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE,
         "all observations belong to the same exact complete2043 image")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    paths = (
        "automatic-admission-before.json", "automatic-admission-after.json",
        "automatic-five-entry-original24/report.json",
        "automatic-original136/report.json", "automatic-original136/actual/report.json",
        "automatic-original136/actual/replay.json",
        "automatic-mixed6/report.json", "automatic-mixed6/replay.json",
    )
    observed = {name: json.loads(read(root/name)) for name in paths}
    identities = {name: identity(root/name) for name in paths}
    before, after = (observed[n] for n in paths[:2])
    need(read(root/paths[0]) == read(root/paths[1]), "whole current pair and ancestry unchanged")
    for pair in (before,after):
        need(pair["status"] == "PASS_COMPLETE2043_COLD_PAIR_AND_BOTH_INPUT_ANCESTRIES"
             and pair["pair"]["compared_files"] == 117
             and pair["pair"]["actual_artifacts_compared_byte_for_byte"]
             and pair["pair"]["shared_artifact_inodes_rejected"],
             "both complete physical117 artifact sets")
        for key in ("first_binding","second_binding"):
            image(pair[key])
            need(pair[key]["functions"] == 2043 and pair[key]["units"] == 37,
                 "whole37-unit combined image")
            need(all(pair[key].get(n) is True for n in
                ("complete_build_custody_rechecked","all_external_build_inputs_rechecked",
                 "complete_parent_and_original_source_inverses_rechecked",
                 "complete_both_input_images_and_ancestry_rechecked",
                 "all_seven_changed_shared_closures_reconstructed")),
                 "all complete source inverses, both input images and every ancestor")
    matrix = observed["automatic-five-entry-original24/report.json"]
    image(matrix)
    need(matrix["status"] == "PASS_COMPLETE2043_ALL_FIVE_RETAINED_EXPLICIT_ENTRIES"
         and matrix["functions"] == 2043 and matrix["total_case_runs"] == 120
         and matrix["native_executed"] and matrix["all_five_entries_physically_replayed"]
         and matrix["original_reference_denominator"] == 24
         and matrix["original24_inputs_and_labels_unchanged"],
         "all five complete original24 native populations")
    need([(r["entry"],r["supported"],r["refused"]) for r in matrix["results"]] == list(ENTRIES),
         "original ordered22/12/16/16/14 supported populations with every refusal retained")
    totals = {key: sum(r["complete_denominators"][key] for r in matrix["results"])
              for key in ("frames","owners","events","snapshots","queries","tensors")}
    need(totals == dict(frames=1680,owners=5840,events=7520,snapshots=1400,queries=560,tensors=440),
         "all explicit120 numerical and physical denominators")
    raw_files = 0
    for row in matrix["results"]:
        directory = root/"automatic-five-entry-original24"/row["entry"]
        need(identity(directory/"report.json") == row["report"], "exact complete scope report")
        replay = json.loads(read(directory/"replay.json"))
        need(replay["status"] == "PASS_COMPLETE_FIXED24_SUCCESSOR_SCOPE_RAW_REPLAY"
             and replay["actual_counts"] == row["actual_counts"]
             and replay["complete_denominators"] == row["complete_denominators"]
             and replay["every_original_frame_and_Owner_object_consumed"],
             "complete actual pure replay of each explicit population")
        image(replay)
        raw_files += replay["files_consumed"]
    need(raw_files == 1855, "all1855 explicit raw files physically consumed")
    automatic = observed["automatic-original136/report.json"]
    actual = observed["automatic-original136/actual/report.json"]
    replay136 = observed["automatic-original136/actual/replay.json"]
    for row in (automatic,actual,replay136):
        image(row)
    need(automatic["status"] == "PASS_COMPLETE2043_INHERITED_AUTOMATIC136_AND_PHYSICAL_REPLAY"
         and automatic["original_cases"] == 136 and automatic["original_supported"] == 120
         and automatic["original_refused"] == 16 and automatic["native_executed"]
         and automatic["all_original_predicates_reexecuted"]
         and automatic["automatic_backward_uses_combined216"] is False,
         "whole original136 bounded automatic gate")
    expected_automatic = dict(backwards=460,clears=40,domain_refusals=16,format_refusals=408,
        gradients_created=160,late_rollbacks=460,private_leaf_backwards=60,snapshots=3384,tensors_retired=568)
    need(actual["status"] == "PASS_SUPERVISED_TYPED_BACKWARD136_WITH_COMPLETE_RAW_REPLAY"
         and automatic["actual_counts"] == actual["actual_counts"] == replay136["actual_counts"] == expected_automatic
         and actual["all120_actual_backwards_qualified"] and actual["all136_actual_raw_replays_complete"]
         and actual["complete_build_and_fresh_reference_bound_before_and_after"],
         "all unchanged automatic numerical, binding, Version and Owner predicates")
    need(replay136["status"] == "PASS_COMPLETE_TYPED_BACKWARD136_RAW_REPLAY"
         and replay136["files_consumed"] == 2729 and replay136["children"] == 136
         and replay136["frames"] == 4030 and replay136["owner_observations"] == 12854
         and replay136["ordered_events"] == 16884 and replay136["fields"] == 57528
         and replay136["replay_executable_or_Torch_launched"] is False,
         "complete automatic raw physical replay")
    need(automatic["report"] == identity(root/"automatic-original136/actual/report.json")
         and actual["replay_report"] == identity(root/"automatic-original136/actual/replay.json")
         and actual["native_report"] == replay136["native_record"]
             == identity(root/"automatic-original136/actual/native/report.json"),
         "all whole automatic record bindings")
    mixed = observed["automatic-mixed6/report.json"]
    mixed_replay = observed["automatic-mixed6/replay.json"]
    for row in (mixed,mixed_replay):
        image(row)
    expected_mixed = dict(attached_binding_exports=70,clear_late_rollbacks=2,
        cleared_binding_exports=10,explicit_exports=80,explicit_full17_snapshots=80,
        explicit_late_rollbacks=80,explicit_releases=80,opcode212=16,opcode213=16,
        opcode214=16,opcode215=16,opcode216=16,private_leaf_backwards_preserved=4,
        stale_backward_refusals=2)
    need(mixed["status"] == "PASS_SUPERVISED2043_AUTOMATIC_AND_ALL_FIVE_EXPLICIT_INTEGRATION"
         and mixed["mixed_counts"] == expected_mixed
         and mixed["integration_cases"] == 6 and mixed["explicit_output_fields"] == 1360
         and mixed["frames"] == 490 and mixed["owner_observations"] == 1524
         and mixed["ordered_events"] == 2014
         and mixed["all_complete_native_and_physical_replay_predicates_passed"]
         and mixed["complete_build_and_fresh_reference_bound_before_and_after"],
         "all additional same-image automatic/explicit/clear/Version interactions")
    need(mixed_replay["status"] == "PASS_COMPLETE2043_MIXED6_PHYSICAL_REPLAY"
         and mixed_replay["files_consumed"] == 287 and mixed_replay["children"] == 6
         and mixed_replay["mixed_counts"] == expected_mixed
         and mixed_replay["explicit_output_fields"] == 1360
         and mixed_replay["frames"] == 490 and mixed_replay["owner_observations"] == 1524
         and mixed_replay["ordered_events"] == 2014
         and mixed_replay["every_original_frame_and_Owner_CAS_consumed"]
         and mixed_replay["all_added_full17_bound_gradient_preservation_and_reclamation_predicates_reexecuted"]
         and mixed_replay["executable_or_Torch_launched"] is False,
         "every complete mixed6 physical record")
    need(mixed["replay_report"] == identity(root/"automatic-mixed6/replay.json")
         and mixed["native_report"] == mixed_replay["native_record"] == identity(root/"automatic-mixed6/native/report.json"),
         "whole mixed reports")
    need(identities == {name: identity(root/name) for name in identities}, "all complete joined reports unchanged")
    result = dict(schema="heptatorch.combined2043.ci-complete-three-gates.v1",
        status="PASS_COMPLETE2043_ORIGINAL136_FIVE_ENTRY120_AND_MIXED6",
        source_sha256=SOURCE,native_sha256=NATIVE,functions=2043,units=37,
        complete_reports=identities,complete117_cold_pair_before_and_after=True,
        original136=dict(cases=136,supported=120,refused=16,counts=expected_automatic,raw_files=2729,
                         frames=4030,owner_observations=12854,ordered_events=16884,fields=57528),
        explicit120=dict(original_cases=24,entry_runs=5,case_runs=120,supported=80,refused=40,
                         raw_files=1855,complete_denominators=totals,fields=23800),
        mixed6=dict(cases=6,counts=expected_mixed,raw_files=287,frames=490,owner_observations=1524,
                    ordered_events=2014,explicit_output_fields=1360),
        original_numerical_Owner_and_replay_predicates_unchanged=True,
        all_three_gates_executed_on_same_native_image=True,
        other_parent_runtime_numerical_acceptance_inherited=False,
        automatic_scope="one op44 edge; finite seed; positive injective nonempty view; strict contiguous leaf; retain_graph=True",
        automatic_backward_uses_combined216=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
