#!/usr/bin/env python3
"""Read selected failure evidence from one exact, digest-pinned failed CI artifact."""
import argparse
import ast
import gzip
import io
import hashlib
import json
import os
import re
import struct
from pathlib import Path, PurePosixPath
import sys
import types
import tarfile
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49609182032
ARTIFACT = 16916158542
HEAD = "8328df5b7074231440dadbe4c73a369d2d222795"
ZIP_BYTES = 2149538657
ZIP_SHA = "2256cd4f8467f3fb4de48b2ade9231413ecdfed327b33c9bb03cc57d5d64a9a4"
TAR_SHA = "8d9cd7ead1542707df7a2eaef44889b48351aa587878e39d7b5f769b701cb36e"
PREFIX = "runner-temp/hia-nested-dual-options/"
SELECTED = {
    PREFIX + "evidence/same-image/report.json": "coordinator-report.json",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.json": "native-nested88-runner.json",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.stderr": "native-nested88.stderr",
    PREFIX + "evidence/same-image/processes/native-nested88/runner.stdout": "native-nested88.stdout",
    PREFIX + "evidence/same-image/native/nested88/report.json": "nested88-report.json",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.json": "mixed88-execution-runner.json",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.stderr": "mixed88-execution.stderr",
    PREFIX + "evidence/same-image/native/nested88/execution/runner.stdout": "mixed88-execution.stdout",
    PREFIX + "evidence/same-image/native/nested88/gate/report.json": "mixed88-supervised-report.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/report.json": "mixed88-native-report.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.json": "mixed88-native-runner.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.stderr": "mixed88-native.stderr",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/native88/runner.stdout": "mixed88-native.stdout",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/raw-replay88/runner.json": "mixed88-replay-runner.json",
    PREFIX + "evidence/same-image/native/nested88/gate/processes/raw-replay88/runner.stderr": "mixed88-replay.stderr",
    PREFIX + "evidence/same-image/native/nested88/gate/replay.json": "mixed88-replay-report.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/observations.json": "case000000-observations.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/owner-objects.json": "case000000-owner-objects.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/events.json": "case000000-events.json",
    PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/transport/requests.frames.bin": "case000000-requests.frames.bin",
    PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/transport/responses.frames.bin": "case000000-responses.frames.bin",
    PREFIX + "application/composed/aggregate.hepta": "nested2330-aggregate.hepta",
    PREFIX + "application/training2307/aggregate.hepta": "dual2307-aggregate.hepta",
    "workspace/tests/typed_view_vjp_common_v1/support.py": "original-wire-adapter.py",
    "workspace/tests/typed_view_vjp_common_v1/original/wire/protocol.py": "original-wire-protocol.py",
    "workspace/tests/typed_view_vjp_common_v1/original/native.py": "original-native-predicates.py",
    PREFIX + "evidence/same-image/native/nested88/gate/producer/scope.py": "original-coexistence-scope.py",
    PREFIX + "application/candidate.json": "application-candidate.json",
    PREFIX + "application/native/build.json": "application-build.json",
}
REQUIRED = {name for name, output in SELECTED.items() if output in (
    "coordinator-report.json", "native-nested88-runner.json", "native-nested88.stderr",
    "native-nested88.stdout", "mixed88-execution.stderr",
    "case000000-observations.json", "case000000-owner-objects.json",
    "case000000-events.json", "case000000-requests.frames.bin", "case000000-responses.frames.bin",
    "mixed88-native-report.json", "nested2330-aggregate.hepta", "dual2307-aggregate.hepta",
    "application-candidate.json", "application-build.json", "original-wire-adapter.py",
    "original-wire-protocol.py", "original-native-predicates.py", "original-coexistence-scope.py")}
MAX_SELECTED_BYTES = 64 << 20


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


class StripRedirectAuthorization(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        need(urllib.parse.urlsplit(target).scheme == "https", "HTTPS artifact redirect")
        redirected = super().redirect_request(request, response, code, message, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        data = self.stream.read(count)
        self.hash.update(data)
        self.size += len(data)
        return data



def framed(raw, magic):
    """Parse every original transport byte without starting a native process."""
    result, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), "complete original frame header")
        tag, size = struct.unpack_from("<8sQ", raw, at)
        need(tag == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "exact original frame magic and bounded complete body")
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), "every retained transport byte consumed")
    return result


def response(raw):
    need(len(raw) >= 32, "complete original tensor response")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "exact tensor response protocol")
    if status:
        need(count == 0 and len(raw) == 32, "complete original error response")
        return status, []
    result, at = [], 32
    for _ in range(count):
        need(at + 32 <= len(raw), "complete original response record")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        need(error == 0 and at + size <= len(raw), "complete zero-error response payload")
        result.append(dict(opcode=opcode, value=value, payload_bytes=size,
                           payload_sha256=digest(raw[at:at + size]), payload_hex=raw[at:at + size].hex()))
        at += size
    need(at == len(raw), "entire original response consumed")
    return status, result


def commands(raw):
    need(len(raw) >= 32, "complete original request header")
    magic, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORCH03" and reserved == 0 and size == len(raw)
         and 0 <= count <= 16383 and 32 + count * 64 <= len(raw),
         "complete original tensor request extent and population")
    return [list(struct.unpack_from("<8Q", raw, 32 + 64 * i)) for i in range(count)]


def original_wire_adapter(selected_output):
    """Load only complete fixed protocol primitives and the complete original adapter class."""
    pins = {
        "original-wire-adapter.py": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f",
        "original-wire-protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
        "original-native-predicates.py": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
        "original-coexistence-scope.py": "237ef2df13b26b30259a6781fbede2b91cfe9341dcb33c2bc39b390c7645378d",
    }
    sources, facts = {}, {}
    for name, expected in pins.items():
        raw = (selected_output / name).read_bytes()
        need(digest(raw) == expected, "whole exact originally executed protocol/predicate source: " + name)
        sources[name] = raw.decode()
        facts[name] = dict(bytes=len(raw), sha256=digest(raw))
    protocol = sources["original-wire-protocol.py"]
    nodes = {node.name:node for node in ast.parse(protocol).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    namespace = dict(struct=struct, MIB=1 << 20)
    extracted = {}
    for name in ("Payload", "packet", "parse"):
        text = ast.get_source_segment(protocol, nodes[name]) + "\n"
        extracted[name] = dict(bytes=len(text.encode()), sha256=digest(text.encode()))
        exec(compile(text, "exact-original-protocol:" + name, "exec",
                     dont_inherit=True, optimize=0), namespace)
    original = types.SimpleNamespace(**{name:namespace[name] for name in ("Payload","packet","parse")})
    support = sources["original-wire-adapter.py"]
    tree = ast.parse(support)
    mapping = [node.value for node in tree.body if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == "OPCODES" for target in node.targets)]
    need(len(mapping) == 1, "one original fixed opcode mapping")
    opcodes = ast.literal_eval(mapping[0])
    need(opcodes == {163:201, 164:202, 165:211, 166:212}, "complete original legacy-to-native opcode map")
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "WireAdapter"]
    need(len(classes) == 1, "one complete original WireAdapter class")
    complete_class = ast.get_source_segment(support, classes[0]) + "\n"
    scope = dict(OPCODES=opcodes)
    exec(compile(complete_class, "exact-original-WireAdapter", "exec",
                 dont_inherit=True, optimize=0), scope)
    adapter = scope["WireAdapter"](original)
    recorded_scope = sources["original-coexistence-scope.py"]
    old_request = 'release=(211,1,4,h,0,0,0,0)if opcode==218 else(opcode,1,10,h,0,0,0,0)'
    need(recorded_scope.count(old_request) == 1,
         "the actual original coexistence source supplies211 directly to the165-based adapter")
    proof = dict(complete_sources=facts, complete_original_protocol_primitives=extracted,
        complete_original_adapter_class=dict(bytes=len(complete_class.encode()), sha256=digest(complete_class.encode())),
        original_opcode_map=opcodes, original_direct211_release_context=old_request,
        no_original_source_or_predicate_changed=True)
    print(json.dumps(dict(diagnostic="complete-original-wire-adapter", **proof,
        source=complete_class), sort_keys=True), flush=True)
    return original, adapter, proof


def audit_release(outer, members, selected_output):
    """Bind the failed release to entire framed bytes and exact native source."""
    native = json.loads((selected_output / "mixed88-native-report.json").read_bytes())
    need(native["status"] == "FAIL" and native["native_executed"] and native["children"] == []
         and native["error"] == "('coexistence-218-release-real-legacy-view', 'complete result count and opcode order')",
         "exact first-case failure at the original strict result-count/opcode predicate")
    observations = json.loads((selected_output / "case000000-observations.json").read_bytes())
    objects = json.loads((selected_output / "case000000-owner-objects.json").read_bytes())
    events = json.loads((selected_output / "case000000-events.json").read_bytes())
    requests = framed((selected_output / "case000000-requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = framed((selected_output / "case000000-responses.frames.bin").read_bytes(), b"HTOWNS01")
    frames = observations["frames"]
    exchanges = [row for row in events if row["kind"] == "exchange"]
    need(len(requests) == len(responses) == len(frames) == len(exchanges) > 0,
         "every original frame has its complete request, response and event")
    bound = []
    for index, (request, reply, frame, event) in enumerate(zip(requests, responses, frames, exchanges), 1):
        need(frame["frame"] == event["frame"] == index
             and frame["request_sha256"] == event["request_sha256"] == digest(request)
             and frame["response_sha256"] == event["response_sha256"] == digest(reply)
             and event["request_bytes"] == len(request) and event["response_bytes"] == len(reply),
             "original complete frame/event/transport identities and order")
        command_rows = commands(request)
        status, result = response(reply)
        need(frame["observed_status"] == status and frame["commands"] == len(command_rows),
             "original observed status and request count match full raw bytes")
        bound.append(dict(frame=index, label=frame["label"], status=status,
            command_words=command_rows, response_records=result,
            request=dict(bytes=len(request), sha256=digest(request)),
            response=dict(bytes=len(reply), sha256=digest(reply))))
    label = "coexistence-218-release-real-legacy-view"
    failed = [row for row in bound if row["label"] == label]
    need(len(failed) == 1 and failed[0]["frame"] == len(bound)
         and failed[0]["status"] == 0 and len(failed[0]["command_words"]) == 1,
         "one final failed release frame has success status and one request")
    failed = failed[0]
    command = failed["command_words"][0]
    need(command[:3] == [211, 1, 4] and command[3] != 0 and command[4:] == [0, 0, 0, 0],
         "actual request is the ordinary legacy211 release contract")
    original, adapter, adapter_proof = original_wire_adapter(selected_output)
    raw_status, raw_records = original.parse(responses[-1])
    parsed_status, parsed_records = adapter.parse(responses[-1])
    raw_codes = [row["opcode"] for row in raw_records]
    parsed_codes = [row["opcode"] for row in parsed_records]
    need(raw_status == parsed_status == 0 and raw_codes == [211]
         and raw_records[0]["value"] == 1 and raw_records[0]["payload"] == b"",
         "the actual native release returned one exact successful211 acknowledgement")
    need(adapter.packet((tuple(command),)) == requests[-1] and parsed_codes == [165],
         "complete original adapter leaves direct211 request but maps its native211 response to165")
    original_predicate = len(parsed_records) == 1 and parsed_codes == [command[0]]
    need(not original_predicate, "exact original strict predicate fails after original response adaptation")
    corrected = [165, *command[1:]]
    corrected_request = adapter.packet((tuple(corrected),))
    need(corrected_request == requests[-1]
         and len(parsed_records) == 1 and parsed_codes == [corrected[0]],
         "logical165 uses identical original native bytes and passes the unchanged strict predicate")
    failed.update(request_hex=requests[-1].hex(), response_hex=responses[-1].hex(),
        raw_native_result_count_and_opcode_order_passed=True,
        original_logical_requested_opcode=command[0], original_adapter_response_opcodes=parsed_codes,
        original_complete_result_count_and_opcode_order_passed=original_predicate,
        corrected_logical_request=corrected, corrected_request_bytes_identical=True,
        corrected_unchanged_strict_result_count_and_opcode_order_passed=True)
    print(json.dumps(dict(diagnostic="exact-original-failed-release-frame", **failed),
                     sort_keys=True), flush=True)
    for row in bound[-5:-1]:
        print(json.dumps(dict(diagnostic="original-preceding-complete-frame", **row),
                         sort_keys=True), flush=True)

    # The strict base predicate fails before CapturedRun can record the normal
    # success-path after Owner. Preserve that absence; do not invent a state.
    labels = {"coexistence-218-before", "coexistence-218-successful-real-view-create-before",
              "coexistence-218-successful-real-view-create-after", "coexistence-218-live-view-owner",
              label + "-before", label + "-after"}
    rows = [row for row in observations["owners"] if row["label"] in labels]
    need(len([row for row in rows if row["label"] == label + "-before"]) == 1,
         "entire exact release before-Owner was retained")
    print(json.dumps(dict(diagnostic="original-release-owner-captures", owners=rows,
        release_after_owner_retained=any(row["label"] == label + "-after" for row in rows)),
        sort_keys=True), flush=True)
    case = PREFIX + "evidence/same-image/native/nested88/gate/native/case-000000/"
    wanted = {}
    for row in rows:
        value = objects[row["sha256"]]
        need(row["live"] == 1 and value["sha256"] == row["sha256"] and value["bytes"] == row["length"]
             and value["file"] == row["file"] == "owners/" + row["sha256"] + ".bin.gz"
             and 0 < value["bytes"] <= 64 << 20, "complete exact release-adjacent live Owner CAS identity")
        name = case + value["file"]
        item = members[name]
        need(item["kind"] == "file" and "hardlink_to" not in item
             and item["size"] == value["compressed_bytes"] <= MAX_SELECTED_BYTES
             and item["sha256"] == value["compressed_sha256"],
             "entire compressed Owner agrees with verified archive manifest")
        wanted[name] = value
    records = {}
    with outer.open("native-evidence.tar") as stream:
        with tarfile.open(fileobj=stream, mode="r|") as archive:
            for member in archive:
                if member.name not in wanted:
                    continue
                value = wanted[member.name]
                need(member.name not in records and member.isfile() and not member.islnk()
                     and member.size == value["compressed_bytes"], "exact ordinary original Owner member")
                source = archive.extractfile(member)
                need(source is not None, "complete original release Owner stream")
                with source:
                    compressed = source.read(MAX_SELECTED_BYTES + 1)
                need(len(compressed) == value["compressed_bytes"]
                     and digest(compressed) == value["compressed_sha256"], "every compressed original Owner byte")
                with gzip.GzipFile(fileobj=io.BytesIO(compressed), mode="rb") as owner:
                    raw = owner.read(value["bytes"] + 1)
                    need(owner.read(1) == b"", "no trailing decompressed Owner bytes")
                need(len(raw) == value["bytes"] and digest(raw) == value["sha256"],
                     "entire physical release-adjacent Owner decompressed and verified")
                output = "release-owner-" + value["sha256"] + ".bin.gz"
                (selected_output / output).write_bytes(compressed)
                records[member.name] = dict(output=output, compressed_bytes=len(compressed),
                    compressed_sha256=digest(compressed), bytes=len(raw), sha256=digest(raw))
    need(set(records) == set(wanted), "all and only requested entire Owner objects read back")

    pins = {
        "nested2330-aggregate.hepta": ("fa4a085ed0e3988dc5f0e2e4e726c10b16aa84952686009e83a9f9aacd65c052", 2330),
        "dual2307-aggregate.hepta": ("7cb3ae5c317d47db62195680b4ff0627723a728ca40a555a79df4d72d805778e", 2307),
    }
    desired = {
        "command", "cross217220_previous_command", "u1542_rankn_adview_command",
        "u1542_rankn_adview_emit_response", "u1542_rankn_adview_drop_tensor",
        "u1542_rankn_adview_lookup", "view_ro211_lookup", "tb220_previous_command",
        "tensor_row_release", "tb221_previous_tensor_row_release",
    }
    sources, complete_bodies = {}, {}
    for filename, (pin, population) in pins.items():
        raw = (selected_output / filename).read_bytes()
        need(digest(raw) == pin, "complete exact previously built native source")
        header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
        found = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
        bodies = {m[1].decode(): m[0] for m in found}
        need(len(found) == len(bodies) == population
             and header + b"".join(bodies.values()) == raw,
             "every native source byte and unique function accounted for")
        complete_bodies[filename] = bodies
        selected = {}
        for name in sorted(desired & set(bodies)):
            source_body = bodies[name]
            outname = filename.removesuffix(".hepta") + "--" + name + ".hepta"
            (selected_output / outname).write_bytes(source_body)
            selected[name] = dict(output=outname, bytes=len(source_body), sha256=digest(source_body),
                callees=sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"', source_body))))
            print(json.dumps(dict(diagnostic="complete-original-native-function", image=filename,
                function=name, **selected[name], source=source_body.decode()), sort_keys=True), flush=True)
        sources[filename] = dict(bytes=len(raw), sha256=digest(raw), functions=population, selected=selected)
    common = desired - {"command", "cross217220_previous_command"}
    need(all(name in complete_bodies["nested2330-aggregate.hepta"]
             and name in complete_bodies["dual2307-aggregate.hepta"]
             and complete_bodies["nested2330-aggregate.hepta"][name] == complete_bodies["dual2307-aggregate.hepta"][name]
             for name in common), "selected inherited release/response bodies unchanged between2307 and2330")
    report = dict(schema="heptatorch.nested2330.original-release-frame-readback.v1",
        status="PASS_EXACT_ORIGINAL_ADAPTER_OPCODE_MISMATCH_READBACK",
        original_run=RUN, original_artifact=ARTIFACT, original_case=0,
        original_failed_frame=failed, complete_frames_verified=len(bound),
        complete_original_wire_adapter_proof=adapter_proof,
        actual_native211_release_acknowledgement_correct=True,
        incorrect_direct_native_opcode_supplied_to_legacy_adapter=True,
        original_owner_captures=rows, complete_original_owner_objects_read_back=records,
        original_native_sources=sources, selected_inherited_release_response_functions_unchanged=True,
        no_original_predicate_modified=True, numerical_tests_rerun=False,
        failed_run_requalified=False, original_native_failure_preserved=True)
    dump(selected_output / "original-release-frame-readback.json", report)
    print(json.dumps(dict(diagnostic="exact-original-release-frame-readback", **report), sort_keys=True), flush=True)
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated Python without site or bytecode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    selected_output = output / "selected"
    selected_output.mkdir()
    token = os.environ["GH_TOKEN"]
    need(bool(token), "read-only GitHub Actions token is present")
    opener = urllib.request.build_opener(StripRedirectAuthorization())

    def request(suffix):
        return urllib.request.Request(
            "https://api.github.com/repos/" + REPOSITORY + suffix,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-exact-failure-evidence-reader"})

    with opener.open(request("/actions/artifacts/" + str(ARTIFACT)), timeout=90) as response:
        raw_metadata = response.read((1 << 20) + 1)
    need(len(raw_metadata) <= 1 << 20, "bounded artifact identity response")
    metadata = json.loads(raw_metadata)
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-nested-dual-options-49609182032-1"
         and metadata["size_in_bytes"] == ZIP_BYTES and not metadata["expired"]
         and metadata["digest"] == "sha256:" + ZIP_SHA
         and metadata["workflow_run"]["id"] == RUN
         and metadata["workflow_run"]["head_sha"] == HEAD
         and metadata["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact original failed run, commit and finalized artifact digest")
    print(json.dumps(dict(stage="download-original-artifact", run=RUN, artifact=ARTIFACT,
                          bytes=ZIP_BYTES, sha256=ZIP_SHA)), flush=True)
    zip_path = output / "original-artifact.zip"
    total, zip_hash = 0, hashlib.sha256()
    with opener.open(request("/actions/artifacts/" + str(ARTIFACT) + "/zip"), timeout=90) as response:
        with zip_path.open("xb") as destination:
            while block := response.read(1 << 20):
                total += len(block)
                need(total <= ZIP_BYTES, "artifact download stays within exact recorded length")
                zip_hash.update(block)
                destination.write(block)
    need(total == ZIP_BYTES and zip_hash.hexdigest() == ZIP_SHA,
         "complete original artifact ZIP bytes match GitHub's retained digest")
    print(json.dumps(dict(stage="zip-digest-verified", bytes=total, sha256=ZIP_SHA)), flush=True)

    saved, seen = {}, set()
    with zipfile.ZipFile(zip_path) as outer:
        infos = outer.infolist()
        need(len(infos) == 3 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
             "exact three-file original transport envelope")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096, "bounded manifest and checksums")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == 88200,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and 0 < archive["size"] == outer.getinfo("native-evidence.tar").file_size <= 64 << 30,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        present = set(SELECTED) & set(members)
        need(REQUIRED <= present, "original coordinator, failing process receipt and stderr retained")
        for name in present:
            need(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
                 and 0 <= members[name]["size"] <= MAX_SELECTED_BYTES,
                 "selected evidence is a bounded original regular file")
        with outer.open("native-evidence.tar") as nested:
            reader = DigestReader(nested)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for member in tar:
                    need(member.name in members and member.name not in seen,
                         "every original tar member has one exact manifest entry")
                    seen.add(member.name)
                    if member.name not in present:
                        continue
                    expected = members[member.name]
                    need(member.isfile() and not member.islnk() and member.size == expected["size"],
                         "selected member is the original ordinary file")
                    stream = tar.extractfile(member)
                    need(stream is not None, "selected original member has a byte stream")
                    with stream:
                        raw = stream.read(MAX_SELECTED_BYTES + 1)
                    need(len(raw) == expected["size"] and digest(raw) == expected["sha256"],
                         "entire selected member bytes equal original transport manifest")
                    name = SELECTED[member.name]
                    (selected_output / name).write_bytes(raw)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw))
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
        release_readback = audit_release(outer, members, selected_output)
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=sorted(set(SELECTED) - present),
        original_release_frame_readback=release_readback,
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    for source, row in saved.items():
        path = selected_output / row["output"]
        raw = path.read_bytes()
        print(json.dumps(dict(diagnostic="selected-original-file", original_path=source, **row)), flush=True)
        if path.suffix in (".stderr", ".stdout"):
            for index, line in enumerate(raw.decode("utf-8", errors="backslashreplace").splitlines(), 1):
                print(json.dumps(dict(diagnostic="original-process-stream", file=path.name,
                                      line=index, text=line)), flush=True)
        elif path.suffix == ".json":
            value = json.loads(raw)
            keys = ("status", "native_executed", "all_required_gates_completed", "failures", "traceback",
                    "completed", "cases", "planned_cases", "error", "error_type", "message", "started",
                    "exit_code", "stdout_EOF", "stderr_EOF", "stderr_bytes", "stderr_sha256",
                    "timed_out", "forced_cleanup", "cleanup_errors", "command", "functions", "units_planned",
                    "source_sha256", "native_sha256", "objects_reused", "all_inputs_unchanged")
            print(json.dumps(dict(diagnostic="original-report-fields", file=path.name,
                                  fields={key: value[key] for key in keys if key in value}),
                             sort_keys=True), flush=True)
    print(json.dumps(dict(status=receipt["status"],
        note="Read-only diagnosis of the failed nested2330 run. A started child is not an admitted numerical gate; original status and streams are unchanged.")),
        flush=True)


if __name__ == "__main__":
    main()
