#!/usr/bin/env python3
"""Read every original typed3104 artifact byte and expose the exact failed input/leaf reply.

Only saved bytes are decoded. No retained source, native image or Torch is run.
The failed original qualification remains failed.
"""
import argparse
import ast
import io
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
    "id": 17018306704,
    "run_id": 49804650246,
    "job_id": 153445443070,
    "head_sha": "6ab21f1f335e43ba27e36dd1dc3d230d1fc77d45",
    "bytes": 3252896883,
    "sha256": "d9401cf9f8d62b60dd77f1f7c0b37964b53d17bdf7889ed908246180735b05a4"
}
TAR = {
    "bytes": 6737889280,
    "sha256": "d9294b8acb4b8c6c23097e64b9a7cea45a67ce05e8b9c5047ab0607c48c2f6d5",
    "members": 67303
}
SOURCE_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
BINARY_SHA = "08e65d8207bf3908e0b1c826bc6d87d500e63a5d6455ddbb5d9eab3963dbe74a"
ROOT = "runner-temp/hia-nested-options-int32-public-ad-acquire/"
NATIVE = ROOT + "evidence/typed-native/native/"
REFERENCE = ROOT + "evidence/typed-reference/observed/"
FAILURE = "one real input becomes the same public requires-grad leaf"
BASE, TAG, BLOCK_BYTES = 139264, 1 << 63, 65536
SELECTED = (
    NATIVE + "report.json", NATIVE + "cases.jsonl", ROOT + "application/candidate.json",
    ROOT + "evidence/typed-native/report.json",
    ROOT + "evidence/typed-native/processes/native/runner.json",
    ROOT + "evidence/typed-native/processes/native/runner.stdout",
    ROOT + "evidence/typed-native/processes/native/runner.stderr",
    REFERENCE + "report.json", REFERENCE + "population.json", REFERENCE + "cases.jsonl.gz",
)
SOURCES = {
    "tests/typed_triangle_initial_page_v1/native.py": "ae27451387ec7c0cb5741a83e06b787ca57e1381fdeba3ce3a59dc1fe7bbda54",
    "tests/typed_triangle_initial_page_v1/program.py": "3e95215ece434328934d840359f3326f03ce1e7a7f83f2cf8c4eeeee0db2f3c5",
    "tests/typed_triangle_initial_page_v1/launch.py": "68b5f5e838fbd4521af7e007a464fdf8c76129c1f6ba1a939380fe496d07a143",
    "tests/typed_triangle_initial_page_v1/native_admission.py": "a34380d820e4dfe72783bc89aafc9db4d9a820a58d1b3a14e03245dd37d5e56d",
    "tests/typed_triangle_initial_page_v1/observer.py": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13",
    "tests/typed_triangle_initial_page_v1/predicates.py": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2",
    "tests/typed_triangle_initial_page_v1/source.py": "1c0342407cc6bcee764a76c724d0ad9c2ddf58d3f8451f778488d6f070c314f0",
    "tests/typed_triangle60011_v2/reference.py": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9",
    "tests/typed_triangle60011_v2/cases.py": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c",
    "tests/typed_triangle60011_v2/collect.py": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2",
    "tools/current_runtime/source/units/runtime800_00.hepta": "fc16ea8e128c192f7c1d353d636bf73ba67c574039ecdbf2733d59a3ef24b13d"
}
MOTHER = "tools/diagnostics/typed3104_page49744537836.py"
MOTHER_IDENTITY = dict(bytes=50602, sha256="5df65b628779c179ff8c3c12a5a9d791f468aaf80094f3ba9316eb3d3589de48")
SOURCE_LEDGER = "reports/typed3104_input49804650246/source-inverses.json"
POPULATION = "eca8774e791f99d1b321e3f22f348d491ca20041f281ca285b036c45579c9b37"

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


class SelectedFiles:
    """Keep every selected original byte on disk under its exact archive name."""
    def __init__(self, root):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=False)
        self.paths, self.facts = {}, {}

    def __iter__(self):
        return iter(self.facts)

    def __contains__(self, name):
        return name in self.facts

    def target(self, name):
        return self.root.joinpath(*safe(name).parts)

    def begin(self, name):
        need(name not in self.paths, "selected original member written once")
        path = self.target(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.paths[name] = path
        return path.open("xb")

    def file_identity(self, name):
        path = self.paths[name]
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "selected retained ordinary file")
        with path.open("rb") as stream:
            digest = DigestReader(stream)
            while digest.read(1 << 20):
                pass
        after = path.lstat()
        keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        need(all(getattr(before, key) == getattr(after, key) for key in keys)
             and digest.size == before.st_size, "complete selected file unchanged during full read")
        return dict(bytes=digest.size, sha256=digest.digest.hexdigest())

    def finish(self, name, fact):
        need(name in self.paths and name not in self.facts
             and self.file_identity(name) == fact, "complete disk capture equals exact original member")
        self.facts[name] = dict(fact)

    def alias(self, name, original):
        need(name not in self.paths and original in self.facts,
             "selected hardlink has one complete retained source")
        path = self.target(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.hardlink_to(self.paths[original])
        self.paths[name] = path
        self.finish(name, self.facts[original])

    def open(self, name):
        need(name in self.facts, "complete selected original file is retained")
        return self.paths[name].open("rb")

    def __getitem__(self, name):
        with self.open(name) as stream:
            raw = stream.read()
        need(identity(raw) == self.facts[name], "every selected byte read equals original member")
        return raw

    def identities(self):
        result = {}
        for name, fact in self.facts.items():
            need(self.file_identity(name) == fact,
                 "entire selected original member rechecked after diagnostic use")
            result[name] = dict(fact)
        return result


def validate_inheritance():
    repository = Path(__file__).resolve().parents[2]
    old_path, ledger_path = repository / MOTHER, repository / SOURCE_LEDGER
    old, raw = old_path.read_bytes(), ledger_path.read_bytes()
    current = Path(__file__).resolve().read_bytes()
    ledger = json.loads(raw)
    need(identity(old) == MOTHER_IDENTITY == ledger["original"]
         and old == ledger["original_text"].encode()
         and ledger["schema"] == "heptatorch.typed3104.input-failure.source-inverse.v1"
         and ledger["current"] == identity(current)
         and ledger["original_path"] == MOTHER and ledger["archive"] == dict(artifact=ARTIFACT, tar=TAR),
         "whole fixed prior diagnostic, new source and original artifact identities")
    derived, positions = old, []
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and derived.count(before) == 1,
             "one complete explicitly retained diagnostic edit")
        at = derived.index(before)
        positions.append(at)
        derived = derived[:at] + after + derived[at + len(before):]
    need(derived == current, "every current diagnostic byte derives from the complete fixed original")
    positioned, global_reverse = current, current
    for edit, at in reversed(list(zip(ledger["edits"], positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(positioned[at:at + len(after)] == after and global_reverse.count(after) == 1,
             "complete diagnostic positional and global inverse scopes")
        positioned = positioned[:at] + before + positioned[at + len(after):]
        global_reverse = global_reverse.replace(after, before)
    need(positioned == global_reverse == old, "both inverses recover the whole original diagnostic")
    def definitions(source):
        lines = source.splitlines(keepends=True)
        return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno])
                for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    before, after = definitions(old), definitions(current)
    for name, fact in ledger["unchanged_complete_helpers"].items():
        need(before[name] == after[name] and identity(after[name]) == fact,
             "entire original archive, frame and Owner helper retained: " + name)
    def archive_block(source):
        text = source.decode()
        start = text.index("\ndef main():\n") + 1
        end = text.index("    report = json.loads(selected[NATIVE", start)
        return text[start:end].encode()
    old_archive, new_archive = archive_block(old), archive_block(current)
    need(old_archive.replace(b"all67012 original members visited", b"all67303 original members visited")
         == new_archive and identity(old_archive) == ledger["complete_archive_block"]["original"]
         and identity(new_archive) == ledger["complete_archive_block"]["current"],
         "complete all-byte archive reader differs only in its fixed census label")
    need(old_path.read_bytes() == old and ledger_path.read_bytes() == raw
         and Path(__file__).resolve().read_bytes() == current,
         "whole diagnostic and frozen source contract remain unchanged")
    return dict(original=identity(old), current=identity(current), ledger=identity(raw),
        complete_source_forward=True, complete_position_inverse=True, complete_global_inverse=True,
        complete_original_archive_reader_retained=True,
        unchanged_complete_helpers=ledger["unchanged_complete_helpers"],
        archived_code_executed=False, native_executed=False, Torch_executed=False)


def original_owner(selected, batch, witness):
    if witness["length"] == 0:
        need(witness["sha256"] == identity(b"")["sha256"] and witness["pointer"] == 0
             and witness["live"] == 1, "exact unmaterialized original Owner")
        return b""
    return retained_owner(selected, batch, witness)


def directory_facts(raw):
    # This reader records the failing predicate without relaxing it or using the
    # executable. Complete original Owner bytes are bound to the retained CAS.
    if not raw:
        return dict(owner=identity(raw), materialized=False, old_page_tag_predicate=True,
                    invalid_required_pages=[], no_complete_typed_semantic_qualification=True)
    def q(at):
        need(type(at) is int and 0 <= at <= len(raw) - 8, "word in complete physical Owner")
        return struct.unpack_from("<Q", raw, at)[0]
    need(len(raw) >= BASE + 144, "complete actual Owner header")
    slots, pool = q(BASE + 16), q(BASE + 24)
    start = BASE + 144 + 552 * slots
    need(0 < slots <= 4096 and start + pool == len(raw), "complete actual arena extent")
    next_node = q(8)
    need(0 <= next_node <= 65536, "same original descriptor-directory bound")
    required = (next_node + 255) // 256
    tables, live = {}, {}
    invalid_state_rows = []
    for kind in range(1, 9):
        rows_by_slot, by_token = [], {}
        for slot in range(slots):
            at = BASE + 128 + ((kind - 1) * slots + slot) * 64
            words = list(struct.unpack_from("<8Q", raw, at))
            if words[1] not in (0, 1):
                invalid_state_rows.append(dict(kind=kind, slot=slot, words=words))
            if words[1]:
                rows_by_slot.append(dict(slot=slot, words=words))
            if words[1] == 1 and 0 < words[0] <= 0xffffffff:
                by_token[(words[0] << 32) | (kind << 24) | (slot + 1)] = words
        tables[str(kind)] = rows_by_slot
        live[kind] = by_token
    pages, missing = [], []
    for page_index in range(256):
        page, hold = q(4096 + page_index * 8), q(6144 + page_index * 8)
        needed = page_index < required
        tagged = bool(page & TAG)
        if needed and not tagged:
            missing.append(page_index)
        buffer_row = live[6].get(hold)
        storage_row = live[2].get(buffer_row[2]) if buffer_row is not None else None
        pair = bool(tagged and buffer_row is not None and storage_row is not None
                    and buffer_row[3:] == [1, 0, 0, 0, 0]
                    and storage_row[2:] == [page & (TAG - 1), 172032, 172032, 1, 1, 0])
        page_payload = None
        if storage_row is not None and storage_row[2] + storage_row[3] <= pool:
            page_payload = identity(raw[start + storage_row[2]:start + storage_row[2] + storage_row[3]])
        pages.append(dict(index=page_index, required=needed, pointer=page, hold=hold,
            Owner_relative_tag=tagged, Buffer_row=buffer_row, Storage_row=storage_row,
            exact_original_permanent_page_pair=pair, complete_page_payload=page_payload))
    return dict(owner=identity(raw), materialized=True, slots=slots, pool=pool,
        pool_start=start, next_descriptor=next_node, original_required_page_count=required,
        complete_fixed_header_words=[q(at) for at in range(0, 4096, 8)],
        all256_directory_entries=pages, all8_nonzero_table_rows=tables,
        invalid_table_state_rows=invalid_state_rows, invalid_required_pages=missing,
        old_page_tag_predicate=not missing, complete_owner_reconstructed=True,
        complete_typed_tensor_semantics_not_replayed=True,
        no_complete_typed_semantic_qualification=True)


def main():
    inheritance = validate_inheritance()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent diagnostic directory")
    args.output.mkdir(parents=True, exist_ok=False)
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
    selected = SelectedFiles(args.output / "selected")
    seen, regular_hashes, captured_bytes = set(), {}, 0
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
        batch_names = sorted({name.split(NATIVE, 1)[1].split("/", 1)[0]
                              for name in index if name.startswith(NATIVE + "batch-")})
        need(batch_names, "actual retained native batches exist")
        last_batch = NATIVE + batch_names[-1] + "/"
        wanted.update(name for name, row in index.items()
                      if row["kind"] == "file" and
                      (name.startswith(last_batch) or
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
                        sink = selected.begin(info.name) if info.name in wanted else None
                        try:
                            while True:
                                chunk = read.read(1 << 20)
                                if not chunk:
                                    break
                                if sink is not None:
                                    sink.write(chunk)
                                    captured_bytes += len(chunk)
                                    need(captured_bytes <= TAR["bytes"],
                                         "selected original regular bytes bounded by exact complete TAR extent")
                        finally:
                            if sink is not None:
                                sink.close()
                        fact = dict(bytes=read.size, sha256=read.digest.hexdigest())
                        need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                             "every original regular file SHA-256 and extent: " + info.name)
                        regular_hashes[info.name] = fact
                        if info.name in wanted:
                            selected.finish(info.name, fact)
            while stream.read(1 << 20):
                pass
            need(stream.size == TAR["bytes"] and stream.digest.hexdigest() == TAR["sha256"],
                 "whole sequential TAR SHA-256 including padding and EOF")
        need(seen == set(index), "all67303 original members visited")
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
                selected.alias(name, at)
        native_readback = zipped.read("native-member-readback.json")
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(args.zip.stat()), "entire downloaded original archive unchanged")
    need(set(SELECTED) <= set(selected), "all original failure and supervision files present")
    report = json.loads(selected[NATIVE + "report.json"])
    need(report["schema"] == "heptatorch.typed-triangle60011-v2.native.v1"
         and report["status"] == "FAIL_NATIVE_ACQUIRE2440_TYPED_TRIANGLE3104"
         and report["exception_type"] == "ValueError" and report["message"] == FAILURE
         and report["planned_cases"] == 3104 and report["planned_sessions"] == 194
         and report["native_executed"] is True, "exact original native input/leaf reply failure")
    completed_count = report["cases"]
    need(type(completed_count) is int and 0 <= completed_count < 3104,
         "read actual completed-case count without assuming failure position")
    failed_case = report["current_case"]
    candidate = json.loads(selected[ROOT + "application/candidate.json"])
    need(candidate["functions"] == report["build"]["functions"] == 2440
         and candidate["units"] == report["build"]["units"] == 44
         and candidate["native_bytes"] == 9187328
         and candidate["source_sha256"] == report["build"]["source_sha256"] == SOURCE_SHA
         and candidate["native_sha256"] == report["build"]["native_sha256"] == BINARY_SHA,
         "complete original exact2440 source and image identity")
    for relative in ("application/native/heptatorch", "application/cold2/native/heptatorch"):
        entry = index.get(ROOT + relative)
        need(entry is not None and entry["kind"] == "file" and entry["size"] == 9187328
             and entry["sha256"] == BINARY_SHA, "both complete original cold ELF payloads verified")
    for name, expected_hash in SOURCES.items():
        need(identity(selected["workspace/" + name])["sha256"] == expected_hash,
             "entire original producer/observer/native source: " + name)
    source = selected[source_paths[0]]
    need(all(selected[name] == source for name in source_paths), "all actual aggregate copies identical")
    pattern = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
    matches = list(pattern.finditer(source))
    functions = {match[1].decode(): match[0] for match in matches}
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(source.startswith(header) and len(matches) == len(functions) == 2440
         and len(matches) == len(re.findall(rb"^fn ", source, re.M)), "all2440 complete unique native functions")
    position = len(header)
    for match in matches:
        need(match.start() == position, "no unparsed aggregate byte between native functions")
        position = match.end()
    need(position == len(source), "entire actual aggregate consumed through EOF")
    policy_names = ("descriptor_page", "dptr", "scalar_previous_typed_descriptor", "typed_descriptor",
                    "so_slot_new", "so_slot_drop", "alloc", "getw", "putw", "command",
                    "rankn_half_arithmetic_previous_command", "u1524_rankn_leaf_command",
                    "u1524_rankn_leaf_emit_response")
    need(all(name in functions for name in policy_names), "all complete directory and allocator policies retained")
    mother_functions = {}
    for name in SOURCES:
        if name.endswith(".hepta"):
            for match in pattern.finditer(selected["workspace/" + name]):
                mother_functions.setdefault(match[1].decode(), []).append((name, match[0]))
    policies = {}
    for name in policy_names:
        actual = functions[name]
        policies[name] = dict(actual=identity(actual),
            mothers=[dict(path=path, identity=identity(raw), entire_body_equal=actual == raw)
                     for path, raw in mother_functions.get(name, [])],
            direct_callees=sorted(set(value.decode() for value in
                re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', actual))))
    population = json.loads(selected[REFERENCE + "population.json"])
    need(type(population) is list and len(population) == 3104
         and identity(canonical(population))["sha256"] == POPULATION
         and report["population_sha256"] == POPULATION
         and population[completed_count]["id"] == failed_case, "entire actual population and exact failed index")
    ref_report = json.loads(selected[REFERENCE + "report.json"])
    need(ref_report["status"] == "PASS_ACTUAL_PINNED_TORCH_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and ref_report["cases"] == 3104 and ref_report["population_sha256"] == POPULATION
         and ref_report["actual_torch_executed"] is True and ref_report["native_executed"] is False
         and ref_report["counts"] == dict(success=3104, error=0, backward_success=24832, backward_error=0)
         and ref_report["observations"] == selected.facts[REFERENCE + "cases.jsonl.gz"],
         "complete original actual Torch3104/24832 reference receipt")
    reference_rows, failure_reference, actual_rows = [], None, 0
    with selected.open(REFERENCE + "cases.jsonl.gz") as packed_reference, \
            gzip.GzipFile(fileobj=packed_reference, mode="rb") as stream:
        for number, line in enumerate(stream):
            need(number < 3104 and line.endswith(b"\n") and len(line) <= 128 << 20,
                 "complete bounded original reference row")
            item = json.loads(line)
            need(item["id"] == population[number]["id"] and item["recipe"] == population[number]
                 and item["recipe_sha256"] == identity(canonical(population[number]))["sha256"]
                 and item["actual_torch_executed"] is True and item["native_executed"] is False
                 and item["outcome"]["status"] == "success"
                 and len(item["outcome"]["backward"]) == 8 and len(item["outcome"]["phases"]) == 16
                 and all(step["status"] == "success" for step in item["outcome"]["backward"]),
                 "each whole original recipe and all eight backwards/sixteen phases")
            reference_rows.append(dict(index=number, id=item["id"], complete_line=identity(line)))
            if number == completed_count:
                failure_reference = item
            actual_rows += 1
    need(actual_rows == 3104 and failure_reference is not None,
         "all original3104 reference lines and compressed EOF read")
    completed = rows(selected[NATIVE + "cases.jsonl"])
    need(len(completed) == completed_count
         and [row["id"] for row in completed] == [row["id"] for row in population[:completed_count]],
         "all actual completed native cases retained without assuming how many")
    for number, item in enumerate(completed):
        need(item["status"] == "PASS" and item["index"] == population[number]["index"]
             and item["recipe_sha256"] == identity(canonical(population[number]))["sha256"]
             and item["counts"]["backwards"] == 8 and item["counts"]["lifetime_phases"] == 16
             and len(item["phases"]) == 16, "every complete retained successful native case record")
    batch_names = sorted({name.split(NATIVE, 1)[1].split("/", 1)[0] for name in selected
                          if name.startswith(NATIVE + "batch-")})
    expected_batches = [f"batch-{number:04d}" for number in range(completed_count // 16 + 1)]
    need(batch_names == expected_batches and last_batch == NATIVE + expected_batches[-1] + "/"
         and [row["directory"] for row in report["sessions"]] == expected_batches[:-1],
         "all completed native sessions and exact partially completed failure batch")
    frames_output = args.output / "decoded-frames"
    frames_output.mkdir()
    all_batch_facts = {}
    for name in batch_names:
        batch = NATIVE + name + "/"
        decoded = decode_frames(selected, batch)
        witnesses = rows(selected[batch + "owner-witnesses.jsonl"])
        transport_key = batch + "transport/transport.json"
        transport = json.loads(selected[transport_key]) if transport_key in selected else None
        if transport is not None:
            need(transport["frames"] == len(decoded) and transport["executable_sha256"] == BINARY_SHA
                 and all(row["pid"] == transport["pid"] for row in witnesses),
                 "same original native process and all full transport/Owner observations")
        need(all(type(row["frame"]) is int and 0 <= row["frame"] <= len(decoded) for row in witnesses),
             "every witness bound inside complete original paired frame sequence")
        dump(frames_output / (name + ".json"), decoded)
        all_batch_facts[name] = dict(frames=len(decoded), Owner_observations=len(witnesses),
            transport_receipt=transport, original_pair_bytes_verified=True,
            whole_Owner_reconstruction=batch == last_batch)
    decoded = decode_frames(selected, last_batch)
    witnesses = rows(selected[last_batch + "owner-witnesses.jsonl"])
    need(witnesses, "at least the exact failed capture's original Owner is retained")
    target_label = failed_case + ":input-allocation:before-late"
    target_frames = [row for row in decoded if row["record"].get("label") == failed_case + ":create-inputs"]
    need(len(target_frames) == 1, "one complete original failed input-creation frame")
    target = target_frames[0]
    need(target["record"]["actual_status"] == 0 and len(target["commands"]) == len(target["replies"]) == 5
         and target["commands"][1][:3] == [202, 1, 1] and target["commands"][1][4:] == [0, 0, 0, 0],
         "the actual five-command frame succeeded before the unchanged public leaf predicate")
    replies = target["replies"]
    input_token = replies[0]["value"]
    predicate = dict(input_token_nonzero=bool(input_token),
        requires_grad_reply_equals_input=replies[1]["value"] == input_token,
        every_reply_payload_empty=all(row["payload"]["bytes"] == 0 for row in replies))
    need(not all(predicate.values()), "the exact original three-part public leaf predicate is false on actual replies")
    failed_input = dict(frame=target["record"]["frame"], label=target["record"]["label"],
        original_predicate="root and replies[1]['value'] == root and all(not value['payload'] for value in replies)",
        actual_predicates=predicate, original_predicate_result=all(predicate.values()),
        original_complete_frame=target, actual_input_token=input_token,
        actual_requires_grad_value=replies[1]["value"],
        actual_reply_payload_bytes=[row["payload"]["bytes"] for row in replies])
    request_raw = frames(selected[last_batch + "transport/requests.frames.bin"], b"HTOWNR01")[failed_input["frame"] - 1]
    response_raw = frames(selected[last_batch + "transport/responses.frames.bin"], b"HTOWNS01")[failed_input["frame"] - 1]
    need(identity(request_raw) == target["complete_request"]
         and identity(response_raw) == target["complete_response"],
         "every byte of the selected failed input request and response is preserved independently")
    (args.output / "failed-input-request.bin").write_bytes(request_raw)
    (args.output / "failed-input-response.bin").write_bytes(response_raw)
    dump(args.output / "failed-input-frame.json", failed_input)
    failed_snapshots, trace, raw_owner_bytes = [], [], 0
    with (args.output / "all-failure-batch-Owner-directories.jsonl").open("xb") as stream:
        for ordinal, witness in enumerate(witnesses):
            raw = original_owner(selected, last_batch, witness)
            facts = directory_facts(raw)
            raw_owner_bytes += len(raw)
            item = dict(ordinal=ordinal, witness=witness, directory=facts)
            stream.write(canonical(item) + b"\n")
            short = dict(ordinal=ordinal, label=witness["label"], frame=witness["frame"],
                whole_owner=facts["owner"], materialized=facts["materialized"],
                next_descriptor=facts.get("next_descriptor"),
                required_page_count=facts.get("original_required_page_count"),
                invalid_required_pages=facts["invalid_required_pages"],
                original_page_tag_predicate=facts["old_page_tag_predicate"])
            trace.append(short)
            if witness["label"] == target_label:
                failed_snapshots.append(item)
    need(len(failed_snapshots) == 1, "one exact failed setup capture retained")
    failure_owner = failed_snapshots[0]
    need(failure_owner["witness"]["frame"] < failed_input["frame"],
         "the exact before-allocation Owner is kept separate from the later failed reply predicate")
    post_frame_owner_rows = [row for row in trace if row["frame"] >= failed_input["frame"]]
    receipt = json.loads(selected[ROOT + "evidence/typed-native/processes/native/runner.json"])
    need(receipt["started"] is True and receipt["exit_code"] != 0,
         "actual original failed native supervision retained")
    need(FAILURE in selected[ROOT + "evidence/typed-native/processes/native/runner.stderr"].decode(),
         "whole original supervised stderr includes the exact actual input/leaf predicate")
    dump(args.output / "diagnostic-Owner-trace.json", trace)
    dump(args.output / "input-before-late-full-directory.json", failure_owner)
    dump(args.output / "all3104-reference-row-identities.json", reference_rows)
    dump(args.output / "failed-case-actual-Torch-observation.json", failure_reference)
    dump(args.output / "completed-native-records.json", completed)
    dump(args.output / "complete-manifest.json", manifest)
    selected_identities = selected.identities()
    dump(args.output / "selected-member-identities.json", selected_identities)
    dump(args.output / "complete2440-function-identities.json",
         {name: identity(raw) for name, raw in functions.items()})
    function_dir = args.output / "complete-native-functions"
    function_dir.mkdir()
    for name in policy_names:
        (function_dir / (name + ".hepta")).write_bytes(functions[name])
    need(set(selected_identities) == set(wanted),
         "every selected original payload retained on disk through final independent readback")
    (args.output / "original-native-member-readback.json").write_bytes(native_readback)
    result = dict(schema="heptatorch.typed3104.input-leaf-original-diagnostic.v1",
        status="PASS_COMPLETE_ORIGINAL_TYPED3104_INPUT_REPLY_FAILURE_READBACK",
        original_artifact=ARTIFACT, original_tar=TAR, original_status=report["status"],
        original_failure=report["message"], original_supervisor=receipt,
        full_original_members=len(seen), full_original_regular_files=len(regular_hashes),
        every_original_member_byte_mode_uid_gid_and_link_verified=True,
        selected_original_files=len(selected_identities), selected_regular_bytes=captured_bytes,
        selected_payloads_spooled_to_disk=True, complete_selected_payloads_rehashed_after_use=True,
        source=identity(source), actual_native=dict(bytes=9187328, sha256=BINARY_SHA),
        actual_functions=len(functions), all3104_actual_reference_rows_read=True,
        actual_reference_backwards=24832, actual_reference_phases=49664,
        completed_native_cases=completed_count, completed_native_sessions=len(report["sessions"]),
        failure_case_index=completed_count, failure_case=failed_case, failure_batch=last_batch,
        all_original_batch_transports=all_batch_facts, all_failure_batch_Owners_reconstructed=True,
        failure_batch_Owner_count=len(witnesses), failure_batch_logical_Owner_bytes=raw_owner_bytes,
        exact_failed_input=failed_input, original_input_before_late_capture=failure_owner,
        available_owner_witnesses_at_or_after_failed_input_frame=post_frame_owner_rows,
        complete_current_native_policies=policies, complete_source_inheritance=inheritance,
        original_public_leaf_predicate_preserved=True, original_FAILURE_preserved=True,
        original_failure_relabelled=False, retained_code_imported=False, retained_code_executed=False,
        native_executed=False, Torch_imported=False, original_archive_modified=False,
        before_allocation_owner_not_relabelled_as_after_creation=True,
        native_bug_versus_fixture_contract_root_cause_not_yet_inferred=True,
        complete_typed_numerical_replay_not_performed=True,
        numerical_qualification_granted=False, full_pytorch_rewrite_complete=False)
    need(validate_inheritance() == inheritance, "entire current reader and frozen helpers unchanged")
    dump(args.output / "diagnosis.json", result)
    print(json.dumps(dict(status=result["status"], original_status=report["status"],
        original_FAILURE_preserved=True, full_original_members=len(seen),
        reference_cases=3104, reference_backwards=24832, completed_native_cases=completed_count,
        completed_native_sessions=len(report["sessions"]), failure_case=failed_case,
        failure_case_index=completed_count, failure_frame=failed_input["frame"],
        actual_input_token=input_token, actual_requires_grad_value=replies[1]["value"],
        original_predicate_result=failed_input["original_predicate_result"],
        actual_predicates=predicate, actual_reply_payload_bytes=failed_input["actual_reply_payload_bytes"],
        complete_failed_request=target["complete_request"], complete_failed_response=target["complete_response"],
        available_owner_witnesses_at_or_after_failed_frame=len(post_frame_owner_rows),
        complete_source=identity(source), native_sha256=BINARY_SHA,
        native_executed_by_diagnostic=False, numerical_qualification_granted=False),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
