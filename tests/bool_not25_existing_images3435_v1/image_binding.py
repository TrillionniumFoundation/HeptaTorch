#!/usr/bin/env python3
"""Bind the two fully received original3435 ELF images to fresh paths without rebuilding."""
import hashlib
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
COMMON_SHA = "133f79f6449f67eb9d68c59971ef7bbd2686e95334e78afe84d4b6868eb64714"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("bool_existing_image_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
import argparse
import json
import stat
import sys
import traceback

FIXED_SOURCE = dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")
ORIGINAL_RUN = dict(id=50411623228, attempt=1, head="3ae87b3da2f15b868b42129f029454540bf30716")
ORIGINAL_ZIPS = {
    "application": dict(id=17281948887, bytes=689751208,
        sha256="597052b3ee6e5ceaa5d17a66a1347b48b57ada9dc9f4d77c65fc0932b0d58d3b"),
    "native": dict(id=17281746169, bytes=134217038,
        sha256="3d70b17be2ac7c7f15332ca274192ecf9ff2dbdc345fbc1eb63b94a00aa0b0f2"),
}


def copy_exact(reads, source, destination, expected, mode):
    raw = reads.bind(source, expected)
    old = reads.rows[str(source)]["physical"]
    G.need(stat.S_ISREG(old["st_mode"]) and old["st_nlink"] == 1,
           "current archive transport is a complete independent ordinary file")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(raw)
    destination.chmod(mode)
    copied = reads.bind(destination, expected)
    current = reads.rows[str(destination)]["physical"]
    G.need(copied == raw and stat.S_IMODE(current["st_mode"]) == mode
           and (old["st_dev"], old["st_ino"]) != (current["st_dev"], current["st_ino"]),
           "new independent exact-byte file and executable mode; original never rewritten")
    return dict(original_path=str(source), original_physical=old,
                current_transport_mode=stat.S_IMODE(old["st_mode"]), restored_original_mode=mode,
                current_path=str(destination), current_physical=current, identity=expected)


def bind(receipt_root, source_file, output):
    contract, reads = G.contract(), G.Reads()
    G.source_inventory(reads)
    admission_raw = reads.bind(HERE / "receipt-admission.json",
                              contract["local_inputs"]["receipt-admission.json"])
    admission = G.parse(admission_raw)
    G.need(admission["schema"] == "heptatorch.bool25.existing-image-receipt-input.v1"
           and admission["original_run"] == ORIGINAL_RUN
           and admission["original_zips"] == ORIGINAL_ZIPS
           and admission["source"] == contract["source"] == FIXED_SOURCE
           and admission["original_application_qualified"] is False,
           "exact original failed Bool run, two immutable archives and unchanged whole source")
    expected_run = admission["receipt_run"]
    G.need(expected_run == dict(id=50425922428, attempt=1,
               head="40667f56ca2256d2e3e948b3762fa4a9be974c05",
               workflow_path=".github/workflows/hia-bool25-original-archives-receipt.yml")
           and admission["receipt_terminal_success"] is True
           and all(isinstance(admission[key], dict) and type(admission[key]["bytes"]) is int
                   and admission[key]["bytes"] > 0 and len(admission[key]["sha256"]) == 64
                   for key in ("receipt_report", "diagnostic")),
           "full actual successor receipt pins required; no guessed result or null admission")
    G.need(receipt_root == receipt_root.resolve(strict=True)
           and source_file == source_file.resolve(strict=True)
           and not receipt_root.is_relative_to(output)
           and not output.is_relative_to(receipt_root)
           and not source_file.is_relative_to(output),
           "received evidence and complete source remain outside the fresh output")
    receipt_raw = reads.bind(receipt_root / "report.json", admission["receipt_report"])
    receipt = G.parse(receipt_raw)
    G.need(receipt["schema"] == "heptatorch.bool25.original-archives.receipt.v1"
           and receipt["status"] == "PASS_WHOLE_ORIGINAL_BOOL_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY"
           and receipt["original_run_id"] == ORIGINAL_RUN["id"]
           and receipt["original_attempt"] == ORIGINAL_RUN["attempt"]
           and receipt["original_head"] == ORIGINAL_RUN["head"]
           and receipt["original_archives_fully_received"] is True
           and all(receipt[key] is False for key in
               ("native_executed", "Torch_executed", "compiler_executed", "original_failure_reclassified"))
           and receipt["original_native_executed"] is False
           and receipt["original_Torch_executed"] is True and receipt["qualification"] == "HOLD",
           "whole actual original-archive receipt; no inherited application qualification")
    diagnostic_raw = reads.bind(receipt_root / "application/complete-original-diagnostic.json",
                                admission["diagnostic"])
    diagnostic = G.parse(diagnostic_raw)
    G.need(diagnostic_raw == reads.bind(HERE / "original-diagnostic.json",
               contract["local_inputs"]["original-diagnostic.json"]),
           "whole actual archived diagnostic agrees with the fixed new reference input")
    G.need(G.identity(diagnostic_raw) == receipt["complete_original_diagnostic"]
           and diagnostic["schema"] == "heptatorch.bool25.complete-original-failure-diagnostic.v1"
           and diagnostic["status"] == "PASS_ORIGINAL_REFERENCE_FAILURE_DATA_RECEIVED_ONLY"
           and diagnostic["original_run_id"] == ORIGINAL_RUN["id"]
           and diagnostic["original_attempt"] == ORIGINAL_RUN["attempt"]
           and diagnostic["original_head"] == ORIGINAL_RUN["head"]
           and diagnostic["original_bitwise_not_reached"] is False
           and diagnostic["original_native_launch_attempted"] is False
           and diagnostic["original_qualification_report_available"] is False
           and diagnostic["first_original_failed_predicate"]["field"] == "logical_bytes_hex"
           and [row["field"] for row in diagnostic["complete_differing_fields"]] == ["logical_bytes_hex"]
           and diagnostic["raw_coordinate_bytes_equal_original_fixture"] is True
           and diagnostic["archived_observer_logical_bytes_equal_raw_coordinates"] is False,
           "actual archived failure must specifically support the byte-observer correction")
    app = G.parse(reads.bind(receipt_root / "application/complete-original-receipt.json"))
    G.need(app == receipt["application"]
           and app["status"] == "PASS_COMPLETE_ORIGINAL_APPLICATION_BYTES_ONLY"
           and app["original_native_executed"] is False and app["original_Torch_executed"] is True
           and app["absent_native_pure_qualification_reports"] ==
             ["application/native/report.json", "application/pure/report.json",
              "application/qualification/report.json"],
           "original failed application has no native trajectory or qualification to reuse")
    G.need(app["original_artifact"]["id"] == ORIGINAL_ZIPS["application"]["id"]
           and app["original_artifact"]["zip"] ==
             {key: ORIGINAL_ZIPS["application"][key] for key in ("bytes", "sha256")},
           "original application ZIP identity exact")
    selected = app["complete_selected_file_pins"]
    old_binding_raw = reads.bind(
        receipt_root / "application/selected/application/cold-binding/binding.json",
        selected["application/cold-binding/binding.json"]["identity"])
    old = G.parse(old_binding_raw)
    old_reference_raw = reads.bind(
        receipt_root / "application/selected/application/reference/report.json",
        selected["application/reference/report.json"]["identity"])
    G.need(G.identity(old_reference_raw) == diagnostic["original_reports"]["reference"],
           "entire original partial reference report remains an explicit retained input")
    image_raw = reads.bind(receipt_root / "native-build/complete-original-image-binding.json")
    received = G.parse(image_raw)
    G.need(image_raw == (json.dumps(receipt["native_build"], sort_keys=True, indent=2,
                                   allow_nan=False) + "\n").encode("utf-8"),
           "whole original canonical image-binding bytes derive from the independently pinned receipt report")
    G.need(received == receipt["native_build"]
           and received["status"] == "PASS_COMPLETE_ORIGINAL_BUILD_BYTES_AND_CROSS_ARCHIVE_IDENTITIES_ONLY"
           and all(received[key] is False for key in
               ("actual_application_images_executed", "native_executed", "Torch_executed",
                "compiler_executed", "original_failure_reclassified"))
           and old["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
           and old["source"] == FIXED_SOURCE and old["native_application_qualified"] is False,
           "complete original source/cold binding and two-image receipt, no native execution")
    G.need(received["original_artifact"]["id"] == ORIGINAL_ZIPS["native"]["id"]
           and received["original_artifact"]["zip"] ==
             {key: ORIGINAL_ZIPS["native"][key] for key in ("bytes", "sha256")},
           "original native ZIP identity exact")
    archive = G.parse(reads.bind(receipt_root / "native-build/complete-archive.json",
                                 received["complete_manifest"]))
    G.need(len(archive["complete_files"]) == received["original_build_files"] == 3175,
           "whole original native archive member census")
    rows = {row["path"]: row for row in archive["complete_files"]}
    G.need(len(rows) == 3175, "one complete original manifest row per exact path")
    for phase in received["complete_original_phase_bindings"]:
        raw = reads.bind(receipt_root / "native-build/selected" / phase["path"], phase["identity"])
        original = old["complete_phase_reports"][phase["phase"]]
        G.need(G.identity(raw) == original["identity"] and G.parse(raw) == original["complete_report"],
               "each entire archived original build-only phase report")
    materialization_raw = reads.bind(receipt_root.parents[1] / "materialization-report.json")
    materialization = G.parse(materialization_raw)
    G.need(materialization["schema"] == "heptatorch.bool25.existing-image-receipt-materialization.v1"
           and materialization["status"] == "PASS_COMPLETE_ACTUAL_RECEIPT_ARTIFACT_ONLY"
           and materialization["receipt_run"] == admission["receipt_run"]
           and materialization["complete_artifact"]["id"] == admission["receipt_artifact"]["id"]
           and materialization["complete_ZIP"]["ZIP"] == admission["receipt_artifact"]["zip"]
           and materialization["complete_receipt"] == receipt
           and materialization["current_receipt_root"] == str(receipt_root)
           and all(materialization[key] is False for key in
                   ("archived_code_executed", "native_executed", "Torch_executed",
                    "compiler_executed", "original_failure_reclassified")),
           "same fresh complete output artifact materialization, no previous process custody relabelled")
    source = reads.bind(source_file, FIXED_SOURCE)
    memory, memory_code = G.local("observer.py")
    cases, cases_code = G.local("cases.py")
    decoder = G.original_observer_source(source)
    abi = memory.validate_source(source)
    source_contract = reads.bind(HERE / "source-contract.json", cases.SOURCE_CONTRACT)
    normal = cases.validate_source(source, source_contract)
    G.need(decoder == old["complete_original_decoder_bodies"]
           and abi == old["complete_owner_source_abi"]
           and normal == old["complete_current_source_binding"]
           == old["complete_bool_not25_contract_source"],
           "same complete3435 source, original source/Owner/body/inverse acceptance predicates")
    images, copies = {}, {}
    for side in ("a", "b"):
        prior = received["complete_images"][side]
        image_name = "cold/" + side + "/native/heptatorch"
        source_name = "cold/" + side + "/native/runtime.hepta"
        row = rows[image_name]
        G.need(prior["identity"] == row["identity"] == old["images"][side]["native"]
               and prior["original_physical"] == row["physical"]
               and prior["original_mode"] == row["mode"]
               and prior["source"] == rows[source_name]["identity"] == FIXED_SOURCE
               and prior["identity"]["bytes"] <= 16777216
               and (row["mode"] & 0o111) != 0,
               "two original independent image bytes, source, mode and original16MiB bound")
        runtime = output / "images" / side / "heptatorch"
        source_destination = output / "images" / side / "runtime.hepta"
        copies[side] = dict(
            image=copy_exact(reads, receipt_root / "native-build/selected" / image_name,
                             runtime, row["identity"], row["mode"]),
            source=copy_exact(reads, source_file, source_destination, FIXED_SOURCE,
                              stat.S_IMODE(source_file.lstat().st_mode)))
        images[side] = dict(source_path=str(source_destination), source=FIXED_SOURCE,
                            runtime_path=str(runtime), native=row["identity"],
                            role="exact received bytes of original independent3435 cold build " + side)
    G.dump(output / "original-failure-diagnostic.json", diagnostic)
    G.dump(output / "complete-archived-original-binding.json", old)
    return dict(schema="heptatorch.bool25.existing-image-binding.v1",
        status="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING",
        source_only_reader=True, compiler_executed_by_reader=False, native_executed_by_reader=False,
        Torch_executed_by_reader=False, native_application_qualified=False, qualification="HOLD",
        source=FIXED_SOURCE, images=images,
        complete_original_decoder_bodies=decoder, complete_owner_source_abi=abi,
        complete_current_source_binding=normal, complete_bool_not25_contract_source=normal,
        complete_current_source_binding_code=cases_code, complete_observer_code=memory_code,
        original_binding_identity=G.identity(old_binding_raw),
        complete_archived_original_binding=old, complete_prior_receipt=receipt,
        complete_receipt_input_admission=admission, complete_fresh_image_source_copies=copies,
        complete_materialization=materialization, complete_materialization_identity=G.identity(materialization_raw),
        complete_received_image_binding_identity=G.identity(image_raw),
        original_failure_diagnostic=G.identity(diagnostic_raw),
        historical_physical_records_not_relabelled_as_current=True,
        current_receipt_and_source_custody=reads.unchanged())


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "original isolated source/image-reader flags")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("receipt-root", "source-file", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    G.need(not output.is_relative_to(G.ROOT), "new image evidence outside immutable source tree")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.bool25.existing-image-binding.v1",
                  status="FAIL_EXISTING_ORIGINAL_IMAGE_BINDING", qualification="HOLD",
                  compiler_executed=False, native_executed=False, Torch_executed=False)
    try:
        result = bind(args.receipt_root.resolve(strict=True), args.source_file.resolve(strict=True), output)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error),
                                traceback=traceback.format_exc())
        raise
    finally:
        G.dump(output / "binding.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
