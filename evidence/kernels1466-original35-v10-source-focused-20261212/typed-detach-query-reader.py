"""Replay the three recorded V9 public reads; never launch native code or Torch."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback
import types

IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
FIXTURES = "9b3cb4d693bdd307e7980602356bc0cb620910aab2f95e80955d0a83318107e0"
ADMISSION = "8c8ae58674b3c9a3218f29b0de5fa41dcf4f3b32645953c66bdd388a6e68f435"
REPORT = "e8d0b46b779804a6675250d338e6a7007a76f39c793b3b946ceab46df8951ea2"
JOURNAL = "b21220822e8b50b69d6140d626116934ebc6b428b7af16e93df3bd417a6d3d56"
NATIVE = "6975b8f103013f121fcb821b65acd3e39d79a111a9e399b59147900093bfa779"
PROTOCOL = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
OBSERVER = "4f041444918c9bb4c1cbd1c7ca3072ce4ae7d03ccef38adb4fe50124aa7382a4"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
READER = "f527bf6df69a3be7d11cef4149555d046b608b0dbfd7c1d0c5d80402bd9ec2b1"
ORIGINAL = "c01590c17cc50b259182379e4394b6d354e959ca8df6f3bd19b313c3cbee570e"
DERIVED = "b18fd909db2745709a88b16de8da95718c6993059cabd9a50db8db67d2f17bb6"
DERIVER = "7486026c76fb823c5ab4b3be2486db4ebdbd628382d297b384ac36773de95ee9"
OWNER = "973ad37c6847c0ee2bd360f6656b6cf8957ed06ef31ede777b02af3649d7f7fd"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, rule, **details):
    if not ok:
        raise ValueError(rule + (": " + repr(details) if details else ""))


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def frames(raw, magic):
    result, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), "entire observed envelope header")
        found, count = struct.unpack_from("<8sQ", raw, at)
        need(found == magic and at + 16 + count <= len(raw), "entire observed envelope body")
        result.append((raw[at:at + 16 + count], raw[at + 16:at + 16 + count]))
        at += 16 + count
    need(at == len(raw), "complete observed stream consumed")
    return result


def audit(v9, patch, output):
    bound = {}
    def bind(path, expected=None):
        path = Path(path)
        raw = path.read_bytes()
        digest = sha(raw)
        if expected is not None:
            need(digest == expected, "complete fixed input identity", path=str(path))
        if str(path) in bound:
            need(bound[str(path)]["sha256"] == digest, "unchanged repeatedly read input")
        bound[str(path)] = dict(bytes=len(raw), sha256=digest)
        return raw
    candidate = v9 / "original35-prepared/candidate"
    native_root = v9 / "actual-complete-execution-v1/original35/native"
    suite, sources = native_root / "f64_48", native_root / "f64-48-source"
    entry = suite / "entry-00"
    original_report = json.loads(bind(suite / "report.json", REPORT))
    need(original_report["status"] == "FAIL" and original_report["native_sha256"] == IMAGE
         and original_report["native_executed"] is True and len(original_report["failures"]) == 1,
         "retain exact original actual F64 failure")
    original_error = original_report["failures"][0]["error"]
    need(original_error["type"] == "ValueError" and original_error["message"] ==
         "actual public metadata/raw reads leave every Owner byte unchanged", "exact original failure")
    derivation = load(patch / "derivation.py", bind(patch / "derivation.py", DERIVER), "read_relocation_derivation")
    old = bind(patch / "original-helper.py", ORIGINAL)
    new, source_proof = derivation.derive(old, bind(patch / "owners.hepta", derivation.OWNERS_SHA))
    need(new == bind(patch / "derived-helper.py", DERIVED), "exact sole-conjunct correction")
    transport = json.loads(bind(entry / "raw/transport.json"))
    need(transport == original_report["entry_groups"][0]["transport"], "original report transport identity")
    need(transport["status"] == "PASS" and transport["frames"] == 494
         and transport["actual_proc_exe_sha256"] == transport["selected_native_sha256"] == IMAGE
         and transport["exit_code"] == 0 and transport["stdout_EOF"] is True
         and transport["stderr_EOF"] is True and transport["forced_cleanup"] is False
         and transport["errors"] == [] and transport["stderr_bytes"] == transport["extra_stdout_bytes"] == 0,
         "original actual process, complete streams, no forced cleanup")
    need(bind(entry / "raw/stderr.bin") == bind(entry / "raw/extra-stdout-after-frames.bin") == b"",
         "original empty EOF tails")
    requests = frames(bind(entry / "raw/requests.frames.bin", transport["request_stream_sha256"]), b"HTOWNR01")
    responses = frames(bind(entry / "raw/responses.frames.bin", transport["response_stream_sha256"]), b"HTOWNS01")
    rows = [json.loads(line) for line in bind(entry / "owner-frames.jsonl", JOURNAL).splitlines()]
    intents = [json.loads(line) for line in bind(entry / "raw/request-intents.jsonl").splitlines()]
    need(len(requests) == len(responses) == len(rows) == len(intents) == 494, "entire original 494-frame stream")
    protocol_path = sources / "frozen719/frozen/protocol.py"
    bind(protocol_path.with_name("owner_client.py"), CLIENT)
    wire = load(protocol_path, bind(protocol_path, PROTOCOL), "recorded_read_wire")
    for index, (row, request, response, intent) in enumerate(zip(rows, requests, responses, intents)):
        need(row["index"] == index and row["request_bytes"] == len(request[1])
             and row["request_sha256"] == sha(request[1]) and row["response_bytes"] == len(response[1])
             and row["response_sha256"] == sha(response[1]), "all original journal/body bindings")
        need(intent == dict(frame=index + 1, intended_bytes=len(request[0]), intended_sha256=sha(request[0])),
             "every actual completed request matches its original recorded intent")
        status, records = wire.parse(response[1])
        need(status == row["status"] and len(records) == row["records"], "every original response decoded")
        body = request[1]
        need(body[:8] == b"HTORCH03" and len(body) >= 32, "ordinary tensor packet")
        count = struct.unpack_from("<Q", body, 8)[0]
        need(32 + 64 * count <= len(body), "all recorded command words present")
        commands = [list(struct.unpack_from("<8Q", body, 32 + 64 * i)) for i in range(count)]
        need(commands == row["commands"], "all original command words match the actual stream")
    selected = rows[491:494]
    token = selected[0]["commands"][0][1]
    need([row["commands"] for row in selected] == [
        [[13, token, 0, 0, 0, 0, 0, 0]], [[96, token, 0, 0, 0, 0, 0, 0]],
        [[98, token, 0, 2, 0, 0, 0, 0]]], "exact three original public read commands")
    blob_manifest = json.loads(bind(entry / "owner-blob-manifest.json"))
    blob_record = blob_manifest[OWNER]
    need(blob_record["path"] == "complete-owner/" + OWNER + ".bin.gz"
         and blob_record["sha256"] == OWNER and blob_record["bytes"] == 699024,
         "complete original physical Owner record")
    compressed = bind(entry / blob_record["path"], blob_record["compressed_sha256"])
    owner_bytes = gzip.decompress(compressed)
    need(len(compressed) == blob_record["compressed_bytes"] and len(owner_bytes) == 699024
         and sha(owner_bytes) == OWNER, "entire original Owner bytes retained")
    for index, row in enumerate(selected):
        need(row["status"] == 0 and row["records"] == 1
             and row["before"]["sha256"] == row["after"]["sha256"] == OWNER
             and row["before"]["length"] == row["after"]["length"] == len(owner_bytes)
             and row["before"]["pointer"] != row["after"]["pointer"],
             "each actual successful query preserved all bytes while committing a new Owner address")
        if index:
            need(selected[index - 1]["after"]["pointer"] == row["before"]["pointer"],
                 "actual consecutive successful Owner addresses")
        (output / (str(row["index"]) + "-request.frame")).write_bytes(requests[row["index"]][0])
        (output / (str(row["index"]) + "-response.frame")).write_bytes(responses[row["index"]][0])
    (output / "original-owner.bin.gz").write_bytes(compressed)
    (output / "original-three-frame-rows.json").write_text(json.dumps(selected, sort_keys=True, indent=2) + "\n")
    observer_path = sources / "owner736.py"
    bind(observer_path, OBSERVER)
    fixture_path = candidate / "tests/current_runtime_f64_fixtures.py"
    bind(candidate / "tools/current_runtime/successor_admission/runtime.py", ADMISSION)
    fixtures = load(fixture_path, bind(fixture_path, FIXTURES), "actual_V9_f64_fixture_adapter")
    need(fixtures.CURRENT_SOURCE == SOURCE and fixtures.CURRENT_IMAGE == IMAGE, "actual V9 fixture profile identity")
    cold = v9.parent / "kernels-original35-v1/work-v1/cold-1/native"
    bind(cold / "runtime.hepta", SOURCE)
    bind(cold / "heptatorch", IMAGE)
    actual_build = json.loads(bind(cold / "build.json", "784076e561629fd2fa6ee30995759c0a9a816df72e0098b7737db91467798f17"))
    actual_profile = json.loads(bind(cold / "manifest.json", "16326f3ed3216eb47d9657dd5a70f46f80940e4ab0d7c8e331a13321b372fd49"))
    need(actual_profile["runtime"]["sha256"] == actual_build["source_sha256"] == SOURCE
         and actual_build["functions"] == actual_build["complete_core_bodies_matched"] == 1466
         and actual_build["native_sha256"] == IMAGE and actual_build["units_planned"] == 28
         and actual_build["status"] == "PASS_NATIVE_BUILD_ONLY", "actual compiled profile, complete source and linked image")
    need(bind(cold / "owners.hepta", derivation.OWNERS_SHA) == bind(patch / "owners.hepta", derivation.OWNERS_SHA),
         "physical compiled wrapper equals the complete wrapper used by the helper source proof")
    bridge = types.SimpleNamespace(HERE=sources, OWNER=OBSERVER, SOURCE=fixtures.SOURCE, IMAGE=fixtures.IMAGE,
        PRODUCER="", PRODUCER_MANIFEST="", FROZEN_CANDIDATE=candidate, PRODUCER_CANDIDATE=candidate)
    adapter = fixtures.current_adapter_type(object, bridge, candidate, (), "f64")()
    adapter.repository = candidate
    class OwnerInputs:
        @staticmethod
        def bind(path, expected=None):
            return bind(path, expected)
    observer = adapter.make_owner(candidate, IMAGE, OwnerInputs())
    observer.pin_profile(cold / "heptatorch", cold / "runtime.hepta")
    need(observer.SOURCE == SOURCE and observer.IMAGE == IMAGE and observer.DESCRIPTOR == 672,
         "original production adapter performs both complete guard inverses and normal actual-profile binding")
    native_path = sources / "frozen719/native.py"
    native_raw = bind(native_path, NATIVE)
    native_tree = ast.parse(native_raw)
    native_class = next(node for node in native_tree.body if isinstance(node, ast.ClassDef) and node.name == "Native")
    methods = [node for node in native_class.body if isinstance(node, ast.FunctionDef) and node.name in ("one", "tensor")]
    need([node.name for node in methods] == ["one", "tensor"], "both complete original query methods")
    assignments = [node for node in native_tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id in ("WIDTH", "DTYPE")
                           or isinstance(target, ast.Tuple) and any(isinstance(x, ast.Name) and x.id == "BASE" for x in target.elts)
                           for target in node.targets)]
    need(len(assignments) == 3, "exact original physical layout and dtype constants")
    scope = dict(WIRE=wire, math=math, struct=struct, require=need)
    exec(compile(ast.Module(body=assignments + methods, type_ignores=[]), str(native_path), "exec"), scope)
    class RecordedReads:
        one, tensor = scope["one"], scope["tensor"]
        def __init__(self):
            self.at = 0
            self.owner = observer
        def capture(self, label):
            row = selected[0]["before"] if self.at == 0 else selected[self.at - 1]["after"]
            decoded = observer.decode_owner(owner_bytes, row["pointer"])
            checks = observer.verify_snapshot(decoded)
            need(checks == row["checks"], "all original committed Owner predicates replay exactly")
            return decoded, row, owner_bytes
        def exchange(self, body, label):
            need(self.at < 3 and body == requests[491 + self.at][1], "replay only exact actually executed query bytes")
            actual = wire.parse(responses[491 + self.at][1])
            self.at += 1
            return actual
    class Driver:
        def __init__(self):
            self.n = RecordedReads()
            self.checks = []
        def check(self, label, actual, expected):
            need(actual == expected, label)
            self.checks.append(dict(label=label, passed=True))
    test_root = candidate / "tests"
    reader_path = test_root / "rankn_kernels_original35/typed_detach_readback.py"
    reader = load(reader_path, bind(reader_path, READER), "fixed_typed_detach_reference_readback")
    reference_package = test_root / "rankn_kernels_original35/typed_detach_reference"
    reference_root = reference_package / "reference"
    integration = ast.parse(bind(patch / "original-typed_detach_integration.py",
        "b8745c041aefa28ed337f910b975aecf5d0e06741b1afd2a7e66ea3ccdbb1790"))
    reference_files = ast.literal_eval(next(node.value for node in integration.body
        if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name)
        and x.id == "REFERENCE_FILES" for x in node.targets)))
    actual_files = {str(path.relative_to(reference_package)) for path in reference_package.rglob("*") if path.is_file()}
    need(len(reference_files) == 19 and actual_files == set(reference_files), "all19 exact original collector files")
    for relative, digest in reader.PRODUCERS.items():
        bind(test_root / relative, digest)
    for relative, expected_file in reference_files.items():
        path = reference_package / relative
        need(path.is_file() and not path.is_symlink(), "complete regular original reference files")
        need(len(bind(path, expected_file["sha256"])) == expected_file["bytes"], "entire original reference extent")
    reference_rows, reference_audit = reader.load_reference(reference_root, test_root)
    expected = reference_rows["unsupported-F64-detach"]["stages"][0]["tensors"]["root"]
    old_module = load(patch / "original-helper.py", old, "retained_failed_read_helper")
    new_module = load(patch / "derived-helper.py", new, "corrected_successful_read_helper")
    old_driver = Driver()
    failure = None
    try:
        old_module.Successor.observe(None, old_driver, token, expected, "recorded-original-source")
    except ValueError as error:
        failure = dict(type=type(error).__name__, message=str(error))
    need(failure == {key: original_error[key] for key in ("type", "message")}
         and old_driver.n.at == 3 and old_driver.checks == [],
         "the original exact assertion fails on the three untouched stored reads")
    new_driver = Driver()
    observed = new_module.Successor.observe(None, new_driver, token, expected, "recorded-original-source")
    need(new_driver.n.at == 3 and len(new_driver.checks) == 19,
         "all original metadata, identities, logical bytes and physical bytes compared")
    for path, row in bound.items():
        need(sha(Path(path).read_bytes()) == row["sha256"], "all actual original inputs remain unchanged")
    return dict(
        schema="heptatorch.typed-detach.successful-read-relocation-replay.v1",
        status="PASS_EXACT_THREE_RECORDED_PUBLIC_READS", native_executed=False, torch_executed=False,
        original_F64_gate_status="FAIL_RETAINED", original_F64_report_sha256=REPORT,
        original_failure_reproduced=failure, source_derivation=source_proof,
        original_process=transport, original_stream_frames_verified=494,
        actual_query_frame_indices=[491, 492, 493], actual_query_opcodes=[13, 96, 98],
        owner_sha256=OWNER, owner_bytes=len(owner_bytes), all_owner_byte_differences=0,
        actual_pointer_pairs=[[row["before"]["pointer"], row["after"]["pointer"]] for row in selected],
        corrected_helper_checks=new_driver.checks, actual_reference=reference_audit,
        actual_logical_hex=observed["logical"].hex(), actual_physical_hex=observed["storage"].hex(),
        full_original_entry_replayed=False, typed_detach_native_lifetime_replayed=False,
        whole_original35_qualified=False, full_pytorch_rewrite_complete=False,
        all_inputs_unchanged=True, inputs=bound,
        native_query_method_source_sha256=NATIVE, physical_decoder_source_sha256=OBSERVER,
        actual_fixture_adapter_sha256=FIXTURES, actual_source_sha256=SOURCE, actual_functions=1466,
        reader_sha256=sha(Path(__file__).read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v9-root", type=Path, required=True)
    parser.add_argument("--patch-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    result, code = None, 1
    try:
        result = audit(args.v9_root.resolve(), args.patch_root.resolve(), args.output.resolve())
        code = 0
    except BaseException as error:
        result = dict(status="FAIL", native_executed=False, torch_executed=False,
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], report_sha256=sha((args.output / "report.json").read_bytes()),
                         native_executed=False, torch_executed=False), sort_keys=True), flush=True)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
