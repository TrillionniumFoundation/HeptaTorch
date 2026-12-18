#!/usr/bin/env python3
"""Read saved Half empty-view protocols/Owners without running native or Torch.

The original fixed Memory byte decoder is explicitly shared. Wire framing,
case reconstruction, tensor/alias checks, population joins and cleanup replay
are implemented here; expected numerical words come only from the saved actual
fixed-PyTorch reference. This is not a second numerical oracle.
"""
import argparse
import ast
import collections
import hashlib
import itertools
import json
import math
import os
import stat
import struct
import sys
import textwrap
import time
import types
import zlib
from pathlib import Path

NATIVE = {'bytes': 11128832, 'sha256': '736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'}
BINDING = {'bytes': 1051636, 'sha256': 'c4ba4a1614427d79a666483bb8ef31cf712f869966882639de96d9cc7826b5de'}
FIXTURE = {'bytes': 23723, 'sha256': 'fdf6466c3443f174ac0f69e39f1a1b728dd4bb20f11cfd1bedc97d8647968c36'}
REFERENCE = {'bytes': 6561321, 'sha256': 'c23663e17d15e0e2574e184c1ab132412f8d657f345956dc6bba7fe70cab5972'}
INPUTS = {
    'source/owner_memory.py': (6156, '59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'),
    'source/owner_client.py': (9780, 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'),
    'source/protocol.py': (4215, '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'),
    'special4_original.py': (25949, 'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'),
    'references/reference348.json.gz': (77635, '42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8'),
}
REPORTS = {
    'debug24': (800808, 'e55536cc84f2aed96e7f84c40568ab67d14d4084b6c75864f96ab776f19410d8'),
    'full348': (10565165, 'a21dc972fb1187145e743978192a469850e2ca6fd6fcc57d666d219a1f22957d'),
}
FIELDS = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')


def need(value, description):
    if not value:
        raise AssertionError(description)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()


def same(a, b, description):
    need(encoded(a) == encoded(b), description)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def identity(st):
    return {key: getattr(st, key) for key in FIELDS}


def exact_int(value, minimum=0):
    need(type(value) is int and minimum <= value < 2**64, 'exact unsigned integer')
    return value


class Inputs:
    def __init__(self, root):
        self.root = root.resolve(strict=True)
        need(self.root == root and root.is_dir(), 'canonical immutable input root')
        self.records = {}
        self.reads = 0

    def read(self, path, expected=None):
        path = Path(path)
        need(path.is_relative_to(self.root) and path.resolve(strict=True) == path, 'canonical descendant without symlink')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'single-link regular original')
        raw = path.read_bytes()
        after = path.lstat()
        need(identity(before) == identity(after) and len(raw) == before.st_size, 'whole stable original read')
        if expected is not None:
            same(pin(raw), expected, 'fixed complete input identity: ' + str(path))
        row = dict(**pin(raw), mode=stat.S_IMODE(before.st_mode), physical=identity(before))
        key = str(path.relative_to(self.root))
        if key in self.records:
            same(row, self.records[key], 'all repeated physical reads equal: ' + key)
        else:
            self.records[key] = row
        self.reads += 1
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for key in sorted(self.records):
            self.read(self.root / key)


def gzip_whole(raw, size=None):
    reader = zlib.decompressobj(31)
    output = reader.decompress(raw, size + 1 if size is not None else 0)
    output += reader.flush()
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail, 'one whole gzip with CRC and EOF, no trailing member')
    if size is not None:
        need(len(output) == size, 'complete decompressed extent')
    return output


def canonical(shape):
    result = [0] * len(shape)
    product = 1
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = product
        product *= max(1, shape[axis])
    return result


def pack_words(words):
    need(all(type(x) is int and 0 <= x < 65536 for x in words), 'exact complete half words')
    return struct.pack('<' + 'H' * len(words), *words)


def geometry(shape, strides, offset, storage):
    return struct.pack('<' + 'Q' * (4 + 2 * len(shape)), 5, len(shape), offset, storage, *shape, *strides)


def request_packet(command):
    # Independent builder for the original one-command HTORCH03 wire format.
    data = bytearray()
    words = []
    for value in command:
        if type(value) is bytes:
            data.extend(b'\0' * ((-len(data)) % 8))
            words.append(96 + len(data))
            data.extend(value)
        else:
            words.append(exact_int(value))
    need(len(words) <= 8, 'one complete 8-word command')
    words.extend([0] * (8 - len(words)))
    return b'HTORCH03' + struct.pack('<3Q', 1, 96 + len(data), 0) + struct.pack('<8Q', *words) + data


def frames(raw, magic):
    result = []
    cursor = 0
    while cursor < len(raw):
        need(len(raw) - cursor >= 16 and raw[cursor:cursor + 8] == magic, 'complete original outer frame header')
        size = struct.unpack_from('<Q', raw, cursor + 8)[0]
        cursor += 16
        need(size <= len(raw) - cursor, 'complete original frame body')
        result.append(raw[cursor:cursor + size])
        cursor += size
    need(cursor == len(raw), 'exact full stream EOF')
    return result


def response(raw):
    need(len(raw) >= 64, 'complete response header and record')
    magic, version, count, status = struct.unpack_from('<8s3Q', raw)
    same([magic.hex(), version, count, status], [b'HTORSP03'.hex(), 3, 1, 0], 'exact original successful one-command response')
    opcode, error, value, size = struct.unpack_from('<4Q', raw, 32)
    need(error == 0 and size == len(raw) - 64, 'entire successful response record and payload')
    return {'opcode': opcode, 'value': value, 'payload_hex': raw[64:].hex()}


def tensor(memory, token, decoder):
    public = memory.row(1, exact_int(token, 1))
    index = public[6]
    node = memory.node(index)
    need(node[24] == token and node[25] & 0xffffffff and node[30] == node[38] == 1, 'public descriptor identity, generation and ownership')
    rank, count, dtype = node[0], node[1], node[72]
    need(rank <= 64 and dtype == 5, 'whole actual Half descriptor')
    if rank <= 4:
        shape, strides = list(node[12:12 + rank]), list(node[16:16 + rank])
    else:
        need(node[12] == decoder.UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0), 'full private geometry union')
        hold_token, size = node[13:15]
        need(size == 64 + 16 * rank, 'exact private geometry extent')
        hold = memory.row(6, hold_token)
        need(hold[3:] == (1, 4, index, node[40], size), 'full private geometry hold')
        storage, raw = memory.storage(hold[2])
        need(storage[3] == size and storage[5] == storage[6] == 1 and storage[7] == 0, 'full private geometry ownership')
        words = struct.unpack('<' + 'Q' * (size // 8), raw)
        need(words[:8] == (decoder.GEOMETRY_MAGIC, 1, rank, index, node[40], count, size, 0), 'full geometry header')
        shape, strides = list(words[8:8 + rank]), list(words[8 + rank:])
    need(math.prod(shape) == count and node[29] % 2 == 0, 'all axes, count and physical alignment')
    storage, raw = memory.storage(node[27])
    version = memory.row(3, node[28])
    logical = bytearray()
    for coordinates in itertools.product(*(range(n) for n in shape)):
        offset = node[29] + 2 * sum(a * b for a, b in zip(coordinates, strides))
        need(0 <= offset <= len(raw) - 2, 'each physical Half address')
        logical += raw[offset:offset + 2]
    return dict(hex=logical.hex(), version=version[2], descriptor_words=list(node), tensor_row_words=list(public),
                storage_row_words=list(storage), version_row_words=list(version), shape=shape, strides=strides,
                token=token, node=index, full_storage_hex=raw.hex(), physical_offset=node[29] // 2)


def cleanup(memory, decoder):
    counts, live = {}, {}
    for kind in range(1, 9):
        tokens = set()
        for slot in range(1, memory.slots + 1):
            at = decoder.BASE + 128 + ((kind - 1) * memory.slots + slot - 1) * 64
            if memory.q(at + 8) == 1:
                tokens.add(memory.q(at) << 32 | kind << 24 | slot)
        live[kind] = tokens
        counts[str(kind)] = len(tokens)
    holds, storages, pages = set(), set(), []
    for page in range(256):
        address, hold = memory.q(4096 + 8 * page), memory.q(6144 + 8 * page)
        if address == 0:
            need(hold == 0, 'absent descriptor page owns no hold')
            continue
        need(address & decoder.TAG and hold not in holds, 'unique tagged descriptor page')
        hold_row = memory.row(6, hold)
        need(hold_row[3:] == (1, 0, 0, 0, 0), 'only exact descriptor-page direct hold remains')
        storage, physical = memory.storage(hold_row[2])
        need(storage[2] == address & (decoder.TAG - 1) and storage[3:] == (256 * 672, 256 * 672, 1, 1, 0), 'full descriptor-page storage record')
        need(len(physical) == 256 * 672 and hold_row[2] not in storages, 'one complete physical descriptor page per owned Storage')
        holds.add(hold)
        storages.add(hold_row[2])
        pages.append(dict(page=page, hold=hold, hold_words=list(hold_row), storage=hold_row[2], storage_words=list(storage)))
    for kind in range(1, 9):
        need(live[kind] == (storages if kind == 2 else holds if kind == 6 else set()), 'whole table population after all release operations: ' + str(kind))
    return counts, pages


def reference_plan(reference, scope):
    same(reference['status'], 'PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY', 'actual reference success')
    same(reference['cases_count'], 348, 'complete reference population')
    need(len(reference['cases']) == 348, 'all reference rows')
    same(reference['reference']['git_version'], 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e', 'fixed actual PyTorch revision')
    same(reference['reference']['cpu_capability'], 'AVX2', 'fixed reference capability')
    selected = []
    for global_index, row in enumerate(reference['cases']):
        population, index = (228, global_index) if global_index < 228 else (120, global_index - 228)
        shape, strides = row['layout']['shape'], row['layout']['stride']
        simple = row['empty_layout']['shape'] == [0]
        if scope == 'debug24':
            if row['pattern'] != 'mixed':
                continue
            if population == 228:
                base = len(shape) == 6 or len(shape) == 1 and (strides == [1] and shape[0] in (32, 33) or strides == [2] and shape[0] in (31, 32, 33, 63, 64, 65) or strides == [3] and shape[0] in (33, 65))
                accepted = base and (simple or len(shape) == 6 or shape == [32] and strides == [2])
            else:
                accepted = simple or shape == [3, 2, 33]
            if not accepted:
                continue
        need(math.prod(shape) == row['size'] and math.prod(row['empty_layout']['shape']) == 0, 'finite actual nonempty/empty domains')
        same(row['first_backward_words'], row['seed_words'], 'complete first reference seed identity')
        need(type(row['first_version']) is int and row['second_version'] == row['first_version'] + 1, 'actual reference initial version preserved')
        same(row['incoming'][1]['words'], [0] * row['size'], 'complete reference empty-backward incoming zero')
        same(row['incoming'][1]['shape'], shape, 'complete incoming shape')
        same(row['incoming'][1]['stride'], canonical(shape), 'actual incoming rowmajor geometry')
        selected.append(dict(id='f16-reference%d-row%03d' % (population, index), population=population, index=index, row=row))
    same(dict(collections.Counter(x['population'] for x in selected)), {228: 13, 120: 11} if scope == 'debug24' else {228: 228, 120: 120}, 'exact fixed row population/order')
    return selected


def source_equality(inputs, fixture_root):
    actual_raw = inputs.read(fixture_root / 'empty_views.py', FIXTURE)
    raw_inputs = {}
    for relative, (size, sha) in INPUTS.items():
        raw_inputs[relative] = inputs.read(fixture_root / relative, dict(bytes=size, sha256=sha))
    original = raw_inputs['special4_original.py'].decode()
    actual = actual_raw.decode()
    def nested(source, name):
        function = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'native')
        found = [n for n in ast.walk(function) if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(found) == 1, 'one full original nested function')
        return ast.dump(found[0], include_attributes=False)
    for name in ('tensor', 'owner', 'call', 'create'):
        need(nested(original, name) == nested(actual, name), 'complete original Owner predicate unchanged: ' + name)
    start = 'memory,raw=owner("all-public-and-graph-owned-objects-released")'
    old = original[original.index('            ' + start):original.index('            result=dict(case=case,status="PASS_FINITE_INLINE_VIEW_CLONE_LIFECYCLE"')]
    new = actual[actual.index('   # BEGIN ORIGINAL COMPLETE CLEANUP') + len('   # BEGIN ORIGINAL COMPLETE CLEANUP\n'):actual.index('   # END ORIGINAL COMPLETE CLEANUP')]
    need(textwrap.dedent(old) == textwrap.dedent(new), 'complete original eight-table cleanup body unchanged')
    decoder = types.ModuleType('shared_frozen_owner_memory')
    exec(compile(raw_inputs['source/owner_memory.py'], str(fixture_root / 'source/owner_memory.py'), 'exec'), decoder.__dict__)
    raw = gzip_whole(raw_inputs['references/reference348.json.gz'], REFERENCE['bytes'])
    same(pin(raw), REFERENCE, 'whole actual reference report')
    return decoder, json.loads(raw), dict(shared_decoder=INPUTS['source/owner_memory.py'], original_nested_functions=['tensor', 'owner', 'call', 'create'], original_cleanup_text_equal=True, actual_fixture=FIXTURE, complete_actual_reference=REFERENCE)


class ReplayCase:
    def __init__(self, inputs, actual, index, planned, saved, decoder):
        self.inputs, self.actual, self.index, self.plan, self.saved, self.decoder = inputs, actual, index, planned, saved, decoder
        self.directory = actual / ('case-%04d' % index)
        self.events = inputs.json(self.directory / 'events.json')
        self.requests = frames(inputs.read(self.directory / 'transport/requests.frames.bin'), b'HTOWNR01')
        self.responses = frames(inputs.read(self.directory / 'transport/responses.frames.bin'), b'HTOWNS01')
        same(len(self.requests), 19, 'all actual 19 request frames')
        same(len(self.responses), 19, 'all actual 19 response frames')
        same(inputs.json(self.directory / 'result.json'), saved, 'entire per-case and aggregate result equality')
        self.position = self.frame = 0
        self.owner_records, self.frame_records = [], []
        self.cache = {}
        self.owner_inputs = {}
        self.last_owner = None

    def owner(self, label):
        need(self.position < len(self.events), 'complete ordered Owner event')
        event = self.events[self.position]
        self.position += 1
        need(set(event) == {'owner'}, 'Owner event is not replaced by command metadata')
        row = event['owner']
        need(set(row) == {'case', 'label', 'pointer', 'bytes', 'sha256'}, 'whole Owner record fields')
        same(row['case'], self.index, 'exact original case-index')
        same(row['label'], label, 'exact ordered Owner label')
        exact_int(row['pointer'])
        size = exact_int(row['bytes'])
        sha = row['sha256']
        need(type(sha) is str and len(sha) == 64 and set(sha) <= set('0123456789abcdef'), 'complete Owner SHA')
        path = self.actual / 'owners' / (sha + '.bin.gz')
        if sha not in self.cache:
            compressed = self.inputs.read(path)
            raw = gzip_whole(compressed, size)
            same(pin(raw), {'bytes': size, 'sha256': sha}, 'all original Owner bytes, gzip CRC and EOF')
            self.cache[sha] = raw
            self.owner_inputs[sha] = dict(raw=pin(raw), gzip=pin(compressed))
        raw = self.cache[sha]
        need(len(raw) == size, 'whole duplicate Owner size')
        if not raw:
            need(row['pointer'] == 0 and self.frame == 0 and label == 'leaf:before', 'only initial absent Owner')
            memory = None
        else:
            need(row['pointer'] > 0, 'real nonempty Owner address')
            memory = self.decoder.Memory(raw)
        # No operation occurs between adjacent observed state boundaries.
        if label.endswith(':before') or label == 'observe-value' or label == 'all-public-and-graph-owned-objects-released':
            if self.last_owner is not None:
                same(row['sha256'], self.last_owner['sha256'], 'complete Owner continuity between operations')
                same(row['pointer'], self.last_owner['pointer'], 'Owner address continuity between operations')
        self.last_owner = row
        self.owner_records.append(row)
        return memory

    def call(self, label, command):
        self.owner(label + ':before')
        self.owner(label + ':after')
        need(self.position < len(self.events), 'complete original command result event')
        event = self.events[self.position]
        self.position += 1
        need(set(event) == {'command_label', 'opcode', 'value', 'payload_hex'}, 'whole original command result fields')
        same(event['command_label'], label, 'exact original command sequence')
        body = request_packet(command)
        need(body == self.requests[self.frame], 'every original request byte agrees with independent reconstructed command: ' + label)
        answer = response(self.responses[self.frame])
        same(answer, {k: event[k] for k in ('opcode', 'value', 'payload_hex')}, 'every original response byte agrees with event')
        same(answer['opcode'], command[0], 'response opcode matches exact request')
        same(answer['payload_hex'], '', 'complete original no-payload reply')
        self.frame_records.append(dict(frame=self.frame + 1, label=label, request=pin(body), response=pin(self.responses[self.frame]), decoded_response=answer))
        self.frame += 1
        return answer['value']

    def observe(self, token):
        memory = self.owner('observe-value')
        need(memory is not None, 'complete real Owner at tensor observation')
        return tensor(memory, token, self.decoder)

    def create(self, label, shape, strides, offset, raw):
        g = geometry(shape, strides, offset, len(raw) // 2)
        result = self.call(label, (147, 1, 1, g, len(g), raw, len(raw), 0))
        exact_int(result, 1)
        return result

    def run(self):
        planned, expected = self.plan, self.plan['row']
        saved = self.saved
        same(saved['id'], planned['id'], 'all original finite case names and order')
        same(saved['population'], planned['population'], 'reference population identity')
        same(saved['original_reference_row'], planned['index'], 'exact actual reference row index')
        same(saved['reference'], expected, 'entire original actual reference row, without discarded fields')
        same(saved['status'], 'PASS_EMPTY_VIEW_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE', 'original successful case')
        shape, strides, offset = expected['layout']['shape'], expected['layout']['stride'], expected['layout']['offset']
        count = expected['size']
        capacity = offset + sum((n - 1) * s for n, s in zip(shape, strides)) + 1
        zero_leaf = bytes(2 * capacity)
        leaf = self.create('leaf', shape, strides, offset, zero_leaf)
        original_leaf = self.observe(leaf)
        same([original_leaf[k] for k in ('hex', 'shape', 'strides', 'physical_offset', 'full_storage_hex')], [bytes(2 * count).hex(), shape, strides, offset, zero_leaf.hex()], 'all original leaf and physical holes')
        self.call('enable-grad', (202, 1, 1, leaf))
        seed_raw = pack_words(expected['seed_words'])
        seed = self.create('first-seed', shape, canonical(shape), 0, seed_raw)
        seed_before = self.observe(seed)
        same([seed_before[k] for k in ('hex', 'full_storage_hex', 'shape', 'strides', 'physical_offset')], [seed_raw.hex(), seed_raw.hex(), shape, canonical(shape), 0], 'all original first seed physical/logical bytes')
        first_graph = self.call('first-identity-clone', (60020, 1, 1, leaf, 0, 0, 0, 0))
        graph_value = self.observe(first_graph)
        same(graph_value['hex'], original_leaf['hex'], 'first actual clone complete values')
        same(self.call('first-backward', (60025, 1, 2, first_graph, seed, 1, 0, 0)), 1, 'original retained first backward reply')
        first_token = self.call('first-leaf-gradient', (60020, 1, 3, leaf, 0, 0, 0, 0))
        first = self.observe(first_token)
        same(first, saved['first'], 'all first gradient Owner descriptor/object fields')
        self.check_gradient(first, expected, first=True)
        empty = expected['empty_layout']
        g = geometry(empty['shape'], empty['stride'], offset, capacity)
        view = self.call('empty-direct-view', (211, 1, 1, leaf, g, len(g), 0, 0))
        view_value = self.observe(view)
        same([view_value[k] for k in ('hex', 'shape', 'strides', 'physical_offset', 'full_storage_hex')], ['', empty['shape'], empty['stride'], offset, zero_leaf.hex()], 'whole empty view geometry and shared leaf storage')
        empty_seed = self.create('empty-seed', empty['shape'], empty['seed_stride'], 0, b'')
        empty_seed_before = self.observe(empty_seed)
        same([empty_seed_before[k] for k in ('hex', 'full_storage_hex', 'shape', 'strides', 'physical_offset')], ['', '', empty['shape'], empty['seed_stride'], 0], 'whole empty seed')
        empty_graph = self.call('empty-clone', (60020, 1, 1, view, 0, 0, 0, 0))
        same(self.observe(empty_graph)['hex'], '', 'actual empty clone')
        same(self.call('empty-backward', (60025, 1, 2, empty_graph, empty_seed, 1, 0, 0)), 1, 'original retained empty backward reply')
        second_token = self.call('second-leaf-gradient', (60020, 1, 3, leaf, 0, 0, 0, 0))
        second = self.observe(second_token)
        held = self.observe(first_token)
        same(second, saved['second'], 'all second gradient Owner descriptor/object fields')
        same(held, saved['held_alias_after'], 'all held gradient alias Owner descriptor/object fields')
        self.check_gradient(second, expected, first=False)
        values = ('hex', 'version', 'shape', 'strides', 'physical_offset', 'full_storage_hex')
        same([held[k] for k in values], [second[k] for k in values], 'all alias values, Version and physical bytes')
        same([held['descriptor_words'][k] for k in (27, 28)], [second['descriptor_words'][k] for k in (27, 28)], 'held and current gradient share actual Storage and Version handles')
        need(second['version'] == first['version'] + 1, 'exact one Version increment, original initial version retained')
        final_leaf = self.observe(leaf)
        leaf_keys = ('hex', 'shape', 'strides', 'physical_offset', 'full_storage_hex')
        same([final_leaf[k] for k in leaf_keys], [original_leaf[k] for k in leaf_keys], 'complete leaf and hole bytes unchanged')
        seed_after = self.observe(seed)
        empty_seed_after = self.observe(empty_seed)
        same([seed_after[k] for k in values], [seed_before[k] for k in values], 'complete first seed immutable')
        same([empty_seed_after[k] for k in values], [empty_seed_before[k] for k in values], 'complete empty seed immutable')
        for i, token in enumerate((second_token, first_token)):
            self.call('release-held-%d' % i, (147, 1, 5, token, 0, 0, 0, 0))
        for i, token in enumerate((empty_graph, first_graph)):
            self.call('release-clone-%d' % i, (60025, 1, 7, token, 0, 0, 0, 0))
        self.call('release-view', (211, 1, 4, view, 0, 0, 0, 0))
        self.call('release-leaf', (211, 1, 4, leaf, 0, 0, 0, 0))
        for i, token in enumerate((seed, empty_seed)):
            self.call('release-seed-%d' % i, (147, 1, 5, token, 0, 0, 0, 0))
        final = self.owner('all-public-and-graph-owned-objects-released')
        counts, pages = cleanup(final, self.decoder)
        same(counts, saved['final_live_object_counts'], 'full eight live table population')
        same(pages, saved['final_descriptor_arena_pages'], 'full surviving descriptor-page records')
        same(saved['all_public_and_autograd_objects_released'], True, 'original complete lifecycle assertion')
        same(saved['actual_native_executed'], True, 'original numerical execution indicator')
        same(saved['frames'], self.frame, 'all saved actual frame counts')
        need(self.position == len(self.events) == 70 and len(self.owner_records) == 51 and self.frame == 19, 'all events/Owners/frames consumed exactly once')
        transport = self.inputs.json(self.directory / 'transport/transport.json')
        exact_int(transport['pid'], 1)
        same(transport['executable_sha256'], NATIVE['sha256'], 'original actual process image')
        same(transport['frames'], 19, 'original complete transport population')
        same(transport['exit_code'], 0, 'original exit status')
        same(transport['responses_before_stdin_eof'], True, 'all responses observed before stdin EOF')
        wanted = [{'frame': i + 1, 'pid': transport['pid'], 'response_bytes': len(raw), 'stdin_open': True} for i, raw in enumerate(self.responses)]
        same(transport['rows'], wanted, 'entire original ordered transport ledger')
        need(set(p.name for p in self.directory.iterdir()) == {'events.json', 'result.json', 'transport'}, 'whole successful case file population')
        need(set(p.name for p in (self.directory / 'transport').iterdir()) == {'requests.frames.bin', 'responses.frames.bin', 'transport.json'}, 'whole original wire file population')
        return dict(id=planned['id'], reference_row=planned['index'], reference_population=planned['population'], complete_reference_row=pin(encoded(expected)),
                    first=first, second=second, held_alias_after=held, original_leaf=original_leaf, final_leaf=final_leaf,
                    first_seed_before=seed_before, first_seed_after=seed_after, empty_seed_before=empty_seed_before, empty_seed_after=empty_seed_after,
                    frames=self.frame_records, owner_observations=self.owner_records, owner_inputs=self.owner_inputs,
                    cleanup_counts=counts, descriptor_arena_pages=pages, original_pid=transport['pid'], logical_gradient_words=2 * count,
                    physical_gradient_words=2 * count, all_complete_fields_equal=True)

    @staticmethod
    def check_gradient(value, expected, first):
        prefix = 'first' if first else 'second'
        same(value['hex'], pack_words(expected[prefix + '_backward_words']).hex(), 'every exact reference logical gradient word')
        same(value['full_storage_hex'], pack_words(expected[prefix + '_grad_physical_words']).hex(), 'every exact reference physical gradient word')
        same(value['version'], expected[prefix + '_version'], 'actual original reference Version')
        same(value['shape'], expected['layout']['shape'], 'all gradient axes')
        same(value['strides'], expected['first_grad_geometry']['stride'] if first else expected['second_grad_strides'], 'all actual gradient strides')
        same(value['physical_offset'], 0, 'actual gradient physical offset')
        need(len(bytes.fromhex(value['full_storage_hex'])) == expected['first_grad_geometry']['storage_bytes'] == 2 * expected['size'], 'entire gradient physical extent')


def run_scope(inputs, native, scope, reference, decoder):
    root = native / scope
    actual = root / 'actual'
    size, sha = REPORTS[scope]
    report = inputs.json(actual / 'report.json', dict(bytes=size, sha256=sha))
    bound = inputs.json(root / 'report.json')
    request = inputs.json(root / 'request.json')
    terminal = inputs.json(root / 'terminal.json')
    same(bound['original_request'], request, 'entire original request')
    same(bound['terminal'], terminal, 'entire original terminal receipt')
    same(terminal['argv'], request['argv'], 'original exact argv')
    same(terminal['exit_code'], 0, 'original successful process')
    same(terminal['timed_out'], False, 'original deadline held')
    same(terminal['stdout_EOF'], True, 'original stdout EOF')
    same(terminal['stderr_EOF'], True, 'original stderr EOF')
    for name in ('stdout', 'stderr'):
        same(pin(inputs.read(root / name)), terminal[name], 'complete original terminal stream ' + name)
    same(terminal['stderr']['bytes'], 0, 'original empty error stream')
    before = inputs.read(root / 'binding-before.json', BINDING)
    after = inputs.read(root / 'binding-after.json', BINDING)
    need(before == after, 'entire original complete cold binding before/after equality')
    same(bound['binding_before'], BINDING, 'original before binding pin')
    same(bound['binding_after'], BINDING, 'original after binding pin')
    same(bound['whole_binding_equal'], True, 'original complete binding equality')
    same(bound['native'], NATIVE, 'original bound exact native image')
    same(bound['report'], dict(bytes=size, sha256=sha), 'whole native report pin')
    same(bound['status'], 'PASS_BOUND_' + scope.upper() + '_NATIVE_REFERENCE_GATE', 'original bound population status')
    same(report['status'], 'PASS_' + scope.upper() + '_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE', 'original actual status')
    same(report['native'], NATIVE, 'same actual native image')
    same(report['source'], FIXTURE, 'entire executed Half fixture identity')
    same(report['failures'], [], 'no hidden original failed cases')
    same(report['Torch_executed'], False, 'original native gate did not execute reference')
    plan = reference_plan(reference, scope)
    count = len(plan)
    same(report['cases'], count, 'original complete case denominator')
    same(report['planned_cases'], count, 'original planned case denominator')
    same(report['planned_backward_calls'], 2 * count, 'original backward denominator')
    same(bound['cases'], count, 'bound case denominator')
    need(len(report['results']) == count, 'entire original result population')
    fixture_root = native / 'source/fixture'
    need(set(report['inputs']) == set(INPUTS), 'entire original fixed-input population')
    for name, (length, sha256) in INPUTS.items():
        row = report['inputs'][name]
        current = inputs.records[str((fixture_root / name).relative_to(inputs.root))]
        same({k: row[k] for k in ('bytes', 'sha256', 'mode')}, {k: current[k] for k in ('bytes', 'sha256', 'mode')}, 'whole restored original fixed input bytes/mode')
        same({'bytes': length, 'sha256': sha256}, {k: row[k] for k in ('bytes', 'sha256')}, 'original declared complete source pin')
        need(row['physical']['st_size'] == length and stat.S_IMODE(row['physical']['st_mode']) == row['mode'] and row['physical']['st_nlink'] == 1, 'original recorded single-link input identity')
    case_dirs = {p.name for p in actual.glob('case-*')}
    same(sorted(case_dirs), ['case-%04d' % i for i in range(count)], 'bidirectional original case-directory population')
    proofs, snapshots, owners = [], [], {}
    for index, (planned, result) in enumerate(zip(plan, report['results'])):
        runner = ReplayCase(inputs, actual, index, planned, result, decoder)
        proof = runner.run()
        proofs.append(proof)
        snapshots.extend(runner.owner_records)
        for key, value in runner.owner_inputs.items():
            if key in owners:
                same(owners[key], value, 'whole duplicate original Owner identity')
            else:
                owners[key] = value
        del runner
    same(snapshots, inputs.json(actual / 'owner-snapshots.json'), 'every original Owner observation in complete exact order')
    need({p.name for p in (actual / 'owners').iterdir()} == {sha + '.bin.gz' for sha in owners}, 'bidirectional entire Owner payload file population')
    same(report['owner_snapshots'], len(snapshots), 'complete actual Owner count')
    same(report['owner_logical_bytes'], sum(r['bytes'] for r in snapshots), 'all original observed Owner bytes')
    same(report['complete_owner_files'], len(owners), 'all original unique Owner files')
    same(report['frames'], 19 * count, 'entire original frame denominator')
    same(report['reference_populations'], {'228': 13, '120': 11} if scope == 'debug24' else {'228': 228, '120': 120}, 'original reference subpopulations')
    same(report['complete348_reference_population_passed'], scope == 'full348', 'original population qualification scope')
    same(bound['complete348_qualified'], scope == 'full348', 'original bound qualification scope')
    for key in ('whole_original_owner_predicates_preserved', 'all_unique_owner_payloads_completely_reread', 'actual_native_executed'):
        same(report[key], True, 'original complete gate field ' + key)
    for key in ('original_special4_replaced', 'original876_or_joint35_qualification_granted', 'complete_fixed_reference_environment_verified_here', 'full_pytorch_rewrite_complete'):
        same(report[key], False, 'original scope boundary ' + key)
    progress = inputs.json(actual / 'progress.json')
    same(progress, {'cases_completed': count, 'failures': [], 'frames': 19 * count}, 'whole original final progress')
    version_histogram = collections.Counter('%d->%d' % (r['first']['version'], r['second']['version']) for r in proofs)
    return dict(status='PASS_COMPLETE_SAVED_PROTOCOL_OWNER_AND_REFERENCE_REPLAY', population=scope, cases=count,
                original_backwards=2 * count, wire_frames=19 * count, owner_observations=len(snapshots), owner_observed_bytes=sum(r['bytes'] for r in snapshots),
                unique_owner_files=len(owners), unique_owner_payload_bytes=sum(r['raw']['bytes'] for r in owners.values()),
                logical_gradient_words=sum(r['logical_gradient_words'] for r in proofs), physical_gradient_words=sum(r['physical_gradient_words'] for r in proofs),
                original_version_transitions=dict(version_histogram), complete_native_report=dict(bytes=size, sha256=sha), original_binding=BINDING,
                cases_replayed=proofs)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--archive-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated pure readback with assertions')
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    def audit(event, values):
        need(event not in ('subprocess.Popen', 'os.fork', 'os.forkpty', 'os.exec', 'os.posix_spawn', 'os.system'), 'no child or native execution in independent replay')
        if event == 'import':
            need(str(values[0]).split('.')[0] not in ('torch', 'numpy'), 'no numerical reference import')
    sys.addaudithook(audit)
    inputs = Inputs(args.archive_root)
    decoder, reference, source_proof = source_equality(inputs, args.archive_root / 'native/source/fixture')
    results = []
    for scope in ('debug24', 'full348'):
        result = run_scope(inputs, args.archive_root / 'native', scope, reference, decoder)
        results.append(result)
        print(json.dumps({k: result[k] for k in ('population', 'status', 'cases', 'wire_frames', 'owner_observations', 'unique_owner_files')}), flush=True)
    inputs.recheck()
    report = dict(schema='heptatorch.f16-empty348.independent-saved-physical-replay.v1',
                  status='PASS_COMPLETE_DEBUG24_AND_FULL348_INDEPENDENT_SAVED_PHYSICAL_REPLAY',
                  archive_root=str(args.archive_root), native_identity=NATIVE, source_proof=source_proof, populations=results,
                  complete_checked_inputs=inputs.records, complete_input_reads=inputs.reads,
                  all_input_bytes_modes_physical_identities_unchanged=True,
                  native_or_Torch_reexecuted=False, independent_numerical_oracle=False,
                  shared_original_owner_byte_decoder=True, saved_actual_reference_is_numerical_expectation=True,
                  replays_existing_execution_only=True, elapsed_seconds=time.monotonic() - started)
    raw = json.dumps(report, sort_keys=True, indent=2, allow_nan=False).encode() + b'\n'
    (args.output / 'report.json').write_bytes(raw)
    print(json.dumps({'status': report['status'], 'report': pin(raw), 'checked_files': len(inputs.records), 'elapsed_seconds': report['elapsed_seconds']}), flush=True)


if __name__ == '__main__':
    main()
