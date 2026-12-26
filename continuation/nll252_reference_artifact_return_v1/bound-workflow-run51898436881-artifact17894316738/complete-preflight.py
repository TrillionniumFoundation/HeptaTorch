import hashlib, json, os, pathlib, re, stat, sys
assert sys.platform == "linux" and sys.implementation.name == "cpython"
assert sys.version_info[:2] == (3, 12) and __debug__
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.optimize == 0
workspace = pathlib.Path(os.environ["GITHUB_WORKSPACE"])
assert workspace.is_absolute() and workspace.resolve(strict=True) == workspace
repository = workspace / "return-package"
assert repository.resolve(strict=True) == repository and pathlib.Path.cwd().resolve(strict=True) == repository
PROGRAM = json.loads(r'''{"path":"continuation/nll252_reference_artifact_return_v1/return_artifact.py","blob_sha":"69b0b8aae3e88ef986c0e713399a37a630a326f1","bytes":84504,"sha256":"3413f52e1135a9f36164612365bc493b9009e9ad46824aabe3f7095995b4551f"}''')
INPUT = json.loads(r'''{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/bound-consumer-input.json","blob_sha":"2c1bb61035ce790a41e430fa4974aaa81aadb612","bytes":10469,"sha256":"d5f157dda8d0b1547e16ff672ca275982e1da7d124e66bc4ab43c288d3b70b78"}''')
FIXED_AUTHORITIES = json.loads(r'''{"reference_input":{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},"plan":{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},"wheel_anchor":{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"}}''')
RUNTIME_PINS = json.loads(r'''[{"path":"continuation/nll252_reference_artifact_return_v1/return_artifact.py","blob_sha":"69b0b8aae3e88ef986c0e713399a37a630a326f1","bytes":84504,"sha256":"3413f52e1135a9f36164612365bc493b9009e9ad46824aabe3f7095995b4551f"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/bound-consumer-input.json","blob_sha":"2c1bb61035ce790a41e430fa4974aaa81aadb612","bytes":10469,"sha256":"d5f157dda8d0b1547e16ff672ca275982e1da7d124e66bc4ab43c288d3b70b78"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/registered-original-artifact.json","blob_sha":"19a101b3c03e94cb20d62d9331383535daa1d1bd","bytes":3117,"sha256":"0bcea8ea1a7fce1219687dc832da5ea651d3e047423610084824900a87821d0c"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-run.json","blob_sha":"49151587f476427e7ff031881d934e81618a4759","bytes":13755,"sha256":"67d7106be95306bc72c97d37978213323f92765f06afdf1471e0b9043b19141b"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-jobs.json","blob_sha":"f11fdc36620de9e0776ff789f99c014be0176735","bytes":3626,"sha256":"7f5ce6e33a5c74574addec13a1955bf1b16f7fe954a4b81db5022f9e0881fd53"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-artifact-object-raw-projection.json","blob_sha":"56458851d7d7b53949eba3748a5e2a692ff3045d","bytes":759,"sha256":"3203652921f7de60ecb1bf4bbc050ceb5319d36f25ede4107b01c331defd07cc"},{"path":"continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/root-reference-log-readback-v1/documents/0011/payload.json","blob_sha":"caff7adfea74c512ed95497374376e1ddb24a773","bytes":1336,"sha256":"ab06127ccf32cfe26bb4c39ffa88a7069a2427f4e8f010fda4fd6f175f7bca06"},{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"}]''')
ARTIFACT_LIST = json.loads(r'''{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-artifacts-list.json","blob_sha":"984b95cdb1b25c9c7188fe4bacdbab08eb0e19d3","bytes":791,"sha256":"34d3f60595e05e888a6bde365ef0dc3926c3611ddd10c6c3ba9dbba9d090914d"}''')
ARTIFACT_PROJECTION_PROOF = json.loads(r'''{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/artifact-object-projection-proof.json","blob_sha":"4f03022a9c9acb9bae0720057cf0fdc01e5d72e4","bytes":1914,"sha256":"0a90637b1ebff1d6ee3efb1a408d44f71aa283accf48705d879f1d2734001de2"}''')
ARTIFACT_METADATA_ADMISSION_PINS = json.loads(r'''[{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-artifacts-list.json","blob_sha":"984b95cdb1b25c9c7188fe4bacdbab08eb0e19d3","bytes":791,"sha256":"34d3f60595e05e888a6bde365ef0dc3926c3611ddd10c6c3ba9dbba9d090914d"},{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/artifact-object-projection-proof.json","blob_sha":"4f03022a9c9acb9bae0720057cf0fdc01e5d72e4","bytes":1914,"sha256":"0a90637b1ebff1d6ee3efb1a408d44f71aa283accf48705d879f1d2734001de2"}]''')
FINITE_INPUT = json.loads(r'''{"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/input-pending-capture.json","blob_sha":"7e29fe615559473e2452cd9f05c99fb7965f173e","bytes":7989,"sha256":"216519af6ae95c8797218814803231701ff0c75a63239a3dd91b55b444e3a8d9"}''')
FINITE_TARGET = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51898436809,"run_attempt":1,"job_id":160455982035,"head_sha":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","workflow_path":".github/workflows/hia-nll252-reference-artifact-return-finite-tests.yml","job_name":"reference-artifact-finite","workflow_name":"HIA NLL252 reference artifact twelve finite storage tests","capture_prefix":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982035/"}''')
FINITE_METHODS = json.loads(r'''["test_01_unbound_rejected_before_token_clock_network_output","test_02_fixed_source_and_unchanged_packet_functions","test_03_metadata_origin_and_mandatory_digest","test_04_one_archive_GET_and_no_storage_Authorization","test_05_outer_ZIP_three_whole_members_and_CRC","test_06_ZIP_duplicate_path_symlink_and_method_rejected","test_07_complete_PAX_tar_empty_and_large_stream","test_08_tar_order_duplicate_link_path_and_unknown_rejected","test_09_gzip_CRC_truncation_trailing_and_decoded_bounds","test_10_original_INDEX_projection_raw_vs_descriptor_domains","test_11_exact_UTF8_base64_empty_and_integer_lexemes","test_12_atomic_total_console_bound_and_partial_write_retention"]''')
FINITE_SOURCE_PINS = json.loads(r'''{"program":{"path":"continuation/nll252_reference_artifact_return_v1/return_artifact.py","blob_sha":"69b0b8aae3e88ef986c0e713399a37a630a326f1","bytes":84504,"sha256":"3413f52e1135a9f36164612365bc493b9009e9ad46824aabe3f7095995b4551f"},"template":{"path":"continuation/nll252_reference_artifact_return_v1/input-unbound-template.json","blob_sha":"b0850c5802b5609ab2bd5f3aacd3af556f5f0038","bytes":9110,"sha256":"28e3a4ddd144e6a2e05cdb8ef317245c1fc1e7d29985127382124d6ae4df0b53"},"packet_source":{"path":"continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py","blob_sha":"1475a28a52cc6cbd8163d615e75babe02cd52357","bytes":46845,"sha256":"038d1ced5325dfeeedba5e4fcf8a6ccfd4f91a84ddf6cf91f0958f3e318ad207"}}''')
FINITE_GATES = ["complete_terminal","finite_JSON_unique","finite_JSON_complete","finite_JSON_safe_numeric_tokens","twelve_method_diagnostics","summary","OK","no_failed_diagnostic","complete_group_boundaries","no_malformed_JSON","completed_run","completed_job","successful_run","successful_job","exactly_one_finite_step","completed_finite_step","successful_finite_step"]
# Explicitly UNBOUND; no invented capture, result identity, artifact or original metadata.
FINITE_PASS_METADATA = json.loads(r'''{"identity":{"blob_sha":"7f9acfde9d22b6e09f856965a2fc5e63de6a4da6","bytes":124015,"sha256":"8a142d67610eff6a36a528e152920013c8a2224e3ca9e4752f520415d55040b6"},"storage":"complete-UTF8-parts","manifest":{"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/complete-result-metadata.json.complete-manifest.json","blob_sha":"bd471d849ec52adedc9fdd2be10dbfddf2576259","bytes":951,"sha256":"fa819daf09211076c0eaaed7c2ecaf53a633abc8a4b0a98ed1962df5bd2705e0"},"parts":[{"ordinal":0,"byte_offset":0,"pin":{"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/complete-result-metadata.json.parts/0000.txt","blob_sha":"7f9acfde9d22b6e09f856965a2fc5e63de6a4da6","bytes":124015,"sha256":"8a142d67610eff6a36a528e152920013c8a2224e3ca9e4752f520415d55040b6"}}]}''')
FINITE_ADMISSION_PINS = json.loads(r'''[{"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/complete-result-metadata.json.complete-manifest.json","blob_sha":"bd471d849ec52adedc9fdd2be10dbfddf2576259","bytes":951,"sha256":"fa819daf09211076c0eaaed7c2ecaf53a633abc8a4b0a98ed1962df5bd2705e0"},{"path":"continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/complete-result-metadata.json.parts/0000.txt","blob_sha":"7f9acfde9d22b6e09f856965a2fc5e63de6a4da6","bytes":124015,"sha256":"8a142d67610eff6a36a528e152920013c8a2224e3ca9e4752f520415d55040b6"}]''')
FINITE_LOGICAL_PATH = "continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/complete-result-metadata.json"
IDS = ("blob_sha", "bytes", "sha256")
MAX_SOURCE = 16777216
MAX_ADMISSION = 2097152

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def exact_pin(pin):
    assert type(pin) is dict and set(pin) == {"path", *IDS}
    path = pin["path"]
    assert type(path) is str and path and not path.startswith("/") and "\\" not in path and "\0" not in path
    assert all(part not in ("", ".", "..") for part in path.split("/"))
    assert type(pin["bytes"]) is int and 0 <= pin["bytes"] <= MAX_SOURCE
    assert type(pin["blob_sha"]) is str and re.fullmatch("[0-9a-f]{40}", pin["blob_sha"])
    assert type(pin["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", pin["sha256"])
    return pin

def whole(pin, maximum=MAX_SOURCE):
    exact_pin(pin)
    assert pin["bytes"] <= maximum
    path = repository / pin["path"]
    assert not path.is_symlink() and path.resolve(strict=True) == path
    before = path.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"]
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
    assert all(getattr(before, key) == getattr(after, key) for key in fields)
    observed = identity(raw)
    assert all(observed[key] == pin[key] for key in IDS), "complete source identity; no truncated wheel anchor"
    return raw

input_raw = whole(INPUT)
value = json.loads(input_raw)
if value.get("binding_status") != "BOUND_REAL_METADATA":
    raise SystemExit("UNBOUND: genuine original run/jobs/artifact raw metadata and RETENTION are required; consumer not invoked")
if FINITE_PASS_METADATA is None:
    raise SystemExit("UNBOUND: complete actual artifact12 PASS metadata is required; consumer not invoked")
assert value["schema"] == "heptatorch.nll252.fixed-reference-artifact-return.v1.input"
assert value["program"] == PROGRAM
assert {name:value["policy"][name] for name in FIXED_AUTHORITIES} == FIXED_AUTHORITIES
assert type(RUNTIME_PINS) is list and len(RUNTIME_PINS) == 10
runtime = {}
for pin in RUNTIME_PINS:
    exact_pin(pin)
    assert pin["path"] not in runtime
    runtime[pin["path"]] = pin
raws = {path:whole(pin) for path,pin in runtime.items()}
assert INPUT["path"] in raws and raws[INPUT["path"]] == input_raw
registration_pin = exact_pin(value["registration_source"])
assert runtime.get(registration_pin["path"]) == registration_pin
registration = json.loads(raws[registration_pin["path"]])
assert set(registration) == {"schema","repository","target","artifact","reference_authorities","metadata_source_pins","qualification_claimed"}
assert registration["schema"] == "heptatorch.nll252.fixed-reference-artifact-return.v1.actual-original-binding"
assert registration["repository"] == "TrillionniumFoundation/HeptaTorch"
assert registration["target"] == value["target"] and registration["artifact"] == value["artifact"]
assert registration["qualification_claimed"] is False
metadata_pins = registration["metadata_source_pins"]
assert type(metadata_pins) is dict and set(metadata_pins) == {"run","jobs","artifact"}
expected = [PROGRAM,INPUT,registration_pin] + [exact_pin(metadata_pins[k]) for k in ("run","jobs","artifact")]
expected += [exact_pin(value["retention_receipt_source"])] + list(FIXED_AUTHORITIES.values())
assert len(expected) == 10 and len({pin["path"] for pin in expected}) == 10
assert runtime == {pin["path"]:pin for pin in expected}, "exact consumer ten-source path and pin closure"
# Run and jobs are complete original API response bytes. The artifact is the exact full
# object byte span from the original complete list response verified below. Parsing never
# replaces these originals; no individual-artifact endpoint response is invented.
metadata = {kind:json.loads(raws[metadata_pins[kind]["path"]]) for kind in ("run","jobs","artifact")}
assert metadata["jobs"]["total_count"] == 1 and len(metadata["jobs"]["jobs"]) == 1
assert metadata["jobs"]["jobs"][0]["id"] == value["target"]["job_id"]
assert metadata["run"]["status"] == "completed" and metadata["jobs"]["jobs"][0]["status"] == "completed"
assert metadata["run"]["conclusion"] == value["target"]["run_conclusion"]
assert metadata["jobs"]["jobs"][0]["conclusion"] == value["target"]["job_conclusion"]
# These two workflow-only admission sources do not expand the consumer's ten-source runtime.
assert ARTIFACT_METADATA_ADMISSION_PINS == [ARTIFACT_LIST, ARTIFACT_PROJECTION_PROOF]
assert len({pin["path"] for pin in ARTIFACT_METADATA_ADMISSION_PINS}) == 2
assert all(pin["path"] not in runtime for pin in ARTIFACT_METADATA_ADMISSION_PINS)
list_raw = whole(ARTIFACT_LIST, MAX_ADMISSION)
proof_raw = whole(ARTIFACT_PROJECTION_PROOF, MAX_ADMISSION)
projection = json.loads(proof_raw)
assert projection["schema"] == "heptatorch.reference-artifact.complete-original-list-object-projection.v1"
assert projection["status"] == "EXACT_ORIGINAL_ARTIFACT_OBJECT_BYTE_SPAN"
assert projection["whole_original_API_response"] == ARTIFACT_LIST
assert projection["object"] == metadata_pins["artifact"]
assert projection["source_url"] == "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/%d/artifacts?per_page=100" % value["target"]["run_id"]
assert projection["raw_object_reencoded"] is False and projection["object_is_complete"] is True
assert projection["whole_parent_preserved"] is True
assert projection["independent_individual_endpoint_response_observed"] is False
assert projection["unsupported_individual_endpoint"]["retry_or_endpoint_bypass"] is False
selection, span = projection["selection"], projection["span"]
assert set(selection) == {"total_count","array_length","artifact_id","artifact_name","root_key","ordinal"}
assert selection["root_key"] == "artifacts" and type(selection["ordinal"]) is int and selection["ordinal"] == 0
assert type(selection["total_count"]) is int and type(selection["array_length"]) is int
assert selection["total_count"] == selection["array_length"] == 1
assert selection["artifact_id"] == value["artifact"]["id"] and selection["artifact_name"] == value["artifact"]["name"]
assert set(span) == {"start_utf16","end_utf16","start_byte","end_byte","bytes"}
assert all(type(span[key]) is int and span[key] >= 0 for key in span)
start, end = span["start_byte"], span["end_byte"]
assert 0 <= start < end <= len(list_raw) and span["bytes"] == end - start
artifact_object_raw = raws[metadata_pins["artifact"]["path"]]
assert list_raw[start:end] == artifact_object_raw
assert len(artifact_object_raw) == metadata_pins["artifact"]["bytes"] == span["bytes"]
assert list_raw.count(artifact_object_raw) == 1
assert len(list_raw[:start].decode("utf-8").encode("utf-16-le")) // 2 == span["start_utf16"]
assert len(list_raw[:end].decode("utf-8").encode("utf-16-le")) // 2 == span["end_utf16"]
artifact_list = json.loads(list_raw)
assert type(artifact_list) is dict and set(artifact_list) == {"total_count","artifacts"}
assert type(artifact_list["total_count"]) is int and artifact_list["total_count"] == 1
assert type(artifact_list["artifacts"]) is list and len(artifact_list["artifacts"]) == 1
assert type(artifact_list["artifacts"][0]) is dict and artifact_list["artifacts"][0] == metadata["artifact"]
assert metadata["artifact"]["id"] == value["artifact"]["id"] and metadata["artifact"]["name"] == value["artifact"]["name"]
assert metadata["artifact"]["size_in_bytes"] == value["artifact"]["bytes"]
assert metadata["artifact"]["digest"] == "sha256:" + value["artifact"]["sha256"]
assert metadata["artifact"]["expired"] is False
assert metadata["artifact"]["workflow_run"]["id"] == value["target"]["run_id"]
assert metadata["artifact"]["workflow_run"]["head_sha"] == value["target"]["head_sha"]

retention_pin = value["retention_receipt_source"]
retention_raw = raws[retention_pin["path"]]
assert len(retention_raw) <= 2097152
retention = json.loads(retention_raw)
assert retention["schema"] == "heptatorch.nll252.reference-only.retention-receipt.v1"
assert retention["entire_archive_readback_verified"] is True and retention["console_is_complete_payload"] is False
# The unchanged consumer compares these exact payload bytes with archive RETENTION.json.

assert type(FINITE_ADMISSION_PINS) is list and len(FINITE_ADMISSION_PINS) >= 2
admission = {}
for pin in FINITE_ADMISSION_PINS:
    exact_pin(pin)
    assert pin["path"] not in runtime and pin["path"] not in admission
    assert pin["path"] not in {source["path"] for source in ARTIFACT_METADATA_ADMISSION_PINS}
    admission[pin["path"]] = pin
carrier = FINITE_PASS_METADATA
assert type(carrier) is dict and set(carrier) == {"identity","storage","manifest","parts"}
assert carrier["storage"] == "complete-UTF8-parts"
assert type(carrier["identity"]["bytes"]) is int and 0 < carrier["identity"]["bytes"] <= MAX_ADMISSION
assert carrier["manifest"]["path"] == FINITE_LOGICAL_PATH + ".complete-manifest.json"
assert admission.get(carrier["manifest"]["path"]) == carrier["manifest"]
manifest = json.loads(whole(carrier["manifest"], MAX_ADMISSION))
assert manifest["schema"] == "heptatorch.complete-UTF8-physical-parts.v1"
assert manifest["logical_path"] == FINITE_LOGICAL_PATH and manifest["whole_identity"] == carrier["identity"]
assert manifest["parts"] == carrier["parts"] and manifest["whole_forward_join_verified"] is True
assert manifest["partial_body_not_substituted"] is True
assert type(carrier["parts"]) is list and 0 < len(carrier["parts"]) <= 7
chunks, offset, used = [], 0, {carrier["manifest"]["path"]}
for ordinal,row in enumerate(carrier["parts"]):
    assert type(row) is dict and set(row) == {"ordinal","byte_offset","pin"}
    assert type(row["ordinal"]) is int and row["ordinal"] == ordinal
    assert type(row["byte_offset"]) is int and row["byte_offset"] == offset
    pin = exact_pin(row["pin"])
    assert pin["path"] == FINITE_LOGICAL_PATH + ".parts/%04d.txt" % ordinal
    assert pin["path"] not in used and admission.get(pin["path"]) == pin and 0 < pin["bytes"] <= 400000
    used.add(pin["path"]); chunks.append(whole(pin, 400000)); offset += pin["bytes"]
assert used == set(admission), "all admission physical files exactly accounted"
finite_raw = b"".join(chunks)
assert offset == carrier["identity"]["bytes"] and identity(finite_raw) == carrier["identity"]
saved = json.loads(finite_raw)
assert saved["schema"] == "heptatorch.nll252.reference-artifact.finite-readback.persisted-metadata.v1"
result = saved["result_metadata"]
assert result["schema"] == "heptatorch.nll252.reference-artifact.finite-readback.plain-result.v1"
assert result["complete_fixed_input"]["target"] == FINITE_TARGET
assert identity(result["complete_input_raw"].encode("utf-8")) == {key:FINITE_INPUT[key] for key in IDS}
finding = result["finding"]
assert finding["target"] == FINITE_TARGET and finding["input"] == FINITE_INPUT
assert finding["status"] == "PASS_COMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_ONLY"
assert finding["complete_finite_source_validation"] is True
assert set(finding["gates"]) == set(FINITE_GATES) and all(finding["gates"][k] is True for k in FINITE_GATES)
assert result["complete_run_metadata"]["status"] == result["complete_job_metadata"]["status"] == "completed"
assert result["complete_run_metadata"]["conclusion"] == result["complete_job_metadata"]["conclusion"] == "success"
finite = finding["finite_JSON"]["value"]
assert finding["finite_JSON"]["count"] == 1 and finding["finite_JSON"]["unsafe_integer_lexemes"] == []
assert set(finite) == {"schema","status","tests_run","expected_tests","methods","failures","errors","skipped","expected_failures","unexpected_successes","source_pins","real_network_calls","real_archive_downloads","real_reference_or_native_execution","old_entry_calls","production_input_remains_unbound"}
assert finite["schema"] == "heptatorch.nll252.fixed-reference-artifact-return.finite.v1"
assert finite["status"] == "PASS_TWELVE_PRIVATE_STORAGE_FIXTURES"
assert finite["tests_run"] == finite["expected_tests"] == 12 and finite["methods"] == FINITE_METHODS
assert finite["source_pins"] == FINITE_SOURCE_PINS
assert all(type(finite[k]) is int and finite[k] == 0 for k in ("failures","errors","skipped","expected_failures","unexpected_successes","real_network_calls","real_archive_downloads","old_entry_calls"))
assert finite["real_reference_or_native_execution"] is False and finite["production_input_remains_unbound"] is True
assert finding["native_qualification"] is False and finding["numerical_qualification"] is False
assert finding["qualification_transferred"] is False and finding["formal_acceptance"] == "HOLD0/17"
print(json.dumps(dict(schema="heptatorch.nll252.reference-artifact-return.workflow-preflight.v1",
    status="COMPLETE_BOUND_SOURCE_AND_ACTUAL_FINITE_ADMISSION_ONLY",
    consumer_runtime_files=10,consumer_runtime_bytes=sum(pin["bytes"] for pin in expected),
    admission_physical_files=len(admission),artifact_metadata_admission_files=2,finite_target=FINITE_TARGET,
    artifact_metadata_origin="COMPLETE_ORIGINAL_LIST_OBJECT_BYTE_PROJECTION",
    independent_original_artifact_endpoint_response_observed=False,
    original_API_bodies_reencoded=False,original_RETENTION_reencoded=False,
    consumer_invocations_so_far=0,native_qualification=False),sort_keys=True),flush=True)
