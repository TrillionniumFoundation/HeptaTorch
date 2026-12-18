"""Execute complete finite public32 native histories from original empty Owner processes."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "56fa893ae88835a6adbebb3d5be32a05245c5b7a96b31a8ceebb97ac31f48f13":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import os
import stat
import struct


def bind_build(root, base, contract, inputs):
    source = inputs.module(HERE / "source.py", "public32_runtime_source_admission",
                           contract["local_inputs"]["source.py"])
    cold = inputs.module(HERE / "cold.py", "public32_runtime_original_cold_checks",
                         contract["local_inputs"]["cold.py"])
    old, _ = source.originals(inputs, base, contract)
    proof, source_binding = source.bind(root / "admission", base, contract)
    cold_raw, cold_fact = read(root / "cold/result.json")
    report = decode(cold_raw)
    need(report["status"] == "PASS_EXACT_RETAINED3215_DOUBLE_COLD_BUILD_ONLY"
         and report["source"] == common.SOURCE and report["functions"] == 3215
         and report["units_per_cold"] == 60 and report["independently_produced_objects"] == 120
         and report["application_compiler_linker_children"] == 122
         and report["application_executed"] is False and report["Torch_executed"] is False
         and report["runtime_qualified"] is False and report["full_pytorch_rewrite_complete"] is False
         and report["all_fixed_inputs_unchanged"] is True,
         "entire actual original two-cold result before application execution")
    images, builds = {}, {}
    for side in ("a", "b"):
        output = root / "cold" / side / "native"
        built, snapshot = old.check_native(output, contract)
        cold.check_native_arguments(output, built, contract)
        partition = old.check_partition(root / "cold" / side / "source", contract, proof,
                                        root / "admission/composed/aggregate.hepta")
        need(snapshot == report["physical_build_files"][side]
             and partition == report["complete_partition_files"][side]
             and identity(read(output / "build.json")[0]) == report["original_build_reports"][side],
             "whole exact physically retained original source/object/ELF build")
        executable = output / "heptatorch"
        raw, fact = read(executable, report["native"])
        need(raw[:4] == b"\x7fELF" and fact["mode"] & 0o111, "actual complete executable ELF")
        images[side] = dict(path=executable, raw=raw, fact=fact)
        builds[side] = dict(report=identity(read(output / "build.json")[0]), physical=snapshot,
                            partition=partition)
    need(images["a"]["raw"] == images["b"]["raw"]
         and (images["a"]["fact"]["stat"]["st_dev"], images["a"]["fact"]["stat"]["st_ino"])
             != (images["b"]["fact"]["stat"]["st_dev"], images["b"]["fact"]["stat"]["st_ino"])
         and report["complete_fixed_inputs"] == inputs.finish(),
         "two complete distinct cold files and every fixed input unchanged")
    binding = dict(cold_report=identity(cold_raw), cold_file=cold_fact, source=source_binding,
                   original_builds=builds, native=report["native"])
    return source, images, binding


def retain_cas(writer, reader, raw):
    key = writer.put(raw)
    need(reader.get(key, len(raw)) == raw, "entire lossless Owner CAS write/read inverse")
    return dict(bytes=len(raw), sha256=key)


def fixed_cas(inputs, base, contract):
    path = "tests/rankn_views/owner_cas.py"
    return inputs.module(base / path, "public32_original_whole_owner_cas",
                         contract["base_inputs"][path])


def process_snapshot(session, executable, admitted, directory, mapped_images, expected_start=None):
    need(session.input is not None and session.poll() is None, "same live own child before stdin EOF")
    pid = session.pid
    proc = Path("/proc") / str(pid)
    command = (proc / "cmdline").read_bytes()
    environment = (proc / "environ").read_bytes()
    need(command == os.fsencode(str(executable)) + b"\0", "exact actual application argv")
    need(environment == b"PATH=\0", "actual native environment must contain only empty PATH")
    need(os.readlink(proc / "exe") == str(executable), "actual own child maps the selected fresh ELF")
    raw_stat = (proc / "stat").read_bytes()
    fields = raw_stat.rsplit(b")", 1)[1].split()
    start = int(fields[19])
    need(int(fields[1]) == os.getpid() and (expected_start is None or start == expected_start),
         "same actual parent and PID start-time incarnation")
    cwd = os.readlink(proc / "cwd")
    need(cwd == str(directory.parent.parent), "actual isolated native case working directory")
    with (proc / "exe").open("rb") as stream:
        before = common.state(os.fstat(stream.fileno()))
        image = stream.read()
        after = common.state(os.fstat(stream.fileno()))
    need(before == after == admitted["fact"]["stat"] and image == admitted["raw"]
         and read(executable) == (admitted["raw"], admitted["fact"]),
         "complete actual mapped ELF bytes and physical file match the admitted fresh build")
    maps = (proc / "maps").read_bytes()
    limits = (proc / "limits").read_bytes()
    need(any(line.split(maxsplit=5)[-1] == os.fsencode(str(executable))
             for line in maps.splitlines() if len(line.split(maxsplit=5)) == 6),
         "actual process maps name the entire selected executable")
    stack = [line.split() for line in limits.splitlines() if line.startswith(b"Max stack size")]
    need(len(stack) == 1 and stack[0][3] == b"8388608" and stack[0][-1] == b"bytes",
         "actual unchanged eight-MiB application stack limit")
    directory.mkdir(parents=True, exist_ok=False)
    for name, raw in (("cmdline.bin", command), ("environment.bin", environment),
                      ("stat.bin", raw_stat), ("maps.bin", maps), ("limits.bin", limits)):
        common.write_new(directory / name, raw)
    image_id = identity(image)
    copy = mapped_images / (image_id["sha256"] + ".elf")
    if copy.exists():
        need(read(copy)[0] == image, "every complete mapped image copy unchanged")
    else:
        common.write_new(copy, image)
    row = dict(pid=pid, start_ticks=start, parent_pid=int(fields[1]), cwd=cwd,
               argv=[str(executable)], environment={"PATH": ""}, stdin_open=True,
               actual_executable=str(executable), executable=image_id, executable_file=admitted["fact"],
               complete_mapped_image=str(copy), process_files={name: identity(raw) for name, raw in (
                   ("cmdline.bin", command), ("environment.bin", environment), ("stat.bin", raw_stat),
                   ("maps.bin", maps), ("limits.bin", limits))})
    save(directory / "process.json", row)
    return row


def observe(session, admitted, expected, phase, record, cas_writer, cas_reader, directory, mapped_images):
    value = session.owner()
    raw = value.pop("bytes")
    retained = retain_cas(cas_writer, cas_reader, raw)
    process = process_snapshot(session, admitted["path"], admitted, directory, mapped_images,
                               record.get("start_ticks"))
    record["start_ticks"] = process["start_ticks"]
    row = dict(phase=phase, owner=retained, expected_source_owner=identity(expected),
               pointer=value["pointer"], length=value["length"], live=value["live"],
               pid=session.pid, stdin_open=True, process=process,
               complete_proc_directory=str(directory), exact_expected_owner_bytes=(raw == expected),
               actual_native_memory_read=True, injected_source_owner_bytes=False)
    record["observations"].append(row)
    save(directory / "observation.json", row)
    need(raw == expected and value["length"] == len(raw)
         and (value["pointer"] == 0) == (len(raw) == 0),
         "entire actual native Owner equals the finite source fixture")
    return row


def preserve_prediction(directory, recipe, writer, reader):
    frames = []
    initial = retain_cas(writer, reader, recipe["initial"])
    for row in recipe["frames"]:
        attempts = []
        for attempt in row["source_attempts"]:
            attempts.append(dict(metadata=attempt["metadata"],
                clone=retain_cas(writer, reader, attempt["complete_clone"]),
                trial=retain_cas(writer, reader, attempt["complete_trial"]),
                complete_entry_response_hex=attempt["complete_entry_response"].hex(),
                entry_response=identity(attempt["complete_entry_response"]),
                actual_native_internal_trial_observed=False))
        frames.append(dict(label=row["label"], request=identity(row["request"]),
            response=identity(row["response"]), before=row["before"],
            committed=retain_cas(writer, reader, row["owner"]), complete_source_attempts=attempts))
    result = dict(schema="heptatorch.public32.complete-source-prediction-custody.v1",
        initial=initial, name=recipe["source_case"]["name"], frames=frames,
        source_entry_attempts=recipe["source_attempts"], source_owner_phases=recipe["source_owner_phases"],
        every_source_clone_and_trial_retained=True, actual_native_memory_reads=False,
        source_states_injected_into_native=False, source_attempts_sent_as_extra_requests=False)
    save(directory, result)
    return result


def capture_facts(directory, expected_stdin, expected_stdout):
    rows = {}
    for name, expected in (("stdin", expected_stdin), ("stdout", expected_stdout), ("stderr", b"")):
        raw, fact = read(directory / (name + ".complete.bin"))
        need(raw == expected, "whole actual native " + name + " capture")
        rows[name] = dict(identity=identity(raw), file=fact)
    need(read(directory / "requests.frames.bin")[0] == expected_stdin
         and read(directory / "responses.frames.bin")[0] == expected_stdout,
         "whole original request/response receipts equal complete actual pipe captures")
    return rows


def run_case(output, side, ordinal, recipe, initialized, admitted, transport, writer, reader, mapped_images):
    directory = output / "cases" / side / ("%02d" % ordinal)
    directory.mkdir(parents=True, exist_ok=False)
    record = dict(schema="heptatorch.public32.actual-native-case.v1", side=side, ordinal=ordinal,
        name=recipe["source_case"]["name"], status="IN_PROGRESS", executable=str(admitted["path"]),
        expected_native=identity(admitted["raw"]), source_entry_attempts=recipe["source_attempts"],
        source_internal_trials_observed=False, source_states_injected=False,
        extra_internal_trial_requests_sent=False, observations=[], wire_frames=[])
    save(directory / "result.json", record)
    session = None
    finished = False
    failure = None
    previous_cwd = Path.cwd()
    expected_stdin, expected_stdout = [], []
    requests = [dict(label="original-empty-public-initialization", request=initialized["request"],
                     response=initialized["response"], owner=initialized["initial"])] + recipe["frames"]
    current = b""
    try:
        os.chdir(directory)
        session = transport.OwnerSession.__new__(transport.OwnerSession)
        transport.OwnerSession.__init__(session, admitted["path"], directory=directory / "transport")
        os.chdir(previous_cwd)
        record.update(pid=session.pid, argv=[str(admitted["path"])], environment={"PATH": ""},
                      cwd=str(directory), initial_original_owner_empty=True)
        for number, wanted in enumerate(requests):
            before = observe(session, admitted, current, "before", record, writer, reader,
                             directory / "proc" / ("%03d-before" % number), mapped_images)
            if number == 0:
                need(before["pointer"] == before["length"] == 0, "original empty buffer before any public request")
            else:
                need(wanted["before"] == identity(current), "whole admitted source frame starts at actual committed state")
            response = session.exchange(wanted["request"])
            expected_stdin.append(transport.REQUEST_MAGIC + struct.pack("<Q", len(wanted["request"])) + wanted["request"])
            expected_stdout.append(transport.RESPONSE_MAGIC + struct.pack("<Q", len(wanted["response"])) + wanted["response"])
            wire = dict(ordinal=number, label=wanted["label"],
                source_client_frame=(None if number == 0 else number - 1),
                request=identity(wanted["request"]), response=identity(response),
                expected_source_response=identity(wanted["response"]),
                exact_response_bytes=(response == wanted["response"]), pid=session.pid,
                alive_after_complete_response=session.poll() is None, stdin_open=session.input is not None)
            record["wire_frames"].append(wire)
            save(directory / "result.json", record)
            after = observe(session, admitted, wanted["owner"], "after", record, writer, reader,
                            directory / "proc" / ("%03d-after" % number), mapped_images)
            need(response == wanted["response"], "complete actual public response differs from fixed finite source fixture")
            if struct.unpack_from("<Q", wanted["response"], 24)[0] != 0:
                need(before["pointer"] == after["pointer"] and before["length"] == after["length"]
                     and before["owner"] == after["owner"],
                     "original refused public frame retains the entire actual committed Owner")
            current = wanted["owner"]
            save(directory / "result.json", record)
        session.finish()
        finished = True
    except BaseException as error:
        failure = dict(type=type(error).__name__, message=str(error))
        record["execution_error"] = failure
    finally:
        os.chdir(previous_cwd)
        if session is not None and getattr(session, "pid", 0) > 0:
            try:
                if not finished:
                    record["failure_cleanup"] = session.abort_native_capture()
                session.close_native_capture()
            except BaseException as cleanup_error:
                record["capture_cleanup_error"] = dict(type=type(cleanup_error).__name__,
                                                        message=str(cleanup_error))
                if failure is None:
                    failure = record["capture_cleanup_error"]
            record.update(exit_code=getattr(session, "exit_code", None),
                          stdout_EOF=getattr(session, "native_stream_EOF", {}).get("stdout", False),
                          stderr_EOF=getattr(session, "native_stream_EOF", {}).get("stderr", False),
                          actual_transport_frames=getattr(session, "frames", 0),
                          original_finish_completed=finished)
        save(directory / "result.json", record)
    if failure is not None:
        record["status"] = "FAIL_COMPLETE_ACTUAL_NATIVE_CASE"
        save(directory / "result.json", record)
        raise ValueError("actual native case failed; complete partial evidence retained: " + str(directory))
    record["complete_pipe_captures"] = capture_facts(directory / "transport",
                                                     b"".join(expected_stdin), b"".join(expected_stdout))
    original = decode(read(directory / "transport/transport.json")[0])
    need(original["pid"] == session.pid and original["frames"] == len(requests)
         and original["exit_code"] == 0 and original["responses_before_stdin_eof"] is True
         and original["executable_sha256"] == admitted["fact"]["sha256"]
         and len(original["rows"]) == len(requests)
         and all(row["frame"] == index + 1 and row["pid"] == session.pid
                 and row["response_bytes"] == len(requests[index]["response"])
                 and row["stdin_open"] is True for index, row in enumerate(original["rows"]))
         and record["exit_code"] == 0 and record["stdout_EOF"] is True and record["stderr_EOF"] is True
         and len(record["observations"]) == 2 * len(requests),
         "whole original successful transport receipt, every response before EOF and both complete EOF streams")
    record.update(status="PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_CASE",
                  complete_original_transport=original, public_client_frames=len(recipe["frames"]),
                  wire_frame_count=len(requests), actual_owner_observations=len(record["observations"]),
                  all_capture_files_closed=True, native_executed=True, Torch_executed=False,
                  runtime_qualified=False, current3390_integrated=False, full_pytorch_rewrite_complete=False)
    save(directory / "result.json", record)
    return record


def execute(root, base, contract):
    output = root / "runtime"
    output.mkdir(parents=True, exist_ok=False)
    inputs = common.bind_inputs(base, contract)
    report = dict(schema="heptatorch.public32.actual-native-population.v1",
                  status="IN_PROGRESS", source=common.SOURCE, cases=[], runtime_process_pid=os.getpid(),
                  native_executed=False, Torch_executed=False, runtime_qualified=False,
                  current3390_integrated=False, full_pytorch_rewrite_complete=False,
                  source_internal_trials_observed=False, source_states_injected=False)
    save(output / "result.json", report)
    writer = prediction_writer = None
    try:
        source, images, binding = bind_build(root, base, contract, inputs)
        initialized, recipes = source.fixture_bundle(inputs, contract)
        transport = inputs.module(HERE / "transport.py", "public32_original_recorded_owner_transport",
                                  contract["local_inputs"]["transport.py"])
        cas = fixed_cas(inputs, base, contract)
        writer, reader = cas.Writer(output / "actual-owner-cas"), cas.Reader(output / "actual-owner-cas")
        prediction_writer = cas.Writer(output / "source-prediction-cas")
        prediction_reader = cas.Reader(output / "source-prediction-cas")
        predictions = output / "source-predictions"
        predictions.mkdir()
        report["complete_source_prediction_reports"] = []
        for ordinal, recipe in enumerate(recipes):
            path = predictions / ("%02d.json" % ordinal)
            preserve_prediction(path, recipe, prediction_writer, prediction_reader)
            report["complete_source_prediction_reports"].append(dict(path=str(path), **identity(read(path)[0])))
        mapped_images = output / "mapped-images"
        mapped_images.mkdir()
        for side in ("a", "b"):
            for ordinal, recipe in enumerate(recipes):
                record = run_case(output, side, ordinal, recipe, initialized, images[side], transport,
                                  writer, reader, mapped_images)
                report["cases"].append(dict(path=str(output / "cases" / side / ("%02d" % ordinal) / "result.json"),
                                           **identity(read(output / "cases" / side / ("%02d" % ordinal) / "result.json")[0]),
                                           side=side, ordinal=ordinal, pid=record["pid"],
                                           start_ticks=record["start_ticks"], name=record["name"],
                                           wire_frames=record["wire_frame_count"],
                                           actual_owner_observations=record["actual_owner_observations"]))
                report["native_executed"] = True
                save(output / "result.json", report)
        _, after_images, after_binding = bind_build(root, base, contract, inputs)
        need(after_binding == binding and all(after_images[side]["raw"] == images[side]["raw"]
             and after_images[side]["fact"] == images[side]["fact"] for side in ("a", "b")),
             "all entire actual source, cold tool/object/ELF and physical inputs unchanged after execution")
        cases = report["cases"]
        need(len(cases) == 12 and len({(row["pid"], row["start_ticks"]) for row in cases}) == 12
             and sum(row["wire_frames"] for row in cases) == 1054
             and sum(row["actual_owner_observations"] for row in cases) == writer.observations == 2108,
             "all12 independent original Owner processes,1054 wire frames and2108 complete actual memory reads")
        report.update(status="PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_PURE_REPLAY_PENDING",
                      complete_actual_build_binding=binding, native=identity(images["a"]["raw"]),
                      actual_processes=12, source_cases_per_cold=6, actual_wire_frames=1054,
                      actual_public_client_frames=1042, actual_empty_initialization_frames=12,
                      actual_owner_observations=2108, source_entry_attempts_per_population=527,
                      source_owner_phases_per_population=521, actual_native_internal_trials_observed=False,
                      all_fixed_inputs_unchanged=True, complete_fixed_inputs=inputs.finish(),
                      qualification="HOLD")
        return report
    except BaseException as error:
        partial_cases = []
        for path in sorted((output / "cases").glob("*/*/result.json")):
            partial_raw = read(path)[0]
            partial = decode(partial_raw)
            partial_cases.append(dict(path=str(path), **identity(partial_raw),
                                      pid=partial.get("pid"), status=partial["status"]))
        report.update(status="FAIL_ACTUAL_RETAINED3215_NATIVE_POPULATION",
                      complete_attempted_case_reports=partial_cases,
                      native_executed=any(type(row["pid"]) is int and row["pid"] > 0 for row in partial_cases),
                      execution_error=dict(type=type(error).__name__, message=str(error)))
        raise
    finally:
        if writer is not None:
            report["complete_actual_owner_cas"] = writer.report()
        if prediction_writer is not None:
            value = prediction_writer.report()
            report["complete_source_prediction_cas"] = dict(original_storage_report=value,
                actual_native_memory_reads=False, source_predicted_puts=value["actual_observations"])
        save(output / "result.json", report)


def main():
    common.environment()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    base, root = args.base.absolute(), args.root.absolute()
    need(base.resolve(strict=True) == base and root.resolve(strict=True) == root,
         "canonical existing fixed baseline and actual evidence root")
    contract = decode(read(HERE / "contract.json")[0])
    result = execute(root, base, contract)
    print(common.canonical({key: result[key] for key in
                           ("status", "source", "actual_processes", "actual_wire_frames",
                            "actual_owner_observations", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
