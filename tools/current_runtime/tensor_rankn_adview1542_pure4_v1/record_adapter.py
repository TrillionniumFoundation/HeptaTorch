#!/usr/bin/env python3
"""Explicit case-report/census adapter for the immutable original16970 records.

The four original frame/Owner decoders remain byte-identical. Native three-field
pins remain the authority for bytes and modes. The additional seven-word physical
metadata belongs to this reader's current observation, never to the native job.
"""
import json
import stat
from pathlib import Path

INDICES = (36, 37, 38, 39)
CORE_FIELDS = {
    "index", "original_line_sha256", "actual_counts", "frames", "owners",
    "readonly_bytes", "rollback_bytes",
    "original_return_identity_observed_in_reference",
    "native_mutation_keeps_same_Tensor_identity",
    "wire_success_value_is_acknowledgement", "reference_wrapper_roles",
    "native_base_roles", "release_order", "internal_allocator_faults_not_executed",
    "numerical_backward_not_executed", "complete_release",
}
WRAPPER_FIELDS = {
    "schema", "status", "original_index", "binary_sha256", "candidate_sha256",
    "transport_file", "transport_bytes", "transport_sha256", "native_pid", "capture",
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def triple(row):
    need(type(row) is dict and set(row) == {"bytes", "sha256", "mode"},
         "exact original native three-field file pin")
    need(type(row["bytes"]) is int and row["bytes"] >= 0 and
         type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777,
         "original extent and mode types")
    digest = row["sha256"]
    need(type(digest) is str and len(digest) == 64 and
         all(c in "0123456789abcdef" for c in digest), "original full SHA256")
    return dict(row)

def metadata(path):
    info = Path(path).lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
         "current ordinary single-link record")
    return [info.st_dev, info.st_ino, info.st_size, info.st_mode,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink]

class OneChildCensus:
    """Only one exact child census has its independently checked report projected."""
    def __init__(self, original, directory, complete_names):
        self.original = original
        self.directory = Path(directory).absolute()
        self.complete_names = set(complete_names)
        self.calls = 0

    def __getattr__(self, name):
        return getattr(self.original, name)

    def file_census(self, directory):
        need(Path(directory).absolute() == self.directory and self.calls == 0,
             "one explicitly admitted child census call")
        self.calls += 1
        whole = self.original.file_census(self.directory)
        need(whole == self.complete_names and "case-report.json" in whole,
             "full actual child set including its independently checked report")
        projected = whole - {"case-report.json"}
        need(projected | {"case-report.json"} == whole and
             "case-report.json" not in projected, "entire one-name set inverse")
        return projected

class CompleteArchive:
    def __init__(self, record, authority, contract, replay, boundary):
        self.root = Path(record).absolute()
        self.authority = Path(authority).absolute()
        self.contract = contract
        self.replay = replay
        self.E = replay.E
        self.boundary = boundary
        self.pending = None
        self.completed = []
        self.case_projections = []
        self.closed = False
        E = self.E
        need(self.root == Path(contract["native_record_directory"]) and
             self.authority == Path(contract["native_authority"]["path"]),
             "fixed native record root and separate authority")
        self.report_raw = E.read(self.root / "report.json", contract["native_report"]["sha256"])
        self.census_raw = E.read(self.root / "records.json", contract["native_census"]["sha256"])
        need(len(self.report_raw) == contract["native_report"]["bytes"] and
             len(self.census_raw) == contract["native_census"]["bytes"],
             "two complete original main records")
        self.report = json.loads(self.report_raw)
        self.catalog = json.loads(self.census_raw)
        need(E.canonical(self.report) == self.report_raw and
             E.canonical(self.catalog) == self.census_raw, "whole canonical native main records")
        need(set(self.catalog) == {"schema", "files", "total_files", "total_bytes",
                                  "excludes_only_own_census"} and
             self.catalog["schema"] == "adview1542-fixed4-complete-record-census-v1" and
             self.catalog["excludes_only_own_census"] is True,
             "original census excludes only itself")
        original = self.catalog["files"]
        need(type(original) is dict and len(original) == self.catalog["total_files"] ==
             contract["native_census_rows"] == 73 and "report.json" in original and
             "records.json" not in original, "all original73 census rows")
        self.native_pins = {name: triple(row) for name, row in original.items()}
        need(sum(row["bytes"] for row in self.native_pins.values()) ==
             self.catalog["total_bytes"] == contract["native_census_bytes"] == 1515205,
             "full original non-self byte population")
        need(self.native_pins["report.json"] == contract["native_report"],
             "report's original census pin is independently frozen")
        self.native_pins["records.json"] = triple(contract["native_census"])
        need(set(self.native_pins) == set(contract["native_files"]) and
             self.native_pins == contract["native_files"] and
             len(self.native_pins) == 74 and
             sum(row["bytes"] for row in self.native_pins.values()) == 1530479,
             "complete separately frozen74-file population")
        need(E.file_census(self.root) == set(self.native_pins), "no omitted or additional native file")
        self.current_metadata = {}
        self.decoder_census = {}
        for name, pin in self.native_pins.items():
            path = E.inside(self.root, name)
            observed = metadata(path)
            need(observed[2] == pin["bytes"] and stat.S_IMODE(observed[3]) == pin["mode"],
                 "original file size/mode with new current physical observation")
            row = dict(pin, physical_metadata=observed)
            E.validate_file_record(row)
            self.current_metadata[name] = observed
            self.decoder_census[name] = row
        # The old boundary library assumes a pre-report census. This projection
        # removes exactly report/self; that library explicitly adds both back.
        self.boundary_census = {name: row for name, row in self.decoder_census.items()
                                if name not in {"report.json", "records.json"}}
        need(set(self.boundary_census) | {"report.json", "records.json"} ==
             set(self.native_pins) and len(self.boundary_census) == 72,
             "whole reversible census projection, no ignored evidence")
        self.names, self.boundary_binding = boundary.bind(
            self.root, self.authority, self.boundary_census, E)
        need(self.names == set(self.native_pins), "original boundary retains all74 names")
        for name in ("report.json", "records.json"):
            E.compare_file_record(E.FILES[str(self.root / name)], self.decoder_census[name])
        need(self.report["schema"] == "adview1542-fixed4-native-actual-v1" and
             self.report["status"] == "PASS" and self.report["indices"] == list(INDICES) and
             self.report["children"] == 4 and len(self.report["cases"]) == 4,
             "the actual original four-case report")
        self.checked_case_reports = {}

    def begin(self, row, binding, native, wire, observer):
        E = self.E
        need(not self.closed and self.pending is None and len(self.completed) < 4,
             "one ordered replay child at a time")
        index = INDICES[len(self.completed)]
        need(row["index"] == index, "all four original reference rows in order")
        name = "case-" + str(index).zfill(6)
        directory = E.inside(self.root, name)
        case_name = name + "/case-report.json"
        case_raw = E.read(E.inside(self.root, case_name), self.native_pins[case_name]["sha256"])
        E.compare_file_record(E.FILES[str(directory / "case-report.json")],
                              self.decoder_census[case_name])
        case = json.loads(case_raw)
        need(E.canonical(case) == case_raw and set(case) == CORE_FIELDS | WRAPPER_FIELDS,
             "complete case report and exact wrapper/core field partition")
        need(case == self.report["cases"][len(self.completed)] and
             case["index"] == case["original_index"] == index and
             case["schema"] == "adview1542-original151e2-case-actual-v1" and
             case["status"] == "PASS" and
             case["candidate_sha256"] == binding["source"]["sha256"] and
             case["binary_sha256"] == binding["binary_identity"]["sha256"],
             "full original case/main/reference/image binding")
        capture = case["capture"]
        need(type(capture) is dict and
             set(capture) == {"owner_objects", "ordered_events", "exact_native_captured_run_sha256"} and
             type(capture["owner_objects"]) is int and capture["owner_objects"] > 0 and
             type(capture["ordered_events"]) is int and capture["ordered_events"] > 0 and
             capture["exact_native_captured_run_sha256"] ==
             "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
             "original CapturedRun identity and exact capture fields")
        core = {key: case[key] for key in CORE_FIELDS}
        restored = dict(core, **{key: case[key] for key in WRAPPER_FIELDS})
        need(E.canonical(restored) == case_raw, "entire case-wrapper projection inverse")
        principal = {item: self.decoder_census[name + "/" + item]
                     for item in self.replay.PRINCIPAL}
        process = dict(name=name, path=name, geometry_index=index, frames=case["frames"],
            owner_observations=case["owners"], owner_objects=capture["owner_objects"],
            exit_code=0, native_sha256=case["binary_sha256"],
            rollback_bytes=case["rollback_bytes"], readonly_bytes=case["readonly_bytes"],
            files=principal, final=core)
        child_names = {item[len(name) + 1:] for item in self.native_pins
                       if item.startswith(name + "/")}
        proxy = OneChildCensus(E, directory, child_names)
        need(self.replay.E is E, "unchanged private original decoder namespace before projection")
        try:
            self.replay.E = proxy
            session = self.replay.ReplaySession(self.root, process, self.decoder_census,
                                                 binding["binary_identity"]["sha256"])
            need(proxy.calls == 1, "one original child-census predicate actually consumed")
        finally:
            self.replay.E = E
        need(self.replay.E is E, "original decoder evidence namespace restored")
        run = native.CapturedRun(wire, observer, binding["binary"], directory,
                                 session=session, persist=False)
        need(run.persist_files is False and
             isinstance(run.session, native.EventSession) and run.session.session is session,
             "original CapturedRun injected recorded session through original event wrapper")
        self.pending = dict(index=index, name=name, case_raw=case_raw, case=case,
                            core=core, process=process, session=session, run=run)
        self.checked_case_reports[name] = self.native_pins[case_name]
        return session, run

    def finish_case(self, session, run, final, binding, projections, admit):
        E = self.E
        item = self.pending
        need(item is not None and item["session"] is session and item["run"] is run,
             "same sole recorded child completes")
        need(type(final) is dict and set(final) == CORE_FIELDS and final == item["core"],
             "all original execute_case outputs independently reconstructed")
        run.finish()
        reconstructed = session.check_reconstruction(run, final, item["index"])
        need(reconstructed == item["process"], "whole original decoder result")
        case = projections.reconstruct_case(final, run, item["index"], binding,
                                            session.raws["transport/transport.json"], admit)
        need(E.canonical(case) == item["case_raw"],
             "entire actual case report including all wrapper fields reconstructed")
        need(len(run.events) == case["capture"]["ordered_events"] and
             len(run.owner_objects) == case["capture"]["owner_objects"],
             "all ordered Owner/exchange events and all gzip CAS objects")
        self.case_projections.append(dict(
            original_case_path=item["name"] + "/case-report.json",
            original_case_pin=self.checked_case_reports[item["name"]],
            projected_process=reconstructed,
            process_record_origin="reader-derived; native producer stored no PROCESS_FIELDS row",
            projected_child_extra_only="case-report.json",
            physical_metadata_origin="current-reader-observation-not-native-history",
            decoder_namespace_restored=self.replay.E is E))
        self.completed.append(case)
        self.pending = None
        return case

    def finish(self, reconstructed_report):
        E = self.E
        need(not self.closed and self.pending is None and len(self.completed) == 4,
             "all four children complete exactly once")
        need(E.canonical(reconstructed_report) == self.report_raw and
             reconstructed_report["cases"] == self.completed, "entire native main report reconstructed")
        seen = {Path(path).relative_to(self.root).as_posix()
                for path in E.FILES if self.root in Path(path).parents}
        need(seen == self.names, "all74 complete original files semantically consumed before final reread")
        need(E.file_census(self.root) == self.names, "whole record population unchanged")
        for name, row in self.decoder_census.items():
            path = E.inside(self.root, name)
            need(metadata(path) == self.current_metadata[name], "full current physical identity unchanged")
            actual = E.file_digest(path, row["sha256"])
            E.compare_file_record(actual, row)
            need(metadata(path) == self.current_metadata[name], "full final whole-byte physical recheck")
        final_names, final_binding = self.boundary.bind(
            self.root, self.authority, self.boundary_census, E)
        need(final_names == self.names and final_binding == self.boundary_binding,
             "external-authority boundary and full74-file set unchanged")
        self.closed = True
        return dict(
            native_record_files=74, native_record_bytes=1530479,
            original_census_rows=73, original_census_excludes_only_self=True,
            old_boundary_projection_rows=72,
            every_original_file_consumed_before_final_reread=True,
            current_physical_identities_before_after=self.current_metadata,
            physical_metadata_origin="current-reader-observation-not-native-history",
            per_case_projections=self.case_projections,
            original_four_decoder_modules_unchanged=True)
