#!/usr/bin/env python3
"""Read every byte of the exact failed720 artifact and decode its retained Owner resources."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import zipfile

ARTIFACT = dict(id=16947862594, run_id=49681685982, job_id=153032386973,
    head_sha="e16d685dce7941697688ee7d4b43fef5e1888302", bytes=2372191632,
    sha256="b77b7acf0e14c53329ab476b094ec148605567963d799c58783df7183994ff32")
TAR = dict(bytes=4606914560, sha256="bdaef12dc12cd6849fbfaf724be5e89decb4f325e605496e2a823d8bd15672dc",
           members=47505)
SOURCE_SHA = "b94ec1eb647f19c2a0a8b26e16548d24206d9118eda31427d7df9b1fd0d6e7d3"
BINARY_SHA = "d4b89d913639787946b1ec7c308db8c42ecd5dcbd675e6cca132851d441ea2be"
CONSTRUCTOR_SHA = "41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"
ROOT = "runner-temp/hia-f32-public-ad-lifecycle-v2/"
NATIVE = ROOT + "evidence/lifecycle-qualification/native/"
FAILURE = "all complete Storage, Version and Buffer rows have exact declared data or descriptor-page owners"
BASE, TAG, BLOCK_BYTES = 139264, 1 << 63, 65536
SELECTED = (
    NATIVE + "report.json", NATIVE + "cases.jsonl", ROOT + "application/candidate.json",
    ROOT + "evidence/lifecycle-qualification/report.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stdout",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stderr",
)
SOURCES = {
    "tests/f32_public_ad_lifecycle_v2/lifecycle.py": "e6986c1ed53d23a6f519e5f02e596914e6c80b01f01b7053a22a5a730b612589",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and not any(part in (".", "..") for part in path.parts) and "\0" not in name,
         "normalized contained original member")
    return path


class DigestReader:
    def __init__(self, stream):
        self.stream, self.digest, self.size = stream, hashlib.sha256(), 0

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def rows(raw):
    values = [json.loads(line) for line in raw.splitlines()]
    need(all(type(value) is dict for value in values), "complete JSON object rows")
    return values


def retained_owner(selected, batch, witness):
    key, length = witness["sha256"], witness["length"]
    need(re.fullmatch("[0-9a-f]{64}", key) and type(length) is int and 0 < length <= 64 << 20,
         "whole original nonempty Owner witness")
    prefix = batch + "owner-cas/"
    manifest = json.loads(selected[prefix + "owners/" + key + ".json"])
    need(manifest["schema"] == "heptatorch.whole-owner-cas.v1"
         and manifest["sha256"] == key and manifest["bytes"] == length
         and manifest["block_bytes"] == BLOCK_BYTES
         and len(manifest["blocks"]) == (length + BLOCK_BYTES - 1) // BLOCK_BYTES,
         "complete physical Owner manifest")
    chunks = []
    for number, digest in enumerate(manifest["blocks"]):
        need(re.fullmatch("[0-9a-f]{64}", digest), "original raw block key")
        raw = gzip.decompress(selected[prefix + "blocks/" + digest + ".gz"])
        need(identity(raw) == dict(bytes=min(BLOCK_BYTES, length - number * BLOCK_BYTES), sha256=digest),
             "complete decompressed Owner block identity")
        chunks.append(raw)
    raw = b"".join(chunks)
    need(identity(raw) == dict(bytes=length, sha256=key), "complete reconstructed Owner identity")
    return raw


def decode_owner(raw):
    def q(at):
        need(type(at) is int and 0 <= at <= len(raw) - 8, "word inside complete original Owner")
        return struct.unpack_from("<Q", raw, at)[0]

    need(len(raw) >= BASE + 128, "whole original Owner header")
    slots, pool = q(BASE + 16), q(BASE + 24)
    start = BASE + 144 + 552 * slots
    need(0 < slots <= 4096 and start + pool == len(raw), "complete arena extent")
    tables = {}
    for kind in range(1, 9):
        table = {}
        for slot in range(slots):
            at = BASE + 128 + ((kind - 1) * slots + slot) * 64
            row = struct.unpack_from("<8Q", raw, at)
            need(row[1] in (0, 1), "all original table row state words")
            if row[1]:
                need(0 < row[0] <= 0xffffffff, "actual live row generation")
                table[(row[0] << 32) | (kind << 24) | (slot + 1)] = row
        tables[kind] = table

    def storage(token):
        need(token in tables[2], "actual live Storage handle")
        row = tables[2][token]
        need(row[5] > 0 and row[3] <= row[4] and row[2] + row[4] <= pool,
             "whole actual Storage extent and strong owner")
        payload = raw[start + row[2]:start + row[2] + row[3]]
        return row, payload

    next_node = q(8)
    need(0 < next_node <= 65536, "actual descriptor directory bound")
    pages, page_storages, page_buffers = {}, set(), set()
    for page_index in range((next_node + 255) // 256):
        pointer, buffer = q(4096 + page_index * 8), q(6144 + page_index * 8)
        need(pointer & TAG and buffer in tables[6], "actual permanent descriptor page")
        hold = tables[6][buffer]
        row, payload = storage(hold[2])
        need(hold[3:] == (1, 0, 0, 0, 0)
             and row[2:] == (pointer & (TAG - 1), 172032, 172032, 1, 1, 0),
             "all original permanent page Buffer/Storage words")
        need(hold[2] not in page_storages and buffer not in page_buffers, "unique permanent page ownership")
        pages[page_index] = pointer
        page_storages.add(hold[2])
        page_buffers.add(buffer)

    nodes = {}
    for index in range(1, next_node):
        at = start + (pages[index >> 8] & (TAG - 1)) + (index & 255) * 672
        need(at + 672 <= len(raw), "complete original descriptor extent")
        node = struct.unpack_from("<84Q", raw, at)
        need(node[38] in (0, 1), "actual descriptor state")
        if node[38]:
            nodes[index] = node

    tensors, data_counts, version_counts = {}, collections.Counter(), collections.Counter()
    for token, row in tables[1].items():
        index = row[6]
        need(index in nodes, "Tensor row owns actual live descriptor")
        node = nodes[index]
        need(node[24] == token and node[30] == 1 and row[2:5] == (node[27], node[28], node[29]),
             "complete actual Tensor/descriptor resource identity")
        stored, payload = storage(node[27])
        need(node[28] in tables[3], "actual live Tensor Version")
        data_counts[node[27]] += 1
        version_counts[node[28]] += 1
        tensors[token] = dict(node=index, descriptor_words=list(node), row=list(row),
            storage=list(stored), version=list(tables[3][node[28]]),
            physical=identity(payload), physical_hex=payload.hex())

    # Observe the explicit native constructor's descriptor+160/+256 resource.
    # The resulting report states exact predicates; it does not execute or repair
    # the old observer, and a mismatch remains visible as a failed predicate.
    workspaces, workspace_counts, workspace_handles = {}, collections.Counter(), set()
    for index, node in nodes.items():
        if not (node[20] or node[32]):
            continue
        handle = node[32]
        hold = tables[6].get(handle)
        row, payload = storage(hold[2]) if hold is not None else (None, b"")
        checks = dict(
            descriptor_pointer_and_hold_both_present=bool(node[20] and handle),
            exact_private_Buffer_words=hold is not None and hold[3:] == (1, 0, 0, 0, 0),
            actual_F32_descriptor=node[72] == 0,
            exact_four_bytes_per_element=row is not None and row[3] == 4 * node[1],
            exact_Owner_relative_pointer=row is not None and node[20] == TAG + row[2],
            exact_unexpired_Storage=row is not None and row[6:] == (1, 0),
            distinct_descriptor_workspace_handle=handle not in workspace_handles,
            distinct_from_permanent_pages=handle not in page_buffers and
                row is not None and hold[2] not in page_storages)
        if hold is not None:
            workspace_counts[hold[2]] += 1
        workspace_handles.add(handle)
        workspaces[index] = dict(descriptor=index, handle=handle, pointer=node[20],
            buffer_row=None if hold is None else list(hold),
            storage_row=None if row is None else list(row),
            physical=identity(payload), physical_hex=payload.hex(), predicates=checks,
            all_workspace_predicates=all(checks.values()))

    complete_counts = data_counts + workspace_counts
    expected_storages = set(complete_counts) | page_storages
    expected_buffers = workspace_handles | page_buffers
    old_predicates = dict(
        data_and_page_storage_disjoint=not set(data_counts).intersection(page_storages),
        Storage_population=set(tables[2]) == set(data_counts) | page_storages,
        Version_population=set(tables[3]) == set(version_counts),
        Buffer_population=set(tables[6]) == page_buffers)
    complete_predicates = dict(
        data_and_page_storage_disjoint=not set(complete_counts).intersection(page_storages),
        Storage_population=set(tables[2]) == expected_storages,
        Version_population=set(tables[3]) == set(version_counts),
        Buffer_population=set(tables[6]) == expected_buffers,
        all_workspace_predicates=all(row["all_workspace_predicates"] for row in workspaces.values()),
        actual_data_and_workspace_strong_references=all(tables[2][token][5] == count
                                                       for token, count in complete_counts.items()),
        actual_Version_references=all(tables[3][token][3] == count for token, count in version_counts.items()),
        no_other_table_resources=all(not tables[kind] for kind in (4, 5, 7, 8)))
    return dict(owner=identity(raw), slots=slots, pool=pool, live_descriptors=len(nodes),
        all_live_descriptor_words={str(k): list(v) for k, v in nodes.items()},
        all_live_table_rows={str(k): {str(t): list(v) for t, v in table.items()}
                             for k, table in tables.items()},
        actual_Tensors={str(k): v for k, v in tensors.items()},
        actual_graph_workspaces={str(k): v for k, v in workspaces.items()},
        old_census_predicates=old_predicates, all_old_census_predicates=all(old_predicates.values()),
        workspace_aware_predicates=complete_predicates,
        all_workspace_aware_predicates=all(complete_predicates.values()),
        unclassified_by_old_Storage=sorted(set(tables[2]) - set(data_counts) - page_storages),
        unclassified_by_old_Buffer=sorted(set(tables[6]) - page_buffers),
        unclassified_after_workspace_Storage=sorted(set(tables[2]) - expected_storages),
        unclassified_after_workspace_Buffer=sorted(set(tables[6]) - expected_buffers))


def frames(raw, magic):
    result, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), "complete original transport frame header")
        seen, size = struct.unpack_from("<8sQ", raw, at)
        need(seen == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "exact original transport framing")
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), "every original transport byte consumed")
    return result


def decode_frames(selected, batch):
    requests = frames(selected[batch + "transport/requests.frames.bin"], b"HTOWNR01")
    responses = frames(selected[batch + "transport/responses.frames.bin"], b"HTOWNS01")
    original = rows(selected[batch + "frames.jsonl"])
    need(len(requests) == len(responses) == len(original), "all original paired physical frames")
    decoded = []
    for number, (request, response, record) in enumerate(zip(requests, responses, original), 1):
        magic, count, total, reserved = struct.unpack_from("<8s3Q", request)
        need(magic == b"HTORCH03" and total == len(request) and reserved == 0
             and 32 + 64 * count <= len(request), "actual complete tensor request")
        commands = [list(struct.unpack_from("<8Q", request, 32 + 64 * i)) for i in range(count)]
        magic, version, count, status = struct.unpack_from("<8s3Q", response)
        need(magic == b"HTORSP03" and version == 3, "actual complete tensor response")
        replies, at = [], 32
        if status:
            need(count == 0 and len(response) == 32, "failed frame has no partial replies")
        for _ in range(count):
            need(at + 32 <= len(response), "complete actual reply header")
            opcode, error, value, size = struct.unpack_from("<4Q", response, at)
            at += 32
            need(error == 0 and at + size <= len(response), "exact actual response extent and status")
            payload = response[at:at + size]
            replies.append(dict(opcode=opcode, value=value, payload=identity(payload), payload_hex=payload.hex()))
            at += size
        need(at == len(response) and record["frame"] == number
             and record["request_sha256"] == identity(request)["sha256"]
             and record["response_sha256"] == identity(response)["sha256"]
             and record["actual_status"] == status, "every original physical byte binds its recorded frame")
        if not status:
            need([reply["opcode"] for reply in replies] == [command[0] for command in commands],
                 "all original successful replies correspond to their exact commands")
        decoded.append(dict(record=record, commands=commands, replies=replies,
                            complete_request=identity(request), complete_response=identity(response)))
    return decoded


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent diagnostic directory")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == ARTIFACT["bytes"], "exact original ZIP extent")
    with args.zip.open("rb") as stream:
        digest = DigestReader(stream)
        while digest.read(1 << 20):
            pass
    need(digest.digest.hexdigest() == ARTIFACT["sha256"], "entire exact original ZIP SHA-256")
    metadata = json.loads(args.metadata.read_bytes())
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact official producer/run/head artifact identity")
    selected, seen, regular_hashes, captured_bytes = {}, set(), {}, 0
    with zipfile.ZipFile(args.zip) as zipped:
        infos = zipped.infolist()
        bundle = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        need(len(infos) == len(bundle) and {i.filename for i in infos} == bundle
             and all(not i.is_dir() for i in infos), "whole original four-member ZIP bundle")
        need(zipped.getinfo("manifest.json").file_size <= 256 << 20, "bounded complete manifest")
        manifest_raw = zipped.read("manifest.json")
        manifest = json.loads(manifest_raw)
        need(zipped.read("SHA256SUMS").decode("ascii").splitlines() ==
             [TAR["sha256"] + "  native-evidence.tar",
              identity(manifest_raw)["sha256"] + "  manifest.json"], "full manifest and TAR checksum receipt")
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and not manifest["missing_inputs"]
             and manifest["archive"]["sha256"] == TAR["sha256"]
             and manifest["archive"]["size"] == TAR["bytes"], "whole original archive receipt")
        index = {row["path"]: row for row in manifest["members"]}
        need(len(index) == len(manifest["members"]) == TAR["members"], "complete exact original member census")
        source_paths = sorted(name for name, row in index.items()
                              if row.get("sha256") == SOURCE_SHA and row["kind"] == "file")
        need(source_paths, "actual complete2388 HIA source retained by exact digest")
        wanted = set(SELECTED) | {"workspace/" + name for name in SOURCES} | set(source_paths)
        wanted.update(name for name, row in index.items()
                      if name.startswith(NATIVE + "batch-") and row["kind"] == "file")
        pending = list(wanted)
        while pending:
            name = pending.pop()
            need(name in index and index[name]["kind"] == "file", "selected original file exists: " + name)
            link = index[name].get("hardlink_to")
            if link and link not in wanted:
                wanted.add(link)
                pending.append(link)
        with zipped.open("native-evidence.tar") as packed:
            stream = DigestReader(packed)
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name in index and info.name not in seen, "each manifested original member exactly once")
                    seen.add(info.name)
                    row = index[info.name]
                    need(info.mode == int(row["mode"], 8) and info.uid == row["uid"] and info.gid == row["gid"],
                         "every original member mode/uid/gid")
                    if info.isdir():
                        need(row["kind"] == "directory", "exact directory kind")
                    elif info.issym():
                        need(row["kind"] == "symlink" and info.linkname == row["target"], "complete symlink identity")
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"] == "file" and info.linkname == row["hardlink_to"], "complete hardlink identity")
                    else:
                        need(info.isfile() and row["kind"] == "file" and info.size == row["size"],
                             "every actual complete regular file extent")
                        payload = tar.extractfile(info)
                        need(payload is not None, "whole original file stream")
                        read = DigestReader(payload)
                        chunks = []
                        while True:
                            chunk = read.read(1 << 20)
                            if not chunk:
                                break
                            if info.name in wanted:
                                chunks.append(chunk)
                                captured_bytes += len(chunk)
                                need(info.size <= 96 << 20 and captured_bytes <= 512 << 20,
                                     "bounded selected original evidence")
                        fact = dict(bytes=read.size, sha256=read.digest.hexdigest())
                        need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                             "every original regular file SHA-256 and extent: " + info.name)
                        regular_hashes[info.name] = fact
                        if info.name in wanted:
                            selected[info.name] = b"".join(chunks)
            while stream.read(1 << 20):
                pass
            need(stream.size == TAR["bytes"] and stream.digest.hexdigest() == TAR["sha256"],
                 "whole sequential TAR SHA-256 including padding and EOF")
        need(seen == set(index), "all47505 original members visited")
        for name, row in index.items():
            if row["kind"] != "file" or "hardlink_to" not in row:
                continue
            chain, at = set(), name
            while at not in regular_hashes:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "original hardlink resolves only within exact archive")
                chain.add(at)
                at = index[at]["hardlink_to"]
            need(regular_hashes[at] == dict(bytes=row["size"], sha256=row["sha256"]),
                 "every hardlink has exact full resolved content identity")
            if name in wanted:
                need(at in selected, "selected hardlink payload retained")
                selected[name] = selected[at]
        native_readback = zipped.read("native-member-readback.json")
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(args.zip.stat()), "entire downloaded original archive unchanged")
    need(set(SELECTED) <= set(selected), "all original failure and supervision files present")
    report = json.loads(selected[NATIVE + "report.json"])
    need(report["schema"] == "heptatorch.f32-public-ad-v2.native-lifecycle720.v1"
         and report["status"] == "FAIL_NATIVE_F32_V2_LIFECYCLE720"
         and report["exception_type"] == "AssertionError" and report["message"] == FAILURE
         and report["planned_cases"] == 720 and report["native_executed"] is True,
         "exact original native failure preserved")
    candidate = json.loads(selected[ROOT + "application/candidate.json"])
    need(candidate["functions"] == report["build"]["functions"] == 2388
         and candidate["native_bytes"] == 9019392 and candidate["units"] == 43
         and candidate["native_sha256"] == report["build"]["native_sha256"] == BINARY_SHA
         and candidate["source_sha256"] == report["build"]["source_sha256"] == SOURCE_SHA,
         "whole original source and exact cold image, without executing either")
    for relative in ("application/native/heptatorch", "application/cold2/native/heptatorch"):
        native_path = ROOT + relative
        need(native_path in index and index[native_path]["kind"] == "file"
             and index[native_path]["size"] == 9019392
             and index[native_path]["sha256"] == BINARY_SHA,
             "both complete actual native binary payloads bind the independently verified source image")
    for name, pin in SOURCES.items():
        need(identity(selected["workspace/" + name])["sha256"] == pin, "whole original reader source: " + name)
    source = selected[source_paths[0]]
    need(all(selected[name] == source for name in source_paths), "every retained exact source copy is identical")
    functions = {m[1].decode(): m[0] for m in re.finditer(
        rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M)}
    need(len(functions) == 2388 and "scalar_previous_typed_descriptor" in functions,
         "entire frozen2388 source includes the actual complete constructor")
    constructor_matches_fixed_ancestor = identity(functions["scalar_previous_typed_descriptor"]) == \
        dict(bytes=14438, sha256=CONSTRUCTOR_SHA)
    completed_rows = rows(selected[NATIVE + "cases.jsonl"])
    need(len(completed_rows) == report["cases"], "every completed original case record is retained")
    args.output.mkdir(parents=True, exist_ok=False)
    batch_names = sorted({name.split(NATIVE, 1)[1].split("/", 1)[0] for name in selected
                          if name.startswith(NATIVE + "batch-")})
    need(batch_names, "actual original native batch retained")
    all_decoded, batch_reports, failure_observations = [], {}, []
    for name in batch_names:
        batch = NATIVE + name + "/"
        decoded = decode_frames(selected, batch)
        witnesses = rows(selected[batch + "owner-witnesses.jsonl"])
        need(witnesses, "actual retained Owner observations")
        observed = []
        for ordinal, witness in enumerate(witnesses):
            need(0 <= witness["frame"] <= len(decoded), "actual Owner observation frame range")
            raw = retained_owner(selected, batch, witness)
            facts = decode_owner(raw)
            observed.append(dict(ordinal=ordinal, witness=witness, decoded=facts))
            if witness["label"] == report["current_case"] + ":constructed:whole-owner":
                failure_observations.append(dict(batch=name, ordinal=ordinal,
                    witness=witness, decoded=facts))
        transport_key = batch + "transport/transport.json"
        transport = json.loads(selected[transport_key]) if transport_key in selected else None
        if transport is not None:
            need(transport["frames"] == len(decoded) and transport["executable_sha256"] == BINARY_SHA,
                 "actual completed transport receipt matches full retained frames/image")
            need(all(row["pid"] == transport["pid"] for row in witnesses), "same retained original native PID")
        dump(args.output / (name + "-physical-frames.json"), decoded)
        dump(args.output / (name + "-whole-Owners.json"), observed)
        all_decoded.extend(decoded)
        batch_reports[name] = dict(frames=len(decoded), Owner_observations=len(observed),
                                  transport_receipt=transport, historical_receipt_present=transport is not None)
    need(len(failure_observations) == 1, "one exact retained constructed Owner at the actual failing case")
    failure_owner = failure_observations[0]
    need(not failure_owner["decoded"]["all_old_census_predicates"],
         "original exact population assertion independently reproduced from physical Owner")
    receipt = json.loads(selected[ROOT + "evidence/lifecycle-qualification/processes/native/runner.json"])
    need(receipt["started"] is True and receipt["exit_code"] != 0, "actual failed supervised producer")
    facts = dict(schema="heptatorch.f32-public-ad-v2.lifecycle720-original-Owner-diagnostic.v1",
        status="PASS_EXACT_ORIGINAL720_FAILURE_OWNER_READBACK", original_artifact=ARTIFACT, original_tar=TAR,
        all_original_member_bytes_modes_and_links_checked=True, complete_regular_files=len(regular_hashes),
        actual_failure_status=report["status"], actual_failure_message=report["message"],
        actual_completed_native_cases=report["cases"], actual_current_case=report["current_case"],
        complete_retained_case_record_count=len(completed_rows),
        exact_original_source=identity(source), exact_original_constructor=identity(functions["scalar_previous_typed_descriptor"]),
        exact_original_binary=dict(bytes=9019392, sha256=BINARY_SHA),
        actual_constructor_equals_fixed1524_ancestor=constructor_matches_fixed_ancestor,
        fixed_ancestor_constructor=dict(bytes=14438, sha256=CONSTRUCTOR_SHA),
        batches=batch_reports, retained_frames=len(all_decoded), actual_failure_Owner=failure_owner,
        original_supervisor=receipt, original_status_preserved=True, original_failure_relabelled_as_pass=False,
        retained_code_imported=False, retained_code_executed=False, native_executed=False, Torch_imported=False,
        numerical_qualification_granted=False, lifecycle_qualification_granted=False,
        capacity2409_qualification_transferred=False, original_archive_modified=False,
        full_pytorch_rewrite_complete=False)
    dump(args.output / "diagnosis.json", facts)
    dump(args.output / "selected-member-identities.json",
         {name: identity(raw) for name, raw in selected.items()})
    (args.output / "original-native-report.json").write_bytes(selected[NATIVE + "report.json"])
    (args.output / "original-candidate.json").write_bytes(selected[ROOT + "application/candidate.json"])
    (args.output / "original-native-member-readback.json").write_bytes(native_readback)
    (args.output / "actual-scalar_previous_typed_descriptor.hepta").write_bytes(functions["scalar_previous_typed_descriptor"])
    print(json.dumps(dict(status=facts["status"], actual_current_case=facts["actual_current_case"],
        actual_completed_native_cases=facts["actual_completed_native_cases"], retained_frames=facts["retained_frames"],
        original_predicates=failure_owner["decoded"]["old_census_predicates"],
        workspace_aware_predicates=failure_owner["decoded"]["workspace_aware_predicates"],
        actual_workspaces=failure_owner["decoded"]["actual_graph_workspaces"]), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
