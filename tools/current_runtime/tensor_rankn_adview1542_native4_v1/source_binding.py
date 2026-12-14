#!/usr/bin/env python3
"""Bind unchanged producer code to one exact external actual SOURCE authority."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import stat
import types
import zlib

B = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q = B / "HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_native4_v1"
O = B / "tensor-rankn-adview1542-native4-source-v1"
D = B / "tensor-rankn-adview1542-draft-v1/native-build-v1"
NATIVE_OUTPUT = B / "tensor-rankn-adview1542-native4-qualification-v1"
AUTHORITY = B / "continuation-inputs/nativeops-adview1542-native4-source-authority-v1.json"
PAYLOAD = B / "continuation-inputs/nativeops-adview1542-native4-source-payload-v1.json.zlib"
PYTHON = B / "native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE_KEY = "nativeops-adview1542-original151e2-view4-source-v1"
SOURCE_CONTROLLER_SHA256 = "6d831d2d17a22942b4960499629504fc8faa7c051c75636eae2040313cff3def"
CANDIDATE_SHA256 = "329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1"
BINARY_SHA256 = "f2652d95b47ea949fa69dfc963c5fa96a6096a217dc0c1c75669bce6e89ce7f8"
COLD_AUTHORITY_SHA256 = "e043b3d2938edca82e5f8b48427be3c0361f8610b1844cca9b531843f2dbdfe2"
COLD_REQUEST_SHA256 = "2ebc916bad61fd7567dcded4aacf6270b7d608e6a729710380ce9afc95097dc8"
COLD_JOB = "1a272a4f408-10ced-16093"

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def physical(row):
    return {key: row[key] for key in ("path", "bytes", "sha256", "mode")}

def complete_authority(authority):
    need(set(authority) == {"schema", "job_id", "request", "launch_raw", "terminal_raw", "output_pages_raw"},
         "complete original six-field SOURCE authority")
    request = authority["request"]
    launch = parse(authority["launch_raw"])
    terminal = parse(authority["terminal_raw"])
    job = authority["job_id"]
    need(launch["job"]["id"] == terminal["job_id"] == job and launch["reused"] is False,
         "the original first launch and actual terminal belong to one SOURCE job")
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        need(launch["job"][key] == request[key], ("original exact request/launch", key))
    need(launch["job"]["env_keys"] == [] and request["env"] == {},
         "exact empty SOURCE environment")
    need(terminal["state"] == "succeeded" and terminal["exit_code"] == 0 and
         terminal["output_complete"] is True and terminal["output_durable"] is True and
         terminal["timed_out"] is False and terminal["cancelled"] is False,
         "complete actual SOURCE success, without a timeout or cancellation")
    pages = authority["output_pages_raw"]
    need(isinstance(pages, list) and pages, "all original terminal output pages")
    result = {}
    for kind in ("stdout", "stderr"):
        offset = 0
        pieces = []
        total = terminal["log_bytes"][kind]["stored"]
        need(total == terminal["log_bytes"][kind]["seen"] and
             terminal["log_synced"][kind] is True and terminal["log_truncated"][kind] is False and
             terminal["log_errors"][kind] is None, "whole untruncated durable original stream")
        for raw_page in pages:
            page = parse(raw_page)
            need(page["job_id"] == job, "original output page job")
            stream = page[kind]
            raw = stream["text"].encode()
            need(stream["offset"] == offset and stream["next_offset"] == offset + len(raw) and
                 stream["size"] == total and raw == bytes.fromhex(stream["bytes_hex"]),
                 "contiguous complete original text and hex bytes")
            offset += len(raw)
            need(stream["eof"] is (offset == total), "exact original stream EOF boundary")
            pieces.append(raw)
        need(offset == total, "all original stream bytes received")
        result[kind] = b"".join(pieces)
    need(result["stderr"] == b"", "SOURCE original stderr is exactly empty")
    return result["stdout"]

def bind(expected_authority_sha256, whole_file, contract_files, all_predicates, candidate):
    need(isinstance(expected_authority_sha256, str) and len(expected_authority_sha256) == 64 and
         all(c in "0123456789abcdef" for c in expected_authority_sha256),
         "one explicit actual SOURCE authority digest from the exact native request")
    need(Path(__file__).resolve().parent == Q, "one frozen producer installation")
    info = AUTHORITY.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and
         stat.S_IMODE(info.st_mode) == 0o600 and 0 < info.st_size <= 2 * (1 << 20),
         "the separate create-only actual authority has the declared ordinary-file form")
    authority_pin = dict(path=str(AUTHORITY), bytes=info.st_size,
                         sha256=expected_authority_sha256, mode=0o600)
    authority_raw = whole_file(authority_pin, body=True)
    authority = parse(authority_raw)
    stdout = complete_authority(authority)
    request = authority["request"]
    need(set(request) == {"host", "executable", "args", "cwd", "env", "stdin",
                          "idempotency_key", "timeout_seconds", "cpu_quota_percent", "memory_max_bytes"},
         "only the frozen SOURCE request fields")
    need(request["host"] == "ai395" and request["executable"] == str(PYTHON) and
         request["cwd"] == str(B) and request["env"] == {} and
         request["idempotency_key"] == SOURCE_KEY and request["timeout_seconds"] == 600 and
         request["cpu_quota_percent"] == 100 and request["memory_max_bytes"] == 4 * (1 << 30),
         "the exact SOURCE path, key, environment and unchanged resource budget")
    args = request["args"]
    need(len(args) == 5 and args[:4] == ["-I", "-S", "-B", "-c"] and
         sha(args[4].encode()) == SOURCE_CONTROLLER_SHA256,
         "the complete frozen SOURCE controller and Python flags")
    cfg = parse(request["stdin"])
    need(set(cfg) == {"schema", "package_directory", "output_directory", "compressed_payload", "payload",
                     "source_contract_sha256", "candidate_source", "controller_text", "controller_sha256", "cold"},
         "the exact complete SOURCE configuration schema")
    need(cfg["schema"] == "adview1542-native4-exact-source-installation-v1" and
         cfg["package_directory"] == str(Q) and cfg["output_directory"] == str(O) and
         cfg["compressed_payload"]["path"] == str(PAYLOAD) and cfg["compressed_payload"]["mode"] == 0o600,
         "fixed package, output and compressed payload paths")
    need(cfg["controller_text"] == args[4] and cfg["controller_sha256"] == SOURCE_CONTROLLER_SHA256,
         "whole controller text is the original submitted code")
    report = parse(stdout)
    report_pin = dict(path=str(O / "report.json"), bytes=len(stdout), sha256=sha(stdout), mode=0o600)
    need(whole_file(report_pin, body=True) == stdout, "whole physical SOURCE report equals original stdout")
    need(report["schema"] == "adview1542-native4-source-actual-v1" and report["status"] == "PASS_SOURCE_ONLY" and
         report["source_files"] == 112 and report["static_files"] == 109 and
         report["original_parent_files"] == 67 and report["named_HIA_bodies"] == 51 and
         report["whole_functions"] == 1542 and report["actual_current_object_count"] == 30 and
         report["candidate_source_sha256"] == CANDIDATE_SHA256 and
         report["actual_current_ELF_sha256"] == BINARY_SHA256 and report["all_inputs_rechecked"] is True,
         "all complete producer SOURCE denominators and actual image identities")
    for key in ("HIA_executed", "Tensor_executed", "Torch_executed", "native_executed", "native_admission_bound"):
        need(report[key] is False, ("SOURCE evidence grants no earlier numerical credit", key))
    names = {"source-proof.json", "input-inventory.json", "materialized-source-manifest.json",
             "source-controller.py", "source-config.json"}
    need(set(report["outputs"]) == names, "all five original SOURCE output bodies")
    output_raw = {}
    auxiliary_pins = [authority_pin, report_pin]
    for name, row in report["outputs"].items():
        need(set(row) == {"path", "bytes", "sha256", "mode"} and
             row["path"] == str(O / name) and row["mode"] == 0o600, "exact output path and mode")
        output_raw[name] = whole_file(row, body=True)
        auxiliary_pins.append(row)
    need(output_raw["source-controller.py"] == args[4].encode() and
         output_raw["source-config.json"] == request["stdin"].encode(),
         "actual SOURCE copied the complete original code and stdin")
    proof = parse(output_raw["source-proof.json"])
    input_report = parse(output_raw["input-inventory.json"])
    manifest = parse(output_raw["materialized-source-manifest.json"])
    ledger = input_report["files"]
    need(input_report["schema"] == "adview1542-native4-complete-actual-source-inputs-v1" and
         input_report["all_inputs_rechecked"] is True and
         input_report["complete_input_count"] == len(ledger) == report["complete_inputs"],
         "the whole actual SOURCE input ledger")
    compressed = whole_file(cfg["compressed_payload"], body=True)
    decoder = zlib.decompressobj()
    payload_raw = decoder.decompress(compressed, cfg["payload"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and
         len(payload_raw) == cfg["payload"]["bytes"] and sha(payload_raw) == cfg["payload"]["sha256"] and
         hashlib.sha1(b"blob " + str(len(payload_raw)).encode() + b"\0" + payload_raw).hexdigest()
             == cfg["payload"]["git_blob_sha1"], "entire original bounded SOURCE payload")
    payload = parse(payload_raw)
    need(payload["schema"] == "adview1542-native4-complete-source-payload-v1" and len(payload["files"]) == 112,
         "all unchanged installed producer source members")
    need(manifest["schema"] == "adview1542-native4-complete-materialized112-v1" and
         set(manifest["files"]) == set(payload["files"]), "complete actual installed file set")
    source_rows = {}
    for name, member in payload["files"].items():
        local = PurePosixPath(name)
        need(name and not local.is_absolute() and str(local) == name and ".." not in local.parts and
             "\\" not in name, "normalized frozen local member path")
        raw = member["text"].encode()
        need(set(member) == {"text", "bytes", "sha256", "git_blob_sha1", "mode"} and
             member["mode"] == 0o644 and len(raw) == member["bytes"] and sha(raw) == member["sha256"] and
             hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == member["git_blob_sha1"],
             "whole source member bytes, SHA256 and Git identity")
        row = dict(path=str(Q / name), bytes=len(raw), sha256=sha(raw), mode=0o644)
        need(manifest["files"][name] == row and whole_file(row, body=True) == raw,
             "every current source body remains exactly the original SOURCE input")
        source_rows[row["path"]] = row
    contract_raw = payload["files"]["source-contract.json"]["text"].encode()
    contract = parse(contract_raw)
    need(sha(contract_raw) == cfg["source_contract_sha256"] == report["source_contract_sha256"] and
         set(contract["files"]) == set(payload["files"]) - {"source-contract.json"} and
         len(contract["files"]) == 111, "the same whole nonrecursive contract at all three bindings")
    contract_files(contract)
    need(contract["candidate"] == candidate and contract["plan"] == report["planned"] and
         contract["runtime_admission_bound"] is False and all(v is None for v in contract["actual"].values()),
         "no mutable SOURCE code or self-referential filled authority slot")
    cold = cfg["cold"]
    need(set(cold) == {"authority_text", "authority_sha256", "request_canonical_sha256", "job_id",
                      "source_sha256", "binary_sha256", "build_directory", "physical_files"},
         "only the original complete cold binding fields")
    need(cold["authority_sha256"] == COLD_AUTHORITY_SHA256 and
         cold["request_canonical_sha256"] == COLD_REQUEST_SHA256 and cold["job_id"] == COLD_JOB and
         cold["source_sha256"] == CANDIDATE_SHA256 and cold["binary_sha256"] == BINARY_SHA256 and
         cold["build_directory"] == str(D) and report["original_cold_job"] == COLD_JOB,
         "this actual SOURCE binds the one completed own1542 cold")
    frozen_cold_files = {
        "build": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/build.json",
            "bytes": 47237,
            "sha256": "b8b05ef13b90bcfa4d5d77facccba888998d648c3b315cb3fce5b1e614dd09ec",
            "mode": 384
        },
        "own_report": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/own-controller-report.json",
            "bytes": 649,
            "sha256": "729269eb72c52e0c9c46ea59571be4ee03b16776c899e64b7b67666a593a71af",
            "mode": 384
        },
        "controller": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/own-cold-controller.py",
            "bytes": 23538,
            "sha256": "888a52707764201f1c5afeb4b4e573ad020281a67f738473612415f20a0506d3",
            "mode": 384
        },
        "configuration": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/own-cold-config.json",
            "bytes": 7025,
            "sha256": "441132977ed9ba675a58b32c24808486392ccdf5485131ef8dc1730694881bc4",
            "mode": 384
        },
        "admission": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/cold-v1-admission.json",
            "bytes": 1272,
            "sha256": "54d38ec4cb418565f289913f7d575884f33bbf197c5363fd4b6a73f0ac8efa73",
            "mode": 384
        },
        "manifest": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/source-v1/partition/manifest.json",
            "bytes": 5530,
            "sha256": "6542f8642b1ded78694c2742872b9718479e7b9883bd2d99508ae8a76da387d0",
            "mode": 420
        },
        "inventory": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/controller-input-inventory.json",
            "bytes": 64608,
            "sha256": "1aa4730a5513ebae81d5f19c56aba11e34798284f0a3fe4b2362504580cc8a1e",
            "mode": 384
        },
        "binary": {
            "path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/native-build-v1/heptatorch",
            "bytes": 6438912,
            "sha256": "f2652d95b47ea949fa69dfc963c5fa96a6096a217dc0c1c75669bce6e89ce7f8",
            "mode": 320
        }
    }
    need(cold["physical_files"] == frozen_cold_files, "all eight independently observed cold physical pins")
    cold_raw = {}
    for name, row in frozen_cold_files.items():
        if name != "binary":
            cold_raw[name] = whole_file(row, body=True)
        else:
            whole_file(row)
    build = parse(cold_raw["build"])
    own = parse(cold_raw["own_report"])
    partition = parse(cold_raw["manifest"])
    cold_inventory = parse(cold_raw["inventory"])
    need(len(cold_inventory) == 229 and own["build_sha256"] == frozen_cold_files["build"]["sha256"] and
         own["configuration_sha256"] == frozen_cold_files["configuration"]["sha256"] and
         build["manifest_sha256"] == frozen_cold_files["manifest"]["sha256"],
         "the whole original cold report, configuration, partition and 229-input closure")
    verifier = types.ModuleType("adview1542_bound_source_controller_verifier")
    verifier.__file__ = str(O / "source-controller.py")
    exec(compile(args[4], verifier.__file__, "exec", dont_inherit=True, optimize=0), verifier.__dict__)
    cold_result = verifier.verify_cold(cold["authority_text"].encode(), cold, build, own, partition)
    need(cold_result == proof["original_cold"], "same complete original authority verifier and result")
    need(proof["object_modes_observed_here_not_claimed_predeclared"] is True,
         "current object modes were observed by SOURCE, not invented from the build report")
    expected = {}
    def add(row):
        need(set(row) == {"path", "bytes", "sha256", "mode"}, "complete independently derived input pin")
        need(row["path"] not in expected or expected[row["path"]] == row,
             "one identity for every repeated physical input")
        expected[row["path"]] = row
    add(cfg["compressed_payload"])
    for row in frozen_cold_files.values():
        add(row)
    for path, pin in cold_inventory.items():
        need(set(pin) == {"bytes", "sha256", "mode"}, "all original cold input values")
        add(dict(path=path, **pin))
    need(len(build["inputs"]) == 36, "the whole original builder input population")
    for path, pin in build["inputs"].items():
        need(set(pin) == {"bytes", "sha256"} and
             {k: cold_inventory[path][k] for k in ("bytes", "sha256")} == pin,
             "every original compiler/linker/source input remains in the cold closure")
    candidate_pin = dict(path=str(D.parent / "source-v1/aggregate.hepta"), bytes=5062247,
                         sha256=CANDIDATE_SHA256, mode=0o644)
    need(cfg["candidate_source"] == candidate_pin, "the one exact complete1542 aggregate")
    add(candidate_pin)
    objects = proof["complete_objects"]
    need(len(objects) == len(build["units"]) == 30 and
         len({row["path"] for row in objects}) == 30, "all30 complete observed object identities")
    identity_keys = {"path", "bytes", "sha256", "mode", "dev", "ino", "nlink", "mtime_ns", "ctime_ns"}
    for unit, row in zip(build["units"], objects):
        need(unit["name"].isidentifier() and set(row) == identity_keys and
             row["path"] == str(D / (unit["name"] + ".o")) and
             row["bytes"] == unit["object_bytes"] and row["sha256"] == unit["object_sha256"] and
             row["nlink"] == 1 and 0 <= row["mode"] <= 0o7777,
             "same complete native object order, path, bytes and observed ordinary-file identity")
        add(physical(row))
    for row in source_rows.values():
        add(row)
    need(set(ledger) == set(expected), "independently derived complete input union, without omitted or extra paths")
    current = {}
    for path, row in ledger.items():
        need(set(row) == identity_keys and path == row["path"] and row["nlink"] == 1 and
             all(type(row[k]) is int for k in ("bytes", "mode", "dev", "ino", "nlink", "mtime_ns", "ctime_ns")) and
             physical(row) == expected[path], "all original whole input pins and exact integer identities")
        current[path] = whole_file(expected[path])
        need(current[path] == row, ("entire current input equals actual SOURCE metadata", path))
    need(all(current[row["path"]] == row for row in objects),
         "all30 object metadata identities are also in the independent ledger")
    hia_path = str(D.parent / "source-v1/report.json")
    need(hia_path in expected, "the original complete HIA SOURCE report is in the cold closure")
    hia_report = parse(whole_file(expected[hia_path], body=True))
    documents = {"source_report": hia_report, "build_report": build,
                 "own_cold_report": own, "producer_source_report": report}
    predicates = [
        dict(document="source_report", path=["status"],
             equals="PASS_ADVIEW1542_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_AND28_SOURCE_IDENTITIES_ONLY", kind="SOURCE_success"),
        dict(document="source_report", path=["functions"], equals=1542, kind="source_functions"),
        dict(document="source_report", path=["partition_units"], equals=30, kind="source_units"),
        dict(document="own_cold_report", path=["status"], equals="PASS_OWN_ADVIEW1542_COLD_BUILD_ONLY", kind="own_cold_success"),
        dict(document="build_report", path=["units_planned"], equals=30, kind="build_objects"),
        dict(document="own_cold_report", path=["tool_processes"], equals=31, kind="build_processes"),
        dict(document="build_report", path=["source_sha256"], equals=CANDIDATE_SHA256, kind="candidate_identity"),
        dict(document="producer_source_report", path=["status"], equals="PASS_SOURCE_ONLY", kind="producer_SOURCE_success"),
    ]
    all_predicates(documents, predicates)
    need(proof["source_controls"]["status"] == "SOURCE_ONLY_PASS" and
         proof["source_controls"]["planned"] == contract["plan"] and
         proof["source_controls"]["complete_files"] == 109 and
         proof["source_controls"]["candidate"]["whole_candidate_sha256"] == CANDIDATE_SHA256 and
         proof["source_controls"]["candidate"]["whole_functions"] == 1542 and
         proof["source_controls"]["candidate"]["named_bodies"] == 51,
         "the same complete actual four-case producer source proof")
    auxiliary = {row["path"]: whole_file(row) for row in auxiliary_pins}
    # No descriptor, Tensor, compiler or child process is created here.
    # Exact current identities are reread again by require_runtime immediately
    # before qualification starts. No installed code gains mutable authority.
    return dict(source=current[candidate_pin["path"]],
        objects=[current[row["path"]] for row in objects],
        external_inputs=[current[path] for path in sorted(current)],
        binary=str(D / "heptatorch"), binary_identity=current[str(D / "heptatorch")],
        source_contract=contract,
        current_input_pins=[expected[path] for path in sorted(expected)],
        auxiliary_pins=auxiliary_pins, auxiliary_identities=auxiliary,
        actual_evidence=dict(source_authority=authority_pin, producer_source_report=report_pin,
            producer_source_outputs=report["outputs"], cold_physical_files=frozen_cold_files,
            original_cold_authority=dict(embedded_in_exact_source_stdin=True,
                bytes=len(cold["authority_text"].encode()), sha256=COLD_AUTHORITY_SHA256,
                original_job=COLD_JOB),
            producer_source_job=authority["job_id"], complete_current_input_count=len(current),
            original_HIA_SOURCE=expected[hia_path], predicates=predicates,
            installed_source_code_changed_by_actual_binding=False))
