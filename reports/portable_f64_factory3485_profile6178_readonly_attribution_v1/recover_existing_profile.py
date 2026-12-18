import base64
import hashlib
import json
from pathlib import Path
import stat
import struct
import zipfile
import zlib

ROOT = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def main():
    manifest_raw = (ROOT / 'manifest-from-git.json').read_bytes()
    assert pin(manifest_raw)['git_blob_sha1'] == '72040e20743c05694eda4d7d0f330f298a23cceb'
    manifest = json.loads(manifest_raw)
    parts = []
    for index, wanted in enumerate(manifest['parts']):
        raw = base64.b64decode((ROOT / ('part-%03d.b64' % index)).read_bytes(), validate=False)
        assert pin(raw) == {key:wanted[key] for key in ('bytes','sha256','git_blob_sha1')}
        parts.append(raw)
    assert len(parts) == 6
    whole = b''.join(parts)
    assert pin(whole) == manifest['archive']
    end = whole.rfind(b'PK\x05\x06')
    assert end >= 0 and end + 22 + struct.unpack_from('<H', whole, end + 20)[0] == len(whole)
    archive = ROOT / 'complete-originals.zip'
    with archive.open('xb') as stream:
        stream.write(whole)
    assert archive.read_bytes() == whole
    wanted = {row['path']:row for row in manifest['members']}
    assert len(wanted) == len(manifest['members']) == 57
    selected = {'restored/all-call-timings.json','restored/report.json'}
    restored = {}
    observations = []
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        assert len(infos) == len(wanted) and {i.filename for i in infos} == set(wanted)
        for info in infos:
            assert not info.is_dir() and not info.flag_bits & 1
            assert stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
            expected = wanted[info.filename]
            assert stat.S_IMODE(info.external_attr >> 16) == expected['mode']
            with z.open(info) as stream:
                raw = stream.read()
                assert stream.read(1) == b''
            observed = pin(raw)
            assert observed == {key:expected[key] for key in ('bytes','sha256','git_blob_sha1')}
            assert len(raw) == info.file_size and zlib.crc32(raw) == info.CRC
            observations.append(dict(path=info.filename, mode=expected['mode'], crc32=info.CRC, **observed))
            if info.filename in selected:
                path = ROOT / Path(info.filename).name
                with path.open('xb') as stream:
                    stream.write(raw)
                path.chmod(expected['mode'])
                assert path.read_bytes() == raw
                restored[info.filename] = dict(path=str(path), **observed)
    assert set(restored) == selected
    assert restored['restored/all-call-timings.json']['bytes'] == 14527428
    assert restored['restored/all-call-timings.json']['sha256'] == '400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab'
    assert archive.read_bytes() == whole and (ROOT / 'manifest-from-git.json').read_bytes() == manifest_raw
    for index, raw in enumerate(parts):
        assert base64.b64decode((ROOT / ('part-%03d.b64' % index)).read_bytes()) == raw
    report = dict(schema='heptatorch.existing6178.complete-git-profile-readback.v1',
                  status='PASS_COMPLETE_EXISTING_6178_ARCHIVE_READ_ONLY',
                  original_commit='a7ae8185034999a09e63e718ed25777ff44889a9',
                  parts=6, archive=pin(whole), complete_members=observations,
                  all_sha_git_crc_mode_eof_verified=True, restored=restored,
                  original_binding_profile_or_native_reexecuted=False,
                  old_physical_identity_inherited=False)
    report_raw = (json.dumps(report, sort_keys=True, indent=2)+'\n').encode()
    with (ROOT/'readback.json').open('xb') as stream:
        stream.write(report_raw)
    print(json.dumps(dict(status=report['status'], members=len(observations),
                          uncompressed_bytes=sum(x['bytes'] for x in observations),
                          restored=restored, readback=pin(report_raw)),sort_keys=True))

if __name__ == '__main__':
    main()
