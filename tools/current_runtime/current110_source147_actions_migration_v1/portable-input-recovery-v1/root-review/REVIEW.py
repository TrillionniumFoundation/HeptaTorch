#!/usr/bin/env python3
"""Read the complete frozen local-origin capsule; do not recreate input entities."""
import hashlib
import io
import json
import resource
import signal
import stat
import tarfile
import time
import zlib
from pathlib import Path

FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_uid', 'st_gid', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
ROOT = Path('/workspace/heptatorch-source147-actions-origin-capsule-v1')
OUT = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def require(value, message):
    if not value:
        raise ValueError(message)


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'unique JSON key')
        result[key] = value
    return result


def read(path, expected):
    require(not path.is_symlink() and path.is_file(), 'ordinary capsule input')
    with path.open('rb') as stream:
        before = stream_stat = __import__('os').fstat(stream.fileno())
        raw = stream.read()
        after = __import__('os').fstat(stream.fileno())
    fields = lambda item: [getattr(item, key) for key in FIELDS]
    require(stat.S_ISREG(stream_stat.st_mode), 'regular open input')
    require(fields(before) == fields(after) == fields(path.stat()), 'complete stable nine-field read')
    require(pin(raw) == expected, 'whole fixed input pin')
    return raw, dict(path=str(path), **pin(raw), before=fields(before), after=fields(after), complete_EOF=True)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(45)
    started = time.monotonic()
    manifest_raw, manifest_read = read(ROOT / 'MANIFEST.json', dict(bytes=276306, sha256='e2659e32a3aa60522d731029283cfc5b4cba06addac54f61865efc4b8205ef10'))
    manifest = json.loads(manifest_raw, object_pairs_hook=object_pairs)
    compressed, compressed_read = read(ROOT / 'COMPLETE_LOCAL_ORIGINS.tar.gz', dict(bytes=6735295, sha256='639d0aa99c8f0ac12e1b9745da4881e4c7f82578e246e6af787b83f1615d19b6'))
    decoder = zlib.decompressobj(31)
    decoded = decoder.decompress(compressed, 34119681)
    require(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data, 'one complete gzip stream')
    require(pin(decoded) == manifest['archive'], 'whole decoded tar')
    expected = {item['member']: item for item in manifest['observations']}
    require(len(expected) == len(manifest['observations']) == 112, 'all unique original members')
    seen = set()
    members = []
    with tarfile.open(fileobj=io.BytesIO(decoded), mode='r:') as archive:
        for member in archive:
            name = member.name
            require(member.isfile() and not Path(name).is_absolute() and '..' not in Path(name).parts and name in expected and name not in seen, 'one declared ordinary tar member')
            raw = archive.extractfile(member).read()
            wanted = {key: expected[name][key] for key in ('bytes', 'sha256')}
            require(member.size == len(raw) and pin(raw) == wanted, 'whole original member bytes')
            seen.add(name)
            members.append(dict(name=name, **pin(raw)))
    require(seen == set(expected), 'complete original member population')
    require(sum(item['bytes'] for item in members) == manifest['local_bytes'] == 34031679, 'complete original byte population')
    require(len(manifest['selected_sources']) == 568, 'all original sources')
    routes = {}
    for item in manifest['selected_sources'].values():
        routes[item['route']] = routes.get(item['route'], 0) + 1
    require(routes == {'Git': 452, 'original-v14-reconstruction': 4, 'complete-local-capsule': 112}, 'original route population')
    report = dict(schema='heptatorch.root.source147-origin-whole-capsule-readback.v1', status='PASS_COMPLETE112_MEMBERS_AND_WHOLE_GZIP_TAR', input_reads=[manifest_read, compressed_read], compressed=pin(compressed), decoded=pin(decoded), members=members, member_count=len(members), member_bytes=sum(item['bytes'] for item in members), selected_origin_routes=routes, elapsed_seconds=time.monotonic()-started, native_executed=False, model_executed=False, SOURCE_executed=False, historical_entities_recreated=False, full_SOURCE_admission=None)
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    (OUT / 'REPORT.json').write_bytes(raw)
    print(json.dumps(dict(status=report['status'], report=pin(raw), seconds=report['elapsed_seconds'], members=len(members))))


if __name__ == '__main__':
    main()
