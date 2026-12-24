"""Pure complete readback of the fixed I64 heaviside native worker evidence.

This module never starts a process, reads /proc, imports Torch, or evaluates HIA.
It calls the original Python comparison/observer functions on retained frame and
Owner bytes. The original common caller remains responsible for both cold builds.
"""
import copy
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types
import zlib

CORE_INPUT = {"path":"continuation/i64_heaviside_v1/native-input.json","blob_sha":"ea7b5c92d533ebc8cd9b6676d346fc87d15bf0c8","bytes":36347,"sha256":"562f52eef46808092949828c2040b227212787d2221558fdf3affd7ab51c59fd"}
SELF_PATH = "continuation/i64_heaviside_v1/read_native.py"
MAX_OWNER = 64 << 20
MAX_GZIP = 65 << 20
MAX_STREAM = 64 << 20
MAX_JSON = 64 << 20
FRAME_LIMIT = 1 << 20
ROW_LIMIT = 20000


def complete_frames(A, raw, magic):
    A.need(type(raw) is bytes and type(magic) is bytes and len(magic) == 8,
           "complete retained frame input")
    rows, at = [], 0
    while at < len(raw):
        A.need(len(rows) < ROW_LIMIT and len(raw) - at >= 16, "complete bounded frame header")
        head, length = struct.unpack_from("<8sQ", raw, at)
        A.need(head == magic and 32 <= length <= FRAME_LIMIT
               and length <= len(raw) - at - 16, "exact complete original frame extent")
        rows.append(raw[at + 16:at + 16 + length])
        at += 16 + length
    A.need(at == len(raw), "whole frame stream consumed")
    return rows


def complete_owner(A, compressed, length, digest):
    A.need(type(compressed) is bytes and len(compressed) <= MAX_GZIP
           and type(length) is int and 0 <= length <= MAX_OWNER
           and type(digest) is str and re.fullmatch("[0-9a-f]{64}", digest) is not None,
           "typed complete bounded Owner archive")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(compressed, length + 1)
    A.need(len(raw) == length and decoder.eof and not decoder.unconsumed_tail
           and not decoder.unused_data and A.identity(raw)["sha256"] == digest,
           "one complete gzip member, no prefix/trailing/concatenated bytes")
    return raw


def inventory(A, output):
    files, directories = {}, {}
    def walk(path):
        A.no_links(path)
        before = path.lstat()
        A.need(stat.S_ISDIR(before.st_mode), "real output directory")
        name = "." if path == output else path.relative_to(output).as_posix()
        directories[name] = A.fields(before)
        for child in sorted(path.iterdir(), key=lambda p: p.name):
            current = child.lstat()
            if stat.S_ISDIR(current.st_mode):
                walk(child)
            else:
                A.need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1,
                       "only singly linked original output files")
                files[child.relative_to(output).as_posix()] = A.fields(current)
        A.need(A.same(A.fields(before), A.fields(path.lstat())), "output directory changed during scan")
    walk(output)
    return dict(files=files, directories=directories)


def read_complete_native(A, custody, I, repository, binary, expected_binary_pin,
                         reference_path, reference_pin, output):
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site
           and sys.dont_write_bytecode, "readback uses -I -S -B")
    repository, binary = Path(repository).absolute(), Path(binary).absolute()
    reference_path, output = Path(reference_path).absolute(), Path(output).absolute()
    for path in (repository, binary, reference_path, output):
        A.no_links(path)
    A.need(output.is_dir() and output.resolve(strict=True) == output,
           "complete stopped native evidence directory")
    for other in (repository, binary.parent, reference_path.parent):
        A.need(output != other and output not in other.parents and other not in output.parents,
               "same original separate native output")
    selected = set()
    def read(path, expected=None, cap=MAX_JSON):
        path = Path(path).absolute()
        raw = custody.read(path, expected, cap)
        selected.add(str(path))
        return raw
    def fact(path):
        return copy.deepcopy(custody.files[str(Path(path).absolute())])
    core_raw = read(repository / CORE_INPUT["path"], CORE_INPUT, 1 << 20)
    A.need(A.same(A.decode(core_raw), I), "complete frozen original core input")
    A.need(Path(__file__).absolute() == repository / SELF_PATH, "exact readonly reader path")
    read(Path(__file__).absolute(), cap=1 << 20)
    required_original_inputs = set()
    for pin in I["fixed_dependencies"]:
        read(repository / pin["path"], pin, 1 << 20)
        required_original_inputs.add(str(repository / pin["path"]))
    read(binary, expected_binary_pin, 16 << 20)
    required_original_inputs.add(str(binary))
    required_original_inputs.add(str(reference_path))
    worker_pin = I["programs"]["native_worker"]
    W = A.load_module(read(repository / worker_pin["path"], worker_pin, 1 << 20),
                      repository / worker_pin["path"], "frozen_divrem_native_readback_worker")
    reference, rows, cases, reference_raw = W.bind_reference(
        A, custody, I, repository, reference_path, reference_pin)
    selected.add(str(reference_path))
    selected.add(str(repository / I["programs"]["cases"]["path"]))
    modules = {}
    for name in ("support", "wire", "observer"):
        pin = I["native_support"][name]
        modules[name] = A.load_module(read(repository / pin["path"], pin, 1 << 20),
            repository / pin["path"], "frozen_divrem_readback_" + name)
    S, wire, observer = modules["support"], modules["wire"], modules["observer"]
    before_inventory = inventory(A, output)
    allowed_files = {"bound-inputs.json", "report.json"}
    allowed_dirs = {"."}
    bound_raw = read(output / "bound-inputs.json")
    bound = A.decode(bound_raw)
    wanted_bound = dict(binary=expected_binary_pin, reference=reference_pin,
        cases=I["programs"]["cases"], native_support=I["native_support"],
        input_authority=I["authority"], HIA_source_and_two_cold_bound_by_common_caller=True)
    A.need(A.same(bound, wanted_bound) and bound_raw == A.encode(wanted_bound),
           "complete original caller-bound native input record")
    report_raw = read(output / "report.json")
    report = A.decode(report_raw)

    A.need(type(report) is dict and type(report.get("complete_input_custody")) is dict
           and report_raw == A.encode(report), "whole canonical original successful native report")
    original_custody = report["complete_input_custody"]
    for path in sorted(required_original_inputs):
        A.need(path in original_custody and A.same(original_custody[path], fact(path)),
               "each original native-required source/binary/reference physical fact")
    # The caller's additional custody is retained in the complete original report.
    # This reader independently verifies the worker's complete fixed inputs + binary + reference;
    # the common caller remains responsible for its wider source/build input closure.
    results, runs, batches = [], [], []
    for batch_index, start in enumerate(range(0, len(rows), 10)):
        directory = output / ("batch-%02d" % batch_index)
        prefix = directory.relative_to(output).as_posix()
        allowed_dirs.update((prefix, prefix + "/owners", prefix + "/transport"))
        for name in ("observations.json", "transport/transport.json",
                     "transport/requests.frames.bin", "transport/responses.frames.bin"):
            allowed_files.add(prefix + "/" + name)
        requests_path = directory / "transport/requests.frames.bin"
        responses_path = directory / "transport/responses.frames.bin"
        request_raw = read(requests_path, cap=MAX_STREAM)
        response_raw = read(responses_path, cap=MAX_STREAM)
        requests = complete_frames(A, request_raw, b"HTOWNR01")
        responses = complete_frames(A, response_raw, b"HTOWNS01")
        A.need(0 < len(requests) == len(responses) <= ROW_LIMIT,
               "all complete original request/response frames")
        transport_path = directory / "transport/transport.json"
        transport_raw = read(transport_path)
        transport = A.decode(transport_raw)
        A.need(type(transport) is dict and type(transport.get("pid")) is int
               and transport["pid"] > 1, "original recorded native PID, never current consumer PID")
        pid = transport["pid"]
        wanted_transport = dict(pid=pid, frames=len(responses),
            executable_sha256=expected_binary_pin["sha256"],
            rows=[dict(frame=index + 1, pid=pid, response_bytes=len(body), stdin_open=True)
                  for index, body in enumerate(responses)],
            exit_code=0, responses_before_stdin_eof=True)
        A.need(A.same(transport, wanted_transport)
               and transport_raw == (json.dumps(wanted_transport, indent=2) + "\n").encode(),
               "complete original success-only transport writer, all frames and normal exit")
        observations_path = directory / "observations.json"
        observations_raw = read(observations_path)
        observations = A.decode(observations_raw)
        A.need(type(observations) is dict
               and set(observations) == {"frames", "owners", "structural", "rollback_bytes", "readonly_bytes"}
               and type(observations["owners"]) is list
               and 0 < len(observations["owners"]) <= ROW_LIMIT,
               "complete original bounded observation schema")
        owner_facts, owner_cache, consumed_owners = {}, {}, []
        checkpoints = {}
        checkpoint_total = 0
        case_values = []
        for index in range(start, min(start + 10, len(rows))):
            name = "case-%02d.json" % index
            allowed_files.add(name)
            case_raw = read(output / name)
            value = A.decode(case_raw)
            A.need(type(value) is dict and case_raw == A.encode(value)
                   and value.get("id") == rows[index]["input"]["id"],
                   "whole canonical original case and exact ordered identity")
            case_values.append((name, case_raw, value))
            label = value["id"]
            local = [(label + "-whole-inputs-before", value["before_owner"]),
                     (label + "-whole-inputs-after", value["after_owner"]),
                     (label + "-released", value["released_owner"])]
            A.need(type(value["actions"]) is list
                   and len(value["actions"]) == len(rows[index]["results"]),
                   "complete original per-case action population")
            for action in value["actions"]:
                A.need(type(action) is dict and type(action.get("name")) is str,
                       "original action object and name")
                if action.get("status") == "PASS_EXACT_TRANSACTION_REFUSAL":
                    local += [(label + "-" + action["name"] + "-error-before", action["before"]),
                              (label + "-" + action["name"] + "-error-after", action["after"]),
                              (label + "-" + action["name"] + "-recovered-owner", action["next_success_owner"])]
            for checkpoint_label, state in local:
                A.need(checkpoint_label not in checkpoints, "unique original explicit live checkpoint")
                checkpoints[checkpoint_label] = state
            checkpoint_total += len(local)

        class ReplaySession:
            def __init__(self):
                self.frames = 0
                self.pid = pid
                self.exit_code = 0
            def exchange(self, request):
                at = self.frames
                A.need(type(request) is bytes and at < len(requests) and request == requests[at],
                       "original comparison generated exact whole next request")
                self.frames += 1
                return responses[at]

        class ReplayRun(S.Run):
            # Deliberately do not invoke Run.__init__ or wire.Session.
            def __init__(self):
                self.wire, self.observe = wire, observer
                self.path = directory
                self.session = ReplaySession()
                self.frames, self.owners, self.structural = [], [], []
                self.rollback_bytes = self.readonly_bytes = 0
                self.owner_at = 0
                self.explicit_live_checks = []
            def owner(self, label, persist=False):
                A.need(persist is True and type(label) is str
                       and self.owner_at < len(observations["owners"]),
                       "one retained original persisted Owner observation")
                item = observations["owners"][self.owner_at]
                A.need(type(item) is dict and set(item) ==
                       {"label", "frame", "pointer", "length", "sha256", "file"},
                       "complete original six-field Owner observation")
                A.need(item["label"] == label and type(item["frame"]) is int
                       and item["frame"] == self.session.frames
                       and type(item["pointer"]) is int and 0 <= item["pointer"] < 1 << 64
                       and type(item["length"]) is int and 0 <= item["length"] <= MAX_OWNER
                       and (item["pointer"] == 0) == (item["length"] == 0)
                       and type(item["sha256"]) is str
                       and re.fullmatch("[0-9a-f]{64}", item["sha256"]) is not None,
                       "original Owner label/frame/pointer/length/digest")
                wanted_name = "owners/" + item["sha256"] + ".bin.gz"
                A.need(item["file"] == wanted_name, "fixed original digest-addressed Owner path")
                owner_path = directory / wanted_name
                allowed_files.add(prefix + "/" + wanted_name)
                key = item["sha256"]
                if key not in owner_cache:
                    compressed = read(owner_path, cap=MAX_GZIP)
                    raw = complete_owner(A, compressed, item["length"], key)
                    owner_cache[key] = raw
                    owner_facts[key] = dict(file=fact(owner_path), decoded_identity=A.identity(raw),
                        one_whole_gzip_member=True)
                raw = owner_cache[key]
                A.need(len(raw) == item["length"], "same digest has exact original Owner extent")
                # OwnerSession.owner asserts live==1 before every persisted row.
                # Explicit case/action checkpoints independently save that value.
                state = dict(pointer=item["pointer"], length=item["length"], bytes=raw, live=1)
                if label in checkpoints:
                    saved = checkpoints.pop(label)
                    A.need(A.same(saved, W.owner_record(A, state)),
                           "exact saved pointer/length/live/full-byte identity checkpoint")
                    self.explicit_live_checks.append(dict(label=label, value=copy.deepcopy(saved)))
                self.owner_at += 1
                self.owners.append(copy.deepcopy(item))
                consumed_owners.append(dict(label=label, frame=item["frame"],
                    pointer=item["pointer"], length=item["length"], decoded_identity=A.identity(raw),
                    file=fact(owner_path), live_source="original OwnerSession.owner successful assertion"))
                return state

        replay = ReplayRun()
        for offset, reference_row in enumerate(rows[start:start + 10]):
            name, case_raw, saved = case_values[offset]
            reconstructed = W.numerical_case(A, replay, reference_row, S)
            A.need(A.same(saved, reconstructed) and case_raw == A.encode(reconstructed),
                   "whole original case reconstructed by unchanged numerical/Owner comparisons")
            results.append(reconstructed)
        A.need(replay.session.frames == len(requests)
               and replay.owner_at == len(observations["owners"])
               and not checkpoints and len(replay.explicit_live_checks) == checkpoint_total,
               "all retained frames and every Owner/checkpoint consumed exactly once")
        wanted_observations = dict(frames=replay.frames, owners=replay.owners,
            structural=replay.structural, rollback_bytes=replay.rollback_bytes,
            readonly_bytes=replay.readonly_bytes)
        A.need(A.same(observations, wanted_observations)
               and observations_raw == (json.dumps(wanted_observations, indent=2, sort_keys=True) + "\n").encode(),
               "complete original observation writer and exact refusal/readonly counters")
        run = dict(path=str(directory), pid=pid, frames=replay.session.frames, exit_code=0,
            rollback_bytes=replay.rollback_bytes, readonly_bytes=replay.readonly_bytes,
            whole_owner_records=len(replay.owners), original_transport_source_unchanged=True)
        runs.append(run)
        batches.append(dict(transport=dict(fact=fact(transport_path), value=transport),
            observations=dict(fact=fact(observations_path), value=observations),
            complete_request_stream=fact(requests_path), complete_response_stream=fact(responses_path),
            complete_case_files=[dict(fact=fact(output / name), value=value)
                                 for name, _, value in case_values],
            complete_Owner_files=[owner_facts[key] for key in sorted(owner_facts)],
            ordered_Owner_observations=consumed_owners,
            explicit_original_live_checkpoints=replay.explicit_live_checks,
            original_success_writer_requires_exit0_and_empty_stderr_and_extra_stdout=True,
            independent_retained_stderr_or_EOF_boolean_file=False,
            no_live_process_read_or_native_execution=True))

    A.need(len(results) == 52 and sum(len(row["actions"]) for row in results) == 52,
           "complete52 heaviside cases and52 actual action results")
    heaviside_count = sum(action["action"] == 7 for row in results for action in row["actions"])
    successes = sum(action["status"] == "PASS_EXACT_NATIVE_TORCH_BYTES_AND_LAYOUT"
                    for row in results for action in row["actions"])
    refusals = sum(action["status"] == "PASS_EXACT_TRANSACTION_REFUSAL"
                   for row in results for action in row["actions"])
    A.need(heaviside_count == 52 and successes == 50 and refusals == 2 and len(runs) == 6,
           "all52 heaviside results:50 complete values and2 rollback refusals, six stopped processes")
    expected_report = dict(schema=W.REPORT_SCHEMA, status=W.REPORT_STATUS,
        actual_native_executed=True, actual_fixed_Torch_compared=True,
        HIA_model_used_for_native_results=False, full_pytorch_rewrite_complete=False,
        binary=expected_binary_pin, reference=reference_pin,
        source_semantics_commit=W.SOURCE_COMMIT, actual_oracle_build_commit=W.WHEEL_COMMIT,
        complete_cases_source=I["programs"]["cases"], cases=52, comparisons=52,
        heaviside_comparisons=52, preserved_original_divrem_gate_required_separately=True,
        all_complete_input_regions_equal=True, all_refusal_Owners_exact=True,
        runtime_processes=runs, complete_results=results, source_after_functions=I["whole_function_routes"],
        complete_input_custody=original_custody,
        actual_SOURCE_and_two_cold_scope="common caller binds actual complete source and both cold build records")
    A.need(A.same(report, expected_report) and report_raw == A.encode(expected_report),
           "every original native report field exactly regenerated or bound")
    A.need(set(before_inventory["files"]) == allowed_files
           and set(before_inventory["directories"]) == allowed_dirs,
           "closed whole original success output, no missing/extra file or directory")
    for path in sorted(required_original_inputs):
        A.need(path in selected and A.same(original_custody[path], fact(path)),
               "complete fixed original input custody remains exact")
    custody.stable()
    after_inventory = inventory(A, output)
    A.need(A.same(before_inventory, after_inventory),
           "every original output file/directory stable before and after complete readback")
    for name, physical in after_inventory["files"].items():
        path = output / name
        A.need(str(path) in selected and A.same(physical, fact(path)["stat"]),
               "every inventoried output file was wholly read with unchanged physical identity")
    local_inputs = [dict(path=path, fact=copy.deepcopy(custody.files[path]))
                    for path in sorted(selected)]
    return dict(schema="heptatorch.i64-heaviside.complete-stopped-native-readback.v1",
        status="PASS_COMPLETE_I64_HEAVISIDE_STOPPED_NATIVE_READBACK",
        native_reexecuted=False, Torch_reexecuted=False, HIA_model_executed=False,
        source_semantics_commit=W.SOURCE_COMMIT, actual_oracle_build_commit=W.WHEEL_COMMIT,
        complete_original_native_report=dict(fact=fact(output / "report.json"), value=copy.deepcopy(report)),
        complete_original_bound_inputs=dict(fact=fact(output / "bound-inputs.json"), value=bound),
        complete_reference=dict(fact=fact(reference_path), value=reference),
        binary=fact(binary), frozen_core_input=fact(repository / CORE_INPUT["path"]),
        frozen_native_program=fact(repository / I["programs"]["native_worker"]["path"]),
        local_complete_readbacks=local_inputs,
        complete_original_output_inventory=after_inventory,
        complete_original_batches=batches,
        cases=52, comparisons=52, heaviside_comparisons=52,
        preserved_original_divrem_gate_required_separately=True, original_processes=6, all_complete_frames_and_Owner_rows_consumed=True,
        all_original_native_Torch_comparisons_replayed=True,
        all_original_output_files_wholly_read=True, before_after_all_files_equal=True,
        original_required_input_count=len(required_original_inputs),
        original_wider_caller_custody_retained_in_report_not_reauthorized=True,
        original_live_value_boundary="explicit case/action checkpoints plus original successful OwnerSession.owner assertions",
        original_EOF_boundary="original success-only finish writer asserts exit0 and empty stderr/extra stdout; no separate EOF/stderr file exists",
        current_consumer_PID_in_result=False, old_parent_or_native_process_liveness_required=False,
        qualification_scope="only complete retained original native comparison evidence; actual source and both cold builds remain the common caller's responsibility",
        authority=dict(new_native_execution=False, new_Torch_execution=False,
                       source_or_two_cold_admission=False, full_pytorch_rewrite=False))
