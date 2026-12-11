#!/usr/bin/env python3
"""Pure original7 outer verification plus complete marker-domain Owner readback."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("resource7 pure readback: " + message)


def load(path, name, raw):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def census(root):
    rows = set()
    for path in root.rglob("*"):
        need(not path.is_symlink(), "no evidence symlinks")
        if path.is_file():
            rows.add(path.relative_to(root).as_posix())
        else:
            need(path.is_dir(), "no special evidence file")
    return rows


SOURCE1173 = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
ORIGINAL_READER = "4a8717e4a850b220eee6dfc9149a3c2bc344b8dcf3370b20bf14d9e97eb8bf25"
EXTRA_RECORD_KEYS = frozenset(("owner", "case_directory", "predicate",
                              "no_native_command_added", "original_numeric_budget_unchanged"))


def canonical(value):
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))


def reader_inverse(raw, proof):
    need(proof["schema"] == "heptatorch.original35.activation1173.resource-reader-inverse.v1"
         and proof["original_sha256"] == ORIGINAL_READER and proof["derived_sha256"] == sha(raw),
         "complete externally bound original reader inverse")
    value = raw.decode("utf-8")
    for edit in reversed(proof["changes"]):
        at = edit["offset"]
        need(value[at:at + len(edit["after"])] == edit["after"], "exact complete reader inverse slice")
        value = value[:at] + edit["before"] + value[at + len(edit["after"]):]
    need(value == proof["original_utf8"] and sha(value.encode()) == ORIGINAL_READER,
         "every original resource7 reader byte restored")
    return dict(original_sha256=ORIGINAL_READER, derived_sha256=sha(raw),
                changes=len(proof["changes"]), whole_file_inverse_exact=True)


def pure_audit(event, arguments):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp",
                 "os.fork", "os.forkpty", "resource.prlimit", "resource.setrlimit"):
        raise RuntimeError("pure marker reader refuses execution and process limit changes")
    if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
        raise RuntimeError("pure marker reader refuses Torch")
    if event == "open" and arguments and isinstance(arguments[0], (str, bytes)):
        name = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if name == "/proc" or name.startswith("/proc/"):
            raise RuntimeError("pure marker reader refuses live process observations")


def replay_transports(directory, report, inputs, image):
    import struct
    indexed = {}
    for suite in report["suites"]:
        base = directory / suite["suite"] / "actual"
        for transport in suite["native_transports"]:
            folder = base / transport["case"]
            raw = inputs.bind(folder / "transport/transport.json")
            ledger = json.loads(raw)
            need(ledger["executable_sha256"] == image and ledger["exit_code"] == 0
                 and ledger["responses_before_stdin_eof"] is True,
                 "each original native stream ends successfully after open-stdin responses")
            requests = inputs.bind(folder / "transport/requests.frames.bin", transport["requests_sha256"])
            responses = inputs.bind(folder / "transport/responses.frames.bin", transport["responses_sha256"])
            commands = []
            at = frames = 0
            while at < len(requests):
                need(at + 16 <= len(requests) and requests[at:at + 8] == b"HTOWNR01",
                     "complete original request envelope")
                size = struct.unpack_from("<Q", requests, at + 8)[0]
                need(at + 16 + size <= len(requests), "complete original request body")
                body = requests[at + 16:at + 16 + size]
                if body[:8] == b"HTORCH03":
                    need(len(body) >= 32, "complete original command header")
                    count = struct.unpack_from("<Q", body, 8)[0]
                    need(32 + 64 * count <= len(body), "complete original command table")
                    commands.extend(tuple(struct.unpack_from("<8Q", body, 32 + 64 * n))
                                    for n in range(count))
                at += 16 + size
                frames += 1
            need(at == len(requests) and frames == ledger["frames"] == transport["frames"]
                 and frames == len(ledger["rows"]), "every original request frame consumed")
            at = response_frames = 0
            while at < len(responses):
                need(at + 16 <= len(responses) and responses[at:at + 8] == b"HTOWNS01",
                     "complete original response envelope")
                size = struct.unpack_from("<Q", responses, at + 8)[0]
                need(32 <= size <= 1 << 20 and at + 16 + size <= len(responses),
                     "complete bounded original response body")
                need(response_frames < len(ledger["rows"])
                     and ledger["rows"][response_frames] == dict(frame=response_frames + 1,
                         pid=ledger["pid"], response_bytes=size, stdin_open=True),
                     "each actual response matches its original physical ledger row")
                at += 16 + size
                response_frames += 1
            need(at == len(responses) and response_frames == frames, "every response frame consumed")
            opcodes = sorted({command[0] for command in commands})
            need(opcodes == transport["opcodes"] and 3 not in opcodes
                 and not set(opcodes).intersection((115, 116, 117, 118, 119)),
                 "the original old-dispatch resource command domain is unchanged")
            key = str(folder.resolve(strict=True))
            need(key not in indexed, "one complete stream pair per original resource recipe")
            indexed[key] = dict(commands=commands, frames=frames, pid=ledger["pid"],
                                requests_sha256=sha(requests), responses_sha256=sha(responses))
    need(len(indexed) == 7, "all seven original native stream pairs")
    return indexed


def verify_request(record, streams):
    folder = Path(record["case_directory"])
    need(folder.is_absolute() and str(folder.resolve(strict=True)) in streams,
         "each observed domain belongs to one actually executed original case")
    request = record["actual_request_operands"]
    if record["role"] == "backward":
        need(set(request) == {"x", "y", "seed", "count"}, "complete original backward request")
        matched = [row for row in streams[str(folder.resolve())]["commands"]
                   if row[0] == 58 and row[1] == request["y"] and row[2] == request["seed"]
                   and row[3] == 1 and row[4:] == (0, 0, 0, 0)]
    else:
        need(record["role"] == "r3" and set(request) == {"root", "root_tensor"},
             "complete original R3 request")
        matched = [row for row in streams[str(folder.resolve())]["commands"]
                   if row[0] == 58 and row[1] == request["root_tensor"] and row[3] == 0
                   and row[4:] == (0, 0, 0, 0)]
    need(matched, "the physically decoded public root occurs in an actual recorded backward request")
    return dict(case_directory=str(folder.resolve()), actual_backward_request_matches=len(matched),
                request_operands=request)


def replay_domain(decoder, marker, record, owner, relation):
    need(type(owner) is bytes and owner and record["role"] in ("backward", "r3"),
         "one complete original physical Owner and exact domain role")
    state = decoder.State(owner)
    raw, checked = marker.physical_domain(state, record["role"], record["actual_request_operands"],
                                         record["actual_reachable_nodes"])
    need(raw == owner and checked["physical_owner_sha256"] == sha(owner)
         and checked["physical_owner_bytes"] == len(owner),
         "all domain facts and the request root come from the exact complete Owner")
    expected = dict(checked, owner=record["owner"], case_directory=record["case_directory"],
                    predicate=relation, no_native_command_added=True, original_numeric_budget_unchanged=True)
    need(set(record) == set(checked) | EXTRA_RECORD_KEYS
         and canonical(record) == canonical(expected),
         "the entire recorded physical domain, every field and every 84Q, reexecutes exactly")
    need(record["owner"]["sha256"] == sha(owner) and record["owner"]["bytes"] == len(owner),
         "archive identity equals recomputed physical domain identity")
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resource-implementation", type=Path, required=True)
    parser.add_argument("--expected-resource-contract-sha256", required=True)
    parser.add_argument("--expected-reader-sha256", required=True)
    parser.add_argument("--expected-derivation-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__ and "torch" not in sys.modules,
         "pure isolated unoptimized -I -S -B reader")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12), "actual CPython3.12 reader")
    sys.addaudithook(pure_audit)
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_relative_to(directory), "fresh separate readback output")
    output.mkdir(parents=True)
    common_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    raw = common_path.read_bytes()
    need(sha(raw) == PROFILE, "unchanged original physical input reader")
    common = load(common_path, "resource7_readback_inputs", raw)
    inputs = common.Inputs()
    reader_raw = inputs.bind(Path(__file__).resolve(), args.expected_reader_sha256)
    reader_derivation = json.loads(inputs.bind(Path(__file__).with_suffix(".derivation.json"),
                                               args.expected_derivation_sha256))
    own_inverse = reader_inverse(reader_raw, reader_derivation)
    implementation = args.resource_implementation.resolve(strict=True)
    contract = json.loads(inputs.bind(implementation / "source-contract.json",
                                     args.expected_resource_contract_sha256))
    for name, expected in contract["inputs"].items():
        path = implementation / name
        need(path.resolve().is_relative_to(implementation), "declared implementation input stays within its root")
        inputs.bind(path, expected)
    marker_path = implementation / "marker_proof.py"
    marker = load(marker_path, "resource7_readback_marker",
                  inputs.bind(marker_path, contract["inputs"]["marker_proof.py"]))
    need(marker.SOURCE == SOURCE1173 and len(marker.IMAGE) == 64
         and all(x in "0123456789abcdef" for x in marker.IMAGE), "exact final1173 source and actual cold image")
    prepared = args.prepared.resolve(strict=True)
    preparation = json.loads(inputs.bind(prepared / "resource-preparation.json",
                                        args.expected_preparation_sha256))
    need(preparation["all206_complete_source_inverses_verified"] is True
         and preparation["native_hia_or_elf_changed"] is False
         and preparation["source_sha256"] == marker.SOURCE
         and preparation["native_sha256"] == marker.IMAGE
         and preparation["source_contract_sha256"] == args.expected_resource_contract_sha256
         and preparation["helper_sha256"] == contract["inputs"]["marker_proof.py"]
         and preparation["allocation_thresholds_numeric_expected_values_and_owner_equations_changed"] is False,
         "the complete declared actual-source preparation")
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "resource7_readback_runtime", inputs.bind(runtime_path))
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    report = json.loads(inputs.bind(directory / "report.json", args.expected_report_sha256))
    outer_path = repository / "tests/qualify_current_runtime.py"
    outer_raw = inputs.bind(outer_path)
    _, outer_inverse = runtime.restore_observer("tests/qualify_current_runtime.py", outer_raw, inputs.bind)
    sys.path.insert(0, str(repository / "tests"))
    outer = load(outer_path, "resource7_frozen_original_outer_reader", outer_raw)
    metrics = outer.qualify_resource7(report, profile["build_sha256"], directory, inputs)
    need(metrics["cases"] == metrics["native_sessions"] == 7 and metrics["allocation_controls"] == 3,
         "all seven original cases and all three actual allocation refusals/recoveries")
    need(profile["functions"] == 1247 and profile["units"] == 25
         and profile["source_sha256"] == marker.SOURCE and profile["native_sha256"] == marker.IMAGE,
         "one complete actual1173/24-unit build profile")
    actual_source = runtime.actual_source(inputs.bind)
    canonical_source, actual_inverse = runtime.restore_canonical(actual_source, inputs.bind)
    actual_functions, canonical_functions = marker.functions(actual_source), marker.functions(canonical_source)
    composition = marker.verify_source(actual_functions, canonical_functions)
    _, relation = marker.specialize(actual_functions[marker.ALIAS], canonical_functions[marker.ALIAS])
    streams = replay_transports(directory, report, inputs, marker.IMAGE)
    owners = {}
    checks = []
    for suite in ("r4", "backward", "r3"):
        adaptation = directory / suite / "adaptation"
        binding_path = adaptation / "source-bindings.json"
        original_binding = report["inputs"][str(binding_path.resolve())]
        binding_raw = inputs.bind(binding_path, original_binding["sha256"])
        need(len(binding_raw) == original_binding["bytes"], "complete original producer-bound adapter proof")
        bindings = json.loads(binding_raw)
        proof = bindings["resource_marker_allocation_source_proof"]
        need(proof["actual_source_sha256"] == marker.SOURCE
             and proof["actual_native_sha256"] == marker.IMAGE
             and proof["native_execution_source_is_complete_actual1173"] is True
             and proof["historical_specialization_is_source_proof_only"] is True
             and proof["allocation_budgets_or_resource_assertions_changed"] is False,
             "actual native source and proof-only specialization are distinct")
        need(canonical(proof["actual_current_source_inverse"]) == canonical(actual_inverse)
             and canonical(proof["complete_nested_wrapper_proof"]) == canonical(composition)
             and canonical(proof["marker"]) == canonical(relation),
             "complete actual1173-to-original800 source composition reexecutes")
        marker_directory = adaptation / "actual-preserve-marker-source"
        need(json.loads(inputs.bind(marker_directory / "complete-proof.json")) == proof,
             "complete on-disk marker proof equals the producer-bound adapter proof")
        records = proof["actual_domain_checks"]
        need({path.name for path in marker_directory.glob("actual-domain-*.json")} ==
             {"actual-domain-%03d.json" % n for n in range(1, len(records) + 1)},
             "all and only the declared complete observed domains")
        need({path.name for path in marker_directory.glob("owner-*.xz")} ==
             {Path(record["owner"]["path"]).name for record in records},
             "all and only the complete physical Owner captures are consumed")
        minimum = 3 if suite == "backward" else (1 if suite == "r3" else 0)
        need(proof["actual_domain_check_count"] == len(records) and len(records) >= minimum,
             "every originally required live allocation domain was actually observed")
        if not records:
            continue
        derivations = [row for row in bindings["edits"] if row["derived_path"] == "owner_state.py"]
        need(len(derivations) == 1, "one recorded complete raw State decoder derivation")
        derivation = derivations[0]
        state_path = adaptation / "owner_state.py"
        state_raw = inputs.bind(state_path, derivation["derived_sha256"])
        restored = state_raw
        for edit in reversed(derivation["edits"]):
            before, after = bytes.fromhex(edit["before_hex"]), bytes.fromhex(edit["after_hex"])
            need(restored.count(after) == edit["count"], "exact original State inverse anchor")
            restored = restored.replace(after, before, edit["count"])
        original = inputs.bind(Path(derivation["original_path"]), derivation["original_sha256"])
        need(restored == original and derivation["changed_definitions"] == ["State"],
             "only the original State format-tag bindings were derived")
        decoder = load(state_path, "resource7_replayed_raw_state_" + suite, state_raw)
        for ordinal, record in enumerate(records, 1):
            need(record["role"] == suite and record["graph66_absent"] is True
                 and record["no_native_command_added"] is True,
                 "the exact originally requested live graph domain")
            row = record["owner"]
            path = Path(row["path"]).resolve(strict=True)
            need(path.is_relative_to(adaptation.resolve()), "recorded owner remains inside its actual adapter output")
            packed = inputs.bind(path, row["compressed_sha256"])
            need(len(packed) == row["compressed_bytes"] and 0 < row["bytes"] <= 1 << 28,
                 "bounded complete owner archive")
            decoder_xz = lzma.LZMADecompressor()
            owner = decoder_xz.decompress(packed, max_length=row["bytes"] + 1)
            need(decoder_xz.eof and not decoder_xz.unused_data
                 and len(owner) == row["bytes"] and sha(owner) == row["sha256"],
                 "one complete actual Owner stream, exact bytes and digest")
            need(json.loads(inputs.bind(marker_directory / ("actual-domain-%03d.json" % ordinal))) == record,
                 "the entire individual observed-domain file equals its producer-bound record")
            request_proof = verify_request(record, streams)
            checked = replay_domain(decoder, marker, record, owner, relation)
            owners[row["sha256"]] = row
            checks.append(dict(suite=suite, ordinal=ordinal, owner_sha256=row["sha256"],
                               live_descriptors=len(checked["actual_live_descriptors"]),
                               observed_graph_ops=checked["observed_graph_ops"],
                               physical_owner_sha256=checked["physical_owner_sha256"],
                               complete_scanned_descriptors=checked["complete_scanned_descriptors"],
                               actual_request_proof=request_proof))
    original_files = census(directory)
    manifest = {}
    for name in sorted(original_files):
        raw = inputs.bind(directory / name)
        manifest[name] = dict(bytes=len(raw), sha256=sha(raw))
    need(not any(x == "torch" or x.startswith("torch.") for x in sys.modules),
         "reader never imported Torch")
    inputs.recheck()
    need(census(directory) == original_files, "complete original evidence directory unchanged")
    (output / "evidence-files.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (output / "read-files.json").write_text(json.dumps(inputs.records, indent=2, sort_keys=True) + "\n")
    result = dict(schema="heptatorch.original35.activation1173.resource7-readback.v1",
        status="PASS_ORIGINAL7_OUTER_AND_COMPLETE_MARKER_DOMAIN_READBACK",
        source_sha256=marker.SOURCE, native_sha256=marker.IMAGE, functions=1247, units=25,
        actual_build_sha256=profile["build_sha256"], complete_original_reader_inverse=own_inverse,
        actual_resource_contract_sha256=args.expected_resource_contract_sha256,
        complete_same_owner_and_actual_request_root_replayed=True,
        every_original_request_and_response_frame_consumed=True,
        complete_marker_source_composition_reexecuted=composition,
        native_report_sha256=args.expected_report_sha256, source_preparation_sha256=args.expected_preparation_sha256,
        original_outer_observer_sha256=sha(outer_raw), complete_original_outer_source_inverse=outer_inverse,
        original_outer_resource_predicates_reexecuted=True, original_resource_census=metrics,
        marker_domain_checks=len(checks), marker_owner_files=len(owners),
        marker_owner_bytes=sum(row["bytes"] for row in owners.values()), actual_domain_checks=checks,
        complete_original_execution_directory_files=len(manifest),
        original_all_owner_rollback_predicates_reexecuted_here=False,
        original_all_owner_rollback_predicates_executed_by_native_producer=True,
        complete_marker_owner_bytes_consumed=True, all_bound_inputs_unchanged=True,
        evidence_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
        read_manifest_sha256=sha((output / "read-files.json").read_bytes()),
        native_executed=False, Torch_executed=False, historical_PASS_transferred=False,
        original35_coordinator_modified_by_this_reader=False, original206_source_files_modified_by_this_reader=False,
        original_numeric_OOM_or_deadlines_changed=False,
        full_pytorch_rewrite_complete=False)
    (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k:result[k] for k in ("status", "marker_domain_checks", "marker_owner_files",
                                          "complete_original_execution_directory_files")}), flush=True)


if __name__ == "__main__":
    main()
