"""Replay every complete native pipe stream, Owner and mapped image without executing the application again."""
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
import gzip
import os
import stat
import struct


def tree(root):
    result = {}
    for path in sorted(root.rglob("*")):
        info = path.lstat()
        need(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode),
             "only complete ordinary evidence files and directories")
        need(path.resolve(strict=True) == path, "canonical evidence path without links")
        if stat.S_ISREG(info.st_mode):
            result[str(path)] = read(path)[1]
    return result


def complete_frames(raw, magic):
    at, result = 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "complete sixteen-byte actual wire header")
        actual_magic, size = struct.unpack_from("<8sQ", raw, at)
        need(actual_magic == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "exact actual wire magic and complete bounded payload")
        at += 16
        result.append(raw[at:at + size])
        at += size
    need(at == len(raw), "entire wire capture consumed to EOF")
    return result


def cas_custody(root, reader, report, puts, logical):
    need({path.name for path in root.iterdir()} == {"blocks", "owners"},
         "exact original CAS directory population")
    owners = {path.name[:-5]: path for path in (root / "owners").iterdir()
              if path.name.endswith(".json")}
    blocks = {path.name[:-3]: path for path in (root / "blocks").iterdir()
              if path.name.endswith(".gz")}
    need(len(list((root / "owners").iterdir())) == len(owners)
         and len(list((root / "blocks").iterdir())) == len(blocks)
         and set(owners) == reader.used_owners and set(blocks) == reader.used_blocks,
         "every retained Owner and block is used by the complete expected histories")
    paths, compressed = set(), 0
    for key, path in owners.items():
        raw = read(path)[0]
        row = decode(raw)
        need(set(row) == {"schema", "bytes", "sha256", "block_bytes", "blocks"}
             and row["sha256"] == key and row["schema"] == "heptatorch.whole-owner-cas.v1"
             and row["block_bytes"] == 65536
             and raw == (common.canonical(row) + "\n").encode(),
             "complete original canonical Owner block manifest")
        need(identity(reader.get(key, row["bytes"])) == {"bytes": row["bytes"], "sha256": key},
             "complete Owner body follows its exact block manifest")
        paths.add(str(path))
    for key, path in blocks.items():
        raw = read(path)[0]
        expanded = gzip.decompress(raw)
        need(0 < len(expanded) <= 65536 and identity(expanded)["sha256"] == key
             and gzip.compress(expanded, compresslevel=6, mtime=0) == raw,
             "entire original deterministic gzip block, without extra members or suffixes")
        compressed += len(raw)
        paths.add(str(path))
    need(report == dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=65536,
                        unique_blocks=len(blocks), unique_owners=len(owners),
                        actual_observations=puts, cumulative_raw_bytes=logical,
                        stored_compressed_block_bytes=compressed, full_raw_owner_bytes_retained=True),
         "every exact original complete CAS counter")
    return paths


def process_evidence(directory, observation, case, admitted, controller_pid, expected_cwd, mapped_copy):
    process = observation["process"]
    need(observation["complete_proc_directory"] == str(directory)
         and decode(read(directory / "observation.json")[0]) == observation
         and decode(read(directory / "process.json")[0]) == process,
         "entire independently retained process/Owner observation documents")
    expected_names = {"cmdline.bin", "environment.bin", "stat.bin", "maps.bin", "limits.bin"}
    need(set(process["process_files"]) == expected_names
         and set(path.name for path in directory.iterdir()) == expected_names | {"process.json", "observation.json"},
         "all complete actual own-child process observations")
    files = {name: read(directory / name)[0] for name in expected_names}
    need({name: identity(raw) for name, raw in files.items()} == process["process_files"]
         and files["cmdline.bin"] == os.fsencode(str(admitted["path"])) + b"\0"
         and files["environment.bin"] == b"PATH=\0",
         "actual command and exactly the empty PATH environment")
    fields = files["stat.bin"].rsplit(b")", 1)[1].split()
    need(files["stat.bin"].startswith(str(case["pid"]).encode() + b" (")
         and int(fields[1]) == controller_pid and int(fields[19]) == case["start_ticks"]
         and process["pid"] == case["pid"] and process["parent_pid"] == controller_pid
         and process["start_ticks"] == case["start_ticks"] and process["stdin_open"] is True
         and process["cwd"] == str(expected_cwd) and process["argv"] == [str(admitted["path"])]
         and process["environment"] == {"PATH": ""} and process["actual_executable"] == str(admitted["path"])
         and process["executable"] == identity(admitted["raw"])
         and process["executable_file"] == admitted["fact"]
         and process["complete_mapped_image"] == str(mapped_copy)
         and read(mapped_copy)[0] == admitted["raw"],
         "same exact actual PID incarnation, selected mapped ELF and complete image")
    need(any(line.split(maxsplit=5)[-1] == os.fsencode(str(admitted["path"]))
             for line in files["maps.bin"].splitlines() if len(line.split(maxsplit=5)) == 6),
         "complete actual maps bind the native image path")
    rows = [line.split() for line in files["limits.bin"].splitlines() if line.startswith(b"Max stack size")]
    need(len(rows) == 1 and rows[0][3] == b"8388608" and rows[0][-1] == b"bytes",
         "complete actual original eight-MiB native stack limit")
    return {str(directory / name) for name in expected_names | {"process.json", "observation.json"}}


def source_prediction(path, recipe, reader):
    value = decode(read(path)[0])
    need(value["schema"] == "heptatorch.public32.complete-source-prediction-custody.v1"
         and value["name"] == recipe["source_case"]["name"] and value["initial"] == common.INITIAL
         and reader.get(value["initial"]["sha256"], value["initial"]["bytes"]) == recipe["initial"]
         and value["source_entry_attempts"] == recipe["source_attempts"]
         and value["source_owner_phases"] == recipe["source_owner_phases"]
         and value["every_source_clone_and_trial_retained"] is True
         and value["actual_native_memory_reads"] is False
         and value["source_states_injected_into_native"] is False
         and value["source_attempts_sent_as_extra_requests"] is False
         and len(value["frames"]) == len(recipe["frames"]),
         "complete source-only prediction custody")
    puts, logical = 1, len(recipe["initial"])
    for actual, wanted in zip(value["frames"], recipe["frames"]):
        need(actual["label"] == wanted["label"]
             and actual["request"] == identity(wanted["request"])
             and actual["response"] == identity(wanted["response"]) and actual["before"] == wanted["before"]
             and actual["committed"] == identity(wanted["owner"])
             and reader.get(actual["committed"]["sha256"], actual["committed"]["bytes"]) == wanted["owner"]
             and len(actual["complete_source_attempts"]) == len(wanted["source_attempts"]),
             "complete fixed source client frame and committed prediction")
        puts += 1
        logical += len(wanted["owner"])
        for current, predicted in zip(actual["complete_source_attempts"], wanted["source_attempts"]):
            need(current["metadata"] == predicted["metadata"]
                 and current["actual_native_internal_trial_observed"] is False
                 and current["complete_entry_response_hex"] == predicted["complete_entry_response"].hex()
                 and current["entry_response"] == identity(predicted["complete_entry_response"]),
                 "original internal source attempt remains separately labelled")
            for name, field in (("clone", "complete_clone"), ("trial", "complete_trial")):
                need(current[name] == identity(predicted[field])
                     and reader.get(current[name]["sha256"], current[name]["bytes"]) == predicted[field],
                     "every entire source clone and discarded/committed trial")
                puts += 1
                logical += len(predicted[field])
    return puts, logical


def actual_case(directory, expected_row, recipe, initialized, admitted, controller_pid, reader, mapped_copy):
    raw = read(directory / "result.json")[0]
    case = decode(raw)
    need(expected_row["path"] == str(directory / "result.json")
         and {key: expected_row[key] for key in ("bytes", "sha256")} == identity(raw)
         and case["schema"] == "heptatorch.public32.actual-native-case.v1"
         and case["status"] == "PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_CASE"
         and case["side"] == expected_row["side"] and case["ordinal"] == expected_row["ordinal"]
         and case["name"] == expected_row["name"] == recipe["source_case"]["name"]
         and case["pid"] == expected_row["pid"] and case["start_ticks"] == expected_row["start_ticks"]
         and case["executable"] == str(admitted["path"]) and case["expected_native"] == identity(admitted["raw"])
         and case["argv"] == [str(admitted["path"])] and case["environment"] == {"PATH": ""}
         and case["cwd"] == str(directory) and case["initial_original_owner_empty"] is True
         and case["source_entry_attempts"] == recipe["source_attempts"]
         and case["source_internal_trials_observed"] is False and case["source_states_injected"] is False
         and case["extra_internal_trial_requests_sent"] is False
         and case["native_executed"] is True and case["Torch_executed"] is False
         and case["runtime_qualified"] is False and case["current3390_integrated"] is False
         and case["full_pytorch_rewrite_complete"] is False,
         "complete exact finite native case and deliberately bounded claims")
    need(not any(key in case for key in ("execution_error", "failure_cleanup", "capture_cleanup_error"))
         and case["exit_code"] == 0 and case["stdout_EOF"] is True and case["stderr_EOF"] is True
         and case["original_finish_completed"] is True and case["all_capture_files_closed"] is True,
         "original zero exit, both complete EOF streams and successful closed capture")
    wanted = [dict(label="original-empty-public-initialization", request=initialized["request"],
                   response=initialized["response"], owner=initialized["initial"])] + recipe["frames"]
    count = len(wanted)
    need(case["wire_frame_count"] == case["actual_transport_frames"] == expected_row["wire_frames"] == count
         and case["public_client_frames"] == len(recipe["frames"])
         and len(case["wire_frames"]) == count
         and len(case["observations"]) == case["actual_owner_observations"] ==
             expected_row["actual_owner_observations"] == 2 * count,
         "entire actual case population includes exactly one public empty initialization")
    captured = {}
    paths = {str(directory / "result.json")}
    for name in ("stdin", "stdout", "stderr"):
        path = directory / "transport" / (name + ".complete.bin")
        stream, fact = read(path)
        need(case["complete_pipe_captures"][name] == dict(identity=identity(stream), file=fact),
             "entire closed actual native pipe file and physical identity")
        captured[name] = stream
        paths.add(str(path))
    need(set(case["complete_pipe_captures"]) == {"stdin", "stdout", "stderr"} and captured["stderr"] == b"",
         "complete original native stderr is empty")
    inputs = complete_frames(captured["stdin"], b"HTOWNR01")
    outputs = complete_frames(captured["stdout"], b"HTOWNS01")
    need(inputs == [row["request"] for row in wanted] and outputs == [row["response"] for row in wanted],
         "every actual native wire byte and complete EOF exactly equal the fixed client history")
    for name, stream in (("requests.frames.bin", captured["stdin"]), ("responses.frames.bin", captured["stdout"])):
        path = directory / "transport" / name
        need(read(path)[0] == stream, "entire original wire receipt equals independently captured pipe bytes")
        paths.add(str(path))
    transport_path = directory / "transport/transport.json"
    original = decode(read(transport_path)[0])
    paths.add(str(transport_path))
    need(original == case["complete_original_transport"]
         and original["pid"] == case["pid"] and original["frames"] == count
         and original["executable_sha256"] == admitted["fact"]["sha256"]
         and original["exit_code"] == 0 and original["responses_before_stdin_eof"] is True
         and len(original["rows"]) == count,
         "complete original transport document")
    need({str(path) for path in (directory / "transport").iterdir()} ==
         {str(directory / "transport" / name) for name in (
             "stdin.complete.bin", "stdout.complete.bin", "stderr.complete.bin",
             "requests.frames.bin", "responses.frames.bin", "transport.json")},
         "exact complete successful transport file population")
    current = b""
    prior = None
    logical = 0
    for number, expected in enumerate(wanted):
        wire = case["wire_frames"][number]
        need(wire == dict(ordinal=number, label=expected["label"],
            source_client_frame=(None if number == 0 else number - 1),
            request=identity(inputs[number]), response=identity(outputs[number]),
            expected_source_response=identity(expected["response"]), exact_response_bytes=True,
            pid=case["pid"], alive_after_complete_response=True, stdin_open=True),
            "complete exact ordered native response while input remained open")
        need(original["rows"][number] == dict(frame=number + 1, pid=case["pid"],
             response_bytes=len(outputs[number]), stdin_open=True),
             "every original response receipt has the same native process and complete extent")
        pair = case["observations"][2 * number:2 * number + 2]
        for phase, observed, whole in (("before", pair[0], current), ("after", pair[1], expected["owner"])):
            need(observed["phase"] == phase and observed["owner"] == identity(whole)
                 and observed["expected_source_owner"] == identity(whole)
                 and observed["length"] == len(whole) and observed["live"] == 1
                 and observed["pid"] == case["pid"] and observed["stdin_open"] is True
                 and observed["exact_expected_owner_bytes"] is True
                 and observed["actual_native_memory_read"] is True
                 and observed["injected_source_owner_bytes"] is False
                 and type(observed["pointer"]) is int
                 and (observed["pointer"] == 0 if not whole else observed["pointer"] > 0)
                 and reader.get(observed["owner"]["sha256"], observed["owner"]["bytes"]) == whole,
                 "every whole actual native Owner byte independently replayed")
            proc_directory = directory / "proc" / ("%03d-%s" % (number, phase))
            paths.update(process_evidence(proc_directory, observed, case, admitted,
                                          controller_pid, directory, mapped_copy))
            logical += len(whole)
        if number == 0:
            need(pair[0]["pointer"] == pair[0]["length"] == 0, "actual original owner was empty before public initialization")
        else:
            need(expected["before"] == identity(current)
                 and pair[0]["pointer"] == prior["pointer"] and pair[0]["length"] == prior["length"],
                 "same entire committed native Owner persists between public requests")
        if struct.unpack_from("<Q", expected["response"], 24)[0] != 0:
            need(pair[0]["pointer"] == pair[1]["pointer"] and pair[0]["length"] == pair[1]["length"]
                 and pair[0]["owner"] == pair[1]["owner"], "native refusal keeps original committed Owner")
        prior, current = pair[1], expected["owner"]
    return dict(pid=case["pid"], start_ticks=case["start_ticks"], source_case=case["name"],
                actual_wire_frames=count, actual_owner_reads=2 * count, complete_owner_bytes=logical,
                complete_native_stdin=identity(captured["stdin"]), complete_native_stdout=identity(captured["stdout"]),
                complete_native_stderr=identity(captured["stderr"])), paths


def execute(root, base, contract):
    output = root / "replay"
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.public32.complete-actual-native-pure-replay.v1",
                  status="IN_PROGRESS", native_application_executed_by_replay=False,
                  Torch_executed=False, runtime_qualified=False,
                  current3390_integrated=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
    save(output / "result.json", result)
    try:
        inputs = common.bind_inputs(base, contract)
        runtime = inputs.module(HERE / "runtime.py", "public32_full_native_binding_for_replay",
                                contract["local_inputs"]["runtime.py"])
        source, images, binding = runtime.bind_build(root, base, contract, inputs)
        initialized, recipes = source.fixture_bundle(inputs, contract)
        old, _ = source.originals(inputs, base, contract)
        cas = runtime.fixed_cas(inputs, base, contract)
        runtime_root = root / "runtime"
        original_files = tree(runtime_root)
        actual = decode(read(runtime_root / "result.json")[0])
        need(actual["status"] == "PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_PURE_REPLAY_PENDING"
             and actual["source"] == common.SOURCE and actual["complete_actual_build_binding"] == binding
             and actual["native"] == identity(images["a"]["raw"]) and actual["native_executed"] is True
             and actual["Torch_executed"] is False and actual["runtime_qualified"] is False
             and actual["current3390_integrated"] is False and actual["full_pytorch_rewrite_complete"] is False
             and actual["source_internal_trials_observed"] is False and actual["source_states_injected"] is False
             and actual["actual_native_internal_trials_observed"] is False
             and actual["all_fixed_inputs_unchanged"] is True and actual["complete_fixed_inputs"] == inputs.finish()
             and actual["qualification"] == "HOLD", "complete successful actual native population receipt")
        process_directory = root / "processes/runtime"
        controller = decode(read(process_directory / "runner.json")[0])
        old.check_receipt(controller, process_directory)
        need(controller["pid"] == actual["runtime_process_pid"]
             and controller["argv"] == [sys.executable, "-I", "-S", "-B", str(HERE / "runtime.py"),
                 "--base", str(base), "--root", str(root)]
             and controller["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800,
             "complete original controller receipt for the exact actual native population")
        expected_paths = {str(runtime_root / "result.json")}
        predicted_reader = cas.Reader(runtime_root / "source-prediction-cas")
        prediction_puts = prediction_bytes = 0
        need(len(actual["complete_source_prediction_reports"]) == len(recipes) == 6,
             "every exact finite source prediction receipt")
        for ordinal, recipe in enumerate(recipes):
            path = runtime_root / "source-predictions" / ("%02d.json" % ordinal)
            row = actual["complete_source_prediction_reports"][ordinal]
            need(row == dict(path=str(path), **identity(read(path)[0])),
                 "complete source prediction document bound to runtime receipt")
            puts, logical = source_prediction(path, recipe, predicted_reader)
            prediction_puts += puts
            prediction_bytes += logical
            expected_paths.add(str(path))
        need(prediction_puts == 1581
             and actual["complete_source_prediction_cas"]["actual_native_memory_reads"] is False
             and actual["complete_source_prediction_cas"]["source_predicted_puts"] == prediction_puts,
             "all527 internal source trials remain predicted evidence")
        expected_paths.update(cas_custody(runtime_root / "source-prediction-cas", predicted_reader,
            actual["complete_source_prediction_cas"]["original_storage_report"], prediction_puts, prediction_bytes))
        actual_reader = cas.Reader(runtime_root / "actual-owner-cas")
        cases = actual["cases"]
        need([(row["side"], row["ordinal"]) for row in cases] ==
             [(side, ordinal) for side in ("a", "b") for ordinal in range(6)]
             and len({(row["pid"], row["start_ticks"]) for row in cases}) == 12,
             "exact ordered12 fresh original Owner process incarnations")
        mapped_copy = runtime_root / "mapped-images" / (identity(images["a"]["raw"])["sha256"] + ".elf")
        need({str(path) for path in (runtime_root / "mapped-images").iterdir()} == {str(mapped_copy)}
             and read(mapped_copy)[0] == images["a"]["raw"], "the entire sole deterministic actual mapped ELF copy")
        expected_paths.add(str(mapped_copy))
        checks = []
        for row in cases:
            directory = runtime_root / "cases" / row["side"] / ("%02d" % row["ordinal"])
            checked, paths = actual_case(directory, row, recipes[row["ordinal"]], initialized,
                images[row["side"]], actual["runtime_process_pid"], actual_reader, mapped_copy)
            expected_paths.update(paths)
            checks.append(checked)
        actual_reads = sum(row["actual_owner_reads"] for row in checks)
        actual_bytes = sum(row["complete_owner_bytes"] for row in checks)
        expected_paths.update(cas_custody(runtime_root / "actual-owner-cas", actual_reader,
            actual["complete_actual_owner_cas"], actual_reads, actual_bytes))
        need(actual["actual_processes"] == len(checks) == 12 and actual["source_cases_per_cold"] == 6
             and actual["actual_wire_frames"] == sum(row["actual_wire_frames"] for row in checks) == 1054
             and actual["actual_public_client_frames"] == 1042 and actual["actual_empty_initialization_frames"] == 12
             and actual["actual_owner_observations"] == actual_reads == 2108
             and actual["source_entry_attempts_per_population"] == 527
             and actual["source_owner_phases_per_population"] == 521,
             "every complete actual and source-only population independently counted")
        need(set(original_files) == expected_paths and tree(runtime_root) == original_files,
             "all actual runtime evidence files consumed completely and unchanged through pure replay")
        _, after_images, after_binding = runtime.bind_build(root, base, contract, inputs)
        need(after_binding == binding and all(after_images[side] == images[side] for side in ("a", "b")),
             "all original actual source/cold/native bytes remain unchanged after replay")
        result.update(status="PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_AND_PURE_REPLAY",
                      source=common.SOURCE, native=actual["native"],
                      complete_actual_controller_receipt=controller,
                      complete_actual_build_binding=binding, complete_cases=checks,
                      actual_processes=12, actual_wire_frames=1054, actual_owner_observations=2108,
                      complete_actual_owner_bytes=actual_bytes, source_predicted_puts=prediction_puts,
                      complete_source_prediction_bytes=prediction_bytes,
                      complete_runtime_files=original_files, complete_fixed_inputs=inputs.finish(),
                      all_inputs_unchanged=True, all_wire_bytes_consumed=True,
                      all_actual_owner_bytes_replayed=True, actual_native_internal_trials_observed=False,
                      source_state_injected=False, extra_internal_trial_requests_sent=False)
        return result
    except BaseException as error:
        result.update(status="FAIL_COMPLETE_ACTUAL_NATIVE_PURE_REPLAY",
                      execution_error=dict(type=type(error).__name__, message=str(error)))
        raise
    finally:
        save(output / "result.json", result)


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
    print(common.canonical({key: result[key] for key in ("status", "source", "actual_processes",
        "actual_wire_frames", "actual_owner_observations", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
