#!/usr/bin/env python3
"""Bind genuine complete36 SOURCE evidence before any retained-source native stage.

The published candidate is HELD. Root must bind the actual whole SOURCE report,
its whole readback, and their real job origin. Fresh SOURCE controls still run
in this same native job. Retained Git provenance never claims live HTTP.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-retained36-v1/"
TARGETS = json.loads("{\"source_program\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/source-gate-v1/check_complete_source.py\",\"blob_sha\":\"f3d7c4bdbe9bee111b47967091828fb990d68f86\",\"bytes\":28286,\"sha256\":\"f3f78450f740249825fdd9745cecb6c56dc18d713f1ea2bf2675bdfb78e3e574\"},\"source_input\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/source-gate-v1/source-input.json\",\"blob_sha\":\"cce8d7321e2e0e17ec323069251c803980aba8f6\",\"bytes\":19803,\"sha256\":\"9fd154f13b9827d3d02f8ea7245e2b0382e2904ef87099143aac3dabc1c0eac4\"},\"source_workflow\":{\"path\":\".github/workflows/hia-retained-upstream-complete36-source.yml\",\"blob_sha\":\"0a66ac04982ef76ab71102ee0507d5eec21ffa00\",\"bytes\":42965,\"sha256\":\"94ae2e8c6f5112dd5818dabc15feb1892413ab4ef05279381fe0c38768fa4624\"},\"loader\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/load_complete_retained.py\",\"blob_sha\":\"ac5302fcaf447687b70652356721f6046e84bc08\",\"bytes\":40005,\"sha256\":\"acf4e68fa8ca4f666d31409559b19fc35f3b5d887d1a698bf9bcd68e6615962c\"},\"closure\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/input-closure-complete.json\",\"blob_sha\":\"041560aa33b0d75d0aad2be5725d1028db6d7fad\",\"bytes\":13529,\"sha256\":\"23bb0b7ed630d0ee04548f318ec7ac080c1940848c1bc3e18258abba881b0819\"},\"inventory\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/inventory-complete.json\",\"blob_sha\":\"2020316531daf17cda7e912c3bfa323a6438205d\",\"bytes\":45222,\"sha256\":\"97b32af1410bce98c77eaec00bae4517cbef647ead9f368eca867bc529e7b208\"},\"provenance\":{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/provenance-complete.json\",\"blob_sha\":\"73514df056e3381b396db97acbfc4dce692e4cab\",\"bytes\":37357,\"sha256\":\"68263ec2cb3e14955436a3878d9213b3f2d363e5617b49cb5f10f4e0284ceac3\"},\"actual_root_gate\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/actual-source-gate.json\",\"blob_sha\":\"b002a3b3d5c79a4996947994372f08ffbd8cf18b\",\"bytes\":2226,\"sha256\":\"d7d287d8879e68f592400fdbecb4fdb66a170f51197e851c7c78f76b9b066c51\"},\"actual_root_finding\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/root-source-finding.json\",\"blob_sha\":\"d51a4dca690e0bbe67e8284282ab2cd4e1a0309a\",\"bytes\":58089,\"sha256\":\"83feea7bff1ecdecca26c3c1feaad1000a49f93391d7172af177b74de54eda9a\"}}")
LEGACY = json.loads("[{\"path\":\"tests/dtype_native_domain_v1/reference.py\",\"blob_sha\":\"e98c26e8b01f0f79556174f4e018e6ab682943f8\",\"bytes\":23509,\"sha256\":\"0e7a11760f04a6384979266c02ad3db623385744904657f14c3fb40b2d062448\"},{\"path\":\"tests/dtype_properties_v1/collect.py\",\"blob_sha\":\"3ca550ea0dc5d761e62fb586120ce9f3c263fec4\",\"bytes\":18351,\"sha256\":\"4431b6ab3013fa40dda167bb7e9656242297eb05f06fcb8338a76ed55e819f9e\"},{\"path\":\"tests/dtype_properties_qualification_v1/readback.py\",\"blob_sha\":\"4bb2c0c7fc22fdcd84ffcf7924374d94fdb3f48d\",\"bytes\":30187,\"sha256\":\"5b2d4f96e8337c906f4cd5df33ba3e5c04435762c9e5da17a121a3612a3ecaeb\"},{\"path\":\"tests/public_dtype_object_v1/collect.py\",\"blob_sha\":\"b2e0a02cc678b732e26fb7a2ab18a1ef1afcaa29\",\"bytes\":20308,\"sha256\":\"0d7b463ac4aa01cbccf39f4834d7cf61e21e0bb2a956a78b5ef19b2cd769cc85\"},{\"path\":\"tests/public_dtype_object_v1/readback.py\",\"blob_sha\":\"930c8e638c49a0614ba91f490c44bedd1c4e5618\",\"bytes\":38845,\"sha256\":\"75b2aea3df55ff2fc37791594b376b0c3ea0758bfcdaa0cbda8f034196b57cf6\"},{\"path\":\"tools/current_runtime/dtype_properties_runtime_v1/build.py\",\"blob_sha\":\"634fb2eb99667ba34426071e9d00af15e2ad5df0\",\"bytes\":28662,\"sha256\":\"4aac4e135eb7f507fdd3d12c02c0587ed6d1f01f94fb16c86e86f33e9535a28c\"},{\"path\":\"tools/current_runtime/public_dtype_object_runtime_v1/build.py\",\"blob_sha\":\"ef50625f5f5f69479711445ffbeb97c542cb0b7b\",\"bytes\":37224,\"sha256\":\"d50bf9911965690595cb8e8ff6a845e38c7fc87d771bcefcd939ec7370ef12a1\"},{\"path\":\"tests/pinned_reference_custody.py\",\"blob_sha\":\"bd8f02a22ebee134580e87781352fe9f00a06598\",\"bytes\":52536,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},{\"path\":\"tests/dtype_properties_v1/upstream.py\",\"blob_sha\":\"263275460043a273db0be341b8c2a82bc9541de6\",\"bytes\":8655,\"sha256\":\"182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a\"},{\"path\":\"tests/public_dtype_object_v1/upstream.py\",\"blob_sha\":\"257e59cbd210c57272bf533e6cace1204b770944\",\"bytes\":6994,\"sha256\":\"1881b2bd58a2ef9f6f04dc5ec325a45b0aad9b16cf874c5d1f5092a451b24798\"},{\"path\":\"tests/public_dtype_reference_v1/upstream.py\",\"blob_sha\":\"ca522f029202bc5fbef6b61ad385c066a28fe60a\",\"bytes\":6651,\"sha256\":\"1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece\"},{\"path\":\"tests/dtype_properties_v1/reference.py\",\"blob_sha\":\"6e70f0f6ac232196b8c8c456dc087029ce5f06d7\",\"bytes\":15817,\"sha256\":\"ff6553cfd7b98df67a2ef87001f13aee74606dbc812da1bd1057cb18ff108f34\"},{\"path\":\"tests/public_dtype_object_v1/reference.py\",\"blob_sha\":\"6d9be6ffd026af7f4baed2eb3407e850f7731787\",\"bytes\":16740,\"sha256\":\"1431cf6cd6053b58d6fbed12a1022e2fcf4e5f14e86d60e3af50285f502bafbe\"},{\"path\":\"tests/dtype_properties_qualification_v1/native_reference.py\",\"blob_sha\":\"cb1db34b3c5ee6ac53ac0310dc9eedd93eef6cf7\",\"bytes\":19895,\"sha256\":\"a980e565b4aa7ec13f566dc5fd8de8ce1ee57a5b9db5e93779c5102e89e6fb70\"},{\"path\":\"tests/dtype_properties_qualification_v1/property_reference.py\",\"blob_sha\":\"b6e961efdbbe26dfe90a6359f4c773b4e82a2c5b\",\"bytes\":5720,\"sha256\":\"3cfc281885507579be1be1c3aa26585752f89f3cec8378e0eb97bcaaccbccc02\"},{\"path\":\"tests/public_dtype_object_v1/object_reference.py\",\"blob_sha\":\"d012e2de2ef36ee75f92e76661b9c3d83b1a32c7\",\"bytes\":6022,\"sha256\":\"e879cfafed00c7229b85bffc5635f3ffacc5b00fb7aa444215ac5917d2a29a42\"},{\"path\":\"tests/dtype_properties_v1/upstream-source-agreement.json\",\"blob_sha\":\"c7601eccdc9d91f93db0ae1f6de6584dc3dc28f3\",\"bytes\":8080,\"sha256\":\"d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d\"},{\"path\":\"tests/public_dtype_object_v1/upstream-source-agreement.json\",\"blob_sha\":\"7b338eb3233a6db1c6140e669040883241f47a78\",\"bytes\":1253,\"sha256\":\"bbfd0ae1d424844edcda2abf60d49a2d54d63582ea43c0c2d1e757f23f604974\"},{\"path\":\"tests/public_dtype_reference_v1/upstream-source-agreement.json\",\"blob_sha\":\"6321bba7d645d6dd5c935b9bc85d237b829dcffe\",\"bytes\":8192,\"sha256\":\"38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23\"}]")
SHARED = json.loads("[{\"path\":\"tests/dtype_properties_v1/upstream-source-agreement.json\",\"blob_sha\":\"c7601eccdc9d91f93db0ae1f6de6584dc3dc28f3\",\"bytes\":8080,\"sha256\":\"d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d\"},{\"path\":\"tests/dtype_properties_v1/upstream.py\",\"blob_sha\":\"263275460043a273db0be341b8c2a82bc9541de6\",\"bytes\":8655,\"sha256\":\"182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a\"},{\"path\":\"tests/public_dtype_object_v1/upstream-source-agreement.json\",\"blob_sha\":\"7b338eb3233a6db1c6140e669040883241f47a78\",\"bytes\":1253,\"sha256\":\"bbfd0ae1d424844edcda2abf60d49a2d54d63582ea43c0c2d1e757f23f604974\"},{\"path\":\"tests/public_dtype_object_v1/upstream.py\",\"blob_sha\":\"257e59cbd210c57272bf533e6cace1204b770944\",\"bytes\":6994,\"sha256\":\"1881b2bd58a2ef9f6f04dc5ec325a45b0aad9b16cf874c5d1f5092a451b24798\"},{\"path\":\"tests/public_dtype_reference_v1/upstream-source-agreement.json\",\"blob_sha\":\"6321bba7d645d6dd5c935b9bc85d237b829dcffe\",\"bytes\":8192,\"sha256\":\"38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23\"},{\"path\":\"tests/public_dtype_reference_v1/upstream.py\",\"blob_sha\":\"ca522f029202bc5fbef6b61ad385c066a28fe60a\",\"bytes\":6651,\"sha256\":\"1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece\"}]")
LEGACY_COMMIT = "670904d2fa16aa29a18d986ae4f2b7d1a0842bf4"
ACTUAL_REPORT = json.loads("{\"identity\":{\"blob_sha\":\"3b3744f6bb54f8809daa33ee4a9186fa549054a2\",\"bytes\":813915,\"sha256\":\"dc98e2b8b10090b5d713b07269fca4c36f52996386b721a637fd365ba9b73d2a\"},\"storage\":\"complete-UTF8-parts\",\"manifest\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/decoded/complete36-controls/source-report.json.complete-manifest.json\",\"blob_sha\":\"fed1fdd8efb5b1fa500dcf046c555ae840c73736\",\"bytes\":1896,\"sha256\":\"4a5045e65b656a7f3e1a950a109a70da5fd5fde7c86ce71568bf2f08ae72d756\"},\"parts\":[{\"ordinal\":0,\"byte_offset\":0,\"pin\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/decoded/complete36-controls/source-report.json.parts/0000.txt\",\"blob_sha\":\"de4df87481384ff35e077f83edc667248a964677\",\"bytes\":400000,\"sha256\":\"812fe0bbb88af6dda4de90e689da478f3415aea1e5e345a3114c300cb51cd0df\"}},{\"ordinal\":1,\"byte_offset\":400000,\"pin\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/decoded/complete36-controls/source-report.json.parts/0001.txt\",\"blob_sha\":\"63861ef5e33a6ea05be4f5e497e2243430e762c3\",\"bytes\":400000,\"sha256\":\"cb168afd64e0fa4a23559839d80cfcf8a28d83344294960d668a6cfbfe934a04\"}},{\"ordinal\":2,\"byte_offset\":800000,\"pin\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/decoded/complete36-controls/source-report.json.parts/0002.txt\",\"blob_sha\":\"02cd5c0164651382818497ee2077c4bee1727e7d\",\"bytes\":13915,\"sha256\":\"57feaf615d3b700aa5b5e32b2a7d44740d6091e3eed94bb73317020ea05a7c52\"}}]}")
ACTUAL_READBACK = json.loads("{\"path\":\"continuation/actual_collector_terminal_recovery_v1/retained36-complete-source/fbd0484d3e34f295ee254c87cec4964917cb9bf4/decoded/complete-readback.json\",\"blob_sha\":\"112ba07ad41761b401c78d82fce9f5acdf37ff14\",\"bytes\":5091,\"sha256\":\"a6173c5c42ffd9d32c5d6ba199a336795b3aad712f7ea9a7e15d661e2972fbb9\"}")
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def fixed(root, pin):
    need(type(pin) is dict and set(pin) == set(PIN_FIELDS),
         "one complete four-field physical evidence pin")
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts
         and str(relative) == pin["path"] and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= (1 << 24), "bounded explicit evidence pathname")
    return whole(root / relative, pin, 1 << 24)


def assembled(root, retained):
    need(type(retained) is dict and set(retained) == {"identity", "storage", "manifest", "parts"}
         and retained["storage"] == "complete-UTF8-parts"
         and type(retained["identity"]["bytes"]) is int and 0 < retained["identity"]["bytes"] <= (1 << 24),
         "the exact bounded original SOURCE byte-parts descriptor")
    manifest_raw, manifest_fact = fixed(root, retained["manifest"])
    manifest = decode(manifest_raw)
    need(set(manifest) == {"schema", "logical_file", "identity", "complete_original_UTF8_bytes",
                          "original_JSON_not_reserialized", "parts"}
         and manifest["schema"] == "heptatorch.complete-UTF8-raw-parts.v1"
         and manifest["identity"] == retained["identity"] and manifest["parts"] == retained["parts"]
         and manifest["complete_original_UTF8_bytes"] is True
         and manifest["original_JSON_not_reserialized"] is True,
         "the fixed manifest preserves the complete original bytes without JSON reserialization")
    parts = retained["parts"]
    need(len(parts) == 3 and len({row["pin"]["path"] for row in parts}) == 3,
         "all three original physical parts exactly once")
    offset, chunks, facts = 0, [], []
    loaded = [(root, retained["manifest"], manifest_raw)]
    for ordinal, row in enumerate(parts):
        need(set(row) == {"ordinal", "byte_offset", "pin"}
             and type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["byte_offset"]) is int and row["byte_offset"] == offset,
             "complete contiguous original SOURCE part order")
        raw, fact = fixed(root, row["pin"])
        need(0 < len(raw) <= 400000 and offset + len(raw) <= retained["identity"]["bytes"],
             "bounded complete part within the fixed original logical source report")
        offset += len(raw)
        chunks.append(raw)
        facts.append(dict(ordinal=ordinal, byte_offset=row["byte_offset"], pin=row["pin"], fact=fact))
        loaded.append((root, row["pin"], raw))
    raw = b"".join(chunks)
    need(offset == len(raw) == retained["identity"]["bytes"] and identity(raw) == retained["identity"],
         "all three identities of the complete concatenated original SOURCE report")
    for where, pin, before in loaded:
        need(fixed(where, pin)[0] == before, "complete part and manifest custody during assembly")
    return raw, dict(logical_file=manifest["logical_file"], identity=identity(raw),
                     storage=retained["storage"], manifest=manifest_fact, complete_parts=facts,
                     complete_EOF=True, original_JSON_not_reserialized=True), loaded


def verify_actual(current, readback, declared, inventory, current_identity):
    need(current["schema"] == "heptatorch.fixed-upstream.complete36-source.v1"
         and current["status"] == "PASS_ACTUAL_COMPLETE36_SOURCE88_AND_ORIGINAL48_CONTROLS_ONLY"
         and current["actual_CPython"] is True
         and current["complete_primary"] is None and current["retention_errors"] == [],
         "successful whole actual complete36 SOURCE report")
    for key in ("actual_HTTP", "actual_native", "actual_Torch", "actual_HIA_compiler",
                "numerical_qualification", "production_activation", "production_materialization_admitted"):
        need(current[key] is False, "source-only actual predicate " + key)
    need(current["complete_source_input"]["identity"] == wanted(TARGETS["source_input"])
         and current["complete_current_workflow"]["identity"] == wanted(TARGETS["source_workflow"])
         and current["current_loader"] == TARGETS["loader"],
         "the exact complete36 producer declaration loader and inspected standalone SOURCE workflow")
    need(current["complete_input_count"] == declared["file_count"] == 50
         and len(current["compiled_python"]) == declared["compiled_python_count"] == 13
         and current["compiled_python"] == [pin for pin in declared["files"] if pin["path"].endswith(".py")]
         and current["compiled_workflow_python"] == [row["identity"] for row in declared["workflow_python"]],
         "all complete producer input compiles and both standalone SOURCE workflow bodies")
    pins = {pin["path"]:pin for pin in declared["files"]}
    need(set(current["complete_inputs"]) == set(pins)
         and current["complete_inputs_after"] == current["complete_inputs"],
         "the complete unchanged actual SOURCE dependency closure")
    for path, pin in pins.items():
        need(current["complete_inputs"][path]["identity"] == wanted(pin)
             and current["complete_inputs"][path]["complete_EOF"] is True,
             "actual whole input identity and EOF " + path)
    names = declared["expected_complete36_controls"]
    need(len(names) == len(current["checks"]) == 8
         and [row["name"] for row in current["checks"]] == names
         and all(row["status"] == "PASS" for row in current["checks"])
         and current["original35_passed"] is True and current["blocked13_passed"] is True
         and len(current["complete_original35_controls"]) == 35
         and len(current["complete_original13_controls"]) == 13
         and all(row["status"] == "PASS" for row in
                 current["complete_original35_controls"] + current["complete_original13_controls"]),
         "all original35 blocked13 and new8 actual SOURCE controls")
    expected_bodies = {row["upstream_path"]:row["source"]["body_identity"] for row in inventory["fixed_sources"]}
    need(current["all36_complete_source_bodies"] == expected_bodies
         and len(expected_bodies) == 36 and sum(row["bytes"] for row in expected_bodies.values()) == 1234365
         and current["unchanged_loader_input_count"] == 38
         and current["complete36_supervised_materialization"] is True
         and type(current["materialized_original_files"]) is int and current["materialized_original_files"] == 88,
         "all36 retained original bodies and actual88 physical source materialization")
    physical = current["complete_materialized_source_files"]
    need(len(physical) == len({row["path"] for row in physical}) == 88
         and sum(row["identity"]["bytes"] for row in physical) == 2627098
         and all(row["complete_EOF"] is True for row in physical),
         "all88 source files with complete EOF and original total byte count")
    original_verify = [{key:row[key] for key in ("parent", "function", "identity")}
                       for row in inventory["original_verify_functions"]]
    need(current["original_verify_functions"] == original_verify,
         "all three complete unchanged original verifier function identities")
    supervision, provenance = current["actual_supervision"], current["complete_materialization_provenance"]
    runner, worker = supervision["complete_runner"], supervision["complete_worker"]
    need(supervision["status"] == "PASS_ORIGINAL900S_SUPERVISION_AND_RETAINED_SOURCE_ONLY"
         and supervision["original_supervisor_timeout_seconds"] == runner["timeout_seconds"] == 900
         and supervision["complete_primary"] is None and supervision["retention_errors"] == []
         and runner["started"] is True and runner["exit_code"] == 0
         and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
         and runner["forced_cleanup"] is False and runner["cleanup_errors"] == []
         and runner["running_descendants_after_cleanup"] == []
         and not runner.get("timed_out", False) and not runner.get("execution_error"),
         "the actual original900s supervisor complete EOF exit and stopped-process boundary")
    need(worker["status"] == "PASS_RETAINED_SOURCE_CUSTODY_ONLY"
         and worker["materialized_original_files"] == 88 and worker["available_source_bodies"] == 36
         and worker["missing_complete_bodies"] == [] and worker["complete_error"] is None,
         "actual worker complete36 success without missing bodies")
    need(provenance["status"] == "PASS_RETAINED_GIT_SOURCE88_AND_UNCHANGED_THREE_VERIFIERS_ONLY"
         and provenance["physical_source_files"] == 88 and provenance["logical_pairs"] == 44
         and provenance["unique_source_bodies"] == 36 and provenance["complete_source_bytes"] == 2627098
         and provenance["fresh_HTTP_requests"] == 0 and provenance["closed_107_109_retried"] is False
         and provenance["failed_capture_statuses_reclassified"] is False
         and provenance["actual_native"] is False and provenance["actual_Torch"] is False
         and provenance["numerical_qualification"] is False
         and current["complete_original_verifier_results"] == provenance["actual_original_verification_results"],
         "explicit retained Git source origin without live HTTP or historical failure reclassification")
    need(readback["schema"] == "heptatorch.retained-upstream.complete36-source-readback.v1"
         and readback["status"] == "PASS_ACTUAL_COMPLETE36_RETAINED_SOURCE88_AND_ORIGINAL48_ONLY"
         and readback["complete_error"] is None
         and readback["original35"] is True and readback["retained13"] is True and readback["complete36"] is True
         and readback["complete36_controls"] == 8 and readback["actual_materialized_source_files"] == 88
         and readback["actual_source_pairs"] == 44 and readback["unique_complete_source_bodies"] == 36
         and readback["original_verifiers"] == 3 and readback["actual_source_bytes"] == 2627098
         and readback["original900s_supervisor"] is True,
         "the complete actual SOURCE readback binds the same original56 controls and source88 result")
    for key in ("actual_HTTP", "actual_native", "actual_Torch", "numerical_qualification",
                "production_materialization_admitted"):
        need(readback[key] is False, "source-only readback predicate " + key)
    rows = readback["files"]
    need(len(rows) == len({row["role"] for row in rows}) == 19
         and all(row["complete_file_retained"] is True for row in rows),
         "nineteen complete actual SOURCE readback roles without missing entries")
    recorded = {row["role"]:row["identity"] for row in rows}
    need(recorded["complete36-controls/source-report.json"] == current_identity,
         "the readback names this exact whole primary SOURCE report")
    return dict(original35=35, blocked13=13, complete36=8, unique_source_bodies=36,
                logical_source_pairs=44, physical_source_files=88, physical_source_bytes=2627098,
                original_verifiers=3, original_supervisor_seconds=900, fresh_HTTP_requests=0,
                historical_SOURCE_report_only=True, historical_output_files_not_claimed_read_here=True,
                nested_INDEX_only_bodies_not_claimed_read_here=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.absolute(), args.output.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    need(root == root.resolve(strict=True) == Path.cwd().resolve(strict=True)
         and root == workspace / ".frontend" and root == Path(__file__).resolve(strict=True).parents[4],
         "one complete same-commit current frontend checkout")
    need(not output.exists() and output.parent == output.parent.resolve(strict=True)
         and not output.is_relative_to(root), "fresh separate retained SOURCE activation output")
    output.mkdir()
    report = dict(schema="heptatorch.f64-native.retained36-source-activation.v1",
        status="ENTERED", actual_CPython=True, actual_HTTP=False, actual_native=False,
        actual_Torch=False, actual_HIA_compiler=False, full_PyTorch_qualification=False,
        fresh_same_job_source_required=True, prior_numerical_qualification_transferred=False,
        complete_current_inputs=[], complete_legacy_consumers=[], complete_retention_errors=[],
        primary_present=False)
    primary = None
    try:
        input_path = args.input.absolute()
        need(input_path == root / PREFIX / "retained-source-input.json",
             "the fixed retained36 native activation input")
        input_raw, input_fact = whole(input_path, limit=1 << 24)
        need(input_fact["identity"]["sha256"] == args.input_sha256,
             "the complete caller-bound retained36 activation declaration")
        value = decode(input_raw)
        need(value["schema"] == "heptatorch.f64-native.retained36-source-activation-input.v1"
             and value["targets"] == TARGETS and value["legacy_consumers"] == LEGACY
             and value["shared_original_verifiers_and_agreements"] == SHARED,
             "all exact retained source producer and original legacy consumer identities")
        need(value["status"] == "ACTIVE_WITH_ACTUAL_COMPLETE36_SOURCE_AND_FRESH_NATIVE_GATES"
             and value["native_activation_enabled"] is True,
             "HELD retained36 candidate cannot launch native qualification")
        need(value["fresh_same_job_source_required"] is True
             and value["source_success_is_native_success"] is False
             and value["prior_numerical_qualification_transferred"] is False
             and value["fresh_HTTP_claimed"] is False,
             "retained SOURCE never transfers numerical or live-HTTP qualification")
        entry = value["actual_source_evidence"]
        need(type(entry) is dict and set(entry) == {"report", "readback", "origin", "visibility"}
             and entry["visibility"] == "COMPLETE_ORIGINAL_REPORT_AND_READBACK_BYTES"
             and entry["report"] == ACTUAL_REPORT and entry["readback"] == ACTUAL_READBACK,
             "whole actual SOURCE evidence must replace the explicit pending entry")
        origin = entry["origin"]
        need(type(origin) is dict and set(origin) ==
             {"repository", "workflow", "run_id", "job_id", "attempt", "head"}
             and origin["repository"] == "TrillionniumFoundation/HeptaTorch"
             and origin["workflow"] == TARGETS["source_workflow"]["path"]
             and type(origin["run_id"]) is int and origin["run_id"] > 0
             and type(origin["job_id"]) is int and origin["job_id"] > 0
             and type(origin["attempt"]) is int and origin["attempt"] == 1
             and type(origin["head"]) is str and len(origin["head"]) == 40
             and all(char in "0123456789abcdef" for char in origin["head"]),
             "the explicit real immutable successful SOURCE job origin")
        loaded, bodies = [], {}
        for role, pin in TARGETS.items():
            raw, fact = fixed(root, pin)
            loaded.append((root, pin, raw))
            bodies[role] = raw
            report["complete_current_inputs"].append(dict(role=role, pin=pin, fact=fact))
        declared, inventory = decode(bodies["source_input"]), decode(bodies["inventory"])
        need(declared["loader"] == TARGETS["loader"] and declared["program"] == TARGETS["source_program"]
             and declared["complete_closure"] == TARGETS["closure"]
             and declared["workflow_path"] == TARGETS["source_workflow"]["path"],
             "the complete original source declaration binds every retained loader role")
        for pin in declared["files"]:
            raw, fact = fixed(root, pin)
            loaded.append((root, pin, raw))
            report["complete_current_inputs"].append(dict(pin=pin, fact=fact))
        program_raw, program_fact = fixed(root, value["program"])
        need(root / value["program"]["path"] == Path(__file__).resolve(strict=True),
             "the entire invoked retained-source activation program")
        loaded.append((root, value["program"], program_raw))
        need((workspace / ".git/HEAD").read_bytes() == (LEGACY_COMMIT + "\n").encode("ascii"),
             "the exact original canonical legacy checkout commit")
        for pin in LEGACY:
            raw, fact = fixed(workspace, pin)
            loaded.append((workspace, pin, raw))
            report["complete_legacy_consumers"].append(dict(pin=pin, fact=fact))
        for pin in SHARED:
            current_raw, unused = fixed(root, pin)
            legacy_raw, unused = fixed(workspace, pin)
            need(current_raw == legacy_raw, "whole current and legacy original verifier/agreement equality")
        current_raw, current_fact, current_parts = assembled(root, entry["report"])
        readback_raw, readback_fact = fixed(root, entry["readback"])
        loaded.extend(current_parts)
        loaded.append((root, entry["readback"], readback_raw))
        evidence = verify_actual(decode(current_raw), decode(readback_raw), declared, inventory,
                                 current_fact["identity"])
        gate, finding = decode(bodies["actual_root_gate"]), decode(bodies["actual_root_finding"])
        need(gate["schema"] == "heptatorch.actual-complete36-root-gate.v1"
             and gate["status"] == "PASS_ACTUAL_RETAINED36_SOURCE88_AND_ORIGINAL56_CONTROLS_SOURCE_ONLY"
             and gate["actual_SOURCE_success"] is True and gate["whole_original_main_report_read"] is True
             and gate["finding"] == TARGETS["actual_root_finding"]
             and gate["whole_main_identity"] == current_fact["identity"]
             and gate["source_gate_identity"] == readback_fact["identity"]
             and gate["run"] == origin["run_id"] and gate["job"] == origin["job_id"]
             and gate["head"] == origin["head"] and gate["workflow_path"] == origin["workflow"]
             and gate["root_whole_reports"] == 14 and gate["root_INDEX_reports"] == 6
             and gate["root_missing_reports"] == 0 and gate["actual_controls"] == 56
             and gate["actual_source_files"] == 88 and gate["actual_source_bytes"] == 2627098
             and gate["new_upstream_HTTP_requests"] == 0
             and gate["original900s_supervision"] is True and gate["original_three_verifiers"] is True,
             "the independently reviewed actual125 root gate and exact real SOURCE report origin")
        need(finding["run"] == origin["run_id"] and finding["job"] == origin["job_id"]
             and finding["head"] == origin["head"] and finding["source_only"] is True
             and finding["standalone_INDEX_bodies_read"] is False
             and finding["actual_source_input"] == TARGETS["source_input"],
             "root finding retains the original14 whole and6 INDEX visibility boundary")
        for field in ("actual_native", "actual_Torch", "actual_HIA_compiler", "numerical_qualification",
                      "production_materialization_admitted", "full_PyTorch_qualification"):
            need(gate[field] is False, "historical root gate remains source-only " + field)
        for where, pin, previous in loaded:
            need(fixed(where, pin)[0] == previous, "every whole input remains unchanged through activation")
        need(whole(input_path, limit=1 << 24)[0] == input_raw,
             "the complete retained36 activation declaration remains unchanged")
        report.update(status="PASS_RETAINED36_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED",
            input=input_fact, program=program_fact, actual_source_report=current_fact,
            actual_source_readback=readback_fact, original_origin=origin, source_result=evidence,
            complete_current_and_legacy_inputs_rechecked=True,
            original19_legacy_consumer_sources_read=True,
            same_six_original_verifiers_and_agreements_in_both_checkouts=True,
            current_inspected_SOURCE_workflow=TARGETS["source_workflow"],
            current_native_workflow_compiled_separately_by_original_preflight=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_OR_HELD_RETAINED36_NATIVE_SOURCE_ACTIVATION"
        report["complete_primary"] = dict(type=type(error).__qualname__, message=str(error),
                                          traceback="".join(traceback.format_exception(error)))
    finally:
        report["primary_present"] = primary is not None
        write(output / "report.json", report)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
