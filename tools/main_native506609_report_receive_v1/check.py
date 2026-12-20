#!/usr/bin/env python3
"""Finite CPython controls; all ZIPs below are synthetic, never the fixed original artifact."""
import argparse
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    lock_raw = (HERE / "source-lock.json").read_bytes()
    assert hashlib.sha256(lock_raw).hexdigest() == args.source_lock_sha256
    lock = json.loads(lock_raw)
    body = (HERE / "receive.py").read_bytes()
    assert dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == lock["files"]["receive.py"]
    M = types.ModuleType("main_native506609_NON_NATIVE_controls_target")
    M.__file__ = str(HERE / "receive.py")
    exec(compile(body, M.__file__, "exec", dont_inherit=True, optimize=0), M.__dict__)
    R, D, Z, contract, sources, source_lock, source_state = M.source_inputs(args.source_lock_sha256)
    output = args.output.absolute()
    assert output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / (
        "hia-main-native506609-controls-" + os.environ["RECEIPT_WINDOW"])
    assert not output.exists()
    output.mkdir()
    results = []
    def accepted(label, fn):
        result = fn()
        results.append(dict(label=label, accepted=True, complete_result=result, NON_NATIVE=True))
    def rejected(label, fn):
        try:
            fn()
        except (ValueError, AssertionError, KeyError, zipfile.BadZipFile) as error:
            results.append(dict(label=label, rejected=True, exception_type=type(error).__name__,
                message=str(error), complete_traceback=traceback.format_exc(), NON_NATIVE=True))
        else:
            raise AssertionError("finite receiver control did not reject " + label)
    def exact_layout():
        rows = M.layout(6309183, 675000)
        assert rows == [dict(index=i, start=i*675000, end=min((i+1)*675000,6309183))
                        for i in range(10)]
        windows = [rows[a:b] for a,b in contract["window_part_ranges"]]
        assert [len(v) for v in windows] == [4,4,2]
        assert [sum(row["end"]-row["start"] for row in v) for v in windows] == [2700000,2700000,909183]
        assert [row["index"] for v in windows for row in v] == list(range(10))
        assert rows[-1]["end"]-rows[-1]["start"] == 234183
        return dict(complete_parts=rows, complete_windows=windows)
    accepted("ten exact ZIP intervals and all three disjoint windows", exact_layout)
    accepted("zero-byte stream remains represented", lambda: M.layout(0,675000))
    rejected("negative extent", lambda: M.layout(-1,675000))
    rejected("boolean is not an exact integer extent", lambda: M.layout(True,675000))
    rejected("zero part size", lambda: M.layout(1,0))
    originals = {
        "run": D.parse_json(sources["original-run.json"]),
        "jobs": D.parse_json(sources["original-jobs.json"]),
        "artifacts": D.parse_json(sources["original-artifacts-http.json"])}
    def official_case(label, mutate=None):
        values = copy.deepcopy(originals)
        if mutate:
            mutate(values)
        target = output / label
        target.mkdir()
        class FixtureAPI:
            parse_json = staticmethod(D.parse_json)
            @staticmethod
            def api_json(c, suffix, token, destination):
                assert c == contract and token == "NON_NATIVE_NO_NETWORK"
                key = "jobs" if "/jobs?" in suffix else "artifacts" if "/artifacts?" in suffix else "run"
                value = values[key]
                R.write_raw(destination, M.json_raw(value))
                return value
        return M.official(R,FixtureAPI,contract,target,"fixture","NON_NATIVE_NO_NETWORK")
    def target_artifact(values):
        return next(v for v in values["artifacts"]["artifacts"] if v["id"] == 17389352234)
    accepted("exact whole frozen official objects via mocked API", lambda: official_case("official-positive"))
    rejected("missing selected artifact", lambda: official_case("missing-artifact",
        lambda v: v["artifacts"].update(total_count=0,artifacts=[])))
    rejected("extra artifact", lambda: official_case("extra-artifact",
        lambda v: v["artifacts"].update(total_count=15,
            artifacts=v["artifacts"]["artifacts"]+[copy.deepcopy(v["artifacts"]["artifacts"][0])])))
    rejected("wrong original source head", lambda: official_case("wrong-head",
        lambda v: v["run"].update(head_sha="0"*40)))
    rejected("changed complete step conclusion", lambda: official_case("changed-step",
        lambda v: v["jobs"]["jobs"][0]["steps"][0].update(conclusion="failure")))
    rejected("changed artifact digest", lambda: official_case("changed-digest",
        lambda v: target_artifact(v).update(digest="sha256:"+"0"*64)))
    rejected("expired artifact", lambda: official_case("expired-artifact",
        lambda v: target_artifact(v).update(expired=True)))
    rejected("SDK-shaped metadata cannot omit original HTTP node_id", lambda: official_case("missing-node-id",
        lambda v: target_artifact(v).pop("node_id")))

    names = sorted(set(contract["required_envelope_reports"]+contract["additional_required_reports"]))
    assert len(names) == 62
    # Original report payload is deliberately never parsed or reserialized by this receiver.
    report_bytes = b'{"ns":18446744073709551615,"zero":-0.0,"decimal":1.00000000000000000001}\n'
    report_rows = [dict(path=name,**M.identity(report_bytes)) for name in names]
    manifest = dict(schema="heptatorch.ci-report-artifact.v1",status="COMPLETE",
        job_status_before_export="success",checkout_commit=contract["original"]["head"],
        checkout_tree=contract["original"]["tree"],tracked_worktree_dirty=False,
        github=dict(GITHUB_REPOSITORY=contract["repository"],GITHUB_RUN_ID="50660954073",
            GITHUB_RUN_ATTEMPT="1",GITHUB_JOB="native",GITHUB_SHA=contract["original"]["head"],
            GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/main",
            HEPTATORCH_SOURCE_HEAD_SHA=contract["original"]["head"]),
        workflow_sha256=M.identity(sources["original-native-workflow.yml"])["sha256"],
        collector_sha256=M.identity(sources["original-collect-ci-reports.py"])["sha256"],
        required_envelope_reports=contract["required_envelope_reports"],missing_envelope_reports=[],
        reports=report_rows,original_report_bytes_reserialized=False)
    fixtures = {name:report_bytes for name in names}
    fixtures["ci-report-manifest.json"] = M.json_raw(manifest)
    def build_zip(files):
        sink = io.BytesIO()
        with zipfile.ZipFile(sink,"w",compression=zipfile.ZIP_DEFLATED) as writer:
            for name,value in sorted(files.items()):
                writer.writestr(name,value)
        return sink.getvalue()
    original_fixture_zip = build_zip(fixtures)
    def whole_fixture():
        actual_names, rows, geometry = M.report_names(original_fixture_zip,Z,contract)
        checked = Z.whole_zip(original_fixture_zip,actual_names,
            {name:M.identity(value) for name,value in fixtures.items()},
            contract["limits"]["maximum_selected_member_bytes"])
        bound = M.manifest_binding(D,contract,fixtures["ci-report-manifest.json"],checked["complete_members"])
        assert bound["complete_original_report_count"] == 62 and len(rows) == 63
        return dict(fixture_ZIP=M.identity(original_fixture_zip),whole_ZIP=checked,manifest_binding=bound)
    accepted("complete synthetic ZIP and unchanged integer decimal and negative-zero bytes", whole_fixture)
    members = {name:dict(identity=M.identity(value)) for name,value in fixtures.items()}
    def manifest_case(mutate):
        value = copy.deepcopy(manifest)
        mutate(value)
        return M.manifest_binding(D,contract,M.json_raw(value),members)
    rejected("missing whole manifest field", lambda: manifest_case(lambda v:v.pop("github")))
    rejected("wrong whole checkout tree", lambda: manifest_case(lambda v:v.update(checkout_tree="0"*40)))
    rejected("changed collector provenance", lambda: manifest_case(lambda v:v.update(collector_sha256="0"*64)))
    rejected("wrong original run attempt", lambda: manifest_case(lambda v:v["github"].update(GITHUB_RUN_ATTEMPT="2")))
    rejected("reordered original required envelopes", lambda: manifest_case(
        lambda v:v.update(required_envelope_reports=list(reversed(v["required_envelope_reports"])))))
    rejected("duplicate original report row", lambda: manifest_case(
        lambda v:v["reports"].__setitem__(1,copy.deepcopy(v["reports"][0]))))
    rejected("missing original report", lambda: manifest_case(lambda v:v["reports"].pop()))
    rejected("wrong original byte count", lambda: manifest_case(lambda v:v["reports"][0].update(bytes=1)))
    rejected("wrong original SHA256", lambda: manifest_case(lambda v:v["reports"][0].update(sha256="0"*64)))
    rejected("boolean original byte count", lambda: manifest_case(lambda v:v["reports"][0].update(bytes=True)))
    rejected("extra original report field", lambda: manifest_case(lambda v:v["reports"][0].update(extra=True)))
    rejected("reordered complete report population", lambda: manifest_case(
        lambda v:v.update(reports=list(reversed(v["reports"])))))
    rejected("parsed and reserialized original reports", lambda: manifest_case(
        lambda v:v.update(original_report_bytes_reserialized=True)))
    rejected("duplicate JSON manifest key", lambda: D.parse_json(b'{"schema":1,"schema":2}'))
    rejected("nonfinite JSON manifest value", lambda: D.parse_json(b'{"x":NaN}'))

    rejected("ZIP payload may not be executable", lambda: M.report_names(
        build_zip({**fixtures,"unexpected.py":b"raise AssertionError"}),Z,contract))
    rejected("ZIP path traversal cannot replace a basename", lambda: M.report_names(
        build_zip({**fixtures,"../unexpected.json":b"{}"}),Z,contract))
    rejected("complete original manifest cannot be omitted", lambda: M.report_names(
        build_zip({k:v for k,v in fixtures.items() if k != "ci-report-manifest.json"}),Z,contract))
    rejected("required report cannot be omitted", lambda: M.report_names(
        build_zip({k:v for k,v in fixtures.items() if k != names[0]}),Z,contract))
    restricted = copy.deepcopy(contract)
    restricted["maximum_whole_expanded_bytes"] = 1
    rejected("whole expansion cap applies before member retention", lambda: M.report_names(
        original_fixture_zip,Z,restricted))
    def exporter_positive():
        target = output / "export-positive"
        target.mkdir()
        R.write_raw(target / "bytes.bin", b"\x00\xff\x80"+report_bytes)
        R.write_raw(target / "empty.bin", b"")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            result = R.export_complete(D,contract,target)
        rows = [json.loads(line) for line in captured.getvalue().splitlines()]
        assert rows[-1] == result and result["complete_file_count"] == 2
        assert all(len(row)==12 and len(row["encoded"])<=16384 for row in rows[:-1])
        inv = D.parse_json(R.stable(target / "transport-inventory.json")[0])
        assert inv["files"][1]["complete_identity"]["bytes"] == 0
        assert len(inv["files"][1]["complete_parts"]) == 1
        assert result["complete_encoded_characters_including_inventory"] <= 4194304
        return dict(complete_result=result,complete_chunk_rows=rows[:-1],complete_inventory=inv)
    accepted("unchanged exporter preserves arbitrary byte and empty streams",exporter_positive)
    def exporter_refusal():
        target = output / "export-refusal"
        target.mkdir()
        R.write_raw(target / "bytes.bin",report_bytes)
        low = copy.deepcopy(contract)
        low["limits"]["maximum_encoded_characters"] = 1
        captured = io.StringIO()
        try:
            with contextlib.redirect_stdout(captured):
                R.export_complete(D,low,target)
        except ValueError:
            assert captured.getvalue() == "" and (target / "transport-inventory.json").is_file()
            assert R.stable(target / "bytes.bin")[0] == report_bytes
            raise
    rejected("whole encoded cap includes inventory and rejects before any chunk",exporter_refusal)
    def failure_storage():
        primary = ValueError("complete primary error remains original")
        class FailingStore:
            @staticmethod
            def save(path,value):
                assert value["message"] == str(primary)
                raise OSError("complete secondary storage error")
        captured = io.StringIO()
        with contextlib.redirect_stderr(captured):
            record = M.retain_failure(FailingStore,output/"never-created.json",primary,"PRIMARY TRACEBACK")
        full = json.loads(captured.getvalue())
        assert full == record and record["type"] == "ValueError"
        assert record["complete_traceback"] == "PRIMARY TRACEBACK"
        assert record["failure_report_storage_error"]["type"] == "OSError"
        assert not (output/"never-created.json").exists()
        return record
    accepted("complete primary and secondary storage failures remain separate",failure_storage)
    for name,row in source_state.items():
        assert R.stable(HERE/name,row["identity"])[1] == row["physical"]
    result = dict(schema="heptatorch.main-native506609.finite-receiver-controls.v1",
        status="PASS_ACTUAL_CPYTHON_SYNTHETIC_INTERFACES_ONLY",complete_controls=results,
        control_count=len(results),complete_generated_source=M.identity(body),
        original_required_envelope_count=53,additional_complete_oracle_reports=9,
        original_artifact_downloaded=False,original_ZIP_decoded=False,
        original_reports_received=False,actual_native_executed=False,actual_Torch_executed=False,
        original_job_log_requested=False,original_ZIP_controls_reexecuted=False,
        mathematical_or_Owner_qualification=False)
    R.save(output/"result.json",result)
    print(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    return result

if __name__ == "__main__":
    main()
