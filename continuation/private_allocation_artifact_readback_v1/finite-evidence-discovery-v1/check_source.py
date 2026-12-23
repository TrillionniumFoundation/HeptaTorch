#!/usr/bin/env python3
"""SOURCE-first discovery of exact small allocation records; full admission stays blocked."""
import argparse, ast, copy, hashlib, json, os, stat, sys, traceback, types
from pathlib import Path
PINS = json.loads(r'''[{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/input.json","blob_sha":"a6b43ca27efe2c31dbb0e6adec18a0ab5b24e252","bytes":29719,"sha256":"49a7d305121da9939a9e43ab6ce49ac92c84c3cbad2fabd5dcbb91cb78a83889"},{"path":"continuation/private_allocation_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"03c98b812d1ad16b4bb87e62fa418ac6fc7df7be","bytes":80111,"sha256":"2bb996d1565dae293c1d5c0542e24a2b8fd300d52b05c72c59e9916fce86a901"},{"path":"continuation/private_allocation_artifact_readback_v1/original-artifact-metadata.json","blob_sha":"83d67aaf720f342ec6855e0db08fb712840428ea","bytes":976,"sha256":"3e1a05cfb67a5a173b3256ea08461d435c160198756cf508999bf4da17539b72"},{"path":".github/workflows/hia-nested-sub-allocation-qualification.yml","blob_sha":"8ffea0d7ff29024da003a6373ce1ca1aed2d682b","bytes":54322,"sha256":"155e49ca18287c9030bc47c651601a0f1a03bc7a440107bd456440fd825cee0b"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/gate_allocation.py","blob_sha":"21e34673d7c56523e8c8584b2bfd761d7dc50898","bytes":19230,"sha256":"9bd3a64ffd63e509f8d15ced5ee0e01132afd31b97f505363a6bf79056482197"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/run_allocation.py","blob_sha":"cdbe14ee5892e83954bc663c22c8db701cbeb3aa","bytes":31530,"sha256":"2b115c9ce93fb67a12a7b9d51f80624dcbcc369c6aa264c6c9c0f1189f52b9ca"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/supervise_private.py","blob_sha":"1a8ab71a926165915c406f60c0b7847cb451ae5b","bytes":6838,"sha256":"70fe8e441e507bdad9932a6cd0aa6df6a53040024bd76f270a1e49c55c25b9cc"},{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/read_original_failure.py","blob_sha":"d2361bce05feb1ab92b0685086ea5f17897fcb7f","bytes":35074,"sha256":"7809709eea4e70b22d353ae884cbcf0534f2b4f8919a4aff2e33d943f3110e66"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-capture.json","blob_sha":"0076c38a71a811d1c831abb9301b45548609cf7e","bytes":1643,"sha256":"10fa41ff37633dd192d9918252ec956e60cd93748583d012da19370419f6b9c6"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-intent.json","blob_sha":"9d287dfb2cbdcec14d3286f366f41442e23749e8","bytes":24221,"sha256":"ba396294906e74d49ff97acdf2c1f76a356481232b7331fb8fffec719f9ed8bc"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/root-workflow-success-and-transport-stop.json","blob_sha":"3883ce320a88432847f51e851668a3029b18d365","bytes":7930,"sha256":"5ea8059cd874a860188eb9764a04b24ff8109d13e387c4171d8b34c19b9954bf"},{"path":"continuation/private_allocation_artifact_readback_v1/input.json","blob_sha":"b5e1f9b2c3f28405b61253facd8910cca6506354","bytes":7210,"sha256":"3e45b963f75d9c16bcf31f49d4cd8491b8e948d754137edbfbe30903e5cf1301"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-design-v1/discovery-input.json","blob_sha":"15e6c47175e7bca9b74e58294c808fb6978cc6cd","bytes":29731,"sha256":"8dd792d1494781ca521f3915791133d1ec983e8ec812c5e16fcb1c7ba86641c5"},{"path":"continuation/private_allocation_artifact_readback_v1/check_source.py","blob_sha":"bddd6713a9b3c161b58ab947c65f037408509321","bytes":10956,"sha256":"c752dcc8fb7392f08cac82b6746ff6ec4305bec8499ebba83b7dde876bb289c5"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/allocation-input.json","blob_sha":"abafcb98cf10643e8412c886a85990d51e7d6e90","bytes":6543,"sha256":"963c567bcfd95facd288eca40b36fdd4258f0d754da207927aba99de3079f06c"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/build_private_probe.py","blob_sha":"fda8aa9e11623368010d3c94aad40f4f39a36217","bytes":24450,"sha256":"7bead800f7d3758c37df2ab81d56af7da85b5d66779b4749a8a9553e3c8ebb00"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/admit_private_probe.py","blob_sha":"9ff99fa530b2293190a5b5f802dcf100cee1e0eb","bytes":13481,"sha256":"81ac9c9af7950839bb1be2b273484b3bdd843bc6481298110479a0a0cd120158"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/fixture-input.json","blob_sha":"0d0e625000d3f7f1d1e5d5c881a6b05782caba9a","bytes":15422,"sha256":"c560fb546cd21988ba8c2d863ae036ee867dfeee006ae56911898e304f15a82b"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/run.py","blob_sha":"250378247834a87912017a57c82c6a71eaa71127","bytes":23759,"sha256":"64e9a1bc4571efe3389517a13ede97fbe2a893244894ecc4f6f30e371e8eb777"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"},{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"}]''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51230088484,"original_job":158241013732,"original_head":"cb43218671edf7a2019cc080233ca19c671797cc","original_workflow":".github/workflows/hia-nested-sub-allocation-qualification.yml","original_artifact":17629489027,"original_artifact_name":"nested-sub-allocation-qualification-51230088484-1","original_artifact_bytes":6842352125,"original_artifact_declared_digest":"sha256:7740fbcd279c82f76700722417a738bb46c95bbe49947956061206336f71eb98"}''')
LIMITS = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())

SCOPE = "unified4005-scalar-native/51230088484-1"
PREFIX = "continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/"
MAXIMUM_OUTPUT_BYTES = 16777216 + 24 + 64

def need(value, label):
    if not value:
        raise ValueError(label)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def expected_selection():
    rows, required = [], []
    def add(role, relative, is_json, must):
        row = dict(role=role, suffix=SCOPE + "/" + relative, json=is_json)
        if is_json:
            row.update(complete_json=True, fields=[])
        rows.append(row)
        if must:
            required.append(role)
    add("private-capacity-build", "private-capacity-build/report.json", True, True)
    maximum = "private-capacity-build/processes/11-run-private-maximum-declared-owner/"
    add("maximum-owner-capacity-terminal", maximum + "terminal.json", True, True)
    add("maximum-owner-capacity-stdout-bound", maximum + "stdout.bin", False, False)
    for side in ("a", "b"):
        base = "allocation-" + side + "/"
        for role, relative, is_json in (
                ("setup-session", "application/setup/session.json", True),
                ("setup-transport", "application/setup/transport/transport.json", True),
                ("setup-requests", "application/setup/transport/requests.frames.bin", False),
                ("setup-responses", "application/setup/transport/responses.frames.bin", False),
                ("outer-process", "process/runner.json", True),
                ("outer-stderr", "process/runner.stderr", False)):
            add(side + "-" + role, base + relative, is_json, True)
        for ordinal in range(1, 49):
            add(side + "-private-%02d" % ordinal,
                base + "application/private-processes/%02d.json" % ordinal,
                True, ordinal <= 8)
    need(len(rows) == 111 and len(required) == 30, "closed selector population")
    return rows, required

def validate_discovery_config(config):
    need(type(config) is dict, "discovery input object")
    selectors, required = expected_selection()
    need(canonical(config["selectors"]) == canonical(selectors), "all111 exact selectors and JSON modes")
    need(canonical(config["required_roles"]) == canonical(required), "all30 required complete roles")
    need(type(config["limits"]) is dict and set(config["limits"]) == set(LIMITS)
         and all(type(config["limits"][key]) is int and config["limits"][key] == value
                 for key, value in LIMITS.items()), "all original limits unchanged")
    need(config["original_scope_directory"] == SCOPE, "same original two-cold scope")
    need(config["program_identity"] == {key:PINS[0][key] for key in ("blob_sha","bytes","sha256")},
         "entire unchanged original reader")
    need(config["parent_recovery_input"] == PINS[12], "original input source path and three identities")
    need(config["status"] == "FIXED_DISCOVERY_ONLY_FULL_ORIGINAL_ADMISSION_REMAINS_BLOCKED",
         "discovery-only status")
    expected_scope = dict(
        read_only_original_run=True, original_job_log_not_refetched=True,
        whole_original_archive_download=False, whole_original_archive_digest_verified=False,
        no_native_or_Torch_reexecution=True, no_original_status_reclassification=True,
        canonical_contract_admission=False, member_transfer_request_limits_unchanged=True,
        discovery_only=True, original_gate_and_join_revalidation=False,
        original_private_capacity_admission_revalidation=False,
        small_members_not_substitutes_for_unread_large_reports=True,
        original_reader_success_would_only_mean_listed_required_members_recovered=True)
    need(canonical(config["scope"]) == canonical(expected_scope), "closed discovery claim boundary")
    blocker = config["specific_source_proven_blocker"]
    need(blocker["relative_member"] == selectors[2]["suffix"][len(SCOPE)+1:]
         and type(blocker["expected_complete_bytes"]) is int
         and blocker["expected_complete_bytes"] == MAXIMUM_OUTPUT_BYTES
         and blocker["existing_per_member_bound"] == LIMITS["max_member_bytes"]
         and blocker["excess_bytes"] == 88
         and blocker["observed_ZIP_member_metadata_not_yet_read"] is True
         and blocker["not_a_required_role_for_this_separate_discovery_only_profile"] is True,
         "source-derived maximum-output refusal is not member admission")
    return selectors, required

def regular(path, bound, expected=None):
    need(path.absolute() == path and path.resolve(strict=True) == path, "canonical whole-file path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "regular complete file inside bound")
    with path.open("rb") as stream:
        raw = stream.read(bound + 1)
        need(stream.read(1) == b"", "complete file EOF")
    after = path.lstat()
    stable = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(tuple(getattr(before,k) for k in stable) == tuple(getattr(after,k) for k in stable)
         and len(raw) == before.st_size <= bound, "whole stable physical file")
    observed = identity(raw)
    if expected is not None:
        need(observed == {key:expected[key] for key in ("blob_sha","bytes","sha256")},
             "complete file three identities")
    return raw, observed

def replay_literal_derivation(root, bodies, declared_sha256):
    path = root / PREFIX / "derivation-source.json"
    raw, pin = regular(path, 1048576)
    need(pin["sha256"] == declared_sha256, "whole executing SOURCE derivation")
    proof = json.loads(raw)
    own_raw, own_pin = regular(root / PREFIX / "check_source.py", 1048576)
    need(Path(__file__).resolve(strict=True) == root / PREFIX / "check_source.py",
         "executing checker at declared source path")
    compile(own_raw, str(root / PREFIX / "check_source.py"), "exec", dont_inherit=True, optimize=0)
    for role, before_raw, after_raw in (
            ("input", bodies[PINS[13]["path"]], bodies[PINS[1]["path"]]),
            ("checker", bodies[PINS[14]["path"]], own_raw)):
        item = proof[role]
        need(before_raw.decode("utf-8") == item["before"]["source"]
             and after_raw.decode("utf-8") == item["after"]["source"],
             "complete " + role + " derivation bodies")
        need(identity(before_raw) == {k:item["before"]["pin"][k] for k in ("blob_sha","bytes","sha256")}
             and identity(after_raw) == {k:item["after"]["pin"][k] for k in ("blob_sha","bytes","sha256")},
             "complete " + role + " derivation identities")
        current = before_raw.decode("utf-8")
        for edit in item["ordered_literal_edits"]:
            need(current.count(edit["before"]) == 1, "unique forward " + role + " literal")
            current = current.replace(edit["before"], edit["after"])
        need(current.encode("utf-8") == after_raw, "whole forward " + role)
        for edit in reversed(item["ordered_literal_edits"]):
            need(current.count(edit["after"]) == 1, "unique inverse " + role + " literal")
            current = current.replace(edit["after"], edit["before"])
        need(current.encode("utf-8") == before_raw, "whole inverse " + role)
    return dict(derivation=pin, executing_checker=own_pin,
                input_literal_edits=len(proof["input"]["ordered_literal_edits"]),
                checker_literal_edits=len(proof["checker"]["ordered_literal_edits"]),
                complete_forward_inverse=True)

def recorded_original_metadata(bodies):
    artifacts = json.loads(bodies[PINS[3]["path"]])
    need(artifacts["total_count"] == 1 and len(artifacts["artifacts"]) == 1, "one recorded original artifact")
    artifact = artifacts["artifacts"][0]
    need(artifact["id"] == EXPECTED["original_artifact"]
         and artifact["name"] == EXPECTED["original_artifact_name"]
         and artifact["size_in_bytes"] == EXPECTED["original_artifact_bytes"]
         and artifact["digest"] == EXPECTED["original_artifact_declared_digest"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == EXPECTED["original_run"]
         and artifact["workflow_run"]["head_sha"] == EXPECTED["original_head"],
         "recorded original artifact tuple")
    state = json.loads(bodies[PINS[11]["path"]])
    need(state["run_id"] == EXPECTED["original_run"]
         and state["job_id"] == EXPECTED["original_job"]
         and state["head"] == EXPECTED["original_head"]
         and state["workflow"] == EXPECTED["original_workflow"]
         and state["run_conclusion"] == state["job_conclusion"] == "success"
         and state["terminal_log_status"] == "TERMINAL_LOG_TOOL_FAILURE_STOP"
         and state["terminal_capture_attempts"] == 1
         and state["automatic_log_retry_allowed"] is False
         and state["complete_native_output_independently_read"] is False,
         "recorded completed job and mandatory terminal transport stop")
    return dict(artifact=PINS[3], original_workflow_status=PINS[11],
                original_success_is_metadata_only=True, no_original_log_GET=True)

def selector_controls(config):
    checks = []
    validate_discovery_config(config)
    checks.append(dict(name="all111-selectors-and30-required-exact", status="PASS"))
    mutations = [
        ("duplicate-role", lambda x:x["selectors"][1].update(role=x["selectors"][0]["role"])),
        ("duplicate-suffix", lambda x:x["selectors"][1].update(suffix=x["selectors"][0]["suffix"])),
        ("other-original-scope", lambda x:x["selectors"][3].update(suffix=x["selectors"][3]["suffix"].replace("51230088484","51230088485"))),
        ("missing-required-selector", lambda x:x["selectors"].pop(3)),
        ("missing-last-bounded-private-slot", lambda x:x["selectors"].pop()),
        ("required-list-missing-role", lambda x:x["required_roles"].pop()),
        ("oversized-output-required", lambda x:x["required_roles"].append("maximum-owner-capacity-stdout-bound")),
        ("incomplete-json-projection", lambda x:x["selectors"][0].update(complete_json=False)),
        ("binary-misclassified-as-json", lambda x:x["selectors"][5].update(json=True)),
        ("integer-is-not-json-boolean", lambda x:x["selectors"][0].update(json=1)),
        ("member-limit-relaxed", lambda x:x["limits"].update(max_member_bytes=16777304)),
        ("selected-limit-relaxed", lambda x:x["limits"].update(max_selected_bytes=67108865)),
        ("transfer-limit-relaxed", lambda x:x["limits"].update(max_transferred_bytes=134217729)),
        ("request-limit-relaxed", lambda x:x["limits"].update(max_requests=257)),
        ("qualification-claim-enabled", lambda x:x["scope"].update(canonical_contract_admission=True)),
        ("source-input-misnamed-as-output", lambda x:x["parent_recovery_input"].update(path="continuation/private_allocation_artifact_readback_v1/complete-input.json"))]
    for name, mutate in mutations:
        changed = copy.deepcopy(config)
        mutate(changed)
        try:
            validate_discovery_config(changed)
        except (ValueError, KeyError, TypeError):
            checks.append(dict(name=name, status="PASS_REFUSAL"))
        else:
            raise AssertionError("changed discovery contract accepted: " + name)
    need(len(checks) == 17, "one positive and16 exact-selector refusal controls")
    return checks

def verify_discovery(recovery, config, module):
    import zlib
    recovery = recovery.absolute()
    need(recovery.resolve(strict=True) == recovery and recovery.is_dir(), "canonical existing recovery")
    raw, report_pin = regular(recovery / "diagnostic-report.json", LIMITS["max_selected_bytes"] + 1048576)
    report = json.loads(raw)
    need(report["schema"] == "heptatorch.private-allocation-original-artifact-readback.v1"
         and report["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
         and report["error"] is None
         and report["actual_native_executed"] is False and report["actual_Torch"] is False
         and report["original_native_reexecuted"] is False
         and report["original_archive_complete_digest_verified"] is False
         and report["original_qualification_granted"] is False,
         "original reader success admits only complete required members")
    saved_input, unused = regular(recovery / "complete-input.json", 1048576, report["input"])
    need(identity(saved_input) == {k:PINS[1][k] for k in ("blob_sha","bytes","sha256")}
         and canonical(json.loads(saved_input)) == canonical(config), "same complete discovery input")
    control_raw, unused = regular(recovery / "source-controls.json", 1048576, report["controls"])
    original_controls = json.loads(control_raw)
    need(original_controls["status"] == "PASS" and len(original_controls["checks"]) == 12
         and original_controls["actual_CPython"] is True and original_controls["actual_HTTP"] is False,
         "reader retained complete original12 SOURCE controls")
    index_raw, unused = regular(recovery / "selection-index.json", 1048576, report["original_member_index"])
    index = json.loads(index_raw)
    selectors, required = validate_discovery_config(config)
    rows = report["members"]
    need(type(rows) is list and len(rows) == len(selectors)
         and len(index["complete_requested_metadata"]) == len(selectors)
         and index["archive_members"] == report["archive_members"] <= LIMITS["max_archive_members"],
         "one full111-row member index and result population")
    attempted = complete = 0
    retained = []
    for selector, row, metadata in zip(selectors, rows, index["complete_requested_metadata"]):
        need(row["role"] == metadata["role"] == selector["role"]
             and row["requested_suffix"] == metadata["requested_suffix"] == selector["suffix"]
             and canonical({key:row[key] for key in metadata}) == canonical(metadata),
             "row preserves exact original selected ZIP metadata")
        need(row["attempted_selected_bytes_before"] == attempted, "one shared selected-byte budget")
        if row["role"] == "maximum-owner-capacity-stdout-bound":
            need(row["present"] is True and row["status"] == "NOT_READ_METADATA_BOUND"
                 and row["original_bytes"] == MAXIMUM_OUTPUT_BYTES
                 and "original member size outside fixed bound" in row["refusal_reasons"]
                 and row["attempted_member_read"] is False and row["attempted_member_bytes"] == 0
                 and row["complete_member_read"] is False and "retained" not in row,
                 "complete maximum-output metadata refusal remains unread")
            continue
        if row["status"] == "ABSENT_IN_ORIGINAL_ARCHIVE":
            need(row["present"] is False and row["role"] not in required
                 and row["attempted_member_read"] is False and row["attempted_member_bytes"] == 0
                 and row["complete_member_read"] is False and "retained" not in row,
                 "only nonrequired unused private ordinals may be absent")
            continue
        need(row["status"] == "COMPLETE_ORIGINAL_MEMBER" and row["present"] is True
             and row["attempted_member_read"] is True and row["complete_member_read"] is True
             and row["attempted_member_bytes"] == row["original_bytes"]
             and row["encrypted"] is False and row["is_directory"] is False
             and row["compression_method"] in (0, 8)
             and 0 <= row["compressed_bytes"] <= LIMITS["max_member_bytes"],
             "every present small member is complete; any read or bound failure is fatal")
        attempted += row["original_bytes"]
        need(row["attempted_selected_bytes_after"] == attempted <= LIMITS["max_selected_bytes"],
             "all attempted selected bytes remain charged")
        basename = row["role"] + (".json" if selector["json"] else ".bin")
        need(row["retained"]["path"] == basename, "closed retained member basename")
        member_raw, member_pin = regular(recovery / basename, LIMITS["max_member_bytes"], row["retained"])
        need(len(member_raw) == row["original_bytes"]
             and (zlib.crc32(member_raw) & 0xffffffff) == row["zip_crc32"], "whole local member and original ZIP CRC")
        if selector["json"]:
            value = json.loads(member_raw)
            need(type(value) is dict and canonical(value) == canonical(row["diagnostic_projection"]),
                 "complete JSON projection matches entire saved original member")
        complete += len(member_raw)
        retained.append(dict(role=row["role"], archive_path=row["archive_path"],
                             retained=row["retained"], zip_crc32=row["zip_crc32"],
                             actual_complete_local_read=True))
    need(attempted == report["attempted_selected_bytes"] and complete == report["complete_selected_bytes"]
         and attempted == complete <= LIMITS["max_selected_bytes"], "whole shared selected-budget ledger")
    complete_roles = {row["role"] for row in retained}
    need(set(required) <= complete_roles, "all30 required whole members physically verified")
    counts = {}
    for side in ("a", "b"):
        private = [row for row in rows if row["role"].startswith(side + "-private-")]
        present = [int(row["role"].rsplit("-", 1)[1]) for row in private if row["present"]]
        need(8 <= len(present) <= 48 and present == list(range(1, len(present)+1)),
             "all actual private ordinals form one complete bounded sequence")
        for row in private:
            if row["present"]:
                need(type(row["diagnostic_projection"]["ordinal"]) is int
                     and row["diagnostic_projection"]["ordinal"] == int(row["role"].rsplit("-",1)[1]),
                     "original private receipt ordinal matches exact selected filename")
        counts[side] = len(present)
    attempts = report["complete_HTTP_range_attempts"]
    need(type(attempts) is list and report["HTTP_attempt_count"] == len(attempts) <= LIMITS["max_requests"]
         and report["HTTP_budget_includes_failed_attempts"] is True
         and report["transferred_bytes_are_confirmed_successes_only"] is True
         and all(row["status"] == "CONFIRMED_COMPLETE_RANGE" for row in attempts),
         "same complete no-retry HTTP attempt ledger")
    requested = sum(row["requested_range_bytes"] for row in attempts)
    reserved = sum(row["reserved_response_read_bytes"] for row in attempts)
    need(requested == report["requested_HTTP_range_bytes"] == report["actual_archive_bytes_transferred"]
         and reserved == report["reserved_HTTP_response_read_bytes"] <= LIMITS["max_transferred_bytes"]
         and all(row["reserved_response_read_bytes"] == row["requested_range_bytes"]+1
                 and row["reserved_response_read_bytes"] <= LIMITS["max_single_range_bytes"] for row in attempts),
         "original per-request and total response reservations remain charged")
    return dict(complete_original_reader_report=report_pin,
                complete_original_members=retained, complete_required_member_count=len(required),
                complete_member_count=len(retained), actual_private_process_counts=counts,
                explicit_maximum_output_refusal=rows[2], attempted_selected_bytes=attempted,
                complete_selected_bytes=complete, reserved_HTTP_response_read_bytes=reserved,
                remaining_selected_bytes=LIMITS["max_selected_bytes"]-attempted,
                remaining_reserved_HTTP_bytes=LIMITS["max_transferred_bytes"]-reserved,
                original_limits=dict(LIMITS), original_full_admission_remains_blocked=True,
                original_gate_revalidated=False, original_private_capacity_admission_revalidated=False,
                original_two_cold_join_revalidated=False, original_qualification_granted=False,
                later_member_recovery_must_share_the_existing_budget=True)

SMALL_ROLE_SOURCE_GUARDS = json.loads(r'''[{"index":4,"fragments":["      MSE4005_SCOPE: ${{ github.workspace }}/build/unified4005-scalar-native/${{ github.run_id }}-${{ github.run_attempt }}","--output \"$MSE4005_SCOPE/allocation-a\"","--output \"$MSE4005_SCOPE/allocation-b\"","--private-probe-build \"$MSE4005_SCOPE/private-capacity-build\""]},{"index":5,"fragments":["    process_dir = output / \"process\"","    application = output / \"application\"","C.regular(process_dir/\"runner.stderr\")"]},{"index":6,"fragments":["MAX_PROCESSES = 48","MAX_OWNER = 16777216","self.output / \"private-processes\" / (\"%02d.json\" % ordinal)","native_run.Run(binary, output / \"setup\", wire, observer, HIGH_AS)"]},{"index":7,"fragments":["    output = scope / \"private-capacity-build\""]},{"index":16,"fragments":["MAX_OWNER = 16777216","CAPACITY = 64","HEADER = 24","OUTPUT = MAX_OWNER + HEADER + CAPACITY","directory = self.output / \"processes\" / label","write_json(directory / \"terminal.json\", row)","(directory / \"stdout.bin\").write_bytes(stdout)"]},{"index":17,"fragments":["\"11-run-private-maximum-declared-owner\""]},{"index":20,"fragments":["self.output / \"owner-cas\" / (pin[\"sha256\"] + \".bin\")","C.write(self.output / \"session.json\", report)"]},{"index":21,"fragments":["self.requests=(self.directory/'requests.frames.bin').open('wb')","self.responses=(self.directory/'responses.frames.bin').open('wb')","(self.directory/'transport.json').write_text"]}]''')

def small_role_provenance(bodies):
    rows = []
    for item in SMALL_ROLE_SOURCE_GUARDS:
        pin = PINS[item["index"]]
        body = bodies[pin["path"]].decode("utf-8")
        need(all(fragment in body for fragment in item["fragments"]),
             "complete original producer path and limit anchors")
        rows.append(dict(source=pin, complete_original_source_read=True,
                         exact_unchanged_fragments=item["fragments"]))
    allocation_input = json.loads(bodies[PINS[15]["path"]])
    need(allocation_input["program"]["path"] == PINS[6]["path"]
         and allocation_input["program"]["sha256"] == PINS[6]["sha256"],
         "original fixed allocation driver is the path producer")
    need(MAXIMUM_OUTPUT_BYTES == 16777304
         and MAXIMUM_OUTPUT_BYTES - LIMITS["max_member_bytes"] == 88,
         "declared maximum-output whole-member obstruction remains")
    return rows

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--derivation-sha256",required=True)
    parser.add_argument("--recovery",type=Path)
    args=parser.parse_args()
    assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not os.environ.get("GH_TOKEN")
    root=args.repository.resolve(strict=True)
    output=args.output.absolute()
    assert output.resolve()==output and not output.exists()
    output.mkdir(parents=True)
    report=dict(schema=("heptatorch.private-allocation-finite-discovery.readback.v1" if args.recovery
                        else "heptatorch.private-allocation-finite-discovery.SOURCE.v1"),status="FAIL",
                actual_CPython=True,actual_HTTP=False,actual_native=False,actual_Torch=False,
                original_qualification_granted=False,original_full_admission_remains_blocked=True,
                complete_source_inputs=[],controls=[],error=None)
    report_name = "discovery-report.json" if args.recovery else "source-report.json"
    module = None
    primary=None
    try:
        bodies={}
        for pin in PINS:
            path=root/pin["path"]
            assert path.resolve(strict=True)==path
            before=path.lstat()
            assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_size==pin["bytes"]<=1048576
            raw=path.read_bytes()
            assert identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
            after=path.lstat()
            stable=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
            assert tuple(getattr(before,k) for k in stable)==tuple(getattr(after,k) for k in stable)
            if path.suffix==".py":
                compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
            bodies[pin["path"]]=raw
            report["complete_source_inputs"].append(pin)
        report["complete_literal_derivation"] = replay_literal_derivation(root,bodies,args.derivation_sha256)
        report["recorded_original_metadata"] = recorded_original_metadata(bodies)
        report["small_role_producer_sources"] = small_role_provenance(bodies)
        proof=json.loads(bodies[PINS[2]["path"]])
        old=bodies[proof["before"]["pin"]["path"]].decode("utf-8")
        new=bodies[PINS[0]["path"]].decode("utf-8")
        assert old==proof["before"]["source"] and new==proof["after"]["source"]
        current=old
        for edit in proof["ordered_literal_edits"]:
            assert current.count(edit["before"])==1
            current=current.replace(edit["before"],edit["after"])
        assert current==new
        for edit in reversed(proof["ordered_literal_edits"]):
            assert current.count(edit["after"])==1
            current=current.replace(edit["after"],edit["before"])
        assert current==old
        old_ast,new_ast=ast.parse(old),ast.parse(new)
        old_defs={n.name:ast.get_source_segment(old,n) for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        new_defs={n.name:ast.get_source_segment(new,n) for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        assert old_defs.keys()==new_defs.keys()
        protected=[name for name in old_defs if name not in ("admit_original","main")]
        assert all(old_defs[name]==new_defs[name] for name in protected)
        report["unchanged_complete_functions_and_classes"]=protected
        config=json.loads(bodies[PINS[1]["path"]])
        assert config["limits"]==LIMITS
        assert config["program_identity"]==identity(new.encode())
        validate_discovery_config(config)
        original_config = json.loads(bodies[PINS[12]["path"]])
        assert config["limits"] == original_config["limits"] == LIMITS
        assert all(type(config[k]) is type(v) and config[k] == v for k,v in EXPECTED.items())
        module=types.ModuleType("exact_private_allocation_original_reader")
        module.__file__=str(root/PINS[0]["path"])
        exec(compile(new,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
        module.admit_original(config)
        if args.recovery is not None:
            report["complete_discovery_verification"] = verify_discovery(args.recovery,config,module)
            for pin in PINS:
                regular(root/pin["path"],1048576,pin)
            report.update(status="PASS_COMPLETE_SMALL_ORIGINAL_MEMBERS_DISCOVERED_FULL_ADMISSION_BLOCKED",
                          whole_source_input_count=len(PINS),all_source_inputs_unchanged=True)
            return
        report["controls"].append(dict(name="fixed-completed-run-tuple",status="PASS"))
        for key,value in EXPECTED.items():
            changed=copy.deepcopy(config)
            changed[key]=value+1 if type(value) is int else value+"-changed"
            try:
                module.admit_original(changed)
            except ValueError:
                report["controls"].append(dict(name="wrong-"+key,status="PASS_REFUSAL"))
            else:
                raise AssertionError("changed exact tuple accepted: "+key)
        for key in ("original_run","original_job","original_artifact","original_artifact_bytes"):
            changed=copy.deepcopy(config)
            changed[key]=True
            try:
                module.admit_original(changed)
            except ValueError:
                report["controls"].append(dict(name="bool-is-not-integer-"+key,status="PASS_REFUSAL"))
            else:
                raise AssertionError("bool target accepted")
        for case in (None,[],{},{"original_run":51230088484}):
            try:
                module.admit_original(case)
            except ValueError:
                report["controls"].append(dict(name="incomplete-config-"+str(len(report["controls"])),status="PASS_REFUSAL"))
            else:
                raise AssertionError("incomplete fixed tuple accepted")
        assert len(report["controls"]) == 18
        report["complete_selector_controls"] = selector_controls(config)
        controls=module.selftest(config["limits"])
        assert controls["status"]=="PASS" and controls["actual_CPython"] is True and controls["actual_HTTP"] is False
        assert len(controls["checks"]) == 12
        assert sum(row["status"] == "PASS" for row in controls["checks"]) == 5
        assert sum(row["status"] == "REJECTED" for row in controls["checks"]) == 7
        report["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]=controls
        for pin in PINS:
            assert identity((root/pin["path"]).read_bytes())=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
        report.update(status="PASS_PRIVATE_ALLOCATION_FINITE_DISCOVERY_SOURCE_ONLY",
                      exact_target_controls=len(report["controls"]),whole_source_input_count=len(PINS),
                      original_range_controls=len(controls["checks"]),
                      exact_selector_controls=len(report["complete_selector_controls"]),
                      required_complete_member_count=30,selector_count=111,
                      compiled_fixed_python_count=sum(pin["path"].endswith(".py") for pin in PINS)+1,
                      whole_forward_inverse=True,all_source_inputs_unchanged=True)
    except BaseException:
        primary=sys.exc_info()[1]
        report["error"]=traceback.format_exc()
    finally:
        raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (output/report_name).open("xb") as stream:
            assert stream.write(raw)==len(raw)
        assert (output/report_name).read_bytes()==raw
        if module is not None and len(raw) <= 1048576:
            module.emit_file(output/report_name)
        print(json.dumps(dict(status=report["status"],source_report=identity(raw),
                             target_controls=report.get("exact_target_controls"),
                             range_controls=report.get("original_range_controls")),sort_keys=True),flush=True)
    if primary is not None:
        raise primary
if __name__=="__main__":
    main()
