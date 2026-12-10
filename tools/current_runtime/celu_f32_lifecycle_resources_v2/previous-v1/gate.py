#!/usr/bin/env python3
"""CELU supplemental lifecycle/resource gates: unchanged exact word/Owner helpers."""
import struct

SELECTOR = 65558
GRAPH = 79
MASK = (1 << 64) - 1


def command(handle, spec):
    alpha_word = spec['alpha_word']
    if type(alpha_word) is not int or not 0 <= alpha_word <= MASK:
        raise AssertionError('alpha is one exact unmodified raw u64 F64 word')
    return (3, SELECTOR, handle, alpha_word)


def counter():
    return dict(words=0, finite=0, NaN_bits=0, infinity_bits=0, zero_bits=0)


def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, 'complete F32 word count', len(raw), len(expected)))
    for offset in range(0, len(raw), 4):
        actual = struct.unpack_from('<I', raw, offset)[0]
        wanted = struct.unpack_from('<I', expected, offset)[0]
        if actual != wanted:
            raise AssertionError((label, offset // 4, 'exact raw F32 word', hex(actual), hex(wanted)))
        counters['words'] += 1
        magnitude = actual & 0x7fffffff
        if magnitude > 0x7f800000:
            counters['NaN_bits'] += 1
        elif magnitude == 0x7f800000:
            counters['infinity_bits'] += 1
        elif magnitude == 0:
            counters['zero_bits'] += 1
        else:
            counters['finite'] += 1


def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
                          'complete live Owner/Storage/Version/descriptor audit: ' + label)


def check_result(state, native, handle, expected, label, counters, fresh_from=()):
    ctx, project = state["ctx"], state["project"]
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    project.need(meta["rank"] == rank and meta["numel"] == expected["numel"]
        and meta["shape"][:rank] == expected["shape"] and meta["strides"][:rank] == expected["strides"]
        and all(meta[key] == expected[key] for key in
                ("storage_offset","storage_bytes","version","requires_grad")),
        "complete dtype/shape/stride/offset/storage/version/gradient metadata: " + label)
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    project.need(node[72] == 0, "actual F32 result descriptor")
    logical = native.run([(98,handle,0,expected["numel"])])[0]
    project.need(logical["value"] == expected["numel"], "complete actual result length")
    compare(physical,bytes.fromhex(expected["physical_hex"]),label+"-physical",counters)
    compare(logical["payload"],bytes.fromhex(expected["logical_hex"]),label+"-logical",counters)
    for old in fresh_from:
        project.need(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"],
                     "fresh independent native Storage and Version")
    return dict(metadata=meta,physical_hex=physical.hex(),logical_hex=logical["payload"].hex(),
                graph_operation=node[5], graph_parents=list(node[6:8]))

