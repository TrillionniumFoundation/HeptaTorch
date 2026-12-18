#!/usr/bin/env python3
"""Join complete actual cold, native transport/Owner and pinned AVX2 reference evidence."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "ba85b7dd3769b5b4ea1b6057149e5b41e248010646243a85d5c57a528e9c9873"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json


TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")


def tensor_equal(actual, reference):
    G.need(all(actual[key] == reference[key] for key in TENSOR_FIELDS),
           "all selected actual F32 values and entire Tensor storage/layout fields match the actual reference")
    G.need((actual["grad_fn"] is not None) == (reference["grad_fn"] is not None),
           "actual graph-history presence; no equality of implementation-specific class names")
    G.need(reference["device"] == "cpu", "actual selected reference device")


def reference_scope(report, receipt):
    G.need(report["schema"] == "heptatorch.current-f32-small-reduce.reference.v1"
           and report["status"] == "PASS_ALL_THIRTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"
           and report["Torch_executed"] is True and report["native_executed"] is False
           and report["allow_unverified_local"] is False
           and report["cpu_capability"] == report["c10_cpu_capability"] == receipt["cpu_capability"] == "AVX2"
           and report["actual_threads"] == 1 and report["actual_version"] == "2.15.0+cpu"
           and report["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["complete_official_wheel_after_numerical_program"] is True,
           "whole actual reference completed with pinned AVX2 dispatch, thread count, wheel and source build")


def compare(native_root, pure, reference, cases, cas):
    G.need(pure["status"] == "PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"
           and pure["public_frames"] == 232 and pure["complete_owner_observations"] == 244
           and pure["original_refusals"] == 6 and len(pure["trajectories"]) == 26
           and len(reference["trajectories"]) == 13, "exact whole native/reference populations")
    selected, boundaries, refusals, selected_tensors, gradients, whole_states = [], [], [], 0, 0, 0
    for index, item in enumerate(cases.load()["cases"]):
        parent = pure["trajectories"][index]
        candidate = pure["trajectories"][13 + index]
        target = reference["trajectories"][index]
        G.need(parent["variant"] == "parent" and candidate["variant"] == "candidate"
               and parent["index"] == candidate["index"] == index,
               "actual parent/candidate role and original recipe index")
        parent, candidate = parent["trajectory"], candidate["trajectory"]
        G.need(parent["recipe"] == candidate["recipe"] == target["recipe"] == item["recipe"]
               and parent["selected"] == candidate["selected"] == target["selected"] == item["selected"]
               and [row["label"] for row in parent["observations"]] ==
                   [row["label"] for row in candidate["observations"]] ==
                   [row["label"] for row in target["observations"]],
               "all original complete ordered trajectory observations")
        if item["selected"]:
            for observed, expected in zip(candidate["observations"], target["observations"]):
                G.need(set(observed["tensors"]) == set(expected["tensors"]), "same complete live Tensor roles")
                for name in observed["tensors"]:
                    tensor_equal(observed["tensors"][name], expected["tensors"][name])
                    selected_tensors += 1
                if observed["label"] in ("read-mean-gradient", "read-axis-sum-gradient"):
                    gradient = expected["base_gradient"]
                    reply, = observed["replies"]
                    G.need(gradient is not None and reply["opcode"] == 11
                           and reply["value"] == gradient["numel"]
                           and reply["payload_hex"] == gradient["logical_bytes_hex"],
                           "actual public gradient payloads match the complete actual Torch gradient")
                    gradients += 1
            selected.append(item["recipe"]["name"])
        else:
            left = cas.Reader(native_root / "parent" / ("%02d" % index) / "owner-cas")
            right = cas.Reader(native_root / "candidate" / ("%02d" % index) / "owner-cas")
            for old, new in zip(parent["observations"], candidate["observations"]):
                old_owner, new_owner = old["owner"], new["owner"]
                G.need(old["frame"] == new["frame"] and old["tensors"] == new["tensors"]
                       and old.get("replies", []) == new.get("replies", [])
                       and old_owner["length"] == new_owner["length"] and old_owner["live"] == new_owner["live"] == 1,
                       "unchanged native boundary full replies, layouts, length and live state")
                before = left.get(old_owner["sha256"], old_owner["length"])
                after = right.get(new_owner["sha256"], new_owner["length"])
                G.need(before == after, "every actual boundary Owner byte agrees across the two fresh native processes")
                whole_states += 1
            if "refusal" in item["recipe"]:
                G.need(target["wire_refusal_translated"] is False
                       and target["observations"][-1]["wire_protocol_refusal_not_translated_to_Torch"] is True
                       and target["observations"][-1]["original_expected_native_status"] == item["recipe"]["expected_status"],
                       "original protocol refusal remains a native contract without invented Torch translation")
                refusals.append(dict(name=item["recipe"]["name"], expected_status=item["recipe"]["expected_status"]))
            else:
                boundaries.append(item["recipe"]["name"])
    old = pure["trajectories"][0]["trajectory"]
    new = pure["trajectories"][13]["trajectory"]
    target = reference["trajectories"][0]
    differences = {}
    for label in ("read-sum", "read-mean", "read-axis-sum", "read-axis-mean"):
        before = next(row for row in old["observations"] if row["label"] == label)["replies"][0]["payload_hex"]
        after = next(row for row in new["observations"] if row["label"] == label)["replies"][0]["payload_hex"]
        role = {"read-sum": "sum", "read-mean": "mean", "read-axis-sum": "axis-sum", "read-axis-mean": "axis-mean-keep"}[label]
        actual = next(row for row in target["observations"] if row["label"] == label)["tensors"][role]["logical_bytes_hex"]
        G.need(before != actual and after == actual, "original finite cancellation discrepancy is actually reproduced and repaired")
        differences[label] = dict(parent_hex=before, candidate_hex=after, actual_Torch_hex=actual)
    G.need(len(selected) == 5 and len(boundaries) == 5 and len(refusals) == 3 and gradients == 2,
           "complete bounded selected/boundary/refusal and backward scope")
    return dict(selected_finite_trajectories=selected, unchanged_success_boundaries=boundaries,
                unchanged_protocol_refusals=refusals, compared_selected_tensor_observations=selected_tensors,
                actual_gradient_payload_comparisons=gradients, entire_boundary_Owner_byte_comparisons=whole_states,
                original_counterexample_actual_differences=differences,
                cross_process_pointer_addresses_not_compared=True,
                nonfinite_selected_domain_qualified=False, generic_PyTorch_reduction_equivalence_claimed=False)



def private_environment(application, reads):
    before = G.parse(reads.bind(application / "private-environment-before.json"))
    after = G.parse(reads.bind(application / "private-environment-after.json"))
    G.need(before == after and before, "complete original private installation before/after equality")
    location = G.parse(reads.bind(application / "private-environment-location.json"))
    private = Path(location["path"])
    G.need(location == dict(path=str(private), source_label_only=True)
           and private.is_absolute() and private == private.resolve(strict=True)
           and not private.is_relative_to(application.parent), "exact external private environment role")
    files, links, total = 0, 0, 0
    used = set()
    for relative, row in before.items():
        path = Path(relative)
        G.need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
               "exact canonical private input path")
        current = private / path
        actual = current.lstat()
        G.need({name: getattr(actual, name) for name in G.C.PHYSICAL_FIELDS} == row["physical"],
               "whole actual private physical input unchanged")
        if row["kind"] == "symlink":
            import os
            import stat
            G.need(set(row) == {"kind", "target", "physical"} and stat.S_ISLNK(actual.st_mode)
                   and os.readlink(current) == row["target"], "same exact original private symlink label")
            links += 1
            continue
        G.need(row["kind"] == "file" and set(row) == {"kind", "identity", "physical", "snapshot"}
               and row["snapshot"] == row["identity"]["sha256"] + ".bin",
               "exact complete private file snapshot role")
        copied = reads.bind(application / "private-file-snapshots" / row["snapshot"], row["identity"])
        G.need(copied == reads.bind(current, row["identity"])
               and (application / "private-file-snapshots" / row["snapshot"]).stat().st_mode & 0o777 == 0o400,
               "every original private input byte and readonly snapshot")
        files += 1
        total += len(copied)
        used.add(row["snapshot"])
    G.need({path.name for path in (application / "private-file-snapshots").iterdir()} == used,
           "complete private snapshot inventory without hidden input")
    return dict(complete_regular_files=files, complete_regular_bytes=total, exact_symlink_labels=links,
                entire_private_environment_before_after_equal=True,
                every_original_regular_input_byte_retained=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native", "pure", "reference", "reference-process", "binding", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    G.source_inventory(reads)
    result = dict(schema="heptatorch.current-f32-small-reduce.qualification.v1",
                  status="FAIL_BOUNDED_ACTUAL_QUALIFICATION", runtime_qualified=False,
                  full_pytorch_rewrite_complete=False, native_executed_by_reader=False,
                  Torch_executed_by_reader=False, qualification="HOLD")
    try:
        binding_raw = reads.bind(args.binding.resolve(strict=True))
        binding = G.parse(binding_raw)
        G.need(binding["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING", "complete original actual image ancestry")
        native = G.parse(reads.bind(args.native.resolve(strict=True) / "report.json"))
        pure = G.parse(reads.bind(args.pure.resolve(strict=True) / "report.json"))
        reference_dir = args.reference.resolve(strict=True)
        reference = G.parse(reads.bind(reference_dir / "report.json"))
        receipt = G.parse(reads.bind(reference_dir / "reference-custody/reference-inputs.json"))
        reference_scope(reference, receipt)
        G.need(native["binding_identity"] == G.identity(binding_raw)
               and native["status"] == "PASS_ALL_THIRTEEN_PAIRED_NATIVE_TRAJECTORIES"
               and native["original_finish_EOF_for_all_26"] is True,
               "all actual native cases use exactly the admitted current binding")
        for report, field in ((native, "source_and_image_custody"), (pure, "complete_input_reads"),
                              (reference, "input_custody")):
            for path, row in report[field].items():
                reads.bind(Path(path), row["identity"])
                G.need(reads.rows[path]["physical"] == row["physical"], "whole same-execution source/evidence custody retained")
        helper, helper_code = G.original(G.REFERENCE_HELPER, "smallreduce_pure_original_reference_custody")
        cases, cases_code = G.local("cases.py")
        cas, cas_code = G.original(G.CAS, "smallreduce_qualification_original_owner_reader")
        reference_proof = helper.read(G.ROOT, reference_dir, args.reference_process.resolve(strict=True),
                                      reference, reads.bind, "tests/current_f32_opcode69_view_native_v1/reference.py", False)
        G.need(reference_proof["installed_wheel_members_verified"] == 12567
               and reference_proof["original_eleven_checks_recomputed_from_raw_inputs"] is True
               and reference_proof["actual_environment_transition_verified"] is True
               and reference_proof["actual_mapped_torch_cpu_code_verified"] is True,
               "entire original official wheel and exact actual reference process qualification")
        G.need(reference["complete_actual_code"] == dict(helper=helper_code, cases=cases_code),
               "complete actual original helper and fixture code")
        private_proof = private_environment(args.native.resolve(strict=True).parent, reads)
        comparison = compare(args.native.resolve(strict=True), pure, reference, cases, cas)
        result.update(status="PASS_ACTUAL_BOUNDED_F32_5_TO_7_ORDER_AND_BOUNDARIES",
                      bounded_finite_reduction_qualified=True,
                      actual_native_executed=True, actual_Torch_executed=True,
                      complete_reference_custody=reference_proof, complete_comparison=comparison,
                      complete_private_environment=private_proof,
                      actual_images=binding["images"], binding_identity=G.identity(binding_raw),
                      complete_input_reads=reads.unchanged(),
                      qualification="PASS_BOUNDED_FINITE_13_TRAJECTORIES_ONLY")
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        result["captured_inputs"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification", "runtime_qualified",
                                                      "full_pytorch_rewrite_complete")}), flush=True)


if __name__ == "__main__":
    main()
