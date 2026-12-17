#!/usr/bin/env python3
"""Compile the complete new reader and test its actual streaming interfaces without network."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import os
import sys
from pathlib import Path
import stat
import tarfile
import traceback
import zipfile

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_preflight_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def execute(output):
    C.need(not output.exists(), "fresh source-only preflight")
    output.mkdir(parents=True)
    before = C.source_census()
    try:
        for path in C.source_paths():
            if path.suffix == ".py":
                compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
        T = C.load(HERE / "transport.py", "common2711_preflight_transport")
        J = C.load(HERE / "join.py", "common2711_preflight_join")
        R = C.load(HERE / "run.py", "common2711_preflight_run")
        shared = C.load(C.ROOT / "tools/ci/common2699_original_groups_v1/resource.py",
                        "common2711_preflight_resource")
        process_body, process_inverse = shared.derived_process()
        original, derived, inverse = C.whole_preserve()
        C.save(output / "complete-reader-inverse.json", inverse)
        C.save(output / "complete-process-inverse.json", process_inverse)
        (output / "complete-derived-reader.py").write_bytes(derived)
        (output / "complete-derived-process.py").write_bytes(process_body)
        C.need(R.PHASES == ("download", "transport", "restore", "join")
               and R.limits()["native_or_Torch_execution_permitted"] is False,
               "all four explicitly read-only phases")
        tests = []
        for name in ("../escape", "/absolute", "a//b", "a/../b", "a\\b", "a\x00b"):
            try:
                C.safe_relative(name)
            except ValueError:
                tests.append(dict(kind="unsafe-relative-path", value=repr(name), refused=True))
            else:
                raise ValueError("unsafe archive name was admitted")
        for event, args in (("subprocess.Popen", ()), ("os.exec", ()), ("import", ("torch",)), ("import", ("numpy",))):
            try:
                J.deny_execution(event, args)
            except RuntimeError:
                tests.append(dict(kind="forbidden-execution-audit", event=event, refused=True))
            else:
                raise ValueError("read-only execution audit did not refuse")
        fixture = output / "small-interface-fixture"
        fixture.mkdir()
        members = {"ordinary": b"complete bytes\x00\xff\n", "nested/unicode-\u03bb": b"literal second file\n"}
        rows = {".": dict(type="directory", mode=0o755), "nested": dict(type="directory", mode=0o755)}
        for name, data in members.items():
            rows[name] = dict(type="file", mode=0o644, bytes=len(data), sha256=C.sha(data))
        tar_bytes = io.BytesIO()
        with tarfile.open(fileobj=tar_bytes, mode="w", format=tarfile.PAX_FORMAT) as archive:
            for name, row in rows.items():
                info = tarfile.TarInfo(name)
                info.mode = row["mode"]
                if row["type"] == "directory":
                    info.type = tarfile.DIRTYPE
                    archive.addfile(info)
                else:
                    info.size = len(members[name])
                    archive.addfile(info, io.BytesIO(members[name]))
        raw_archive = gzip.compress(tar_bytes.getvalue(), mtime=0)
        raw_index = gzip.compress(b"".join((json.dumps(dict(path=name, **row), sort_keys=True) + "\n").encode()
                                         for name, row in rows.items()), mtime=0)
        C.need(original["manifest_rows"](raw_index) == rows, "complete original manifest reader actual interface")
        metadata = dict(zip(T.META_NAMES, (raw_index, b"{}\n", b"{}\n")))
        raw_part = dict(index=1, offset=0, filename="archive.part-01.bin",
                        bytes=len(raw_archive), sha256=C.sha(raw_archive))
        provider = fixture / "provider.zip"
        with zipfile.ZipFile(provider, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in {raw_part["filename"]: raw_archive, **metadata}.items():
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
        pin = C.identity(provider)
        expected = [dict(index=1, raw=raw_part, official=dict(size_in_bytes=pin["bytes"], digest="sha256:" + pin["sha256"]))]
        archive_pin = dict(bytes=len(raw_archive), sha256=C.sha(raw_archive))
        first = original["read_all"]([provider], expected, metadata, rows, archive_pin,
                                     fixture / "positive-read", enforce_resource=False)
        inputs = dict(rows=rows, helper=original, paths=[provider], expected=expected,
                      metadata=metadata, lock=dict(archive=archive_pin))
        second = T.extract_members(inputs, fixture / "positive-restored", fixture / "restored-index.jsonl")
        C.need(first["entries"] == second["entries"] == 4 and first["files"] == second["files"] == 2
               and all((fixture / "positive-restored" / name).read_bytes() == data for name, data in members.items()),
               "actual complete provider/PAX/physical-restoration interface")
        bad = copy.deepcopy(expected)
        bad[0]["raw"]["sha256"] = "0" * 64
        try:
            original["read_all"]([provider], bad, metadata, rows, archive_pin,
                                 fixture / "negative-raw-digest", enforce_resource=False)
        except ValueError as error:
            C.need("independently hashed raw part" in str(error), "specific complete raw digest refusal")
            tests.append(dict(kind="corrupted-expected-raw-digest", refused=True))
        else:
            raise ValueError("corrupted raw part digest was admitted")
        environment_adapter = C.load(HERE / "download_resource.py", "common2711_preflight_download_environment")
        control = C.load(HERE / "environment_control.py", "common2711_preflight_public_environment_control")
        downloader, environment_inverse = environment_adapter.derive(shared)
        C.save(output / "complete-download-environment-inverse.json", environment_inverse)
        controlled_names = (*environment_adapter.ENV_NAMES,
                            "HEPTATORCH_READBACK_UNLISTED_ENV", "GITHUB_WORKSPACE")
        original_environment = {name: os.environ.get(name) for name in controlled_names}
        environment_results = []
        try:
            for name in environment_adapter.ENV_NAMES:
                os.environ[name] = control.DUMMY_TOKEN if name == "GITHUB_TOKEN" else (
                    control.DUMMY_NO_PROXY if name.lower() == "no_proxy" else control.DUMMY_PROXY)
            os.environ["HEPTATORCH_READBACK_UNLISTED_ENV"] = "PUBLIC_UNLISTED_ENV_CONTROL"
            os.environ["GITHUB_WORKSPACE"] = "/public/dummy/workspace-must-not-be-inherited"
            for phase, executor in (("download", downloader), ("isolated", shared)):
                directory = output / ("actual-dummy-environment-" + phase)
                command = [sys.executable, "-I", "-S", "-B", str(HERE / "environment_control.py"),
                           "--expect", phase]
                receipt = executor.execute(command, directory, 60, output, output, R.limits())
                C.save(directory / "process.json", receipt)
                R.complete_process(receipt, directory)
                observed = json.loads((directory / "runner.stdout").read_bytes())
                C.need(observed["status"] == "PASS_PUBLIC_DUMMY_CHILD_ENVIRONMENT_AND_LITERAL_RESTORE_PARENT"
                       and observed["phase"] == phase and observed["all_dummy_values_matched"] is True
                       and observed["no_environment_values_printed"] is True
                       and observed["unlisted_and_workspace_environment_absent"] is True
                       and observed["original_restore_parent_checked_without_environment"] is True
                       and observed["wrong_restore_parent_refused"] is True,
                       "actual non-secret allowlist positive/negative child and restore controls")
                resources = json.loads((directory / "resource-report.json").read_bytes())
                C.need(resources["profile"] == R.limits()
                       and resources["actual_process_resource_violation"] is None
                       and resources["final_resource_violation"] is None,
                       "actual dummy child retains original resource observation and full cleanup")
                environment_results.append(dict(phase=phase, result=observed,
                    process=C.identity(directory / "process.json"),
                    stdout=C.identity(directory / "runner.stdout"),
                    stderr=C.identity(directory / "runner.stderr"),
                    resource=C.identity(directory / "resource-report.json")))
        finally:
            for name, value in original_environment.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
        C.need(len(environment_results) == 2, "both actual download and isolated environment populations")
        C.need(C.source_census() == before, "all complete reader inputs unchanged through actual interface tests")
        report = dict(status="PASS_SOURCE_AND_SMALL_COMPLETE_TRANSPORT_INTERFACES_ONLY",
                      source_inputs=before, complete_original_reader_inverse=inverse,
                      actual_dummy_environment_controls=environment_results,
                      complete_download_environment_inverse=environment_inverse,
                      complete_original_process_inverse=process_inverse, negative_controls=tests,
                      small_fixture=dict(entries=4, files=2, first_readback=first["status"],
                                         physical_restore=second),
                      official_artifacts_downloaded=False, official_nineteen_stage_join_executed=False,
                      native_executed=False, Torch_executed=False,
                      whole_original_native_and_reference_predicates_modified=False)
        C.save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], source_inputs=len(before),
                              negative_controls=len(tests), actual_environment_controls=len(environment_results)), sort_keys=True))
    except BaseException:
        C.save(output / "failure.json", dict(status="FAIL_SOURCE_PREFLIGHT_PRESERVED",
                                            traceback=traceback.format_exc(), input_before=before))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    execute(args.output.absolute())


if __name__ == "__main__":
    main()
