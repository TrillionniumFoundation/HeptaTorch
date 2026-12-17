#!/usr/bin/env python3
"""Execute the whole actual2831 resource source join, with no native execution."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--repository', required=True, type=Path)
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.implementation.name == 'cpython' and sys.version_info[:2] == (3, 12)
    repo = a.repository.resolve(strict=True)
    out = a.output.absolute()
    assert out.resolve() == out and not out.exists()
    out.mkdir(parents=True)
    rows = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        raw = path.read_bytes()
        after = path.stat()
        keys = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
        assert all(getattr(before,k) == getattr(after,k) for k in keys)
        row = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                   physical={k:getattr(after,k) for k in keys})
        assert expected is None or row['sha256'] == expected, str(path)
        assert str(path) not in rows or rows[str(path)] == row
        rows[str(path)] = row
        return raw
    def load(path, name):
        raw = bind(path)
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0), module.__dict__)
        return module
    bind(Path(__file__).resolve())
    base = repo/'tools/current_runtime/successor_image16_v1'
    reader = load(base/'command_route_domain.py','actual_complete_resource_join')
    inverse = load(base/'source_inverse.py','actual_complete_source_inverse')
    source = bind(a.source)
    canonical, source_proof = inverse.verify(source, bind)
    rt = types.SimpleNamespace(read=lambda path,pin=None,bind=bind:bind(path,pin))
    result = reader.prove_resource_sources(source,canonical,rt,bind,source_proof)
    for path,row in list(rows.items()):
        bind(Path(path),row['sha256'])
    whole = (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    (out/'complete-source-proof.json.gz').write_bytes(gzip.compress(whole,9,mtime=0))
    report = dict(status='PASS_COMPLETE_ACTUAL_RESOURCE_CONDITIONAL_SOURCE_JOIN_ONLY',
        source_sha256=hashlib.sha256(source).hexdigest(),
        canonical_sha256=hashlib.sha256(canonical).hexdigest(),
        complete_source_proof=dict(bytes=len(whole),sha256=hashlib.sha256(whole).hexdigest()),
        complete_source_inverse=source_proof, all_inputs_before_and_after=rows,
        conditional_source_verified=result['conditional_source_verified'],
        family_trace_required=result['family_trace_required'],
        family_trace_status=result['family_trace_status'],
        actual_owner_observations_executed=False, original7_executed=False,
        native_executed=False, Torch_executed=False, full_original35_qualified=False)
    (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','family_trace_status','native_executed')},sort_keys=True))


if __name__ == '__main__':
    main()
