#!/usr/bin/env python3
"""Retain full shared-library readback and print bounded actual binary evidence."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import sys

READER_SHA = "c7da568d41ff119c02317f19ddf5c1f5b2a00c6a05ffcde44ee61e0ad18cd330"
PREFIX = "runner-temp/hia-public-dtype-shared/"
COUNTS = dict(original_static_actual_calls=26912, actual_shared_scalar_calls=53824,
    actual_dlopen_calls=8, actual_dlclose_calls=8, actual_dlsym_export_calls=16,
    actual_missing_symbol_refusals=8, cold_builds=2, valid_calls_per_phase=4418,
    invalid_raw_calls_per_phase=2310, bounded_linker_flat_calls=98,
    native_compile_and_pack_flat_calls=4, total_new_flat_native_calls=102,
    invalid_object_controls=82, no_space_controls=12, exact_capacity_controls=2,
    standalone_invalid_controls=2)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "direct complete ordinary evidence file")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in keys),
         "every complete evidence byte stable through readback")
    return raw


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated pure consumer")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    repository = Path(__file__).resolve().parents[2]
    reader = whole(repository / "tools/current_runtime/public_dtype_shared_inspection_v1/read.py")
    need(identity(reader) == dict(bytes=39949, sha256=READER_SHA),
         "the complete previously published original shared readback is unchanged")
    raw = whole(root / "report.json")
    need(whole(root / "complete-reader.stdout") == raw,
         "the entire original reader stdout equals its complete retained JSON report")
    report = json.loads(raw)
    need(report["schema"] == "heptatorch.public-dtype.actual-shared-archive-readback.v1"
         and report["status"] == "PASS_COMPLETE_ACTUAL_SHARED_LIBRARIES_RAW_CALLS_AND_ORIGINAL_RECEIPTS"
         and report["artifact"]["id"] == 16983143813
         and report["artifact"]["workflow_run"]["id"] == 49764759962
         and {key: report["whole_zip"][key] for key in ("bytes", "sha256")} == dict(bytes=490825450,
             sha256="03db09154edbe56dd611385aaa3a47ddd012a1c6004e04cc0241678e402df157")
         and report["whole_zip"]["mode"] == format(stat.S_IMODE((root / "artifact.zip").stat().st_mode), "04o")
         and report["whole_tar"]["sha256"] ==
             "4f64793265cf34a53dec2d15d2f13f3ab6b1fcfc4e26eb97566f3c3cc92a502f"
         and report["full_members"] == 2179 and report["full_payload_bytes"] == 717121609,
         "complete exact original shared artifact and all original archive bytes were read")
    need(report["all_original_population_counts"] == COUNTS
         and report["actual_valid_calls"] == 35344 and report["actual_invalid_raw_calls"] == 18480
         and report["actual_owned_stage_invocations"] == 14
         and report["actual_shared_library_bytes_recovered"]
         and report["no_source_model_bytes_or_expected_library_hash_used"],
         "all original native raw-call and Owner populations, without source-model binaries")
    for flag in ("native_or_Torch_reexecuted", "retained_code_executed",
                 "public_Python_API_qualified", "CPython_frontend_qualified",
                 "general_dynamic_linker_qualified", "registry_changed"):
        need(report[flag] is False, "original execution and qualification boundary: " + flag)
    selected = {}
    for name, fact in report["complete_selected_payloads"].items():
        relative = PurePosixPath(name)
        need(name and not relative.is_absolute() and str(relative) == name
             and not any(part in (".", "..") for part in relative.parts) and "\0" not in name,
             "exact normalized original member name")
        path = root.joinpath("selected", *relative.parts)
        need(str(path) == fact["path"] and path.resolve(strict=True) == path
             and path.is_relative_to(root / "selected"), "complete selected file remains at its exact original output path")
        value = whole(path)
        need(identity(value) == {key: fact[key] for key in ("bytes", "sha256")}
             and fact["extracted_data_mode"] == "0600"
             and stat.S_IMODE(path.stat().st_mode) == 0o600,
             "every retained complete selected payload and data-only mode remains unchanged")
        selected[name] = identity(value)
    qualification = json.loads(whole(root / "selected" / (PREFIX + "qualification.json")))
    producer = json.loads(whole(root / "selected" / (PREFIX + "application/report.json")))
    need(qualification == report["full_original_qualification_fields"]
         and qualification["status"] == "PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
         and producer["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_BUILD_AND_ACTUAL_CALLS"
         and all(value[key] == number for value in (qualification, producer) for key, number in COUNTS.items()),
         "entire original qualification and producer report remain joined to every exact population count")
    primary = whole(root / "actual-primary-records.json")
    need(len(json.loads(primary)) == 4418, "all complete original actual primary reference records retained")
    libraries = report["actual_cold_libraries"]
    need(len(libraries) == 2 and [row["cold"] for row in libraries] == ["first", "second"],
         "exactly both complete original cold libraries")
    outputs, previous = [], None
    destination = root / "actual-libraries"
    destination.mkdir(exist_ok=False)
    for number, row in enumerate(libraries):
        member = PREFIX + "application/" + row["cold"] + "/libheptatorch_dtype.so"
        data = whole(root / "selected" / member)
        need(row["original_member"] == member and identity(data) == selected[member]
             and identity(data) == {key: row[key] for key in ("bytes", "sha256")}
             and data.hex() == row["entire_library_hex"], "entire actual library bytes equal all original retained identities")
        need(data[:7] == b"\x7fELF\x02\x01\x01"
             and struct.unpack_from("<HH", data, 16) == (3, 62),
             "actual complete little-endian x86_64 ELF shared library")
        need(previous is None or previous == data, "both complete actual cold library byte payloads are identical")
        previous = data
        path = destination / ("libheptatorch_dtype-" + row["cold"] + ".so")
        with path.open("xb") as stream:
            stream.write(data)
        need(whole(path) == data, "complete actual binary retained independently as data")
        outputs.append(dict(cold=row["cold"], original_member=member, **identity(data),
            full_elf=row["full_elf"], object_sha256=row["original_object_sha256"],
            linker_sha256=row["linker_sha256"], filter_sha256=row["filter_sha256"],
            entire_library_hex=data.hex() if len(data) <= 256 << 10 else None,
            whole_binary_in_stdout=len(data) <= 256 << 10))
    need(whole(root / "report.json") == raw and identity(whole(
         repository / "tools/current_runtime/public_dtype_shared_inspection_v1/read.py"))["sha256"] == READER_SHA,
         "complete original reader and complete original report unchanged through bounded presentation")
    result = dict(schema="heptatorch.shared-library.complete-binary-compact-presentation.v1",
        status="PASS_COMPLETE_ACTUAL_SHARED_BINARY_COMPACT_PRESENTATION",
        complete_reader=identity(reader), complete_original_report=identity(raw),
        complete_original_stdout=identity(raw), complete_selected_files=len(selected),
        complete_selected_payload_identities=selected, full_original_members=2179,
        whole_original_zip=report["whole_zip"], whole_original_tar=report["whole_tar"],
        all_original_population_counts=COUNTS, actual_primary_records=identity(primary),
        actual_primary_record_count=4418, libraries=outputs, actual_valid_calls=35344,
        actual_invalid_raw_calls=18480, actual_Owner_stage_invocations=14,
        original_all53824_raw_native_records_replayed_by_unchanged_reader=True,
        entire_actual_libraries_equal=True, full_original_report_and_stdout_retained=True,
        native_executed=False, Torch_executed=False, public_Python_API_qualified=False,
        CPython_frontend_qualified=False, general_dynamic_linker_qualified=False, registry_changed=False)
    with (root / "compact-binary-readback.json").open("xb") as stream:
        stream.write(canonical(result))
    brief = {key: value for key, value in result.items() if key != "complete_selected_payload_identities"}
    sys.stdout.buffer.write(canonical(brief))
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
