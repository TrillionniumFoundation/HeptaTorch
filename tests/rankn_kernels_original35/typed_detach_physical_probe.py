#!/usr/bin/env python3
"""Probe source-derived complete Owner proofs; this is not Torch qualification."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def factory(wire, dtype, raw):
    config = struct.pack('<8Q', 1, 0, 2, 0, 0, 0, 160, len(raw))
    return b'HTORCH03' + struct.pack('<3Q', 1, 160 + len(raw), 0) + struct.pack('<8Q', 97, dtype, 96, 0, 0, 0, 0, 0) + config + raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    helper = load(REPO / 'tools/current_runtime/rankn_kernels_original35_v1/typed_detach_successors.py', 'detach_physical_helper')
    cases = load(HERE / 'typed_detach_cases.py', 'detach_physical_cases').cases()
    helper.need(sha(args.binary.read_bytes()) == helper.IMAGE and sha(args.source.read_bytes()) == helper.SOURCE, 'exact actual1466 image and source')
    wire_path = REPO / 'tests/differentiable_view_native_review/protocol.py'
    helper.need(sha(wire_path.read_bytes()) == '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9', 'frozen actual transport')
    wire = load(wire_path, 'detach_physical_wire')
    args.output.mkdir(exist_ok=False)
    blobs = args.output / 'complete-owner'
    blobs.mkdir()
    session = wire.Session(args.binary, directory=args.output / 'transport')
    frames, proofs = [], []

    def owner():
        value = session.owner()
        digest = sha(value['bytes'])
        path = blobs / (digest + '.bin.gz')
        if not path.exists():
            path.write_bytes(gzip.compress(value['bytes'], mtime=0))
        return value

    def frame(body, label, expected=0):
        before = owner()
        response = session.exchange(body)
        status, rows = wire.parse(response)
        after = owner()
        frames.append(dict(frame=session.frames, label=label, status=status, expected_status=expected,
                           request_sha256=sha(body), response_sha256=sha(response),
                           before={k: v for k, v in before.items() if k != 'bytes'}, before_sha256=sha(before['bytes']),
                           after={k: v for k, v in after.items() if k != 'bytes'}, after_sha256=sha(after['bytes'])))
        helper.need(status == expected, 'exact actual native status')
        if expected:
            helper.need(not rows and before == after, 'complete refusal rollback')
        return rows, before['bytes'], after['bytes']

    try:
        owner()
        helper.need(sha(Path('/proc/%d/exe' % session.pid).read_bytes()) == helper.IMAGE, 'actual child image')
        seed = frame(factory(wire, 0, struct.pack('<2I', 0x3f800000, 0x80000000)), 'seed-existing-page')[0][0]['value']
        for case in cases:
            label, width = case['label'], case['width']
            rows, baseline, root_live = frame(factory(wire, case['dtype'], bytes.fromhex(case['physical_hex'])), label + '/create')
            root = rows[0]['value']
            rows, before, alias_live = frame(wire.packet([(19, root)]), label + '/detach')
            alias = rows[0]['value']
            creation = helper.verify_creation(before, alias_live, root, alias, case)
            words = {4: (0x3fe8000000000000, 0xbfe0000000000000), 5: (0x3a00, 0xb800), 6: (0x3f40, 0xbf00)}[case['dtype']]
            fills = []
            for index, (token, word) in enumerate(zip((alias, root), words)):
                rows, before, after = frame(wire.packet([(100, token, word, 0)]), label + '/fill-' + str(index))
                helper.need(rows[0]['value'] == 1, 'actual fill acknowledgement')
                fills.append(helper.verify_fill(before, after, token, (word.to_bytes(width, 'little') * 2).hex()))
            rows, before, after = frame(wire.packet([(41, root)]), label + '/root-release')
            helper.need(rows[0]['value'] == 1, 'actual public release acknowledgement')
            release = helper.verify_shared_release(before, after, root)
            frame(wire.packet([(19, root)]), label + '/stale-root', 1)
            rows, _, final = frame(wire.packet([(41, alias)]), label + '/last-release')
            reclaimed = helper.verify_companion_final(baseline, final, root_live, alias_live, root, alias,
                                                       (words[1].to_bytes(width, 'little') * 2).hex())
            proofs.append(dict(label=label, creation=creation, fills=fills, root_release=release, final=reclaimed))
        frame(wire.packet([(41, seed)]), 'release-seed')
        session.finish()
        report = dict(status='PASS_TYPED_DETACH_PHYSICAL_PROOF_PROBE', cases=len(proofs), proofs=proofs,
                      torch_executed=False, torch_qualification_claimed=False, frames=frames, pid=session.pid,
                      source_sha256=helper.SOURCE, image_sha256=helper.IMAGE, exit_code=session.exit_code)
    except BaseException as error:
        report = dict(status='FAIL', error=repr(error), traceback=traceback.format_exc(), frames=frames, proofs=proofs,
                      torch_executed=False, torch_qualification_claimed=False)
        try:
            session.finish()
            report['failed_run_exit_code'] = session.exit_code
        except BaseException as finish_error:
            report['failed_run_finish_error'] = repr(finish_error)
        raise
    finally:
        (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
