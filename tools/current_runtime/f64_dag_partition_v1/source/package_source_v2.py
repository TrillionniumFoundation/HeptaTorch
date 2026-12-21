"""Create a self-contained source capsule; full cold/trace artifacts remain separate."""
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile
import types

R = Path('/workspace/HeptaTorch-numeric-f64-dag-v1')
F = Path('/tmp/HeptaTorch-complex-fill-native-v1/materialized-v1')
P = Path('/tmp/HeptaTorch-f64-dag-partition-publication-v2')
Q = P / 'repository/tools/current_runtime/f64_dag_partition_v1'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())

def main():
    P.mkdir(parents=True, exist_ok=False); Q.mkdir(parents=True, exist_ok=False)
    mapping = {}
    for path in sorted((F/'candidate').rglob('*')):
        if path.is_file(): mapping['basis/candidate/'+str(path.relative_to(F/'candidate'))] = path
    for name in ['stack-module-compiler','stack-linker-session']:
        mapping['basis/toolchain/'+name] = R/'partition-v4/toolchain'/name
    assert len(mapping) == 37
    for name in ['partition-control-v1','partition-control-v2','partition-control-v3','partition-control-v4',
                 'partition-plan-control-v4','partition-cold-control-v1','partition-products-control-v1',
                 'partition-resources-control-v1','partition-numeric-control-v1','partition-fill44-control-v1',
                 'partition-fill21-control-v1','partition-fill-comparison-control-v1','partition-source-package-control-v1']:
        for path in sorted((R/name).rglob('*')):
            if path.is_file(): mapping['receipts/'+str(path.relative_to(R))] = path
    reports = ['preparatory-static-failures.json','basis-census-v1.json','local-caller-closure-v1.json',
               'backward-destination-census-v1.json','partition-plan-v4.json','partition-request-v1.json',
               'partition-request-v2.json','partition-request-v3.json','partition-numeric-profile-v1.json',
               'partition-numeric-profile-inverse-v1.json','partition-v4/report.json','partition-v4/inputs.json',
               'partition-cold-v1/native/build.json','source/verify_build_products.inverse.json',
               'partition-products-v1/report.json','partition-resources-v1/report.json',
               'partition-numeric-v1/report.json','partition-fill44-v1/report.json',
               'partition-fill21-v1/report.json','partition-fill-comparison-v1/report.json']
    for name in reports: mapping['receipts/'+name] = R/name
    rows = []
    for member, path in sorted(mapping.items()):
        before = physical(path); raw = path.read_bytes(); assert physical(path) == before
        rows.append({'member': member, 'path': str(path), 'mode': stat.S_IMODE(before[2]),
                     'physical': before, **pin(raw)})
    manifest = {'files': rows, 'files_count': len(rows), 'file_bytes': sum(r['bytes'] for r in rows),
                'physical_identity_applies_to_originals_only': True}
    manifest_raw = encode(manifest)
    out = P/'source-inputs.tar.xz'
    with out.open('xb') as raw_out:
        with lzma.LZMAFile(raw_out, 'w', preset=1) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.PAX_FORMAT) as archive:
                info = tarfile.TarInfo('manifest.json'); info.size=len(manifest_raw); info.mode=0o644
                archive.addfile(info, io.BytesIO(manifest_raw))
                for row in rows:
                    path=Path(row['path']); before=physical(path); data=path.read_bytes()
                    assert before == row['physical'] == physical(path)
                    assert pin(data) == {k:row[k] for k in ('bytes','sha256')}
                    info=tarfile.TarInfo(row['member']); info.size=len(data); info.mode=row['mode']
                    archive.addfile(info,io.BytesIO(data))
        raw_out.flush();os.fsync(raw_out.fileno())
    compressed=out.read_bytes();parts=[]
    for index,at in enumerate(range(0,len(compressed),131072)):
        raw=base64.b64encode(compressed[at:at+131072])+b'\n'
        path=f'archive/part-{index:04d}.xz.b64';put(Q/path,raw)
        parts.append({'path':path,**pin(raw),'decoded_bytes':len(compressed[at:at+131072])})
    put(Q/'archive/index.json',encode({'archive':pin(compressed),'manifest':pin(manifest_raw),
                                     'files_count':len(rows),'file_bytes':manifest['file_bytes'],'parts':parts}))
    put(P/'archive-originals.json',manifest_raw)
    for row in rows:
        path=Path(row['path']); assert physical(path)==row['physical']
        assert pin(path.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    for name in ['materialize.py','plan_partition.py','control.py','verify_build_products.py',
                 'verify_partition_resources.py','package_source_v1.py','package_source_v2.py']:
        put(Q/'source'/name,(R/'source'/name).read_bytes())
    put(Q/'source/request.json',(R/'partition-request-v4.json').read_bytes())
    for dest,src in [('whole-unit-inverse.json','partition-v4/delta/whole-unit-inverse.json'),
                     ('previous-manifest.json','partition-v4/delta/before/manifest.json'),
                     ('current-manifest.json','partition-v4/candidate/tools/current_runtime/source/manifest.json')]:
        put(Q/'proof'/dest,(R/src).read_bytes())
    B=types.ModuleType('frozen_builder');B.__file__=str(F/'candidate/tools/current_runtime/build.py');builder=(F/'candidate/tools/current_runtime/build.py').read_bytes()
    exec(compile(builder,'<frozen-builder>','exec'),B.__dict__)
    bodies=B.parse_source((F/'candidate/tools/current_runtime/source/runtime.hepta').read_bytes())['definitions']
    moved=[]
    for row in json.loads((R/'partition-request-v4.json').read_bytes())['moves']:
        raw=bodies[row['function']];path='source/moved-functions/'+row['function']+'.hepta'
        put(Q/path,raw);moved.append({**row,'path':path,**pin(raw)})
    put(Q/'proof/moved-functions.json',encode(moved))
    expected=[]
    for path in sorted((R/'partition-v4').rglob('*')):
        if path.is_file() and path.name not in ('inputs.json','report.json'):
            expected.append({'path':str(path.relative_to(R/'partition-v4')),
                             'mode':stat.S_IMODE(path.stat().st_mode),**pin(path.read_bytes())})
    assert len(expected)==48
    put(Q/'proof/expected-materialized.json',encode(expected))
    scope={'status':'SOURCE_ONLY_PACKET','runtime':{'bytes':12123516,'sha256':BASIS},
           'image':{'bytes':14049280,'sha256':'4931f731ddd0b12f139c3f7ef3e5546efb35aaa0d448570801095f6931200d8c'},
           'included':'Complete basis source and toolchain, materializer, 21 whole functions, all-unit inverse, source-check failures, original build/product/resource/numerical reports and complete controller terminals.',
           'not_included':'Complete native ELF/objects/link request, raw numerical frames, and partial generated source directories from failed checks.',
           'excluded_originals_retained_at':str(R),'full_native_evidence_packet_pending':True,
           'independent_prelaunch_physical_ledger_for_cold':False,
           'original_builder_complete_bytes_before_after':True,
           'DAG_implemented':False,'default_promoted':False,'source33_qualified':False,'original35_qualified':False}
    put(Q/'SCOPE.json',encode(scope));put(P/'prepared-summary.json',encode(scope))
    print(json.dumps({'publication':str(Q),'archive':pin(compressed),'archive_files':len(rows),'materialized_products':48}))

BASIS='a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
if __name__=='__main__':main()
