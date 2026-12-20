#!/usr/bin/env python3
"""Independent native diagnostics for metadata mode and stale view history.

These fresh sessions observe NG bytes only; the frozen original76 references,
candidate, and comparisons are untouched. No Torch or compiler is executed.
"""
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import stat
import struct
import sys
import traceback

SOURCE = Path('/run/heptatorch-root-ng-direct-public-restore-v1/originals/artifact-0/prepared-NG/full-aggregate.hepta')
BINARY = Path('/run/heptatorch-root-ng-direct-public-restore-v1/originals/artifact-0/native-first/heptatorch')
PROTOCOL = Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1/current/tests/differentiable_view_native_review/protocol.py')


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected):
    a = path.lstat()
    raw = path.read_bytes()
    b = path.lstat()
    identity = lambda s: [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
    assert identity(a) == identity(b) and pin(raw)['sha256'] == expected
    return raw, dict(path=str(path), **pin(raw), mode=stat.S_IMODE(a.st_mode), physical=identity(a))


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def main():
    here = Path(__file__).resolve().parent
    out = Path(sys.argv[1]).absolute()
    assert out.resolve() == out and not out.exists()
    out.mkdir(parents=True)
    observer_path = here / 'original_bool700_observer.py'
    inputs = []
    for path, digest in ((SOURCE, '7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235'),
                         (BINARY, '866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'),
                         (PROTOCOL, '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'),
                         (observer_path, '519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63')):
        _, row = read(path, digest)
        inputs.append(row)
    spec = importlib.util.spec_from_file_location('original76_readonly_byte_observer', observer_path)
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    results = []
    for scenario in ('chain', 'saved_version', 'derived_requires', 'own_requires'):
        for mode in (0, 1):
            directory = out / (scenario + '-mode' + str(mode))
            directory.mkdir()
            n = observer.Native(BINARY, SOURCE, PROTOCOL, directory)
            live = {}
            states = []
            result = dict(scenario=scenario, metadata_mode=mode, status='RUNNING')

            def view(source, shape, strides, offset=0):
                cfg = struct.pack('<10Q', len(shape), *shape, *([0] * (4-len(shape))),
                                  *strides, *([0] * (4-len(strides))), offset)
                return n.one(111, source, n.w.Payload(cfg), 80)['value']

            def snapshot(label):
                owner = n.s.owner()
                raw = owner['bytes']
                compressed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=1)
                path = directory / (label + '.owner.xz')
                path.write_bytes(compressed)
                assert lzma.decompress(compressed) == raw
                memory = observer.Memory(raw)
                nodes = {}
                for name, token in live.items():
                    index = memory.public_node(token)
                    words = memory.node(index)
                    node = dict(token=token, index=index, words=list(words), requires=words[4],
                                operation=words[5], parents=list(words[6:8]), edges=list(words[9:11]),
                                own_view_flags=words[83], attribute_version=words[82],
                                version=memory.row(3, words[28])[2], base=words[80],
                                history_epoch=words[79], history_binding=words[76],
                                gradient_present=bool(words[45]), gradient_node=words[48])
                    nodes[name] = node
                states.append(dict(label=label, owner=pin(raw), compressed=pin(compressed),
                                   path=path.name, frame=n.s.frames, nodes=nodes))

            try:
                live['base'] = n.create(0, [6], struct.pack('<6f', 1., 2., 3., 4., 5., 6.))
                if scenario in ('chain', 'saved_version'):
                    n.one(90, live['base'], 1)
                if scenario == 'chain':
                    live['view1'] = view(live['base'], [2, 3], [3, 1])
                    n.one(93, live['view1'])
                    live['view2'] = view(live['view1'], [3, 2], [2, 1])
                    n.one(93, live['view2'])
                    live['old_copy'] = n.one(109, live['view2'], 0, 0)['value']
                    live['seed'] = n.create(0, [3, 2], struct.pack('<6f', 1., 1., 1., 1., 1., 1.))
                elif scenario == 'saved_version':
                    live['view'] = view(live['base'], [3], [1], 1)
                    live['root'] = n.one(2, 3, live['view'], live['view'])['value']
                    live['seed'] = n.create(0, [3], struct.pack('<3f', 1., 1., 1.))
                else:
                    live['input'] = view(live['base'], [2, 3], [3, 1])
                    n.one(90, live['input'] if scenario == 'own_requires' else live['base'], 1)
                    shape = struct.pack('<5Q', 2, 3, 2, 0, 0)
                    live['result'] = n.one(112, live['input'], n.w.Payload(shape), 40)['value']
                snapshot('before-mutation')
                if scenario in ('chain', 'saved_version'):
                    n.one(95, live['base'], n.w.bits(1.))
                else:
                    n.one(100, live['result'], n.w.bits(42.), 1)
                snapshot('after-mutation-before-getter')
                for token in live.values():
                    n.one(13, token, mode)
                snapshot('after-metadata-getters')
                if scenario in ('chain', 'saved_version'):
                    root_name = 'old_copy' if scenario == 'chain' else 'root'
                    backward = n.one(58, live[root_name], live['seed'], 0)
                    result['backward_status'] = backward['value']
                    result['backward_payload_hex'] = backward['payload'].hex()
                    snapshot('after-backward')
                result['audit'] = n.one(53)['value']
                result['status'] = 'OBSERVED'
            except BaseException:
                result.update(status='DIAGNOSTIC_FAILED', error=traceback.format_exc())
            finally:
                n.finish()
                result.update(states=states, frames=n.s.frames, exit_code=n.s.exit_code,
                              Torch_executed=False, original76_qualification=False,
                              fresh_restored_binary_identity=True)
                save(directory / 'report.json', result)
            results.append(result)
    for row in inputs:
        _, now = read(Path(row['path']), row['sha256'])
        assert now == row
    report = dict(schema='heptatorch.original76.NG.metadata-refresh-diagnostics.v1',
                  status='COMPLETE_NATIVE_DIAGNOSTICS' if all(r['status'] == 'OBSERVED' for r in results) else 'FAILED_NATIVE_DIAGNOSTICS', inputs=inputs, sessions=len(results), results=results,
                  original76_qualification=False, source_admission=False, Torch_executed=False,
                  shared_candidate_modified=False)
    save(out / 'report.json', report)
    print(json.dumps(dict(status=report['status'], sessions=len(results), report=str(out / 'report.json'),
                          states=[dict(scenario=r['scenario'], mode=r['metadata_mode'], status=r['status'],
                                       backward_status=r.get('backward_status'), audit=r.get('audit')) for r in results])))

    return 0 if all(r['status'] == 'OBSERVED' for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
