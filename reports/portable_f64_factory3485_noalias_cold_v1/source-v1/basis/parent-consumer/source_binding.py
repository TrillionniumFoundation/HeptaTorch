"""Recompute the unchanged source-only admission by reading its existing outputs."""
import argparse
import gzip
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CUSTODY_SHA256 = "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"


def custody():
    path = HERE / "custody.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CUSTODY_SHA256:
        raise AssertionError("whole fixed custody helper")
    spec = importlib.util.spec_from_file_location("portable3478_cold_custody", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


class ReadbackOutputs:
    """Keep all original computations; verify existing output bytes without writes."""
    def __init__(self, common, prepared, original):
        self.common = common
        self.prepared = prepared
        self.original = original
        self.saved = set()
        self.reports = set()

    def __getattr__(self, name):
        return getattr(self.common, name)

    def save(self, path, raw, mode=0o644):
        C = self.common
        path = Path(path)
        C.need(type(raw) is bytes and path.is_relative_to(self.prepared), "bounded existing source output")
        relative = path.relative_to(self.prepared).as_posix()
        C.need(relative.startswith("generated/") or relative == "unexecuted-native-recipe.json", "only original source output roles")
        C.need(relative not in self.saved, "each recomputed output consumed once")
        actual, row = C.read(path, C.pin(raw), mode)
        C.need(actual == raw, "entire recomputed original output bytes")
        self.saved.add(relative)
        return row

    def save_report(self, path, value):
        C = self.common
        path = Path(path)
        C.need(path.parent == self.prepared / "proofs" and path.name.endswith(".json.gz"), "original source proof location")
        name = path.name[:-8]
        C.need(name in self.original["full_original_reports"] and name not in self.reports, "exact original source proof role")
        expected = self.original["full_original_reports"][name]
        packed, physical = C.read(path, expected["compressed"], 0o644)
        raw = gzip.decompress(packed)
        wanted = C.json_bytes(value)
        C.need(raw == wanted and C.same(C.parse_json(raw), value), "all recomputed source proof fields and scalar types")
        C.need(C.same(C.pin(raw), expected["uncompressed"]) and C.same(physical, expected["compressed"]), "whole source proof and original current physical identity")
        self.reports.add(name)
        return {"compressed": physical, "uncompressed": C.pin(raw)}


def verify(package, prepared, expected_report_sha256):
    K = custody()
    package, prepared = Path(package), Path(prepared)
    K.need(prepared.is_absolute() and prepared.resolve(strict=True) == prepared, "canonical materialized source root")
    lock, C, producers = K.source_package(package)
    before = K.census(prepared)
    raw, report_record = C.read(prepared / "report.json", mode=0o644)
    C.need(type(expected_report_sha256) is str and len(expected_report_sha256) == 64 and C.pin(raw)["sha256"] == expected_report_sha256, "caller-pinned original source admission report")
    report = C.parse_json(raw)
    C.need(report["schema"] == "heptatorch.portable3478.full-source-admission.v1" and report["profile"] == "SOURCE_ONLY" and report["status"] == "PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY", "complete independent source-only admission")
    C.need(C.same(report["source"], K.SOURCE) and type(report["functions"]) is int and report["functions"] == 3478 and type(report["materialized_units"]) is int and report["materialized_units"] == 30, "exact source and complete unit population")
    C.need(report["historical_parent_native_binding"] == "NOT_EXECUTED_NOT_TRANSFERRED", "no historical native binding transfer")
    for field in ("compiler_executed", "native_application_executed", "Torch_executed", "runtime_qualified", "qualification_transferred", "native_cold_or_double_cold_qualified", "original876_35_F64_qualified", "retained_bootstrap_tools_recompiled"):
        C.need(report[field] is False, "source-only flag: " + field)
    C.need(C.same(producers, report["producer_inputs"]), "all actual unchanged source producers")
    manifest_raw, _ = C.read(prepared / "source-manifest.json", lock["manifest"], 0o644)
    C.need(manifest_raw == C.read(package / "capsule-manifest.json", lock["manifest"], 0o644)[0], "complete source manifest equality")
    manifest = C.parse_json(manifest_raw)
    actual = C.census(prepared / "source", manifest["files"])
    C.need(len(actual) == 77 and C.same(actual, report["complete_source_inputs_before"]) and C.same(actual, report["complete_source_inputs_after"]), "all 77 current inputs equal original admission identities")
    restoration_raw, restoration_record = C.read(prepared / "restoration.json", report["restoration_report"], 0o644)
    restoration = C.parse_json(restoration_raw)
    C.need(C.same(restoration_record, report["restoration_report"]) and C.same(restoration["new_actual_files"], actual), "complete current restoration identity")
    C.need(restoration["status"] == "PASS_COMPLETE_NEW_SOURCE_PHYSICAL_RESTORATION_ONLY" and restoration["historical_physical_identifiers_transferred"] is False and restoration["compiler_or_native_or_Torch_executed"] is False, "original restoration source scope")
    C.need(set(restoration["fixed_part_inputs"]) == {row["path"] for row in lock["ordered_parts"]}, "all fixed source parts")
    for name, row in restoration["fixed_part_inputs"].items():
        C.need(C.same(C.read(package / name, row, 0o644)[1], row), "entire unchanged original capsule part")
    expected_files = {"source/" + name for name in manifest["files"]} | {"report.json", "restoration.json", "source-manifest.json", "unexecuted-native-recipe.json"}
    expected_files |= {"proofs/" + name + ".json.gz" for name in report["full_original_reports"]}
    expected_files |= {"generated/" + name for name in C.population(prepared / "generated")}
    C.need(set(before) == expected_files, "exact full source-admission output population")
    outputs = ReadbackOutputs(C, prepared, report)
    attempts = C.source_only_audit()
    admission = C.module(package / "admission.py", "portable3478_unchanged_complete_source_replay")
    recomputed = admission.admit(prepared / "source", lock, manifest, prepared, outputs)
    recomputed["restoration_report"] = restoration_record
    recomputed["producer_inputs"] = producers
    recomputed["forbidden_execution_attempts"] = attempts
    C.need(not attempts and C.same(recomputed, report), "entire original source admission independently recomputed, no omitted fields")
    C.need(outputs.reports == set(report["full_original_reports"]), "every complete source proof consumed")
    C.need(outputs.saved == {name for name in before if name.startswith("generated/")} | {"unexecuted-native-recipe.json"}, "every generated source and original recipe checked exactly once")
    for name, row in producers.items():
        C.need(C.same(C.read(package / name, row, row["mode"])[1], row), "all source producers unchanged after replay")
    for name, row in restoration["fixed_part_inputs"].items():
        C.need(C.same(C.read(package / name, row, row["mode"])[1], row), "all capsule parts unchanged after replay")
    after = K.census(prepared)
    C.need(C.same(before, after), "entire prepared directory unchanged through full source replay")
    return {"schema": "heptatorch.portable3478.full-source-replay.v1", "status": "PASS_COMPLETE_PORTABLE3478_SOURCE_REPLAY_ONLY", "profile": "SOURCE_ONLY", "source": K.SOURCE, "functions": 3478, "source_input_count": 77, "materialized_units": 30, "original_report": report_record, "complete_original_result": recomputed, "prepared_census": after, "generated_files_compared_whole": sorted(outputs.saved), "complete_source_proofs": sorted(outputs.reports), "all_original_fields_and_physical_identities_equal": True, "historical_parent_native_binding_executed": False, "historical_qualification_transferred": False, "compiler_executed": False, "native_application_executed": False, "Torch_executed": False}


def main():
    K = custody()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-package", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-source-report-sha256", required=True)
    parser.add_argument("--expected-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    K.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B with active assertions")
    K.bootstrap(HERE, args.expected_lock_sha256)
    K.need(not args.output.is_relative_to(args.prepared) and not args.output.is_relative_to(args.source_package), "independent readback output")
    result = verify(args.source_package, args.prepared, args.expected_source_report_sha256)
    K.save(args.output, result)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
