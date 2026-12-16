#!/usr/bin/env python3
"""Read the exact failed720 v3 artifact, real getter frames, full Owners and native public-reference policy."""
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

ARTIFACT = {
    "id": 16953829506,
    "run_id": 49696808928,
    "job_id": 153083998303,
    "head_sha": "1a7697b51eb5ffd32cf77bc0e483f5df76c62715",
    "bytes": 2373883944,
    "sha256": "725bdcfa0ef79ae6045eec03b5a07e068da326edb5ce8f8deb6e4b0b1a3877fa"
}
TAR = {
    "bytes": 4616181760,
    "sha256": "f8dabf40bbf47c7fb4b102ca3830ae5cfe078f10a2680749f3db82e249b5fe3f",
    "members": 47882
}
SOURCE_SHA = "b94ec1eb647f19c2a0a8b26e16548d24206d9118eda31427d7df9b1fd0d6e7d3"
BINARY_SHA = "d4b89d913639787946b1ec7c308db8c42ecd5dcbd675e6cca132851d441ea2be"
ROOT = "runner-temp/hia-f32-public-ad-lifecycle-v3/"
NATIVE = ROOT + "evidence/lifecycle-qualification/native/"
FAILURE = "exact native triple public-reference count"
BASE, TAG, BLOCK_BYTES = 139264, 1 << 63, 65536
SELECTED = (
    NATIVE + "report.json", NATIVE + "cases.jsonl", ROOT + "application/candidate.json",
    ROOT + "evidence/lifecycle-qualification/report.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stdout",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stderr",
)
SOURCES = {
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/f32_public_ad_lifecycle_v3/lifecycle.py": "3887c9ba65deb0f5304524994074c32dd04de772dc014d4f1e8bf417aa98dd05",
    "tests/f32_public_ad_lifecycle_v3/native.py": "0208b56019cca2ee1fc75f79a289ea8ca7a46dacc52d2f76a4861642ac78d019",
    "tests/f32_public_ad_lifecycle_v3/observer.py": "a377baf5c34de0beb5dd1b939d176ad8ac9e6149d48a5b8f56f060f59549c59a",
    "tests/f32_public_ad_lifecycle_v3/admission.py": "fe7d47201c832decf9a3095a0513bd2e63bddbf094e9056b1f285694d6da0e8b",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tools/current_runtime/f32_public_autograd_v2/kernels.hepta": "5cfc7d308901dc8994b9ffd868c2a310af779657e33fd91f164ef94a4ba1f42b",
    "tools/current_runtime/f32_public_autograd_v2/dispatch.hepta": "01c42dc37e5f230f452b76cea3ba8a5c0df2b2d734cb165ab3c6ec94d0217687"
}
ANCESTOR_POLICIES = {
    "gradient_get_public": {
        "bytes": 1010,
        "sha256": "157963e7844fcb04ce91b78e6ecf9ac22e7354e495df218c00119e0e681f8065"
    },
    "publish_tensor": {
        "bytes": 1732,
        "sha256": "70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227"
    },
    "retained_publish_original": {
        "bytes": 5203,
        "sha256": "c3b5236da6ac77640c81cc6f6a4a1778a7bb1f5bee3bec15215ac5d0690198b0"
    },
    "native_softmin_protocol_public_count": {
        "bytes": 626,
        "sha256": "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621"
    },
    "native_softmin_protocol_public_acquire": {
        "bytes": 1461,
        "sha256": "c1cd57057ec73b61d06955133af58635d859ae33d7eee7f58cc033dd37aae73d"
    },
    "drop_tensor": {
        "bytes": 1314,
        "sha256": "496c29ca7f62be5386008d612bf5973bd0f05f4dc75f89dd65577f5ff88a13d5"
    },
    "finish_command": {
        "bytes": 1052,
        "sha256": "dcd20e76ed0473860d8e5c13b89ed071fc788666c29637fa0b9212a3e5d5ebe7"
    },
    "public_node": {
        "bytes": 704,
        "sha256": "8f772f092b35d098919dc3c430fcd77f237f88c3521c1c0f76320fd2e732798e"
    },
    "scalar_peek_public": {
        "bytes": 667,
        "sha256": "7c67c68e667b862ef90762ebf6f2a3113352680db797e915df068a96662088f9"
    },
    "native_softmin_protocol_targeted": {
        "bytes": 3950,
        "sha256": "32aa636c9de07e384dc8dbc02e42892edcd269184186b5e6087e5442e4263293"
    },
    "native_targeted_grad_materialize": {
        "bytes": 2788,
        "sha256": "bffd5bf8876144ba6443c79124ed501280180f884a3927ba4666af3bb27093b4"
    },
    "native_targeted_grad_capture": {
        "bytes": 4502,
        "sha256": "b9c76c522d68f0fc22f10ad8a4d0b42915e8332e562f4c79e03f6e5c841ab885"
    },
    "native_tensor_contiguous": {
        "bytes": 3690,
        "sha256": "5caca4cb6e1edeb49f66abb16fff94a48ad92eedbc90f9adecaad63dec4157aa"
    }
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
        need(seen == set(index), "all47882 original members visited")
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
         and report["status"] == "FAIL_NATIVE_F32_V2_LIFECYCLE720_WORKSPACE_V3"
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
    need(all(selected[name] == source for name in source_paths),
         "every retained exact source copy is byte-identical")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    matches = list(pattern.finditer(source))
    functions = {match[1].decode(): match[0] for match in matches}
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(source.startswith(header) and len(matches) == len(functions) == 2388
         and len(matches) == len(re.findall(rb"^fn ", source, re.M)),
         "every exact compiled source function is complete and unique")
    position = len(header)
    for match in matches:
        need(match.start() == position, "no unparsed exact native source byte")
        position = match.end()
    need(position == len(source), "whole exact native aggregate EOF")
    policy_rows = {}
    policy_names = set(ANCESTOR_POLICIES) | {"f32_public_ad_v2_command", "command",
        "f32_public_ad_v2_previous_command", "gradient_binding", "gradient_assign",
        "gradient_reference_retain", "gradient_reference_release", "graph_collect"}
    for name in sorted(policy_names):
        need(name in functions, "current compiled source contains complete policy: " + name)
        raw = functions[name]
        current = identity(raw)
        ancestor = ANCESTOR_POLICIES.get(name)
        policy_rows[name] = dict(current=current, frozen1524_ancestor=ancestor,
            equal_complete_frozen1524_body=ancestor is not None and current == ancestor,
            direct_callees=sorted(set(value.decode() for value in
                re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', raw))))
    kernel = selected["workspace/tools/current_runtime/f32_public_autograd_v2/kernels.hepta"]
    kernel_functions = {match[1].decode(): match[0] for match in pattern.finditer(kernel)}
    need(set(kernel_functions) == {"f32_public_ad_v2_select", "f32_public_ad_v2_command"}
         and all(functions[name] == raw for name, raw in kernel_functions.items()),
         "whole exact compiled v2 routing/getter bodies equal the frozen source producer")
    acquire_callers = sorted(name for name, raw in functions.items()
                             if b'"function":"native_softmin_protocol_public_acquire"' in raw)
    getters = ("gradient_get_public", "publish_tensor", "retained_publish_original",
               "native_softmin_protocol_public_count", "native_softmin_protocol_public_acquire")
    getter_bodies_match_ancestor = all(policy_rows[name]["equal_complete_frozen1524_body"]
                                      for name in getters)
    # Source reasoning is reported separately from retained native bytes. These
    # exact declarations bind the actual compiled program; no HIA is executed.
    idempotent_lines = (
        b'  previous_public_word:u64 = call(v158,v162) {"function":"getw"}\n'
        b'  previous_public_count:u64 = call(previous_public_word) {"function":"native_softmin_protocol_public_count"}\n'
        b'  already_public:bool = compare.ge(previous_public_count,v163)\n'
        b'  public_word:u64 = select(already_public,previous_public_word,v163)\n'
        b'  v164:u64 = call(v158,v162,public_word) {"function":"putw"}\n')
    publication_preserves_existing_count = functions["retained_publish_original"].count(idempotent_lines) == 1
    v2_getter_uses_same_publication = b'  x80:u64 = call(s_get,handle_get) {"function":"gradient_get_public"}\n' \
        in functions["f32_public_ad_v2_command"]
    completed_rows = rows(selected[NATIVE + "cases.jsonl"])
    need(len(completed_rows) == report["cases"], "all completed original case records retained")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "native-functions").mkdir()
    for name in sorted(policy_names):
        (args.output / "native-functions" / (name + ".hepta")).write_bytes(functions[name])
    batch_names = sorted({name.split(NATIVE, 1)[1].split("/", 1)[0] for name in selected
                          if name.startswith(NATIVE + "batch-")})
    need(batch_names, "actual original native batches retained")
    all_decoded, batch_reports, failure_observations, export_frames = [], {}, [], []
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
            if witness["label"] in (report["current_case"] + ":old-export-identity",
                                    report["current_case"] + ":new-export-identity"):
                failure_observations.append(dict(batch=name, ordinal=ordinal,
                    witness=witness, decoded=facts))
        for frame in decoded:
            if frame["record"]["label"] in (report["current_case"] + ":old-three-exports",
                                             report["current_case"] + ":new-three-exports"):
                export_frames.append(dict(batch=name, decoded=frame))
        transport_key = batch + "transport/transport.json"
        transport = json.loads(selected[transport_key]) if transport_key in selected else None
        if transport is not None:
            need(transport["frames"] == len(decoded) and transport["executable_sha256"] == BINARY_SHA,
                 "complete original transport receipt and exact image")
            need(all(row["pid"] == transport["pid"] for row in witnesses),
                 "all original Owner observations belong to the same native process")
        dump(args.output / (name + "-physical-frames.json"), decoded)
        dump(args.output / (name + "-whole-Owners.json"), observed)
        all_decoded.extend(decoded)
        batch_reports[name] = dict(frames=len(decoded), Owner_observations=len(observed),
            transport_receipt=transport, historical_receipt_present=transport is not None)
    need(failure_observations and export_frames, "actual recorded getter frame and post-export Owner")
    failure_owner = max(failure_observations, key=lambda item: (item["batch"], item["witness"]["frame"]))
    matched = [item for item in export_frames if item["batch"] == failure_owner["batch"]
               and item["decoded"]["record"]["frame"] == failure_owner["witness"]["frame"]]
    need(len(matched) == 1, "one actual three-getter frame immediately binds the failing Owner")
    actual_frame = matched[0]["decoded"]
    commands, replies = actual_frame["commands"], actual_frame["replies"]
    need(actual_frame["record"]["actual_status"] == 0
         and actual_frame["record"]["expected_status"] == 0
         and len(commands) == len(replies) == 3
         and sorted(command[0] for command in commands) == [91, 217, 221],
         "exact successful old/v2/v2 getter request and all three original replies")
    targets = []
    for command in commands:
        if command[0] == 91:
            need(command[2:] == [0] * 6, "original91 getter has only its target operand")
            targets.append(command[1])
        else:
            need(command[1:3] == [2, 2] and command[4:] == [0] * 4,
                 "v2 gradient getter action2 and all reserved words")
            targets.append(command[3])
    handles = [reply["value"] for reply in replies]
    need(len(set(targets)) == len(set(handles)) == 1 and targets[0] > 0 and handles[0] > 0
         and all(reply["payload"] == identity(b"") for reply in replies),
         "all three getters return the same actual nonzero gradient Tensor for the same target")
    target, handle = targets[0], handles[0]
    owner = failure_owner["decoded"]
    need(str(target) in owner["actual_Tensors"] and str(handle) in owner["actual_Tensors"],
         "actual target and gradient are complete live Tensor rows in the retained whole Owner")
    target_tensor, gradient = owner["actual_Tensors"][str(target)], owner["actual_Tensors"][str(handle)]
    word = gradient["descriptor_words"][25]
    valid_encoding = word in (0, 1) or word >> 32 == 1 and 2 <= (word & 0xffffffff) <= 0xffffffff
    count = word if word in (0, 1) else word & 0xffffffff
    need(valid_encoding and target_tensor["descriptor_words"][48] == gradient["node"]
         and gradient["descriptor_words"][24] == handle
         and gradient["descriptor_words"][30] == gradient["descriptor_words"][38] == 1,
         "exact public count word200 and actual target-to-gradient binding, Tensor row and descriptor")
    original_predicate = count == 3
    need(not original_predicate, "unchanged original exact-three assertion independently fails on retained bytes")
    receipt = json.loads(selected[ROOT + "evidence/lifecycle-qualification/processes/native/runner.json"])
    need(receipt["started"] is True and receipt["exit_code"] != 0, "actual failed supervised native producer")
    public_reference = dict(actual_frame=actual_frame, actual_owner_witness=failure_owner["witness"],
        target_handle=target, gradient_handle=handle, gradient_node=gradient["node"],
        complete_target_descriptor_words=target_tensor["descriptor_words"],
        complete_gradient_descriptor_words=gradient["descriptor_words"],
        complete_gradient_Tensor_row=gradient["row"], complete_gradient_Storage_row=gradient["storage"],
        complete_gradient_Version_row=gradient["version"],
        public_count_descriptor_index=25, public_count_descriptor_byte_offset=200,
        actual_public_word=word, actual_public_count=count, original_expected_count=3,
        original_exact_three_predicate=original_predicate, all_three_successful_handles_identical=True,
        request_contains_only_the_three_getters=True,
        actual_full_gradient_payload=gradient["physical"],
        exact_compiled_getter_and_count_bodies_equal_fixed_ancestor=getter_bodies_match_ancestor,
        actual_v2_getter_calls_original_gradient_get_public=v2_getter_uses_same_publication,
        actual_publication_preserves_existing_public_word=publication_preserves_existing_count,
        exact_current_public_acquire_callers=acquire_callers)
    facts = dict(schema="heptatorch.f32-public-ad-v2.lifecycle720-exact-public-reference-diagnostic.v1",
        status="PASS_EXACT_ORIGINAL720_PUBLIC_REFERENCE_FAILURE_READBACK",
        original_artifact=ARTIFACT, original_tar=TAR, complete_regular_files=len(regular_hashes),
        all_original_member_bytes_modes_and_links_checked=True,
        actual_failure_status=report["status"], actual_failure_message=report["message"],
        actual_completed_native_cases=report["cases"], actual_current_case=report["current_case"],
        complete_retained_case_record_count=len(completed_rows),
        exact_original_source=identity(source), exact_original_functions=len(functions),
        exact_original_binary=dict(bytes=9019392, sha256=BINARY_SHA),
        current_complete_policies=policy_rows, retained_public_reference=public_reference,
        batches=batch_reports, retained_frames=len(all_decoded), actual_failure_Owner=failure_owner,
        original_supervisor=receipt, original_status_preserved=True,
        original_failure_relabelled_as_pass=False, retained_code_imported=False,
        retained_code_executed=False, native_executed=False, Torch_imported=False,
        numerical_qualification_granted=False, lifecycle_qualification_granted=False,
        current_native_function_modified=False, original_comparator_modified=False,
        capacity_or_clone_qualification_transferred=False, original_archive_modified=False,
        full_pytorch_rewrite_complete=False)
    dump(args.output / "diagnosis.json", facts)
    dump(args.output / "selected-member-identities.json",
         {name: identity(raw) for name, raw in selected.items()})
    (args.output / "original-native-report.json").write_bytes(selected[NATIVE + "report.json"])
    (args.output / "original-candidate.json").write_bytes(selected[ROOT + "application/candidate.json"])
    (args.output / "original-native-member-readback.json").write_bytes(native_readback)
    for name in ("runner.json", "runner.stdout", "runner.stderr"):
        (args.output / ("original-native-" + name)).write_bytes(
            selected[ROOT + "evidence/lifecycle-qualification/processes/native/" + name])
    print(json.dumps(dict(status=facts["status"], actual_current_case=facts["actual_current_case"],
        actual_completed_native_cases=facts["actual_completed_native_cases"],
        retained_frames=facts["retained_frames"], public_reference=public_reference,
        complete_current_policy_identities=policy_rows,
        source=facts["exact_original_source"], binary=facts["exact_original_binary"],
        original_failure_preserved=True, native_executed_by_diagnostic=False,
        numerical_qualification_granted=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
