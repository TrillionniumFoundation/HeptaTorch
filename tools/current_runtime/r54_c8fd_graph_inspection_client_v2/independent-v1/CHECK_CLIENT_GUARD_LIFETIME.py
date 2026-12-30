"""Independent tests of the complete production classes and original wire parser.

The subprocess transport is replaced only at _write/_read. No native process
or HIA program is executed. Backend liveness changes are explicit synthetic
signals used to test retained synchronization and Python finalizers.
"""
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import threading
import weakref

BASE = Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1')
OUT = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


class Gate:
    def __init__(self):
        self.lock = threading.RLock()
        self.depth = 0

    def __enter__(self):
        self.lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, *args):
        self.depth -= 1
        self.lock.release()


class Node:
    def __init__(self, identity, lease, release=None):
        self._identity = identity
        self._lease = lease
        self.release = release

    def __del__(self):
        if self.release:
            self.release()


def main():
    candidate = (BASE / 'matching_candidate/heptatorch/_tensor.py').read_bytes()
    assert pin(candidate) == dict(bytes=197457, sha256='1879d3bb348b6b48d0913a889368a8f8b785ca8a568bb0a0f29aa96d558109d0')
    original = (BASE / 'matching_tensor.py').read_bytes()
    assert pin(original) == dict(bytes=196346, sha256='48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8')
    manifest = json.loads((BASE / 'MATCHING_CLIENT_CANDIDATE.json').read_bytes())
    modules = manifest['candidate_files']
    for row in modules:
        raw = (BASE / 'matching_candidate' / row['path']).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        compile(raw, row['path'], 'exec')
    guard = (BASE / 'ORIGINAL_NO_EFFECTS.py').read_bytes()
    assert pin(guard) == dict(bytes=2346, sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9')
    ns = {}
    exec(compile(guard, 'ORIGINAL_NO_EFFECTS.py', 'exec'), ns)
    effects = ns['NoEffects']()
    assert 'heptatorch' not in sys.modules
    sys.path.insert(0, str(BASE / 'matching_candidate'))
    results = []
    with effects:
        tensor = importlib.import_module('heptatorch._tensor')
        native = importlib.import_module('heptatorch._native')

        def environment():
            owner = tensor.TensorSession.__new__(tensor.TensorSession)
            owner._gate = Gate()
            owner._grad_nodes = weakref.WeakValueDictionary()
            owner._native_graph_owners = {}
            owner._syncing_graph_owners = False
            owner._graph_sync_again = False
            owner._closing_graph = False
            owner._session_finalizer = None
            session = tensor._OwnedGraphNativeSession.__new__(tensor._OwnedGraphNativeSession)
            session._graph_owner = weakref.ref(owner)
            session._lock = threading.RLock()
            session._closed = False
            session._attempted = session._completed = 0
            session._timeout = 1
            owner.native = session
            live, frames, events, probes, incoming = {23: True}, [], [], [], []
            config = {'status': 0, 'event_callback': None, 'query_change': False}

            def write(request, deadline):
                assert owner._gate.depth > 0
                magic, length = struct.unpack_from('<8sQ', request)
                assert magic == b'HTOWNR01' and length == len(request) - 16
                body = request[16:]
                opcode, handle, mode, action = struct.unpack_from('<4Q', body, 32)
                frames.append(dict(opcode=opcode, handle=handle, mode=mode, action=action, request=pin(request)))
                if opcode == 41:
                    live[handle] = False
                if opcode == 96 and mode == 7 and config['query_change']:
                    live[23] = False
                status = config['status']
                if status:
                    raw = struct.pack('<8s3Q', b'HTORSP03', 3, 0, status)
                else:
                    raw = struct.pack('<8s3Q4Q', b'HTORSP03', 3, 1, 0, opcode, 0, 0, 0)
                incoming.extend([struct.pack('<8sQ', b'HTOWNS01', len(raw)), raw])

            def read(length, deadline):
                raw = incoming.pop(0)
                assert len(raw) == length
                return raw

            def event(row):
                events.append(row)
                callback, config['event_callback'] = config['event_callback'], None
                if callback:
                    callback()

            def probe(handle, action):
                assert owner._gate.depth > 0 and action == 2
                probes.append((handle, action))
                return live.get(handle, False)

            def abort():
                session._closed = True

            session._write, session._read, session._event = write, read, event
            session._graph_probe, session._abort = probe, abort
            node = Node('n', 23)
            owner._grad_nodes['n'] = node
            owner._native_graph_owners['n'] = node
            return owner, session, node, live, frames, events, probes, config

        for mode in (4, 6):
            owner, session, node, live, frames, events, probes, config = environment()
            packet = native.encode_packet([(96, 17, mode)])
            result = session.exchange(packet, expected_opcodes=(96,))
            assert result == (native.Response(96, 0, b''),)
            assert len(events) == 1 and events[0]['status'] == 0
            assert not probes and owner._native_graph_owners == {'n': node}
            assert session._attempted == session._completed == 1
            results.append(dict(case='complete_mode_%d_original_transport_parser' % mode, frames=frames, probes=probes))

        for action in (2, 3):
            owner, session, node, live, frames, events, probes, config = environment()
            config['query_change'] = True
            packet = native.encode_packet([(96, 17, 7, action)])
            assert not tensor._graph_inspection_preserves_owners(packet)
            session.exchange(packet, expected_opcodes=(96,))
            assert probes == [(23, 2)] and not owner._native_graph_owners
            results.append(dict(case='query7_action%d_retains_full_registry_sync' % action, frames=frames, probes=probes, synthetic_liveness_change=True))

        owner, session, node, live, frames, events, probes, config = environment()
        config['status'] = 7
        try:
            session.exchange(native.encode_packet([(96, 17, 6)]))
        except native.NativeError as error:
            assert error.status == 7
        else:
            raise AssertionError('original parser must raise NativeError')
        assert not session.closed and not probes and owner._native_graph_owners == {'n': node}
        assert events[-1]['status'] == 7
        results.append(dict(case='real_native_error_parser_keeps_original_exception_path', frames=frames, probes=probes))

        owner, session, node, live, frames, events, probes, config = environment()
        config['event_callback'] = lambda: session.exchange(native.encode_packet([(41, 23)]), expected_opcodes=(41,))
        session.exchange(native.encode_packet([(96, 17, 4)]), expected_opcodes=(96,))
        assert [x['opcode'] for x in frames] == [96, 41]
        assert probes == [(23, 2)] and not owner._native_graph_owners
        results.append(dict(case='nested_mutation_in_real_transport_event_is_synchronized', frames=frames, probes=probes))

        owner, session, node, live, frames, events, probes, config = environment()

        class ConvertingBytearray(bytearray):
            def __bytes__(self):
                assert owner._gate.depth > 0
                session.exchange(native.encode_packet([(41, 23)]), expected_opcodes=(41,))
                return memoryview(self).tobytes()

        session.exchange(ConvertingBytearray(native.encode_packet([(96, 17, 6)])))
        assert [x['opcode'] for x in frames] == [41, 96]
        assert probes == [(23, 2)] and not owner._native_graph_owners
        results.append(dict(case='mutable_conversion_reentrant_release_under_gate', frames=frames, probes=probes))

        owner, session, node, live, frames, events, probes, config = environment()

        class Expected:
            def __iter__(self):
                session.exchange(native.encode_packet([(41, 23)]), expected_opcodes=(41,))
                yield 96

        session.exchange(native.encode_packet([(96, 17, 4)]), expected_opcodes=Expected())
        assert [x['opcode'] for x in frames] == [41, 96]
        assert probes == [(23, 2)] and not owner._native_graph_owners
        results.append(dict(case='original_expected_opcode_conversion_reentrant_release', frames=frames, probes=probes))

        owner, session, node, live, frames, events, probes, config = environment()
        released = []

        def finalize():
            released.append((owner._gate.depth, owner._syncing_graph_owners))
            session.exchange(native.encode_packet([(96, 17, 6)]))
            assert owner._graph_sync_again
            session.exchange(native.encode_packet([(41, 23)]))

        node.release = finalize
        config['query_change'] = True
        del node
        session.exchange(native.encode_packet([(96, 17, 7, 3)]))
        assert released == [(1, True)]
        assert [x['opcode'] for x in frames] == [96, 96, 41]
        assert not owner._native_graph_owners and not owner._grad_nodes
        assert not owner._syncing_graph_owners
        results.append(dict(case='last_owner_finalizer_nested_inspection_requests_rescan', frames=frames, probes=probes, released=released))

        owner, session, node, live, frames, events, probes, config = environment()
        config['event_callback'] = lambda: setattr(session, '_closed', True)
        session.exchange(native.encode_packet([(96, 17, 6)]))
        assert session.closed and owner._closing_graph and not owner._native_graph_owners and not probes
        results.append(dict(case='real_transport_success_close_still_clears_registry', frames=frames, probes=probes))

    assert effects.events == []
    output = dict(schema='r54.inspection.independent-production-lifetime-checks.v1', status='PASS_INDEPENDENT_PYTHON_LIFETIME_AND_WIRE_PARSER_ONLY', candidate=pin(candidate), original=pin(original), complete_modules_checked=len(modules), checks=len(results), results=results, NoEffects_events=effects.events, native_executed=False, HIA_executed=False, backend_liveness_is_synthetic=True, original3043_qualification=None, full_SOURCE_qualification=None)
    raw = (json.dumps(output, sort_keys=True, indent=2) + '\n').encode()
    (OUT / 'INDEPENDENT_CLIENT_LIFETIME_ACTUAL.json').write_bytes(raw)
    print(json.dumps(dict(status=output['status'], checks=output['checks'], output=pin(raw))))


if __name__ == '__main__':
    main()
