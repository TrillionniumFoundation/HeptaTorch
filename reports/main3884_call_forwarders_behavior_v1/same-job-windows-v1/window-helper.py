
# Explicit successor transport profile. All original exporter constants and
# original export_reports remain unchanged above this insertion.
MAX_SPLIT_WINDOWS = 64
WINDOW_INDEX_RAW_CAP = 65536
WINDOW_INDEX_ENCODED_RESERVE = 131072
GLOBAL_CAP_MESSAGE = "unchanged complete global inline encoded cap; full archive remains"
WINDOW_SCHEMA = "heptatorch.main3908.original48.complete-report-window.v1"


def group_report_streams(lengths, encoded_plan_bytes):
    need(type(encoded_plan_bytes) is int and 0 < encoded_plan_bytes <= MAX_ENCODED,
         "complete original plan encoded length")
    need(isinstance(lengths, list) and all(type(n) is int and n > 0 for n in lengths),
         "exact positive complete-stream encoded lengths")
    budget = MAX_ENCODED - encoded_plan_bytes - WINDOW_INDEX_ENCODED_RESERVE
    need(budget > 0, "one window reserves its complete plan and complete index")
    groups, current, used = [], [], 0
    for ordinal, count in enumerate(lengths):
        need(count <= budget, "one complete original stream fits its window")
        if current and used + count > budget:
            groups.append(current)
            current, used = [], 0
        current.append(ordinal)
        used += count
    if current or not lengths:
        groups.append(current)
    need(1 <= len(groups) <= MAX_SPLIT_WINDOWS,
         "explicit successor window population bound")
    need([i for group in groups for i in group] == list(range(len(lengths))),
         "every original stream once in original order")
    for group in groups:
        need(sum(lengths[i] for i in group) + encoded_plan_bytes
             + WINDOW_INDEX_ENCODED_RESERVE <= MAX_ENCODED,
             "every complete window includes both metadata streams within four MiB")
    return groups


def bind_window_inputs(transport_sha256):
    gate = Path(__file__).resolve().parent
    producer = gate.parents[2]
    need(gate == producer / "tools/current_runtime/main3908_original48_application_gate_v1",
         "exact successor transport namespace")
    bound = common.Inputs()
    raw = bound.read(gate / "contract.json")
    need(identity(raw)["sha256"] == transport_sha256,
         "workflow-pinned complete successor transport contract")
    contract = decode(raw)
    need(contract["schema"] == "heptatorch.main3908.original48.same-job-window-contract.v1"
         and contract["source"] == common.SOURCE
         and contract["native_contract"] == dict(bytes=180629,
             sha256="311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206")
         and contract["original_limits"] == dict(raw_part_bytes=RAW_PART,
             raw_stream_bytes=MAX_STREAM, global_encoded_characters=MAX_ENCODED,
             chunk_characters=CHUNK, whole_file_bytes=MAX_FILE,
             whole_selected_bytes=MAX_SELECTED)
         and contract["window_limits"] == dict(max_windows=MAX_SPLIT_WINDOWS,
             index_raw_bytes=WINDOW_INDEX_RAW_CAP,
             index_encoded_reserve=WINDOW_INDEX_ENCODED_RESERVE,
             encoded_characters_including_all_indices=MAX_ENCODED)
         and contract["original_global_limit_changed"] is False
         and contract["runtime_qualification_inherited"] is False,
         "fixed new profile and all unchanged original limits")
    for name, pin in contract["local_inputs"].items():
        bound.read(common.relative(gate, name), pin)
    for name, pin in contract["complete_repository_inputs"].items():
        bound.read(common.relative(producer, name), pin)
    need(bound.read(HERE / "contract.json", contract["native_contract"])
         == read(HERE / "contract.json")[0], "same original native contract")
    need(contract["complete_repository_inputs"][
             "tools/current_runtime/main3884_call_forwarders_native_v1/archive.py"]
         == dict(bytes=13852,
             sha256="d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270"),
         "complete original exporter is a separately retained immutable input")
    return contract, bound


def prepare_split_export(root, artifact, split_contract, source_inputs):
    import contextlib
    import traceback
    captured_stdout = artifact / "original-inline.stdout"
    captured_stderr = artifact / "original-inline.stderr"
    caught = None
    complete_traceback = None
    with captured_stdout.open("x", encoding="utf-8", newline="\n") as out:
        with captured_stderr.open("x", encoding="utf-8", newline="\n") as err:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    export_reports(root, artifact)
                except BaseException as exc:
                    caught = exc
                    complete_traceback = traceback.format_exc()
    stdout_raw, stdout_physical = C.read(captured_stdout, MAX_FILE)
    stderr_raw, stderr_physical = C.read(captured_stderr, MAX_FILE)
    original_attempt = dict(
        schema="heptatorch.main3908.original48.preserved-original-inline-attempt.v1",
        outcome="PASS" if caught is None else "FAIL",
        exception_type=None if caught is None else type(caught).__name__,
        exception_message=None if caught is None else str(caught),
        complete_traceback=complete_traceback,
        complete_stdout=identity(stdout_raw), complete_stderr=identity(stderr_raw),
        complete_stdout_physical=stdout_physical,
        complete_stderr_physical=stderr_physical,
        original_global_encoded_cap=MAX_ENCODED,
        original_function_unchanged=True, original_failure_reclassified=False,
        runtime_qualified=False)
    if caught is not None:
        save(artifact / "original-inline-attempt.json", original_attempt)
        if not (type(caught) is ValueError and str(caught) == GLOBAL_CAP_MESSAGE):
            raise caught
        need(stdout_raw == stderr_raw == b"",
             "exact original cap refusal preceded every original chunk")
    plan_path = artifact / "complete-export-plan.json"
    raw_plan, plan_physical = C.read(plan_path, MAX_STREAM)
    plan = decode(raw_plan)
    need(plan["schema"] == "heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"
         and plan["qualification"] == "TRANSPORT_ONLY"
         and plan["raw_part_bytes"] == RAW_PART
         and plan["original_raw_stream_cap"] == MAX_STREAM
         and plan["original_global_encoded_character_cap"] == MAX_ENCODED
         and plan["original_chunk_characters"] == CHUNK
         and plan["all_whole_file_bytes_retained"] is True
         and plan["no_native_execution_in_export"] is True
         and plan["no_qualification_promoted"] is True,
         "entire original export plan and unchanged caps")
    compressed_plan, encoded_plan = encode(raw_plan)
    streams, total_raw, files = [], 0, []
    seen = set()
    for file_index, row in enumerate(plan["complete_files"]):
        name = row["path"]
        need(name not in seen, "unique original report path")
        seen.add(name)
        path = common.relative(root, name)
        raw, physical = C.read(path, MAX_FILE)
        total_raw += len(raw)
        need(total_raw <= MAX_SELECTED and identity(raw) == row["complete_identity"]
             and physical == row["complete_original_physical"],
             "complete original report identity and original physical custody")
        parts = ranges(raw)
        need(len(parts) == len(row["complete_parts"]), "all original complete report parts")
        for part_index, ((start, end, part), declared) in enumerate(zip(parts, row["complete_parts"])):
            compressed, encoded = encode(part)
            fact = dict(member="reports/" + name + ".part-" + str(part_index).zfill(4) + ".utf8",
                role="main3908-call-forwarders-complete-report-part", part_index=part_index,
                start=start, end_exclusive=end, complete_identity=identity(part),
                compressed_identity=identity(compressed), encoded_characters=len(encoded))
            need(fact == declared, "every full original part identity and complete compression")
            streams.append(dict(ordinal=len(streams), file_index=file_index,
                fact=fact, raw=part, compressed=compressed, encoded=encoded))
        files.append(dict(path=name, identity=identity(raw), physical=physical))
    need([r["path"] for r in plan["complete_files"]] == sorted(seen)
         and total_raw == plan["whole_selected_bytes"]
         and len(streams) == plan["complete_part_streams"],
         "entire original population and order independently rebuilt")
    original_encoded = len(encoded_plan) + sum(len(s["encoded"]) for s in streams)
    original_accepted = original_encoded <= MAX_ENCODED
    need(original_accepted == (caught is None),
         "recomputed complete original global predicate equals its actual outcome")
    if caught is None:
        success_raw, success_physical = C.read(artifact / "export-result.json", MAX_STREAM)
        success = decode(success_raw)
        need(success["status"] == "PASS_COMPLETE_MAIN3908_CALL_FORWARDER_REPORT_EXPORT"
             and success["plan"] == identity(raw_plan)
             and success["streams"] == len(streams) + 1
             and success["complete_files"] == len(files)
             and success["encoded_characters"] == original_encoded
             and success["whole_selected_bytes"] == total_raw
             and success["earlier_failures_unchanged"] is True
             and success["qualification"] == "TRANSPORT_ONLY",
             "complete preserved original successful result when its original cap passes")
        original_attempt["complete_original_success_result"] = dict(
            identity=identity(success_raw), physical=success_physical)
        save(artifact / "original-inline-attempt.json", original_attempt)
    else:
        need(not (artifact / "export-result.json").exists(),
             "original cap failure has no fabricated original success result")
    attempt_raw, attempt_physical = C.read(artifact / "original-inline-attempt.json", MAX_STREAM)
    need(decode(attempt_raw) == original_attempt, "complete actual original attempt saved and read back")
    archive_raw, archive_physical = C.read(artifact / "complete-archive.json", MAX_FILE)
    archived = decode(archive_raw)
    need(archived["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
         and archived["independent_every_payload_readback"] is True
         and archived["all_original_payloads_unchanged"] is True
         and archived["earlier_failure_conclusions_changed"] is False
         and archived["runtime_qualified"] is False and archived["qualification"] == "HOLD",
         "whole original attempted-byte archive already passed its original full readback")
    def index_bytes(window, count, ordinals):
        index = dict(schema=WINDOW_SCHEMA, qualification="TRANSPORT_ONLY",
            profile=split_contract["profile"], window=window, windows=count,
            original_complete_plan=identity(raw_plan),
            original_complete_plan_physical=plan_physical,
            preserved_original_inline_attempt=identity(attempt_raw),
            complete_original_archive_report=identity(archive_raw),
            original_selected_file_count=len(files), original_part_stream_count=len(streams),
            original_whole_selected_bytes=total_raw,
            original_global_encoded_characters=original_encoded,
            original_global_encoded_cap=MAX_ENCODED,
            original_global_encoded_predicate_passed=original_accepted,
            original_failure_reclassified=False,
            data_stream_ordinals=ordinals,
            complete_streams=[dict(ordinal=i, file_index=streams[i]["file_index"],
                                  complete_part=streams[i]["fact"]) for i in ordinals],
            unchanged_original_limits=split_contract["original_limits"],
            explicit_window_limits=split_contract["window_limits"],
            data_plus_whole_plan_plus_whole_index_required=True,
            application_bytes_remain_in_original_complete_TAR=True,
            host_received_complete_reports=False, runtime_qualified=False)
        return (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    groups = group_report_streams([len(s["encoded"]) for s in streams], len(encoded_plan))
    while True:
        refined, changed = [], False
        for window, ordinals in enumerate(groups):
            raw_index = index_bytes(window, len(groups), ordinals)
            if (len(raw_index) > WINDOW_INDEX_RAW_CAP
                    or len(encode(raw_index)[1]) > WINDOW_INDEX_ENCODED_RESERVE):
                need(len(ordinals) > 1, "one complete part and its exact index fit the explicit metadata bounds")
                middle = len(ordinals) // 2
                refined.extend((ordinals[:middle], ordinals[middle:]))
                changed = True
            else:
                refined.append(ordinals)
        need(1 <= len(refined) <= MAX_SPLIT_WINDOWS,
             "metadata-aware complete grouping remains within the explicit window count")
        groups = refined
        if not changed:
            break
    need([i for group in groups for i in group] == list(range(len(streams))),
         "metadata refinement preserves every complete original stream once")
    destination = artifact / "windows"
    destination.mkdir(exist_ok=False)
    completed = []
    covered = []
    for window, ordinals in enumerate(groups):
        raw_index = index_bytes(window, len(groups), ordinals)
        need(len(raw_index) <= WINDOW_INDEX_RAW_CAP, "whole new window index raw cap")
        compressed_index, encoded_index = encode(raw_index)
        need(len(encoded_index) <= WINDOW_INDEX_ENCODED_RESERVE,
             "complete new index fits its explicit encoded reserve")
        index_member = "main3908-original48-window-" + str(window).zfill(4) + "-index.json"
        outgoing = [(index_member, "main3908-original48-complete-window-index",
                     raw_index, compressed_index, encoded_index),
                    ("main3908-call-forwarders-complete-export-plan.json",
                     "main3908-call-forwarders-complete-report-index",
                     raw_plan, compressed_plan, encoded_plan)]
        outgoing.extend((streams[i]["fact"]["member"], streams[i]["fact"]["role"],
                         streams[i]["raw"], streams[i]["compressed"], streams[i]["encoded"])
                        for i in ordinals)
        encoded_total = sum(len(item[4]) for item in outgoing)
        need(encoded_total <= MAX_ENCODED and all(len(item[2]) <= MAX_STREAM for item in outgoing),
             "actual complete window with both whole indices is at most four MiB")
        index_path = destination / ("window-" + str(window).zfill(4) + "-index.json")
        with index_path.open("xb") as stream:
            stream.write(raw_index)
        need(C.read(index_path, WINDOW_INDEX_RAW_CAP)[0] == raw_index,
             "entire window index independent file readback")
        log_path = destination / ("window-" + str(window).zfill(4) + ".log")
        digest, prefix_bytes, chunk_count = hashlib.sha256(), 0, 0
        with log_path.open("xb") as output:
            for member, role, raw, compressed, encoded in outgoing:
                for chunk in chunks(member, role, raw, compressed, encoded):
                    line = (json.dumps(chunk, sort_keys=True, separators=(",", ":")) + "\n").encode()
                    output.write(line)
                    digest.update(line)
                    prefix_bytes += len(line)
                    chunk_count += 1
            eof = dict(status="COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF",
                schema=WINDOW_SCHEMA, window=window, windows=len(groups),
                complete_window_index=identity(raw_index), original_complete_plan=identity(raw_plan),
                complete_chunk_prefix=dict(bytes=prefix_bytes, sha256=digest.hexdigest()),
                chunks=chunk_count, streams=len(outgoing), data_stream_ordinals=ordinals,
                encoded_characters=encoded_total, encoded_cap=MAX_ENCODED,
                all_indices_counted=True, original_global_predicate_passed=original_accepted,
                original_failure_reclassified=False, qualification="TRANSPORT_ONLY")
            output.write((json.dumps(eof, sort_keys=True, separators=(",", ":")) + "\n").encode())
        log_raw, log_physical = C.read(log_path, MAX_FILE)
        need(identity(log_raw[:prefix_bytes]) == eof["complete_chunk_prefix"]
             and log_raw[prefix_bytes:] == (json.dumps(eof, sort_keys=True, separators=(",", ":")) + "\n").encode(),
             "entire original chunk output and complete final EOF independent readback")
        completed.append(dict(window=window, path=log_path.relative_to(artifact).as_posix(),
            identity=identity(log_raw), physical=log_physical,
            index_path=index_path.relative_to(artifact).as_posix(), index_identity=identity(raw_index),
            data_stream_ordinals=ordinals, complete_EOF=eof))
        covered.extend(ordinals)
    need(covered == list(range(len(streams))), "entire collection exactly covers every original part")
    for row in files:
        reread, physical = C.read(common.relative(root, row["path"]), MAX_FILE)
        need(identity(reread) == row["identity"] and physical == row["physical"],
             "whole original report unchanged through all windows")
    reread, physical = C.read(plan_path, MAX_STREAM)
    need(reread == raw_plan and physical == plan_physical, "whole original plan unchanged")
    need(C.read(artifact / "original-inline-attempt.json", MAX_STREAM) == (attempt_raw, attempt_physical)
         and C.read(artifact / "complete-archive.json", MAX_FILE) == (archive_raw, archive_physical),
         "whole original attempt and archive unchanged")
    for row in completed:
        reread, physical = C.read(common.relative(artifact, row["path"]), MAX_FILE)
        need(identity(reread) == row["identity"] and physical == row["physical"],
             "every completed whole window remains unchanged")
    result = dict(schema="heptatorch.main3908.original48.complete-window-collection.v1",
        status="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS",
        profile=split_contract["profile"], qualification="TRANSPORT_ONLY",
        original_complete_plan=identity(raw_plan), complete_original_archive_report=identity(archive_raw),
        preserved_original_inline_attempt=identity(attempt_raw),
        original_global_encoded_characters=original_encoded,
        original_global_encoded_cap=MAX_ENCODED, original_global_predicate_passed=original_accepted,
        original_global_refusal_preserved=not original_accepted, original_failure_reclassified=False,
        complete_windows=completed, window_count=len(completed),
        complete_original_files=files, original_part_stream_count=len(streams),
        original_whole_selected_bytes=total_raw, all_original_parts_covered_once=True,
        all_window_metadata_counted=True, complete_source_inputs=source_inputs.finish(),
        all_application_bytes_in_complete_TAR=True,
        host_received_complete_reports=False, runtime_qualified=False,
        native_execution_in_transport=False, Torch_execution_in_transport=False)
    save(artifact / "complete-window-collection.json", result)
    collection_raw, collection_physical = C.read(artifact / "complete-window-collection.json", MAX_STREAM)
    need(decode(collection_raw) == result, "entire final bounded collection index readback")
    print(common.canonical(dict(
        status=result["status"], collection=identity(collection_raw),
        complete_windows=[dict(window=r["window"], path=r["path"], identity=r["identity"]) for r in completed],
        original_global_predicate_passed=original_accepted,
        original_global_encoded_characters=original_encoded,
        original_global_encoded_cap=MAX_ENCODED,
        original_failure_reclassified=False, host_received_complete_reports=False,
        qualification="TRANSPORT_ONLY")), flush=True)
    return result
