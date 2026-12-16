#!/usr/bin/env python3
"""Read exact failed2440 lifecycle720 archive, empty-view first-backward Version and full physical Owners."""
import argparse
import ast
import collections
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import tarfile
import zipfile

ARTIFACT = {
    "id": 16982223557, "run_id": 49736713624, "job_id": 153215450092,
    "head_sha": "802272d00e150750e73840cb2724feeded79d214",
    "bytes": 4810179380,
    "sha256": "1ef21c6e6d2e05d0ce0fa602853950f787510572ea45c5cf3a38640dac48a947"
}
TAR = {
    "bytes": 9744424960,
    "sha256": "ec3f86c3deba432917e762e8495e259f97544c7fcbf15e21f95fe12b3f83c60e",
    "members": 487019
}
SOURCE_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
BINARY_SHA = "08e65d8207bf3908e0b1c826bc6d87d500e63a5d6455ddbb5d9eab3963dbe74a"
ROOT = "runner-temp/hia-acquire2440-f32-6156/"
NATIVE = ROOT + "evidence/lifecycle-qualification/native/"
REFERENCE = ROOT + "evidence/lifecycle-reference/observed/"
CASE = "f32-v2-life-r2-empty-view_triangle-57-217-221-public_grad_first"
FAILURE = "('" + CASE + ":backward-0:old', 'actual Torch observation', 'version', 2, 1)"
BASE, TAG, BLOCK_BYTES = 139264, 1 << 63, 65536
SELECTED = (
    NATIVE + "report.json", NATIVE + "cases.jsonl", ROOT + "application/candidate.json",
    ROOT + "evidence/lifecycle-qualification/report.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.json",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stdout",
    ROOT + "evidence/lifecycle-qualification/processes/native/runner.stderr",
    REFERENCE + "report.json", REFERENCE + "population.json", REFERENCE + "cases.jsonl.gz",
)
SOURCES = {
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tools/current_runtime/f32_public_autograd_v2/kernels.hepta": "5cfc7d308901dc8994b9ffd868c2a310af779657e33fd91f164ef94a4ba1f42b",
    "tools/current_runtime/f32_public_autograd_v2/dispatch.hepta": "01c42dc37e5f230f452b76cea3ba8a5c0df2b2d734cb165ab3c6ec94d0217687",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py": "edb35e752bc3c0ea522cbd8a2858e3ef04108ba60d0222786abbfff61daa2bab",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/native.py": "f9761f3e4ee17b7f8c34d7eaeb33f61821ec8021c4ac513afb12067bb565c22c",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/replay.py": "4f0c5bca6f1ec54af8513363d6b00b024d569408e13228b9b94a876ea79cfe73",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/cases.py": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/derive.py": "9fbcd2d1ef06af47167f6b2e64928db98c8f4b81b69a977be9a7840c7f54a722",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/reference.py": "e5eba8309d693cb30be9b66e86938e780cba8609547c30488e8864bcb7769067",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/collect.py": "89669a0cdaa188eb7784dfec6b9d1dc0495ff6bd2c59898c3d951ff504a20e01",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/admission.py": "ea508d28b2efb1dca094d0665c303896c568a1715651afc5236c94d691d4bded",
    "tools/current_runtime/integrated_activation1177_owned_view/gradient_accumulate.hepta": "c7809192a3b4382ba6fd1a268b4330cc5827afb6d9242445b78e70cc499f9e37",
    "tools/current_runtime/integrated_activation1177_owned_view/dview_construct_incoming.hepta": "ab398cda27fec9d4e0071bd5e508e42268908965a6a080fd034b7370de218710",
    "tools/current_runtime/integrated_activation1177_owned_view/incoming_describe_alias.hepta": "b0e59af71c1b0add45e3171d32d488c5fc727c8158749accc3bee8ec1d94aa20",
    "tools/current_runtime/integrated_activation1179_incoming_cache_v2/incoming_construct.hepta": "19b55e38af135935913fc7dbfa19207832c8b277bd0e3a2bede878a304031392",
    "tools/current_runtime/source/units/runtime800_01.hepta": "26a2c3be048f07b1310500d52cdb5983e1ddf7626ba52bfae091e66f3aa33c2c",
    "tools/current_runtime/source/units/runtime800_00.hepta": "fc16ea8e128c192f7c1d353d636bf73ba67c574039ecdbf2733d59a3ef24b13d"
}
MOTHER = "tools/diagnostics/f32_lifecycle720_public49696808928.py"
MOTHER_IDENTITY = dict(bytes=39554, sha256="0c3f8e298359157799cb8fc215994d834e29d1be3bbed082793f881d2822f14c")
TRANSPORT_EDITS = [
    [
        "def main():\n",
        "def main():\n    inheritance = validate_inheritance()\n"
    ],
    [
        "actual complete2388 HIA source retained by exact digest",
        "actual complete2440 HIA source retained by exact digest"
    ],
    [
        "        wanted.update(name for name, row in index.items()\n                      if name.startswith(NATIVE + \"batch-\") and row[\"kind\"] == \"file\")\n",
        "        wanted.update(name for name, row in index.items()\n                      if row[\"kind\"] == \"file\" and\n                      (name.startswith(NATIVE + \"batch-0006/\") or\n                       name.startswith(NATIVE + \"batch-\") and name.rsplit(\"/\", 1)[-1] in\n                       (\"frames.jsonl\", \"owner-witnesses.jsonl\", \"transport.json\",\n                        \"requests.frames.bin\", \"responses.frames.bin\")))\n"
    ],
    [
        "all47882 original members visited",
        "all487019 original members visited"
    ]
]
POPULATION = "c79abf651b88edb92b3e933a306d248c951d768000d0894db57fcdc69c048d8b"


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


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def validate_inheritance():
    repository = Path(__file__).resolve().parents[2]
    old_path = repository / MOTHER
    old = old_path.read_bytes()
    need(identity(old) == MOTHER_IDENTITY, "complete frozen pure physical decoder identity")
    current_path = Path(__file__).resolve()
    current = current_path.read_bytes()
    old_text, current_text = old.decode("utf-8"), current.decode("utf-8")
    old_helpers = old_text[old_text.index("def need("):old_text.index("def main(")]
    new_helpers = current_text[current_text.index("def need("):current_text.index("def canonical(")]
    need(old_helpers == new_helpers, "all original pure physical helper definitions remain byte-identical")
    marker = "    report = json.loads"
    old_start = old_text.index("\ndef main():\n") + 1
    current_start = current_text.index("\ndef main():\n") + 1
    old_transport = old_text[old_start:old_text.index(marker, old_start)]
    new_transport = current_text[current_start:current_text.index(marker, current_start)]
    derived = old_transport
    for before, after in TRANSPORT_EDITS:
        need(derived.count(before) == 1, "unique whole transport-prefix derivation")
        derived = derived.replace(before, after)
    need(derived == new_transport, "entire original archive transport prefix with only four explicit edits")
    for before, after in reversed(TRANSPORT_EDITS):
        need(derived.count(after) == 1, "unique entire inverse of archive transport prefix")
        derived = derived.replace(after, before)
    need(derived == old_transport, "complete original transport prefix inverse")
    need(isinstance(ast.parse(old), ast.Module) and isinstance(ast.parse(current), ast.Module),
         "complete original and current diagnostic source parses")
    return dict(current_path=str(current_path), current=identity(current),
        frozen_decoder_path=str(old_path), frozen_decoder=identity(old),
        unchanged_complete_helpers=identity(old_helpers.encode()),
        original_transport_prefix=identity(old_transport.encode()),
        current_transport_prefix=identity(new_transport.encode()),
        complete_transport_inverse=True, complete_helper_bytes_equal=True,
        retained_producer_imported=False, retained_producer_executed=False)


def public_count(word):
    if word in (0, 1):
        return word
    need(word >> 32 == 1 and 2 <= (word & 0xffffffff) <= 0xffffffff,
         "complete original public-reference word encoding")
    return word & 0xffffffff


def tensor_geometry(value):
    node = value["descriptor_words"]
    rank = node[0]
    need(2 <= rank <= 4 and node[72] == 0, "actual F32 rank2..4 descriptor geometry")
    return dict(rank=rank, numel=node[1], shape=node[12:12 + rank],
                strides=node[16:16 + rank], offset=node[4],
                version=value["version"][2], public_references=public_count(node[25]),
                physical_hex=value["physical_hex"], physical=value["physical"],
                Tensor_handle=node[24], Storage_handle=node[27], Version_handle=node[28],
                node=value["node"], incarnation=node[40])


def bound_gradient(facts, target):
    tensor = facts["actual_Tensors"].get(str(target))
    need(tensor is not None, "actual target Tensor in complete retained Owner")
    node = tensor["descriptor_words"]
    need(node[45] in (0, 1), "literal actual gradient-presence flag")
    if not node[45]:
        need(node[48] == node[49] == 0, "actual absent binding has no gradient node/incarnation")
        return None
    gradient_node = facts["all_live_descriptor_words"].get(str(node[48]))
    need(gradient_node is not None and gradient_node[40] == node[49]
         and gradient_node[30] == gradient_node[38] == 1, "complete actual gradient binding")
    gradient = facts["actual_Tensors"].get(str(gradient_node[24]))
    need(gradient is not None and gradient["node"] == node[48], "actual private/public gradient Tensor row")
    return dict(geometry=tensor_geometry(gradient), Tensor=gradient,
                target_descriptor_words=node, gradient_descriptor_words=gradient_node)


def prove_initial_publication(functions, observed, trace, decoded, target, first, final):
    published = [row for row in trace if row["witness"]["label"] ==
                 CASE + ":old-three-exports:after-idempotent-getters"]
    need(len(published) == 1 and first is not None and final is not None,
         "one actual initial private-to-public publication observation")
    middle = published[0]["gradient"]
    need(middle is not None, "initial actual publication retains the real gradient binding")
    initial = [row for row in trace if row["witness"]["label"] == CASE + ":old-three-exports:before-getters"]
    need(len(initial) == 1, "one actual pre-publication binding")
    before = observed[initial[0]["ordinal"]]["decoded"]
    after = observed[published[0]["ordinal"]]["decoded"]
    need(observed[initial[0]["ordinal"]]["witness"] == initial[0]["witness"]
         and observed[published[0]["ordinal"]]["witness"] == published[0]["witness"]
         and published[0]["witness"]["frame"] == initial[0]["witness"]["frame"] + 1,
         "complete original Owners immediately bracket the actual three-getter frame")
    old_handle, new_handle = first["geometry"]["Tensor_handle"], middle["geometry"]["Tensor_handle"]
    need(old_handle != new_handle and old_handle & 0xffffffff == new_handle & 0xffffffff
         and new_handle >> 32 == (old_handle >> 32) + 1
         and (old_handle >> 24) & 255 == (new_handle >> 24) & 255 == 1,
         "actual same Tensor slot is dropped and freshly generated on its first public export")
    need(first["geometry"]["node"] == middle["geometry"]["node"] == final["geometry"]["node"]
         and first["geometry"]["incarnation"] == middle["geometry"]["incarnation"] ==
             final["geometry"]["incarnation"]
         and middle["geometry"]["public_references"] == 1
         and final["geometry"]["Tensor_handle"] == new_handle,
         "same actual gradient descriptor/incarnation, one publication and then explicit held references")
    expected_descriptor = list(first["gradient_descriptor_words"])
    expected_descriptor[24], expected_descriptor[25] = new_handle, 1
    need(middle["gradient_descriptor_words"] == expected_descriptor
         and middle["Tensor"]["descriptor_words"] == expected_descriptor
         and first["target_descriptor_words"] == middle["target_descriptor_words"] ==
             final["target_descriptor_words"],
         "all84 gradient words change only public handle/count; all84 target words remain identical")
    expected_final = list(expected_descriptor)
    expected_final[25] = (1 << 32) | 3
    need(final["gradient_descriptor_words"] == final["Tensor"]["descriptor_words"] == expected_final,
         "all84 final gradient words differ only by the two actual additional public references")
    expected_row = list(first["Tensor"]["row"])
    expected_row[0] += 1
    need(middle["Tensor"]["row"] == final["Tensor"]["row"] == expected_row
         and first["Tensor"]["storage"] == middle["Tensor"]["storage"] == final["Tensor"]["storage"]
         and first["Tensor"]["version"] == middle["Tensor"]["version"] == final["Tensor"]["version"]
         and first["Tensor"]["physical_hex"] == middle["Tensor"]["physical_hex"] == final["Tensor"]["physical_hex"]
         and first["Tensor"]["physical"] == middle["Tensor"]["physical"] == final["Tensor"]["physical"],
         "complete actual Tensor row generation change preserves every Storage/Version/data word and byte")
    expected_tables = {kind: dict(rows) for kind, rows in before["all_live_table_rows"].items()}
    need(expected_tables["1"].pop(str(old_handle)) == first["Tensor"]["row"]
         and str(new_handle) not in expected_tables["1"], "old private slot and fresh public token are distinct")
    expected_tables["1"][str(new_handle)] = expected_row
    need(after["all_live_table_rows"] == expected_tables,
         "all eight complete resource tables equal the exact one-row publication projection")
    expected_nodes = dict(before["all_live_descriptor_words"])
    expected_nodes[str(first["geometry"]["node"])] = expected_descriptor
    need(after["all_live_descriptor_words"] == expected_nodes,
         "every complete live descriptor equals the exact two-word publication projection")
    expected_tensors = dict(before["actual_Tensors"])
    expected_tensors.pop(str(old_handle))
    expected_tensors[str(new_handle)] = middle["Tensor"]
    need(after["actual_Tensors"] == expected_tensors
         and before["actual_graph_workspaces"] == after["actual_graph_workspaces"]
         and before["all_workspace_aware_predicates"] and after["all_workspace_aware_predicates"],
         "all complete Tensor bytes and workspace ownership survive initial publication")
    frame = decoded[published[0]["witness"]["frame"] - 1]
    commands = [[91, target, 0, 0, 0, 0, 0, 0],
                [217, 2, 2, target, 0, 0, 0, 0],
                [221, 2, 2, target, 0, 0, 0, 0]]
    need(frame["record"]["label"] == CASE + ":old-three-exports"
         and frame["commands"] == commands and len(frame["replies"]) == 3
         and frame["record"]["actual_status"] == frame["record"]["expected_status"] == 0
         and all(row["value"] == new_handle and row["payload"] == identity(b"")
                 and row["payload_hex"] == "" for row in frame["replies"]),
         "all three exact physical public requests return the same newly published real handle")
    return dict(actual_private_Tensor_handle=old_handle, actual_public_Tensor_handle=new_handle,
        actual_descriptor=first["geometry"]["node"], actual_incarnation=first["geometry"]["incarnation"],
        first_private_Version=first["geometry"]["version"], public_Version=middle["geometry"]["version"],
        final_Version=final["geometry"]["version"],
        complete_first_and_public_Tensor_rows=[first["Tensor"]["row"], middle["Tensor"]["row"]],
        complete_Storage_row=first["Tensor"]["storage"], complete_Version_row=first["Tensor"]["version"],
        physical=first["Tensor"]["physical"], original_frame=frame,
        before_witness=initial[0]["witness"], publication_witness=published[0]["witness"],
        whole_before_Owner=before["owner"], whole_after_Owner=after["owner"],
        complete_all8_tables_and_all84_word_descriptors_checked=True,
        all_other_Tensor_and_workspace_bytes_unchanged=True,
        exact_current_publish_function=identity(functions["retained_publish_original"]),
        original_same_handle_assumption_rejected=True, original_native_comparator_unchanged=True)


def bind_actual_publication_policy(actual, mother, count_body):
    """Bind the real protocol-aware body and recover the complete frozen policy."""
    need(identity(mother) == dict(bytes=4323,
         sha256="fea49eecc38d83a53fbdaec43ee128951709089caf221b7f58b8af6daf4d11f1"),
         "complete frozen4323 publication mother")
    need(identity(actual) == dict(bytes=5203,
         sha256="c3b5236da6ac77640c81cc6f6a4a1778a7bb1f5bee3bec15215ac5d0690198b0"),
         "complete actual compiled5203 protocol-aware publication policy")
    need(identity(count_body) == dict(bytes=626,
         sha256="c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621"),
         "complete actual public-count decoder used by the actual policy")
    edits = [
    [
        "  branch v28 b5(v19,v20,v21) b15(v19,v21)\n",
        "  branch v28 b5(v19,v20,v21) protocol_nonzero(v19,v21,v26)\n"
    ],
    [
        "block b5(v29:mutbuf,v30:u64,v31:u64)\n",
        "block protocol_nonzero(pns:mutbuf,pnp:u64,pnr:u64)\n  pntwo:u64 = const() {\"value\":2}\n  pnold:bool = compare.le(pnr,pntwo)\n  branch pnold b15(pns,pnp) protocol_existing(pns,pnp,pnr)\nblock protocol_existing(pes:mutbuf,pep:u64,per:u64)\n  pec:u64 = call(per) {\"function\":\"native_softmin_protocol_public_count\"}\n  pez:u64 = const() {\"value\":0}\n  pebad:bool = compare.eq(pec,pez)\n  branch pebad protocol_invalid(pes) b15(pes,pep)\nblock protocol_invalid(pis:mutbuf)\n  pie:u64 = const() {\"value\":9}\n  pir:u64 = call(pis,pie) {\"function\":\"terror\"}\n  ret(pir)\nblock b5(v29:mutbuf,v30:u64,v31:u64)\n"
    ],
    [
        "  v164:u64 = call(v158,v162,v163) {\"function\":\"putw\"}\n",
        "  previous_public_word:u64 = call(v158,v162) {\"function\":\"getw\"}\n  previous_public_count:u64 = call(previous_public_word) {\"function\":\"native_softmin_protocol_public_count\"}\n  already_public:bool = compare.ge(previous_public_count,v163)\n  public_word:u64 = select(already_public,previous_public_word,v163)\n  v164:u64 = call(v158,v162,public_word) {\"function\":\"putw\"}\n"
    ]
]
    derived = mother
    for before, after in edits:
        before, after = before.encode("utf-8"), after.encode("utf-8")
        need(derived.count(before) == 1, "unique complete publication policy derivation")
        derived = derived.replace(before, after)
    need(derived == actual, "all actual publication bytes derived by exactly three explicit edits")
    for before, after in reversed(edits):
        before, after = before.encode("utf-8"), after.encode("utf-8")
        need(derived.count(after) == 1, "unique complete publication policy inverse")
        derived = derived.replace(after, before)
    need(derived == mother, "every frozen publication byte recovered from the actual function")
    begin, end = b"block b5(", b"block b15("
    old_private = mother[mother.index(begin):mother.index(end)]
    current_private = actual[actual.index(begin):actual.index(end)]
    need(current_private == old_private and identity(current_private) == dict(bytes=3029,
         sha256="1f965b4ed3ee8212743e9ba14ee13eb6b3aab42d350e32bb7584bb7d92169827"),
         "entire private drop/new/Storage/Version/descriptor rebinding path unchanged")
    return dict(actual=identity(actual), frozen_mother=identity(mother),
        complete_actual_public_count_decoder=identity(count_body),
        complete_private_reallocation_region=identity(current_private),
        explicit_whole_function_edits=len(edits), complete_forward_and_inverse=True,
        existing_public_reference_protocol_preserved=True,
        private_zero_public_count_still_routes_to_complete_original_reallocation=True,
        initial_publication_sets_actual_public_count_one=True,
        mathematical_or_Owner_predicates_changed=False,
        original_native_FAILURE_preserved=True)


def main():
    inheritance = validate_inheritance()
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
        need(source_paths, "actual complete2440 HIA source retained by exact digest")
        wanted = set(SELECTED) | {"workspace/" + name for name in SOURCES} | set(source_paths)
        wanted.update(name for name, row in index.items()
                      if row["kind"] == "file" and
                      (name.startswith(NATIVE + "batch-0006/") or
                       name.startswith(NATIVE + "batch-") and name.rsplit("/", 1)[-1] in
                       ("frames.jsonl", "owner-witnesses.jsonl", "transport.json",
                        "requests.frames.bin", "responses.frames.bin")))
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
        need(seen == set(index), "all487019 original members visited")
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
         and report["status"] == "FAIL_NATIVE_F32_V2_LIFECYCLE720_EXPLICIT_OWNERSHIP_V4"
         and report["exception_type"] == "AssertionError" and report["message"] == FAILURE
         and report["planned_cases"] == 720 and report["cases"] == 192
         and report["current_case"] == CASE and report["native_executed"] is True,
         "exact original first-empty-view first-backward failure preserved")
    candidate = json.loads(selected[ROOT + "application/candidate.json"])
    need(candidate["functions"] == report["build"]["functions"] == 2440
         and candidate["native_bytes"] == 9187328 and candidate["units"] == 44
         and candidate["native_sha256"] == report["build"]["native_sha256"] == BINARY_SHA
         and candidate["source_sha256"] == report["build"]["source_sha256"] == SOURCE_SHA,
         "entire actual cold source and native image, without executing either")
    for relative in ("application/native/heptatorch", "application/cold2/native/heptatorch"):
        entry = index.get(ROOT + relative)
        need(entry is not None and entry["kind"] == "file" and entry["size"] == 9187328
             and entry["sha256"] == BINARY_SHA, "both complete actual cold ELF payloads retained")
    for name, pin in SOURCES.items():
        need(identity(selected["workspace/" + name])["sha256"] == pin,
             "whole original producer/observer/native mother source: " + name)
    source = selected[source_paths[0]]
    need(all(selected[name] == source for name in source_paths), "all exact compiled source copies equal")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    matches = list(pattern.finditer(source))
    functions = {match[1].decode(): match[0] for match in matches}
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(source.startswith(header) and len(matches) == len(functions) == 2440
         and len(matches) == len(re.findall(rb"^fn ", source, re.M)),
         "all2440 actual compiled source functions complete and unique")
    position = len(header)
    for match in matches:
        need(match.start() == position, "no unparsed actual aggregate byte")
        position = match.end()
    need(position == len(source), "complete actual native aggregate EOF")
    policy_names = (
        "to_zero_factory_incoming", "dview_previous_incoming_construct",
        "incoming_construct", "toggle_previous_incoming_construct",
        "dview_construct_incoming", "incoming_describe_alias",
        "incoming_version_bump", "incoming_adopt_gradient", "ensure_backward_work",
        "gradient_accumulate", "gradient_binding", "gradient_assign",
        "gradient_get_public", "gradient_reference_retain", "gradient_reference_release",
        "partial_apply_node", "partial_check_node", "command", "f32_public_ad_v2_command",
        "retained_publish_original", "native_softmin_protocol_public_count",
        "so_slot_drop", "so_slot_new", "so_handle", "so_slot_lookup")
    mother_functions = {}
    for path in SOURCES:
        if not path.endswith(".hepta"):
            continue
        for match in pattern.finditer(selected["workspace/" + path]):
            mother_functions.setdefault(match[1].decode(), []).append((path, match[0]))
    policy_rows = {}
    for name in policy_names:
        need(name in functions, "actual complete current policy retained: " + name)
        actual = functions[name]
        mothers = mother_functions.get(name, [])
        policy_rows[name] = dict(current=identity(actual),
            frozen_sources=[dict(path=path, body=identity(raw), complete_body_equal=raw == actual)
                            for path, raw in mothers],
            direct_callees=sorted(set(value.decode() for value in
                re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', actual))))
    # The full bodies are retained even if a mother's expected equality is false;
    # a structural mismatch is evidence, not permission to alter or execute it.
    unchanged_zero_factory = policy_rows["to_zero_factory_incoming"]["frozen_sources"]
    need(len(unchanged_zero_factory) == 1 and unchanged_zero_factory[0]["complete_body_equal"],
         "one exact complete frozen zero-factory body in the actual compiled source")
    for name in ("so_slot_drop", "so_slot_new", "so_handle", "so_slot_lookup"):
        mothers = policy_rows[name]["frozen_sources"]
        need(len(mothers) == 1 and mothers[0]["complete_body_equal"],
             "entire original slot publication/reallocation policy in actual compiled source: " + name)
    publication_mothers = mother_functions.get("retained_publish_original", [])
    need(len(publication_mothers) == 1,
         "one complete frozen predecessor publication body retained in the original archive")
    publication_source = bind_actual_publication_policy(
        functions["retained_publish_original"], publication_mothers[0][1],
        functions["native_softmin_protocol_public_count"])
    dump(args.output / "complete-actual-publication-source-inverse.json", publication_source)
    population = json.loads(selected[REFERENCE + "population.json"])
    need(type(population) is list and len(population) == 720
         and identity(canonical(population))["sha256"] == POPULATION
         and report["population_sha256"] == POPULATION
         and population[192]["id"] == CASE, "whole exact720 population and actual failure index")
    reference_report = json.loads(selected[REFERENCE + "report.json"])
    need(reference_report["status"] == "PASS_ACTUAL_PINNED_TORCH_F32_V2_LIFECYCLE720_REFERENCE"
         and reference_report["cases"] == 720 and reference_report["population_sha256"] == POPULATION
         and reference_report["actual_torch_executed"] is True
         and reference_report["native_executed"] is False
         and reference_report["counts"] == dict(success=720, error=0, backward_success=4320, backward_error=0)
         and reference_report["observations"] == identity(selected[REFERENCE + "cases.jsonl.gz"]),
         "original complete successful actual Torch720/4320 reference identity")
    observations, reference_facts = [], []
    with gzip.GzipFile(fileobj=io.BytesIO(selected[REFERENCE + "cases.jsonl.gz"]), mode="rb") as zipped_rows:
        for number, line in enumerate(zipped_rows):
            need(number < 720 and line.endswith(b"\n") and len(line) <= 16 << 20,
                 "bounded complete reference observation line")
            item = json.loads(line)
            need(item["id"] == population[number]["id"] and item["recipe"] == population[number]
                 and item["recipe_sha256"] == identity(canonical(population[number]))["sha256"]
                 and item["actual_torch_executed"] is True and item["native_executed"] is False
                 and item["outcome"]["status"] == "success"
                 and len(item["outcome"]["backward"]) == 6 and len(item["outcome"]["phases"]) == 18
                 and all(step["status"] == "success" for step in item["outcome"]["backward"]),
                 "each full original actual observation, raw recipe and six backwards/eighteen phases")
            observations.append(item)
            reference_facts.append(dict(index=number, id=item["id"], complete_line=identity(line),
                root_versions=[step["gradients"]["root"]["version"]
                               for step in item["outcome"]["backward"]]))
    need(len(observations) == 720, "complete gzip EOF and720 actual observations")
    completed = rows(selected[NATIVE + "cases.jsonl"])
    need(len(completed) == 192
         and [item["id"] for item in completed] == [item["id"] for item in population[:192]]
         and [row["directory"] for row in report["sessions"]] ==
             [f"batch-{number:04d}" for number in range(6)],
         "all192 completed nonempty native cases and all six completed native sessions")
    need(all(item["status"] == "PASS" and item["native_executed"] is True
             and item["actual_torch_comparison"] is True and item["successful_backwards"] == 6
             and item["full_late_rollback"] is True and item["whole_raw_owner_retained"] is True
             and len(item["phases"]) == 18 and len(item["backward"]) == 6
             and item["recipe_sha256"] == identity(canonical(population[number]))["sha256"]
             for number, item in enumerate(completed)),
         "entire192 retained successful producer records, full input identities and lifecycle counts")
    expected = observations[192]
    phases = {phase["label"]: phase for phase in expected["outcome"]["phases"]}
    need(len(phases) == 18 and phases["constructed"]["old_public_gradient"] is None
         and phases["backward-0"]["old_public_gradient"]["version"] == 1
         and expected["recipe"]["input"]["shape"] == [4, 6]
         and expected["recipe"]["view"] == dict(shape=[0, 4], strides=[6, 1], offset=1),
         "real empty output view on nonempty24-element root and original expected first Version1")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "native-functions").mkdir()
    for name in policy_names:
        (args.output / "native-functions" / (name + ".hepta")).write_bytes(functions[name])
    # Preserve all completed-case transport/Owner witness bytes. Only the failed
    # batch's Owners are reconstructed below; no192-case numerical replay is claimed.
    all_batches = sorted({name.split(NATIVE, 1)[1].split("/", 1)[0] for name in selected
                          if name.startswith(NATIVE + "batch-")})
    need(all_batches == [f"batch-{number:04d}" for number in range(7)],
         "all six completed batches and exact failed batch retained")
    previous_batches = {}
    for number in range(6):
        name = f"batch-{number:04d}"
        batch = NATIVE + name + "/"
        decoded = decode_frames(selected, batch)
        witnesses = rows(selected[batch + "owner-witnesses.jsonl"])
        transport = json.loads(selected[batch + "transport/transport.json"])
        need(transport["frames"] == len(decoded) and transport["executable_sha256"] == BINARY_SHA
             and all(0 <= row["frame"] <= len(decoded) and row["pid"] == transport["pid"]
                     for row in witnesses), "all completed original frame/witness/transport identities")
        previous_batches[name] = dict(frames=len(decoded), owner_observations=len(witnesses),
            transport_receipt=transport,
            full_frame_bytes_verified=True, full_failure_batch_Owner_reconstruction_only=True)
    batch = NATIVE + "batch-0006/"
    decoded = decode_frames(selected, batch)
    witnesses = rows(selected[batch + "owner-witnesses.jsonl"])
    need(witnesses, "full failure-batch physical Owner observations retained")
    creates = [frame for frame in decoded if frame["record"]["label"] == CASE + ":create"]
    backwards = [frame for frame in decoded if frame["record"]["label"] == CASE + ":commit-backward-0"]
    need(len(creates) == len(backwards) == 1 and len(creates[0]["replies"]) == 3,
         "unique actual failing-case construction and first backward")
    root, seed = creates[0]["replies"][0]["value"], creates[0]["replies"][2]["value"]
    need(root > 0 and seed > 0 and root != seed
         and backwards[0]["record"]["actual_status"] == 0
         and backwards[0]["record"]["expected_status"] == 0
         and len(backwards[0]["commands"]) == len(backwards[0]["replies"]) == 1
         and backwards[0]["commands"][0][0] == 57
         and backwards[0]["replies"][0]["value"] == 1
         and backwards[0]["replies"][0]["payload"] == identity(b""),
         "one real successful generic57 first backward before observer Version failure")
    need(not any("clear-root-binding" in frame["record"]["label"] for frame in decoded),
         "the actual failure preceded every root clear/rebind operation")
    observed, trace = [], []
    for ordinal, witness in enumerate(witnesses):
        need(0 <= witness["frame"] <= len(decoded), "actual failure Owner frame range")
        raw = retained_owner(selected, batch, witness)
        facts = decode_owner(raw)
        item = dict(ordinal=ordinal, witness=witness, decoded=facts)
        observed.append(item)
        if str(root) in facts["actual_Tensors"]:
            binding = bound_gradient(facts, root)
            trace.append(dict(ordinal=ordinal, witness=witness,
                root=tensor_geometry(facts["actual_Tensors"][str(root)]),
                gradient=binding, actual_owner=identity(raw)))
    before_getters = [row for row in trace if row["witness"]["label"] == CASE + ":old-three-exports:before-getters"]
    constructed = [row for row in trace if row["witness"]["label"] == CASE + ":constructed:whole-owner"]
    failure_owner = [row for row in trace if row["witness"]["label"] == CASE + ":backward-0:whole-owner"]
    need(len(before_getters) == len(constructed) == len(failure_owner) == 1
         and constructed[0]["gradient"] is None
         and before_getters[0]["witness"]["frame"] == backwards[0]["record"]["frame"],
         "actual no-gradient construction and complete post-backward pre-getter Owner")
    first = before_getters[0]["gradient"]
    final = failure_owner[0]["gradient"]
    # Persist literal original observations before any inferred combined predicate.
    # These records remain available even when one of the old assumptions fails.
    pair_checks = dict(
        first_binding_present=first is not None,
        final_binding_present=final is not None,
        final_Version2=final is not None and final["geometry"]["version"] == 2,
        first_public0=first is not None and first["geometry"]["public_references"] == 0,
        final_public3=final is not None and final["geometry"]["public_references"] == 3,
        both_shape4x6=first is not None and final is not None and
            first["geometry"]["shape"] == final["geometry"]["shape"] == [4, 6],
        both_numel24=first is not None and final is not None and
            first["geometry"]["numel"] == final["geometry"]["numel"] == 24,
        both_physical96_zero_bytes=first is not None and final is not None and
            first["geometry"]["physical_hex"] == final["geometry"]["physical_hex"] == "00" * 96,
        same_Version_handle=first is not None and final is not None and
            first["geometry"]["Version_handle"] == final["geometry"]["Version_handle"],
        same_Tensor_handle=first is not None and final is not None and
            first["geometry"]["Tensor_handle"] == final["geometry"]["Tensor_handle"])
    observed_pair = dict(status="OBSERVED_ORIGINAL_PRE_AND_POST_GETTER_BINDING_BEFORE_PREDICATES",
        original_FAILURE_preserved=True, source_sha256=SOURCE_SHA, native_sha256=BINARY_SHA,
        case_index=192, case_id=CASE, first=first, final=final,
        first_witness=before_getters[0]["witness"], final_witness=failure_owner[0]["witness"],
        original_Torch_gradient=phases["backward-0"]["old_public_gradient"],
        original_joint_predicates=pair_checks, all_original_joint_predicates=all(pair_checks.values()),
        original_native_comparator_modified=False, diagnostic_predicates_modified=True,
        only_diagnostic_same_handle_assumption_replaced_by_complete_publication_proof=True,
        qualification_granted=False)
    dump(args.output / "precondition-binding-observations.json", observed_pair)
    dump(args.output / "precondition-complete-physical-frames.json", decoded)
    dump(args.output / "precondition-complete-whole-Owners.json", observed)
    dump(args.output / "precondition-complete-root-gradient-trace.json", trace)
    dump(args.output / "precondition-complete-original-Torch-observation.json", expected)
    print(json.dumps(observed_pair, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    publication = prove_initial_publication(functions, observed, trace, decoded, root, first, final)
    dump(args.output / "complete-private-to-public-publication-proof.json", publication)
    need(first is not None and final is not None
         and first["geometry"]["version"] == final["geometry"]["version"] == 2
         and first["geometry"]["public_references"] == 0
         and final["geometry"]["public_references"] == 3
         and first["geometry"]["shape"] == final["geometry"]["shape"] == [4, 6]
         and first["geometry"]["numel"] == final["geometry"]["numel"] == 24
         and first["geometry"]["physical_hex"] == final["geometry"]["physical_hex"] == "00" * 96
         and first["geometry"]["Version_handle"] == final["geometry"]["Version_handle"]
         and first["geometry"]["node"] == final["geometry"]["node"]
         and first["geometry"]["incarnation"] == final["geometry"]["incarnation"],
         "actual private first gradient and exported Version2 of the same24-zero gradient")
    reference_gradient = phases["backward-0"]["old_public_gradient"]
    need(reference_gradient["physical_hex"] == first["geometry"]["physical_hex"]
         and reference_gradient["shape"] == first["geometry"]["shape"]
         and reference_gradient["strides"] == first["geometry"]["strides"],
         "actual retained native gradient values/shape/strides match Torch; only Version differs here")
    transport_key = batch + "transport/transport.json"
    transport = json.loads(selected[transport_key]) if transport_key in selected else None
    if transport is not None:
        need(transport["frames"] == len(decoded) and transport["executable_sha256"] == BINARY_SHA
             and all(row["pid"] == transport["pid"] for row in witnesses),
             "actual failed-batch transport and all same-child Owner witnesses")
    receipt = json.loads(selected[ROOT + "evidence/lifecycle-qualification/processes/native/runner.json"])
    need(receipt["started"] is True and receipt["exit_code"] != 0,
         "original actual failed native producer supervision retained")
    dump(args.output / "batch-0006-physical-frames.json", decoded)
    dump(args.output / "batch-0006-whole-Owners.json", observed)
    dump(args.output / "batch-0006-root-gradient-trace.json", trace)
    dump(args.output / "all720-reference-identities-and-versions.json", reference_facts)
    dump(args.output / "failure-actual-Torch-observation.json", expected)
    dump(args.output / "native-completed192.json", completed)
    dump(args.output / "complete-manifest.json", manifest)
    dump(args.output / "selected-member-identities.json",
         {name: identity(raw) for name, raw in selected.items()})
    retained = args.output / "selected"
    for name, raw in selected.items():
        path = retained.joinpath(*safe(name).parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    (args.output / "original-native-member-readback.json").write_bytes(native_readback)
    facts = dict(schema="heptatorch.f32-lifecycle720-empty-view-Version.diagnostic.v1",
        status="PASS_EXACT2440_EMPTY_VIEW_FIRST_GRAD_VERSION_FAILURE_READBACK",
        original_artifact=ARTIFACT, original_tar=TAR,
        complete_original_members=len(seen), complete_regular_files=len(regular_hashes),
        all_original_member_bytes_modes_and_links_checked=True,
        source=identity(source), functions=len(functions),
        native=dict(bytes=9187328, sha256=BINARY_SHA),
        original_native_status=report["status"], original_failure=report["message"],
        actual_native_completed_cases=192, failure_case_index=192, failure_case=CASE,
        entire_original_population720=True, entire_actual_reference720=True,
        actual_reference_backwards=4320, actual_reference_phases=12960,
        all192_completed_native_records_and_full_transport_retained=True,
        previous_completed_batches=previous_batches,
        failure_batch=dict(frames=len(decoded), Owner_observations=len(observed),
            transport_receipt=transport, historical_receipt_present=transport is not None),
        root_has24_elements=True, only_output_view_and_seed_are_empty=True,
        original_reference_gradient=reference_gradient,
        actual_pre_getter_bound_gradient=first, actual_failure_bound_gradient=final,
        actual_initial_binding_absent=True,
        actual_private_first_gradient_version=first["geometry"]["version"],
        original_Torch_first_gradient_version=1,
        mismatch_precedes_getters=first["geometry"]["version"] != reference_gradient["version"],
        mismatch_precedes_clear=True, exact_current_policies=policy_rows,
        complete_initial_publication=publication,
        complete_actual_publication_source_inverse=publication_source,
        original_native_comparator_modified=False,
        diagnostic_same_Tensor_handle_assumption_corrected=True,
        source_zero_factory_matches_frozen_mother=unchanged_zero_factory[0]["complete_body_equal"],
        native_internal_incoming_steps_instrumented=False,
        internal_branch_inference_requires_bound_source_and_external_geometry=True,
        original_supervisor=receipt, source_inheritance=inheritance,
        original_FAILURE_preserved=True, original_failure_relabelled_as_pass=False,
        retained_code_imported=False, retained_code_executed=False,
        native_executed=False, Torch_imported=False, original_archive_modified=False,
        numerical_qualification_granted=False, lifecycle_qualification_granted=False,
        current_native_modified=False, original_comparator_modified=False,
        full_pytorch_rewrite_complete=False)
    need(validate_inheritance() == inheritance, "complete diagnostic and frozen decoder unchanged")
    dump(args.output / "diagnosis.json", facts)
    print(json.dumps(dict(status=facts["status"], original_status=report["status"],
        complete_original_members=len(seen), reference_cases=720, reference_backwards=4320,
        completed_native_cases=192, failure_case_index=192, failure_case=CASE,
        actual_private_gradient_version=first["geometry"]["version"], actual_reference_gradient_version=1,
        actual_private_gradient=first["geometry"], exported_gradient=final["geometry"],
        first24_values_are_zero=True,
        mismatch_before_getters=facts["mismatch_precedes_getters"], before_clear=True,
        source=identity(source), native=facts["native"],
        zero_factory_full_source_equal=facts["source_zero_factory_matches_frozen_mother"],
        complete_current_policies=policy_rows,
        complete_actual_publication_source_inverse=publication_source,
        original_FAILURE_preserved=True,
        native_executed_by_diagnostic=False, numerical_qualification_granted=False),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
