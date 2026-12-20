"""Capture complete immutable resource7 inputs and outputs; no workload replay."""
from pathlib import Path
import base64
import hashlib
import io
import json
import os
import stat
import tarfile
import time
import traceback

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'actual-v1'
OLD = Path('/var/tmp/HeptaTorch-original-resource7-b689-successors-H-v1')
PURE1 = Path('/var/tmp/HeptaTorch-original-resource7-b689-pure-replay-H-v1')
PURE2 = Path('/var/tmp/HeptaTorch-original-resource7-b689-pure-replay-H-v2')
ROOTS = [('source_preparation', OLD / 'source-preparation-v1', 157),
         ('original_actual', OLD / 'actual-v1', 793),
         ('failed_pure_replay', PURE1 / 'actual-v1', 1),
         ('successful_pure_replay', PURE2 / 'actual-v1', 3),
         ('original_source_package', OLD / 'package', 7),
         ('first_pure_source_package', PURE1 / 'package', 4),
         ('second_pure_source_package', PURE2 / 'package', 6)]
PINS = {
    str(OLD / 'source-preparation-v1/report.json'): (777419, '6022c7ff5b085ccacb0e4427d5f6e0068209b4f4adbe9462ec1c57d53170e94c'),
    str(OLD / 'source-preparation-v1/native/report.json'): (616848, 'e8e2358f4e48d0b9c5eed30a55b160003f4bcb2f25855cb126cabc1e6d6c5cd8'),
    str(OLD / 'actual-v1/report.json'): (1051265, 'bea191b5c9fdf692b35f4882c282d7e5f69577ef932374b6a23e7b7a6c25fb0b'),
    str(OLD / 'actual-v1/native/report.json'): (629052, 'c305f7477fc3ec9fc48dfe65e844ff6653a792da6becd9110ed0163762efee52'),
    str(PURE1 / 'actual-v1/report.json'): (1009822, 'bb5c84e65b688795648bdf1af69fb62bf6c8b016751afe21ab5ab9619a3f7aa3'),
    str(PURE2 / 'actual-v1/report.json'): (1176549, 'ed821b3234b900806ed06b6d6da85d142006559b0e14f91ce2f8a1cc14cb76e6'),
    str(PURE2 / 'actual-v1/physical-domain-qualification.json'): (5313, '4881f424f71159bfdf0139caa37b64e8c14e88a6f136856aaee5d644f067dd71'),
}

def need(ok, text):
    if not ok:
        raise ValueError(text)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def js(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def physical(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_mtime_ns, st.st_ctime_ns]

def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'unique regular original file: ' + str(path))
    raw = path.read_bytes()
    need(physical(before) == physical(path.lstat()), 'original file changed during complete read: ' + str(path))
    return raw, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode), physical=physical(before))

def population(root):
    result = {}
    for path in sorted(root.rglob('*')):
        st = path.lstat()
        need(not stat.S_ISLNK(st.st_mode), 'original population symlink')
        if stat.S_ISDIR(st.st_mode):
            continue
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'original population nonregular or multiple link')
        result[str(path)] = physical(st)
    return result

def main():
    OUT.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    report = dict(schema='heptatorch.original-resource7.complete-custody-capture.v1', status='RUNNING',
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original_native_execution_replayed=False, pure_qualification_reexecuted=False,
        old_failed_reports_retained=True, full_pytorch_rewrite_complete=False,
        whole35_status='OPEN', all17_full_subsystems_status='OPEN_HOLD')
    try:
        top_raw, top_identity = read(PURE2 / 'actual-v1/report.json')
        need((len(top_raw), sha(top_raw)) == PINS[str(PURE2 / 'actual-v1/report.json')], 'complete successful pure result pin')
        top = json.loads(top_raw)
        need(top['status'] == 'PASS_ALL_ORIGINAL_RESOURCE7_WITH_COMPLETE_SOURCE_AND_PHYSICAL_DOMAIN'
             and top['original_qualification'] == dict(allocation_controls=3, assertions=1060, cases=7,
                 frames=378, native_sessions=7, worker_sessions=3)
             and top['physical_domain']['snapshots'] == 391 and top['physical_domain']['live_descriptor_reads'] == 1675
             and top['physical_domain']['raw_owner_bytes'] == 487096816
             and top['all_inputs_unchanged'] is True and top['all_original_output_populations_unchanged'] is True,
             'entire original successful seven-case and physical domain result')
        files, objects, root_populations = {}, {}, {}
        def bind(path, role, expected=None):
            spelling = str(Path(path).absolute())
            raw, row = read(spelling)
            need(expected is None or row == expected, 'all original complete input bytes/modes/physical identities retained: ' + spelling)
            if spelling in PINS:
                need((row['bytes'], row['sha256']) == PINS[spelling], 'original complete report pin: ' + spelling)
            if spelling in files:
                old = files[spelling]
                need(all(old[k] == row[k] for k in row), 'file changed between original roles')
                if role not in old['roles']:
                    old['roles'].append(role)
            else:
                files[spelling] = dict(row, roles=[role], object='objects/' + row['sha256'])
            if row['sha256'] in objects:
                need(objects[row['sha256']]['bytes'] == row['bytes'], 'object extent collision')
            else:
                objects[row['sha256']] = dict(bytes=row['bytes'], representative=spelling)
            return raw
        for spelling, expected in sorted(top['inputs'].items()):
            bind(spelling, 'successful_pure_original_input', expected)
        for role, root, count in ROOTS:
            initial = population(root)
            need(len(initial) == count, 'exact complete original file population: ' + role)
            root_populations[role] = initial
            for spelling in initial:
                bind(spelling, role)
        for path in sorted(HERE.iterdir()):
            bind(path, 'capture_source')
        need(set(PINS).issubset(files), 'every complete historical result retained')
        index = dict(schema='heptatorch.original-resource7.complete-custody-index.v1', files=files,
            total_files=len(files), total_file_bytes=sum(row['bytes'] for row in files.values()),
            original_bound_input_files=len(top['inputs']), original_bound_input_bytes=sum(row['bytes'] for row in top['inputs'].values()),
            original_output_populations={role:dict(root=str(root), files=count) for role,root,count in ROOTS},
            complete_original_native_cases=7, original_native_job='1a29146cdde-774e-a9ed',
            original_pure_jobs=['1a2914ee73a-774e-aa42','1a29151cd23-774e-aa53'],
            original_source_preparation_job='1a2913b921d-774e-a974',
            complete_pure_result=top_identity, complete_report_pins={p:dict(bytes=n,sha256=s)for p,(n,s)in PINS.items()},
            unique_objects=len(objects), unique_object_bytes=sum(row['bytes'] for row in objects.values()),
            original_JSON_and_source_bytes_unchanged=True, complete_original_byte_mode_physical_custody=True,
            full_pytorch_rewrite_complete=False)
        index_raw = js(index)
        (OUT / 'custody-index.json').write_bytes(index_raw)
        archive_path = OUT / 'complete-custody.tar.xz'
        with tarfile.open(archive_path, mode='w:xz', preset=6, format=tarfile.PAX_FORMAT) as archive:
            def add(name, raw, mode):
                info = tarfile.TarInfo(name); info.size = len(raw); info.mode = mode; info.mtime = 0
                info.uid = info.gid = 0; info.uname = info.gname = ''
                archive.addfile(info, io.BytesIO(raw))
            add('custody-index.json', index_raw, 0o600)
            for digest, row in sorted(objects.items()):
                raw, identity = read(row['representative'])
                need(identity['sha256'] == digest and identity['bytes'] == row['bytes'], 'full unchanged object during archive')
                add('objects/' + digest, raw, 0o600)
        seen = set()
        with tarfile.open(archive_path, mode='r:xz') as archive:
            for member in archive:
                need(member.isfile() and member.name not in seen, 'complete archive regular unique members')
                raw = archive.extractfile(member).read()
                if member.name == 'custody-index.json':
                    need(raw == index_raw, 'complete index archive round trip')
                else:
                    need(member.name.startswith('objects/') and member.name.count('/') == 1, 'confined complete archive object')
                    digest = member.name.split('/')[1]
                    need(digest in objects and len(raw) == member.size == objects[digest]['bytes'] and sha(raw) == digest,
                         'complete original object archive round trip')
                seen.add(member.name)
        need(seen == {'custody-index.json'} | {'objects/' + d for d in objects}, 'no missing archive object')
        for spelling, expected in files.items():
            _, row = read(spelling)
            need(all(row[k] == expected[k] for k in row), 'every original byte/mode/physical identity unchanged after capture')
        for role, root, count in ROOTS:
            need(population(root) == root_populations[role], 'every original output population unchanged after capture')
        transfer = OUT / 'transfer'; transfer.mkdir()
        chunks = []; archive_hash = hashlib.sha256(); offset = 0
        with archive_path.open('rb') as stream:
            while True:
                raw = stream.read(48000)
                if not raw: break
                encoded = base64.b64encode(raw)
                name = 'part-%06d.b64' % len(chunks)
                (transfer / name).write_bytes(encoded)
                need(base64.b64decode((transfer / name).read_bytes(), validate=True) == raw, 'complete transfer part round trip')
                chunks.append(dict(path=name, offset=offset, bytes=len(raw), sha256=sha(raw),
                    base64_bytes=len(encoded), base64_sha256=sha(encoded)))
                archive_hash.update(raw); offset += len(raw)
        archive_identity = dict(path=str(archive_path), bytes=offset, sha256=archive_hash.hexdigest())
        transfer_index = dict(schema='heptatorch.original-resource7.complete-transfer.v1', archive=archive_identity,
            chunks=chunks, chunks_count=len(chunks), raw_chunk_bytes=48000, index=dict(bytes=len(index_raw), sha256=sha(index_raw)))
        transfer_raw = js(transfer_index); (OUT / 'transfer-index.json').write_bytes(transfer_raw)
        report.update(status='PASS_COMPLETE_ORIGINAL_RESOURCE7_CUSTODY_CAPTURE',
            total_files=index['total_files'], total_file_bytes=index['total_file_bytes'],
            original_bound_input_files=index['original_bound_input_files'], original_bound_input_bytes=index['original_bound_input_bytes'],
            original_output_files=sum(count for _,_,count in ROOTS), unique_objects=len(objects),
            unique_object_bytes=index['unique_object_bytes'], archive_members=len(seen),
            all_original_inputs_outputs_and_physical_identities_unchanged=True,
            all_original_file_populations_unchanged=True, every_archive_object_full_readback=True,
            archive=archive_identity, index=dict(path=str(OUT/'custody-index.json'), bytes=len(index_raw),sha256=sha(index_raw)),
            transfer_index=dict(path=str(OUT/'transfer-index.json'),bytes=len(transfer_raw),sha256=sha(transfer_raw)),
            transfer_chunks=len(chunks), original_native_qualification=top['original_qualification'],
            physical_domain=top['physical_domain'], preserved_failures=['a9ed_supplemental_reader','aa42_pure_reader'])
    except BaseException:
        report.update(status='FAIL_ORIGINAL_RESOURCE7_CUSTODY_CAPTURE', error=traceback.format_exc())
    finally:
        report['elapsed_seconds'] = time.monotonic() - start
        (OUT / 'report.json').write_bytes(js(report))
        print(json.dumps({k:v for k,v in report.items() if k != 'physical_domain'}, sort_keys=True), flush=True)
    return 0 if report['status'].startswith('PASS_') else 1

if __name__ == '__main__':
    raise SystemExit(main())
