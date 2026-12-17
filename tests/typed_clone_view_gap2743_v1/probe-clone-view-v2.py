#!/usr/bin/env python3
"""Observe normal typed clone-to-view admission on an exact native image.

This is a new finite diagnostic. It does not reuse an earlier numerical PASS or
alter the runtime Owner. Every original request, response and observed Owner is
retained. The original protocol and own-child client are byte-pinned inputs.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
PROTOCOL = '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
CLIENT = 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
PARENT_NATIVE = '55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706'


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


def execute(binary, output, wire, dtype, rank, depth):
    directory = output / ('dtype%d-rank%d-clones%d' % (dtype, rank, depth))
    directory.mkdir()
    owner_root = directory / 'owners'
    owner_root.mkdir()
    owners, frames = [], []
    session = wire.Session(binary, directory=directory / 'transport')
    live, result, error = [], None, None

    def owner(label):
        observed = session.owner()
        identity = pin(observed['bytes'])
        destination = owner_root / (identity['sha256'] + '.bin.gz')
        if not destination.exists():
            destination.write_bytes(gzip.compress(observed['bytes'], mtime=0))
        need(gzip.decompress(destination.read_bytes()) == observed['bytes'],
             'entire observed Owner saved without truncation')
        owners.append(dict(label=label, pointer=observed['pointer'],
                           length=observed['length'], live=observed['live'],
                           pid=session.pid, frame=len(frames), **identity))
        return observed

    def call(commands, label):
        request = wire.packet(commands)
        response = session.exchange(request)
        status, replies = wire.parse(response)
        frames.append(dict(label=label, status=status, request=pin(request),
                           response=pin(response), replies=[dict(opcode=r['opcode'],
                           value=r['value'], payload_hex=r['payload'].hex()) for r in replies]))
        if status == 0:
            need(len(replies) == len(commands) and
                 [r['opcode'] for r in replies] == [c[0] for c in commands],
                 'all ordered ordinary protocol replies')
        else:
            need(not replies, 'failed transaction has no partial public result')
        return status, replies

    def success(commands, label):
        status, replies = call(commands, label)
        need(status == 0, (label, status))
        return replies

    try:
        success([], 'initialize')
        owner('initialized')
        shape = [1] * (rank - 2) + [2, 3]
        strides = [6] * (rank - 2) + [3, 1]
        bits = ([0, 0x8000, 0x3c00, 0xbc00, 0x3800, 0xb800, 0x4000, 0xc000]
                if dtype == 5 else
                [0, 0x8000, 0x3f80, 0xbf80, 0x3f00, 0xbf00, 0x4000, 0xc000])
        geometry = struct.pack('<' + 'Q' * (4 + rank * 2), dtype, rank, 1, 8,
                               *shape, *strides)
        physical = struct.pack('<8H', *bits)
        leaf = success([(147, 1, 1, wire.Payload(geometry), len(geometry),
                         wire.Payload(physical), len(physical), 0)], 'create-leaf')[0]['value']
        live.append(leaf)
        success([(202, 1, 1, leaf, 0, 0, 0, 0)], 'enable-leaf-grad')
        current = leaf
        for index in range(depth):
            current = success([(60020, 1, 1, current, 0, 0, 0, 0)],
                              'clone-%d' % index)[0]['value']
            need(current not in live, 'clone has a fresh public Tensor handle')
            live.append(current)
        query, values = success([(60020, 1, 5, current), (60020, 1, 6, current)],
                                'inspect-actual-view-base')
        words = struct.unpack('<' + 'Q' * (len(query['payload']) // 8), query['payload'])
        need(len(words) == 14 + 2 * rank and words[1] == dtype and words[2] == rank
             and list(words[14:14 + rank]) == shape and values['payload'] == physical[2:14],
             'whole actual base geometry and logical Half/BFloat16 bits')
        base_offset, storage_elements = words[4], words[5]
        need((base_offset, storage_elements) == ((0, 6) if depth else (1, 8)),
             'view geometry uses the actual new clone storage rather than original leaf storage')
        view_shape = [1] * (rank - 2) + [2, 2]
        view_geometry = struct.pack('<' + 'Q' * (4 + rank * 2), dtype, rank,
                                    base_offset, storage_elements, *view_shape, *strides)
        before = owner('before-view')
        status, replies = call([(211, 1, 1, current, wire.Payload(view_geometry),
                                 len(view_geometry), 0, 0)], 'ordinary-as-strided-view')
        after = owner('after-view')
        if status:
            need(before == after, 'all original Owner bytes, extent and pointer roll back')
        else:
            view = replies[0]['value']
            need(view not in live, 'fresh ordinary differentiable view handle')
            live.append(view)
        if depth == 0:
            need(status == 0, 'unchanged direct-leaf view control is admitted')
        result = dict(dtype=dtype, rank=rank, clone_depth=depth,
                      status=status, before=pin(before['bytes']), after=pin(after['bytes']),
                      full_owner_rollback=(before == after) if status else None,
                      original_base_offset=base_offset, original_base_storage_elements=storage_elements,
                      raw_request_result_observed=True, numerical_backward_executed=False)
        for handle in reversed(live):
            command = ((60020, 1, 7, handle) if handle in live[1:1 + depth]
                       else (211, 1, 4, handle))
            success([command], 'release-%d' % handle)
        live.clear()
        owner('released')
    except BaseException as caught:
        error = dict(type=type(caught).__name__, message=str(caught),
                     traceback=traceback.format_exc())
        raise
    finally:
        try:
            session.finish()
        finally:
            save(directory / 'frames.json', frames)
            save(directory / 'owners.json', owners)
            save(directory / 'result.json', dict(result=result, error=error,
                 actual_pid=session.pid, actual_exit_code=session.exit_code))
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated Python with assertions')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    need(pin(binary.read_bytes()) == dict(bytes=10473472, sha256=PARENT_NATIVE),
         'exact original2743 native image')
    need(pin((HERE / 'protocol.py').read_bytes())['sha256'] == PROTOCOL and
         pin((HERE / 'owner_client.py').read_bytes())['sha256'] == CLIENT,
         'whole unchanged original protocol and own-child client')
    spec = importlib.util.spec_from_file_location('clone_view_gap_original_wire', HERE / 'protocol.py')
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for dtype in (5, 6):
        for rank in (5, 64):
            for depth in (0, 1, 2):
                row = execute(binary, args.output, wire, dtype, rank, depth)
                rows.append(row)
                print(json.dumps(row, sort_keys=True), flush=True)
    refused = [r for r in rows if r['clone_depth'] and r['status']]
    report = dict(status='OBSERVED_TYPED_CLONE_VIEW_GAP' if len(refused) == 8
                  else 'OBSERVED_TYPED_CLONE_VIEW_ADMISSION_DIFFERENCE',
                  actual_pid=os.getpid(), actual_argv=sys.orig_argv, cases=rows,
                  controls=4, clone_view_cases=8, actual_refusals=len(refused),
                  original_source='f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6',
                  native=pin(binary.read_bytes()), new_native_child_processes=12,
                  Torch_executed=False, runtime_modified=False,
                  original_numerical_qualifications_transferred=False,
                  full_PyTorch_qualified=False)
    save(args.output / 'report.json', report)
    print(json.dumps({k:report[k] for k in ('status','controls','clone_view_cases','actual_refusals')},
                     sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
