"""Collect all frozen admission packages and their complete original bytes."""
import base64
import hashlib
import io
import json
from pathlib import Path
import stat
import zipfile

HERE = Path(__file__).resolve().parent
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
def encoded(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def record(path, raw, commit): return dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),mode=0o644,source_commit=commit)

packages = [
    (Path('/tmp/heptatorch-noalias-profile-integration-c10d-v1/repository'), 'tools/current_runtime/f64_factory3485_noalias_profile_v1', '36bf801f518816fa6b51d6f10f27717ae7a65dfa', 26),
    (Path('/tmp/heptatorch-noalias-original35-c10d-v1/repository'), 'tools/current_runtime/f64_factory3485_noalias_original35_v1', '5ec79cdc2fcce42a62415a00554dc4e62ba20ff4', 12),
    (Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/repository'), 'tools/current_runtime/f64_factory3485_noalias_v1', '92fb04548cb8d95c6eb9ec708099fff09b948503', 24),
    (Path('/tmp/heptatorch-factory3485-noalias-consumer-c10d-v1/repository'), 'tools/current_runtime/portable_f64_factory3485_noalias_source_v1', '212b5a800f6b9f08c507ffd6a4505c8ca605c643', 77),
    (Path('/tmp/heptatorch-factory3485-noalias-consumer-c10d-v1/repository'), 'tools/current_runtime/portable_f64_factory3485_noalias_cold_v1', '825138751bd0462e685ab5b07a1675133a634920', 66),
]
payloads, rows, groups = {}, [], []
for root, rel, commit, count in packages:
    paths = sorted(p for p in (root / rel).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    assert len(paths) == count, (rel, len(paths))
    for path in paths:
        assert not path.is_symlink() and path.stat().st_nlink == 1 and stat.S_ISREG(path.stat().st_mode)
        name = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        assert name not in payloads
        payloads[name] = raw
        rows.append(record(name,raw,commit))
    groups.append(dict(path=rel,files=count,source_commit=commit))
    if rel.rsplit('/',1)[-1].startswith('portable_'):
        lock = json.loads((root/rel/'inputs.json').read_bytes())
        assert set(lock['files']) | {'inputs.json'} == {p.relative_to(root/rel).as_posix() for p in paths}
        for name, row in lock['files'].items():
            data=payloads[rel+'/'+name]
            assert len(data)==row['bytes'] and sha(data)==row['sha256']
canonical = Path('/workspace/scratch/c10d27f434b9/final3485-entry-profile-bridge-c10d-v1/repository')
for name, pin in [
    ('tests/common2019_sum_f32_v1/source_binding.py','744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a'),
    ('tests/common2019_sum_f32_v1/source-delta.json','7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1'),
    ('tools/current_runtime/source/runtime.hepta','aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')]:
    raw = (canonical/name).read_bytes()
    assert sha(raw)==pin
    payloads[name]=raw
    rows.append(record(name,raw,'36bf801f518816fa6b51d6f10f27717ae7a65dfa'))
frozen=json.loads((HERE/'frozen-remote.json').read_bytes())
raw=base64.b64decode(frozen['data_base64'],validate=True)
assert sha(raw)=='352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd'
assert blob(raw)==frozen['git_blob_sha1']
payloads[frozen['path']]=raw
rows.append(record(frozen['path'],raw,frozen['commit']))
rows.sort(key=lambda r:r['path'])
assert len(rows)==209 and len(payloads)==209
manifest=dict(schema='heptatorch.noalias3485.complete-admission-components.v1',repository='TrillionniumFoundation/HeptaTorch',
    source_sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d',
    files_count=len(rows),files_bytes=sum(r['bytes'] for r in rows),packages=groups,files=rows,
    actual_cold_receipts_included=False,numerical_qualification_transferred=False)
manifest_raw=encoded(manifest)
(HERE/'components-manifest.json').write_bytes(manifest_raw)
buffer=io.BytesIO()
with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name, raw in [('components-manifest.json',manifest_raw)]+[('repository/'+r['path'],payloads[r['path']]) for r in rows]:
        info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
        info.create_system=3
        info.external_attr=(stat.S_IFREG|0o644)<<16
        info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
archive=buffer.getvalue()
assert zipfile.ZipFile(io.BytesIO(archive)).testzip() is None
(HERE/'components.zip').write_bytes(archive)
(HERE/'components.zip.base64').write_text(base64.b64encode(archive).decode()+'\n')
assert (HERE/'components.zip.base64').stat().st_size<=1048576
prepared=dict(schema='heptatorch.noalias3485.complete-components-preparation.v1',files=len(rows),bytes=manifest['files_bytes'],
    archive_bytes=len(archive),archive_sha256=sha(archive),manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),
    script_bytes=(HERE/'deploy.py').stat().st_size,script_sha256=sha((HERE/'deploy.py').read_bytes()))
(HERE/'preparation.json').write_bytes(encoded(prepared))
print(json.dumps(prepared,sort_keys=True))
