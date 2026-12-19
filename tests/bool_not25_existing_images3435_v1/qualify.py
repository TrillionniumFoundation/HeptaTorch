#!/usr/bin/env python3
"""Join complete actual cold, native transport/Owner and pinned AVX2 reference evidence."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "133f79f6449f67eb9d68c59971ef7bbd2686e95334e78afe84d4b6868eb64714"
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
           "all selected actual Bool/I64 values and entire Tensor storage/layout fields match the actual reference")
    G.need((actual["grad_fn"] is not None) == (reference["grad_fn"] is not None),
           "actual graph-history presence; no equality of implementation-specific class names")
    G.need(reference["device"] == "cpu", "actual selected reference device")


def reference_scope(report, receipt):
    G.need(report["schema"] == "heptatorch.bool-not25.reference.v1"
           and report["status"] == "PASS_BOOL_NOT25_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY"
           and report["Torch_executed"] is True and report["native_executed"] is False
           and report["allow_unverified_local"] is False
           and report["cpu_capability"] == report["c10_cpu_capability"] == receipt["cpu_capability"] == "AVX2"
           and report["actual_threads"] == 1 and report["actual_version"] == "2.15.0+cpu"
           and report["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["complete_official_wheel_after_numerical_program"] is True,
           "whole actual reference completed with pinned AVX2 dispatch, thread count, wheel and source build")


def compare(native_root, pure, reference, cases, cas, adapter, reads):
    fixture = cases.load()
    G.need(pure["schema"] == "heptatorch.bool-not25.native-pure.v1"
           and pure["status"] == "PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"
           and pure["public_frames"] == 52 and pure["complete_owner_observations"] == 64
           and pure["original_refusals"] == 6 and len(pure["trajectories"]) == 2
           and len(reference["trajectories"]) == len(fixture["cases"]) == 1,
           "all25 commands on both new3435 native cold images and the complete pinned reference")
    compared, states = [], []
    tensors = frames = refusals = 0
    for index, item in enumerate(fixture["cases"]):
        left_row, right_row = pure["trajectories"][index], pure["trajectories"][1 + index]
        G.need(left_row["variant"] == "a" and right_row["variant"] == "b"
               and left_row["index"] == right_row["index"] == index,
               "exact original case order and both fresh cold roles")
        left, right = left_row["trajectory"], right_row["trajectory"]
        target = reference["trajectories"][index]
        G.need(left == right, "all complete original trajectories are identical across both cold native images")
        a = adapter.compare_trajectory(left, target, item, tensor_equal)
        b = adapter.compare_trajectory(right, target, item, tensor_equal)
        G.need(a == b and a["compared_complete_tensors"] == item["plan"]["tensors"],
               "every original14 field, graph presence and CPU device for both native images")
        tensors += 2 * a["compared_complete_tensors"]
        frames += 2 * left["public_frames"]
        refusals += 2 * left["rollback_frames"]
        directories = [native_root / side / ("%02d" % index) for side in ("a", "b")]
        readers = [cas.Reader(directory / "owner-cas") for directory in directories]
        owners = [G.json_lines(reads.bind(directory / "owner-witnesses.jsonl")) for directory in directories]
        lives = [G.json_lines(reads.bind(directory / "owner-live.jsonl")) for directory in directories]
        G.need(len(owners[0]) == len(owners[1]) == len(lives[0]) == len(lives[1])
               == item["plan"]["owner_observations"],
               "every whole actual Owner witness including each pre/post rollback read")
        for ordinal, (old, new, old_live, new_live) in enumerate(zip(owners[0], owners[1], lives[0], lives[1])):
            G.need({k: v for k, v in old_live.items() if k != "live"} == old
                   and {k: v for k, v in new_live.items() if k != "live"} == new
                   and old_live["live"] == new_live["live"] == 1
                   and all(old[k] == new[k] for k in ("label", "frame", "sha256", "length")),
                   "whole paired Owner roles, labels, sizes and live flags; process addresses stay independent")
            before = readers[0].get(old["sha256"], old["length"])
            after = readers[1].get(new["sha256"], new["length"])
            G.need(before == after and G.identity(before) == dict(bytes=old["length"], sha256=old["sha256"]),
                   "every complete actual Owner byte equal across the two independent native processes")
            states.append(dict(case=index, ordinal=ordinal, label=old["label"], frame=old["frame"],
                               identity=G.identity(before), entire_raw_bytes_compared=True))
        wire = {}
        for name in ("requests.frames.bin", "responses.frames.bin"):
            raw_a = reads.bind(directories[0] / "transport" / name)
            raw_b = reads.bind(directories[1] / "transport" / name)
            G.need(raw_a == raw_b, "every actual original request/response wire byte equal across both cold images")
            wire[name] = G.identity(raw_a)
        compared.append(dict(index=index, name=item["recipe"]["name"], comparison=a,
                             complete_paired_wire_bytes=wire,
                             complete_Owner_pairs=len(owners[0])))
    G.need(tensors == 10 and frames == 52 and refusals == 6 and len(states) == 32,
           "entire25 dual-native scope realized; all32 actual Owner observations per process")
    return dict(declared_case_count=1, actual_native_processes=2,
                actual_Torch_trajectories=1, complete_original_tensor_comparisons=tensors,
                original14_fields_preserved=list(TENSOR_FIELDS),
                actual_public_frames=frames, actual_protocol_refusals=refusals,
                paired_complete_Owner_bytes_comparisons=len(states),
                actual_complete_Owner_observations=2 * len(states),
                complete_cases=compared, complete_paired_Owner_identities=states,
                cross_process_pointer_addresses_not_compared=True,
                same_transaction_pointer_length_live_and_bytes_preserved=True,
                historical_original17_third_layer_failure_not_relabelled=True,
                arbitrary_depth_autograd_qualified=False,
                full_PyTorch_rewrite_qualified=False)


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
    result = dict(schema="heptatorch.bool-not25.qualification.v1",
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
               and native["status"] == "PASS_BOOL_NOT25_CURRENT3435_DOUBLE_COLD_NATIVE_TRAJECTORIES"
               and native["original_finish_EOF_for_all_2"] is True,
               "all actual native cases use exactly the admitted current binding")
        for report, field in ((native, "source_and_image_custody"), (pure, "complete_input_reads"),
                              (reference, "input_custody")):
            for path, row in report[field].items():
                reads.bind(Path(path), row["identity"])
                G.need(reads.rows[path]["physical"] == row["physical"], "whole same-execution source/evidence custody retained")
        helper, helper_code = G.original(G.REFERENCE_HELPER, "smallreduce_pure_original_reference_custody")
        cases, cases_code = G.local("cases.py")
        adapter, adapter_code = G.local("torch_case.py")
        cas, cas_code = G.original(G.CAS, "smallreduce_qualification_original_owner_reader")
        reference_proof = helper.read(G.ROOT, reference_dir, args.reference_process.resolve(strict=True),
                                      reference, reads.bind, "tests/bool_not25_existing_images3435_v1/reference.py", False)
        G.need(reference_proof["installed_wheel_members_verified"] == 12567
               and reference_proof["original_eleven_checks_recomputed_from_raw_inputs"] is True
               and reference_proof["actual_environment_transition_verified"] is True
               and reference_proof["actual_mapped_torch_cpu_code_verified"] is True,
               "entire original official wheel and exact actual reference process qualification")
        G.need(reference["complete_actual_code"] == dict(helper=helper_code, cases=cases_code, adapter=adapter_code),
               "complete actual original helper and fixture code")
        old_reference, old_reference_code = G.local("original-reference.py")
        diagnostic_raw = reads.bind(HERE / "original-diagnostic.json",
                                    G.contract()["local_inputs"]["original-diagnostic.json"])
        diagnostic = G.parse(diagnostic_raw)
        G.need(reference["complete_original_observer_code"] == old_reference_code
               and reference["original_diagnostic_identity"] == G.identity(diagnostic_raw)
               and len(reference["original_observer_reproductions"]) == 1,
               "actual original observer source and fixed complete prior failure")
        reproduced = reference["original_observer_reproductions"][0]
        original_tensor = reproduced["complete_original_observation"]["tensor"]
        saved_tensor = diagnostic["complete_original_first_observation"]["tensor"]
        G.need(reproduced["status"] == "ORIGINAL_ASSERTION_REPRODUCED"
               and reproduced["original_verdict_reclassified"] is False
               and reproduced["failure"]["message"] == diagnostic["original_reference_failure"]["message"]
               and all(original_tensor[key] == saved_tensor[key] for key in TENSOR_FIELDS),
               "original failed fourteen-field observation is preserved, not relabelled as new success")
        private_proof = private_environment(args.native.resolve(strict=True).parent, reads)
        comparison = compare(args.native.resolve(strict=True), pure, reference, cases, cas, adapter, reads)
        result.update(status="PASS_ACTUAL_BOOL_NOT25_CURRENT3435_NATIVE_AND_REFERENCE",
                      bounded_bool_not25_qualified=True,
                      actual_native_executed=True, actual_Torch_executed=True,
                      complete_reference_custody=reference_proof, complete_comparison=comparison,
                      complete_private_environment=private_proof,
                      actual_images=binding["images"], binding_identity=G.identity(binding_raw),
                      complete_input_reads=reads.unchanged(),
                      qualification="PASS_BOUNDED_BOOL_NOT25_CURRENT3435_ONLY")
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
