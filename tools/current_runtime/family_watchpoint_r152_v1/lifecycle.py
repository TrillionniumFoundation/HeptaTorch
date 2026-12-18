#!/usr/bin/env python3
"""Exercise the real a38 entry/retry observer with the original wire transport.

This is a mechanical observation control. It grants no original35 or numeric
compatibility qualification. All original protocol and OwnerSession bytes stay
unchanged; no method is replaced by this control.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'
PROTOCOL = '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
TRANSPORT = 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
CLIENT = 'a4f572f0046cf1634e302eb0289428dc75be0c7b70a854299a8c409edd099ec0'


def need(value, message):
    if not value:
        raise ValueError('actual family trace control: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, 'whole saved original bytes')
    return dict(path=str(path), **pin(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'fixed isolated assertion-enabled Python')
    config_raw = args.config.read_bytes()
    config = json.loads(config_raw)
    bound = {}
    def bind(path):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        identity = pin(raw)
        need(str(path) in config['fixed_inputs'] and identity == {key: config['fixed_inputs'][str(path)][key]
             for key in ('bytes', 'sha256')}, 'whole preconfigured executable input')
        need(bound.setdefault(str(path), identity) == identity, 'whole repeated executable binding')
        return raw
    def module(path, name):
        raw = bind(path)
        result = types.ModuleType(name)
        result.__file__ = str(path)
        sys.modules[name] = result
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
        return result
    bind(Path(__file__).resolve())
    need(pin(bind(HERE / 'original/protocol.py'))['sha256'] == PROTOCOL
         and pin(bind(HERE / 'original/owner_client.py'))['sha256'] == TRANSPORT
         and pin(bind(HERE / 'client.py'))['sha256'] == CLIENT, 'whole original transport and proved client')
    wire = module(HERE / 'original/protocol.py', 'family_control_original_wire')
    client_module = module(HERE / 'client.py', 'family_control_original_observer_client')
    binary = Path(config['build']) / 'heptatorch'
    need(pin(bind(binary))['sha256'] == IMAGE, 'whole actual native image')
    output = Path(config['lifecycle_output'])
    output.mkdir(parents=True, exist_ok=False)
    observer = client_module.discover(pin(bind(HERE / 'server.py')))
    session = wire.Session(binary, directory=output / 'transport')
    rows = []
    before = session.owner()
    need(before['length'] == 0 and before['pointer'] == 0 and before['bytes'] == b'', 'original fresh empty Owner')
    who = client_module.process_identity(session.pid)
    observer.register(pid=session.pid, start_ticks=who['start_ticks'], binary_sha256=IMAGE,
                      source_sha256=SOURCE, case='actual-a38-mechanical-lifecycle', session_index=0)
    def exchange(body, expected_status=0):
        before = session.owner()
        family = 0 if not before['bytes'] else struct.unpack_from('<Q', before['bytes'], 4088)[0]
        index = session.frames + 1
        observer.begin(pid=session.pid, frame_index=index, request_hex=body.hex(),
                       pre_family=family, pre_owner_sha256=pin(before['bytes'])['sha256'])
        response = session.exchange(body)
        after = session.owner()
        post = 0 if not after['bytes'] else struct.unpack_from('<Q', after['bytes'], 4088)[0]
        ack = observer.end(pid=session.pid, frame_index=index, response_hex=response.hex(),
                          post_family=post, post_owner_sha256=pin(after['bytes'])['sha256'])
        readback = observer.read_report(ack)
        need({key: readback[key] for key in ('bytes', 'sha256')} == ack['report_pin'], 'whole acknowledged session report')
        status, records = wire.parse(response)
        need(status == expected_status and family == post == 0, 'original status and full family')
        stem = output / 'frames' / ('%06d' % index)
        rows.append(dict(index=index, pid=session.pid, request=save(stem.with_suffix('.request.bin'), body),
            response=save(stem.with_suffix('.response.bin'), response),
            before=save(stem.with_suffix('.before.bin'), before['bytes']),
            after=save(stem.with_suffix('.after.bin'), after['bytes']),
            before_pointer=before['pointer'], after_pointer=after['pointer'], pre_family=family, post_family=post,
            session_report=ack['report_pin'], response_status=status))
        if expected_status:
            need(before == after, 'malformed frame preserves every original Owner byte')
        return records
    malformed = b'HTORCH03' + struct.pack('<3Q', 0, 32, 1)
    exchange(malformed, 100)
    small = exchange(wire.packet([wire.full((2,), 2.0), (39, wire.reference(1), 0, 2)]))
    need(len(small) == 2 and small[1]['payload'] == struct.pack('<2f', 2.0, 2.0), 'actual small original numeric bytes')
    large = exchange(wire.packet([wire.full((40000,), 3.0)]))
    need(len(large) == 1, 'one original capacity-growth result')
    final = exchange(wire.packet([(39, large[0]['value'], 0, 40000)]))
    need(len(final) == 1 and final[0]['payload'] == struct.pack('<f', 3.0) * 40000, 'whole grown native tensor payload')
    ack = observer.unregister(pid=session.pid)
    observed = observer.read_report(ack, return_bytes=True)
    need(pin(observed['raw']) == ack['report_pin'], 'whole final detached session report')
    trace = json.loads(observed['raw'])
    need(trace['status'] == 'PASS_OBSERVED_ORIGINAL_FRAME_FAMILY_WRITES'
         and trace['detached_before_original_finish'] is True and len(trace['frames']) == 4
         and trace['frames'][0]['trial_indexes'] == []
         and len(trace['frames'][2]['trial_indexes']) >= 2, 'actual no-entry refusal and capacity-growth retry coverage')
    session.finish()
    need(session.exit_code == 0 and session.frames == 4, 'unchanged original finish and exact frame count')
    observer.close()
    for path in bound:
        bind(Path(path))
    need(args.config.read_bytes() == config_raw, 'whole original config unchanged')
    report = dict(schema='heptatorch.actual-a38-family-lifecycle-control.r152.v1',
        status='PASS_ACTUAL_A38_FAMILY_ENTRY_RETRY_LIFECYCLE', source_sha256=SOURCE, native_sha256=IMAGE,
        frames=rows, observed_session=dict(path=ack['report_path'], **ack['report_pin']),
        actual_trial_count=len(trace['trials']), original_parent_exit_code=session.exit_code,
        original_transport_and_methods_modified=False, all_bound_inputs_unchanged=True,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    raw = (json.dumps(report, indent=2, sort_keys=True) + '\n').encode()
    save(output / 'report.json', raw)
    print(json.dumps(dict(status=report['status'], report=pin(raw), frames=len(rows),
                         actual_trial_count=report['actual_trial_count'], original35_qualified=False)), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
