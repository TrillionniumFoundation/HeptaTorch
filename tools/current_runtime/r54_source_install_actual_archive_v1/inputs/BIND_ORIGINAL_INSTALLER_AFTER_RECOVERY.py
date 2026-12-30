"""Pure full-evidence binder; no filesystem writes or process execution."""
import copy
import hashlib
import json

PINS = {
    "original_launch": {"bytes": 949854, "sha256": "bac28e7d171686d9dedc4196ee7ec14428d3c94d9622899062457f5b0752e271"},
    "original_request": {"bytes": 864916, "sha256": "4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425"},
    "recovery_controller": {"bytes": 83530, "sha256": "ca5ed6af7ca7f3e26ab80020a7fb715f3928f5426a876e60dbf7ead2b158a598"},
    "recovery_launch": {"bytes": 988082, "sha256": "9e60305ad4f08d5171f1c21ba2146ae40f24136de8251ea1e4d19444b082309b"},
    "recovery_spec": {"bytes": 9119, "sha256": "b2f9290b354ac692aa16657be33b030ef12ffb9a4ceef5bb8c2c7d329a5b4c5f"},
    "original_census": {"bytes": 4470539, "sha256": "fd2c0290c34c412f0eb570bd06c63008863b681bbe3bd051bde45f8a12995f5b"},
    "local_transaction_check": {"bytes": 65355, "sha256": "62589bd06e9f1d411b3180b1073d03bd80ba3755ba74e7774215643a09a4d553"},
    "retry_template": {"bytes": 2024336, "sha256": "56b26f6e8bd9e046aab8fb637a8686f11613a88ae95fe3299b361ebcbd8c817b"},
}
ACTUAL = ("report", "handoff", "journal", "start", "status", "streams")
VERSION_KEYS = {"st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"}
UNCHANGED_RENAME_KEYS = ("st_dev", "st_ino", "st_size", "st_mtime_ns")
PASS = "PASS_EXACT_THREE_HISTORICAL_RUNTIMES_RECOVERED_AND_MARKERS_ARCHIVED_ONLY"
AFTER_PASS = "PASS_ALL_ORIGINAL1833_INPUTS_AND26_CLOSED_DIRECTORIES"
TEST_NAMES = (
    "complete-forward-and-inverse", "occupied-runtime", "changed-marker",
    "changed-marker-version", "symlink-marker", "hardlink-marker",
    "occupied-archive-child", "wrong-runtime-payload", "injected-after-first-marker",
)
RETRY_KEY = "r54-unified-matching-copy-phase64-source27-install-v1-after-exact-three-alias-recovery"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole bytes required")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def ident(row):
    return {"bytes": row["bytes"], "sha256": row["sha256"]}


def row_identity(row):
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256"}, "exact whole file row")
    need(type(row["path"]) is str and row["path"].startswith("/") and "/../" not in row["path"], "absolute fixed row")
    need(type(row["bytes"]) is int and row["bytes"] >= 0, "whole row size")
    need(type(row["sha256"]) is str and len(row["sha256"]) == 64 and all(c in "0123456789abcdef" for c in row["sha256"]), "whole row SHA")


def version(value, size):
    need(type(value) is dict and set(value) == VERSION_KEYS, "all five original version fields")
    need(all(type(v) is int for v in value.values()), "lossless integer versions, no float or bool")
    need(value["st_size"] == size, "version agrees with complete bytes")
    return value


def token_version(token):
    parts = token.split(":")
    need(len(parts) == 5 and all(x.isdecimal() for x in parts), "complete original version token")
    return dict(zip(("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"), map(int, parts)))


def read_sequence(records, expected):
    need(type(records) is list and len(records) == len(expected), "complete ordered original read population")
    versions = {}
    for rec, row in zip(records, expected):
        row_identity(row)
        need(set(rec) == {"input", "result", "version"} and rec["input"] == row and rec["result"] == ident(row), "each whole read identity and original order")
        v = version(rec["version"], row["bytes"])
        path = row["path"]
        need(path not in versions or versions[path] == v, "every repeated actual read retains all five version integers")
        versions[path] = v
    return versions


def file_state(state, expected_row):
    need(set(state) == {"row", "version", "mode", "inode", "device"} and state["row"] == expected_row, "complete committed file state")
    row_identity(expected_row)
    v = version(state["version"], expected_row["bytes"])
    need(type(state["mode"]) is int and 0 <= state["mode"] <= 0o7777, "actual integer file mode")
    need(type(state["inode"]) is int and type(state["device"]) is int and state["inode"] == v["st_ino"] and state["device"] == v["st_dev"], "actual inode and device agree")
    return v


def move_state(state, kind, before_row, after_row):
    need(set(state) == {"kind", "before", "after", "ctime_recorded_not_forged"}, "whole exact committed move")
    need(state["kind"] == kind and state["ctime_recorded_not_forged"] is True, "exact committed move kind and real ctime")
    a = file_state(state["before"], before_row)
    b = file_state(state["after"], after_row)
    need(all(a[k] == b[k] for k in UNCHANGED_RENAME_KEYS) and state["before"]["mode"] == state["after"]["mode"], "rename retains bytes, inode, mode and mtime")
    return a, b


def verify_terminal(start, status, streams, launch, job_id, handoff_raw):
    need(start["audit_recorded"] is True and start["local_record_pending"] is False and type(start["reused"]) is bool, "complete actual launch custody")
    job = start["job"]
    need(job["id"] == job_id and job["launch_state"] == "launched" and job["launch_error"] is None and start["launch"]["ok"] is True, "exact actual successful launch")
    for key in ("args", "cwd", "executable", "host", "idempotency_key"):
        need(job[key] == launch[key], "actual launch exact field " + key)
    need(job["env_keys"] == sorted(launch["env"]) and job["execution_mode"] == "operator", "original environment keys and execution interface")
    need(status["job_id"] == streams["job_id"] == job_id and streams["audit_recorded"] is True, "all raw process observations bind the same actual job")
    need(status["state"] == "succeeded" and type(status["exit_code"]) is int and status["exit_code"] == 0, "known successful terminal, not unknown")
    for key in ("audit_recorded", "log_synced", "output_complete", "output_durable", "terminal_publication_confirmed"):
        if key != "log_synced":
            need(status[key] is True, "durable whole terminal " + key)
    for key in ("automatic_retry", "cancelled", "timed_out"):
        need(status[key] is False, "no timeout, cancellation or automatic retry")
    need(status["terminal_publication_protocol"] == 1, "original durable terminal protocol")
    payload = {}
    for name in ("stdout", "stderr"):
        item = streams[name]
        need(item["offset"] == 0 and item["eof"] is True, "complete stream starts at zero and ends at EOF")
        need(type(item["size"]) is int and type(item["next_offset"]) is int, "integer complete stream counts")
        raw = bytes.fromhex(item["bytes_hex"])
        need(len(raw) == item["size"] == item["next_offset"] and raw.decode() == item["text"], "complete exact stream raw bytes")
        need(status["log_bytes"][name] == {"seen": len(raw), "stored": len(raw)}, "all actual stream bytes stored")
        need(status["log_errors"][name] is None and status["log_synced"][name] is True and status["log_truncated"][name] is False, "complete durable untruncated stream")
        payload[name] = raw
    need(payload == {"stdout": handoff_raw, "stderr": b""}, "actual stdout is the complete exact handoff, empty stderr")
    return {"job_id": job_id, "exit_code": 0, "stdout": pin(payload["stdout"]), "stderr": pin(payload["stderr"]), "complete_durable_terminal": True}


def derive(read, request):
    need(type(request) is dict and set(request) == {"schema", "ready", "actual_job_id", "inputs"}, "exact binder request fields")
    need(request["schema"] == "r54.unified.original-installer-recovery-binder.v1" and request["ready"] is True, "actual recovery binding required")
    need(type(request["actual_job_id"]) is str and request["actual_job_id"], "actual recovery job remains unbound")
    entries = request["inputs"]
    need(type(entries) is dict and set(entries) == set(PINS) | set(ACTUAL) and all(entries[k] is not None for k in ACTUAL), "all complete actual records must be bound")
    raw = {}
    reads = []
    for key in list(PINS) + list(ACTUAL):
        r = entries[key]
        need(type(r) is dict and type(r.get("bytes")) is int and r["bytes"] > 0 and type(r.get("sha256")) is str, "exact complete evidence pin")
        b = read(r)
        need(pin(b) == ident(r) and (key not in PINS or pin(b) == PINS[key]), "whole evidence immutable identity " + key)
        raw[key] = b
        reads.append({"role": key, "input": r, "result": pin(b)})
    original = parse(raw["original_launch"])
    q = parse(raw["original_request"])["request"]
    spec = parse(raw["recovery_spec"])
    launch = parse(raw["recovery_launch"])
    census = parse(raw["original_census"])
    local = parse(raw["local_transaction_check"])
    template = parse(raw["retry_template"])
    R = parse(raw["report"])
    H = parse(raw["handoff"])
    journal = [parse(line) for line in raw["journal"].splitlines() if line]
    need(original["stdin"].encode() == launch["stdin"].encode() == raw["original_request"], "all original request bytes unchanged")
    need(launch["args"] == ["-I", "-S", "-B", "-c", raw["recovery_controller"].decode(), "apply"], "actual final recovery controller and mode")
    need(R["schema"] == "r54.unified.exact-three-alias-recovery-actual.v1" and R["status"] == H["status"] == PASS, "genuine exact recovery status, not preflight")
    need(R["specification"] == H["specification"] == PINS["recovery_spec"] and R["request"] == H["request"] == PINS["original_request"], "actual report and handoff bind entire original inputs")
    report_row = dict(path=spec["apply_audit"] + "/REPORT.json", **pin(raw["report"]))
    need(H["report"] == report_row and H["mode"] == "apply" and H["source_stage"] == q["stage"], "whole actual report locator and unchanged source stage")
    need(H["complete_original_inputs"] == 1833 and H["complete_original_closed_directories"] == 26 and H["original_SOURCE_outer_unchanged"] == q["outer_launch"], "exact original populations and next SOURCE launch")
    resource = dict(cpu_seconds=15, alarm_seconds=30, timeout_seconds=35, memory_max_bytes=268435456, nice=19)
    need(R["resource"] == spec["resource"] == resource, "unchanged recovery resource")
    need(launch["timeout_seconds"] == original["timeout_seconds"] == 35 and launch["memory_max_bytes"] == original["memory_max_bytes"] == 268435456 and launch["nice"] == original["nice"] == 19 and launch["cpu_quota_percent"] is original["cpu_quota_percent"] is None, "unchanged actual H envelope")
    for key in ("full_SOURCE_admission", "cold_qualification", "original32_qualification", "full3043_qualification"):
        need(R[key] is None, "recovery never grants " + key)
    need(H["full_SOURCE_admission"] is None, "handoff has no SOURCE qualification")
    for key in ("per_file_atomic_no_overwrite", "multiple_file_kill_recovery_uses_durable_intents", "source_indices_and_all_original_controls_unchanged", "original_population_and_budgets_unchanged"):
        need(R[key] is True, "complete recovery claim " + key)
    need(R["original_helpers"] == local["original_helpers"] and local["source"] == PINS["recovery_controller"], "all fourteen original whole helpers exact")
    tests = R["transaction_tests"]
    need(tests["status"] == "PASS_NINE_REAL_FILESYSTEM_TRANSACTION_CASES_ONLY" and tests["full1833_mutation_tested"] is False and tests["ctime_not_part_of_byte_and_inode_inverse"] is True, "honest actual transaction test scope")
    need([x["name"] for x in tests["cases"]] == list(TEST_NAMES) and all(x["passed"] is True for x in tests["cases"]), "all nine original transaction tests executed")
    need([x["committed_moves"] for x in tests["cases"]] == [6, 0, 0, 0, 0, 0, 0, 0, 1], "complete forward and injected-failure transaction traces")
    for case in tests["cases"]:
        inv = case["inverse"]
        need(inv["source_namespace_reversed"] is True and inv["all_bytes_retained"] is True and inv["ctime_not_forged"] is True and len(inv["operations"]) == case["committed_moves"], "complete test inverse retained")
        need((case["error"] is None) == (case["name"] == TEST_NAMES[0]), "actual success and refusal roles preserved")
    need(census["request"] == PINS["original_request"] and census["first_pass"] == census["second_pass"] and census["changed_between_passes"] == [], "whole stable real original census")
    need(census["first_pass_counts"] == {"EXACT": 1830, "MISSING": 3} and len(q["fixed_inputs"]) == len(census["first_pass"]) == 1833, "exact complete original population")
    present = {}
    missing = []
    for row, rec in zip(q["fixed_inputs"], census["first_pass"]):
        need(rec["input"] == row, "exact original fixed census order")
        if rec["status"] == "MISSING":
            missing.append(row)
        else:
            need(rec["status"] == "EXACT" and rec["observed"] == ident(row) and rec["before"] == rec["after"] == rec["path_after"], "whole original present input")
            present[row["path"]] = version(rec["before"], row["bytes"])
    need(missing == [x["target"] for x in spec["moves"]] and len(present) == 1830, "exact only three missing originals")
    pre = R["complete_preflight"]
    for key, value in dict(original_source_owned_install_expand_executed=True, complete_fixed_inputs=1833, originally_present=1830, missing_originals=3, complete_aliases=1046, complete_closed_scopes=26, original_source_payloads=27, marker_dependencies_found=False, whole_cleanup_journal_entries=88).items():
        need(type(pre[key]) is type(value) and pre[key] == value, "complete actual preflight " + key)
    first_reads = list(q["bundle_parts"]) + [spec["census"], q["aliases"], q["directories"], spec["cleanup_summary"], spec["cleanup_journal"]]
    for move in spec["moves"]:
        first_reads += [move["marker"], move["source"]]
    first_reads += [r for r in q["fixed_inputs"] if r["path"] in present]
    unique_reads = {}
    for row in first_reads:
        need(row["path"] not in unique_reads or unique_reads[row["path"]] == row, "preflight original repeated row identity")
        unique_reads[row["path"]] = row
    expected_before = first_reads + [unique_reads[p] for p in sorted(unique_reads)]
    before_versions = read_sequence(pre["read_rows"], expected_before)
    need(pre["unique_read_inputs"] == len(unique_reads) and pre["runtime_reads"] == len(expected_before), "all preflight reads accounted")
    for path, v in present.items():
        need(before_versions[path] == v, "all 1830 original versions unchanged before recovery")
    transaction = R["transaction"]
    need(transaction["all_moves_per_file_atomic"] is True and len(transaction["original_marker_states"]) == len(transaction["created_runtime_states"]) == len(transaction["marker_archive_copies"]) == 3, "all exact transaction records")
    states = transaction["original_marker_states"] + transaction["created_runtime_states"]
    expected_marker_proofs = []
    expected_source_proofs = []
    for i, move in enumerate(spec["moves"]):
        marker_version = token_version(move["marker_version"])
        source_version = present[move["source"]["path"]] if move["source_version_kind"] == "actual_census" else token_version(move["source_version"])
        expected_marker_proofs.append(dict(row=move["marker"], version=marker_version))
        expected_source_proofs.append(dict(row=move["source"], version=source_version))
        need(before_versions[move["marker"]["path"]] == marker_version and before_versions[move["source"]["path"]] == source_version, "actual original marker and donor identities")
        archived = dict(path=spec["apply_audit"] + "/marker-originals/%02d.json" % i, **ident(move["marker"]))
        a, b = move_state(states[i], "marker-" + str(i), move["marker"], archived)
        need(a == marker_version, "exact original marker before relocation")
        copied = dict(path=spec["apply_audit"] + "/marker-copies/%02d.json" % i, **ident(move["marker"]))
        copy_v = file_state(transaction["marker_archive_copies"][i], copied)
        need(copy_v["st_ino"] != marker_version["st_ino"], "original marker and verified archive copy are distinct")
        staged = dict(path=spec["apply_audit"] + "/runtime-staging/%02d.runtime.hepta" % i, **ident(move["target"]))
        a, b = move_state(states[i + 3], "runtime-" + str(i), staged, move["target"])
        need(b["st_ino"] != source_version["st_ino"], "restored runtime clone does not alter canonical donor inode")
    need(pre["marker_proofs"] == expected_marker_proofs and pre["source_proofs"] == expected_source_proofs, "complete original source and marker authority proofs")
    expected_journal = []
    for state in states:
        expected_journal.append(dict(phase="intent", kind=state["kind"], before=state["before"], destination=state["after"]["row"]["path"]))
        expected_journal.append(dict(phase="completed", **state))
    expected_journal.append(dict(phase="complete", status=PASS, complete_original_inputs=1833, complete_original_closed_directories=26))
    need(journal == expected_journal, "complete durable thirteen-record transaction journal agrees with every report state")
    after = R["complete_after_verification"]
    need(after["status"] == AFTER_PASS and after["complete_fixed_inputs"] == 1833 and after["complete_fixed_input_bytes"] == 503882159, "all complete after inputs")
    for key in ("all_original1830_present_versions_unchanged", "all_original_source_control_bytes_unchanged", "only_three_missing_fixed_files_created", "all_three_marker_originals_and_copies_preserved"):
        need(after[key] is True, "complete after claim " + key)
    expected_after = list(q["fixed_inputs"]) + [x["source"] for x in spec["moves"]] + [x["after"]["row"] for x in states[:3]] + [x["row"] for x in transaction["marker_archive_copies"]] + [spec["cleanup_summary"], spec["cleanup_journal"], spec["census"]]
    after_versions = read_sequence(after["whole_after_readback"], expected_after)
    need(after["complete_closed_directories"] == {p: sorted(v) for p, v in q["closed_directories"].items()} and len(q["closed_directories"]) == 26, "all 26 complete unchanged original directory inventories")
    for p, v in after_versions.items():
        if p in before_versions:
            need(v == before_versions[p], "every overlapping before/after original integer identity equal")
    for state in states:
        need(after_versions[state["after"]["row"]["path"]] == state["after"]["version"], "all six committed states checked in full after-read")
    for state in transaction["marker_archive_copies"]:
        need(after_versions[state["row"]["path"]] == state["version"], "all three whole archive copies checked again")
    inverse = after["inverse"]
    expected_inverse = []
    for state in reversed(states):
        destination = state["before"]["row"]["path"] if state["kind"].startswith("marker-") else spec["apply_audit"] + "/rollback-hold/" + state["kind"] + ".hepta"
        expected_inverse.append(dict(operation="rename_noreplace", source=state["after"]["row"], required_source_version=state["after"]["version"], required_source_mode=state["after"]["mode"], destination=destination, destination_must_be_absent=True, retains_all_bytes=True))
    need(inverse["function"] == "reverse_recovery" and inverse["operations"] == expected_inverse and inverse["source_bytes_presence_inode_mode_and_mtime_reversible"] is True and inverse["ctime_is_real_and_not_reconstructed"] is True and inverse["execution_requires_fresh_exact_bound_actual_state"] is True, "all six complete exact actual-state inverse operations")
    terminal = verify_terminal(parse(raw["start"]), parse(raw["status"]), parse(raw["streams"]), launch, request["actual_job_id"], raw["handoff"])
    need(template["ready"] is False and template["tool_arguments"] is None and template["actual_recovery_report"] is template["actual_recovery_handoff"] is template["actual_recovery_terminal"] is None, "original template was genuinely unbound")
    retry = copy.deepcopy(original)
    retry["idempotency_key"] = RETRY_KEY
    result = encoded(retry)
    meta = template["metadata_inverse"]
    need(meta["before_utf8"].encode() == raw["original_launch"] and meta["before"] == PINS["original_launch"] and meta["after_utf8"].encode() == result and meta["after"] == pin(result), "entire predeclared retry endpoints")
    need(meta["edits"] == [dict(path=["idempotency_key"], before=original["idempotency_key"], after=RETRY_KEY)], "only original installer idempotency changes")
    reverse = copy.deepcopy(retry)
    reverse["idempotency_key"] = original["idempotency_key"]
    need(encoded(reverse) == raw["original_launch"] and retry["stdin"].encode() == raw["original_request"], "whole original launch inverse and exact original stdin")
    proof = dict(schema="r54.unified.original-installer-recovery-binding.actual.v1", status="PASS_EXACT_RECOVERY_BOUND_ORIGINAL_INSTALLER_RETRY_ONLY", ready=True, complete_evidence_reads=reads, recovery_report=report_row, recovery_terminal=terminal, complete_preflight_read_count=len(expected_before), complete_after_read_count=len(expected_after), complete_original_fixed_inputs=1833, complete_original_closed_directories=26, committed_original_markers=3, created_exact_runtimes=3, complete_transaction_journal_records=len(journal), original_installer_launch=PINS["original_launch"], original_installer_request=PINS["original_request"], retry_launch=pin(result), changed_fields=["idempotency_key"], original_source_outer=q["outer_launch"], original_installer_executed=False, full_SOURCE_admission=None, cold_qualification=None, original32_qualification=None, full3043_qualification=None)
    return result, encoded(proof)
