"""Read complete grouped CAS custody. This does not execute or qualify native code."""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import time
import traceback

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def physical(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_mtime_ns, st.st_ctime_ns]

def safe_name(name):
    assert isinstance(name, str) and name and '\\' not in name
    p = PurePosixPath(name)
    assert not p.is_absolute() and all(x not in ('', '.', '..') for x in name.split('/'))
    assert str(p) == name
    return p

def pin(path):
    assert not path.is_symlink(), str(path)
    with path.open('rb') as f:
        before = os.fstat(f.fileno())
        assert stat.S_ISREG(before.st_mode)
        h = hashlib.sha256()
        for part in iter(lambda: f.read(65536), b''):
            h.update(part)
        assert physical(os.fstat(f.fileno())) == physical(before)
    return dict(bytes=before.st_size, sha256=h.hexdigest(),
                mode=stat.S_IMODE(before.st_mode), physical=physical(before))

def stable_read(path):
    before = pin(path)
    raw = path.read_bytes()
    assert len(raw) == before['bytes'] and hashlib.sha256(raw).hexdigest() == before['sha256']
    assert pin(path) == before
    return raw

def match(raw, row):
    assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']

def structured(result):
    if result.get('structuredContent') is not None:
        return result['structuredContent']
    return json.loads(''.join(x['text'] for x in result['content'] if x['type'] == 'text'))

def verify_dictionary(package, group, body):
    path = package/'sdk'/('group-%04d.dictionary.json' % group['index'])
    dictionary = json.loads(stable_read(path))
    assert dictionary['schema'] == 'heptatorch.cas-git-sdk.line-dictionary.v1'
    assert dictionary['group'] == group
    assert dictionary['producer_full_string_roundtrip_exact'] is True
    assert dictionary['transient_original_string_no_physical_identity'] is True
    lines = body.decode('ascii').splitlines()
    raw = dictionary['template']
    assert len(dictionary['substitutions']) == len(lines)
    seen = set()
    for item in dictionary['substitutions']:
        index, token = item['line'], item['token']
        assert index not in seen and 0 <= index < len(lines)
        assert token not in lines[index] and raw.count(token) == item['occurrences']
        seen.add(index)
        raw = raw.replace(token, lines[index])
    raw_bytes = raw.encode('ascii')
    assert len(raw_bytes) == dictionary['raw_bytes']
    value = json.loads(raw)
    assert value['group'] == group
    assert not value['createSDK'].get('isError')
    assert not value['fetchSDK'].get('isError')
    assert structured(value['createSDK'])['sha'] == group['git_blob']
    assert structured(value['fetchSDK'])['content'].encode('ascii') == body
    files = []
    for result in value['reads']:
        assert not result.get('isError')
        parsed = structured(result)
        assert not parsed.get('truncated')
        files.extend(parsed['files'])
    assert len(files) == len(group['parts'])
    assert len({f['path'] for f in files}) == len(files)
    for part in group['parts']:
        f = next(f for f in files if f['path'] == part['path'])
        assert f['eof'] is True and f['size'] == part['bytes']
        assert f['sha256'] == part['sha256'] and f['version'] == part['version']
        match(f['text'].encode('ascii'), part)
    return dict(group=group['index'], bytes=len(raw_bytes),
                sha256=hashlib.sha256(raw_bytes).hexdigest(),
                complete_H_and_Git_responses_reconstructed=True)

def verify_xz(path):
    d = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    total, h = 0, hashlib.sha256()
    with path.open('rb') as stream:
        while True:
            part = stream.read(65536)
            if not part:
                break
            assert not d.eof, 'trailing or concatenated XZ stream'
            result = d.decompress(part, max_length=65536)
            while True:
                total += len(result)
                h.update(result)
                if d.eof or d.needs_input:
                    break
                result = d.decompress(b'', max_length=65536)
            assert not d.unused_data
    assert d.eof and not d.unused_data and d.check == lzma.CHECK_CRC64
    return dict(bytes=total, sha256=h.hexdigest(), single_stream_crc64=True)

class TarReader:
    def __init__(self, stream):
        self.stream, self.h, self.count = stream, hashlib.sha256(), 0
    def read(self, size):
        raw = self.stream.read(size)
        self.h.update(raw)
        self.count += len(raw)
        return raw
    def exact(self, size):
        data = bytearray()
        while len(data) < size:
            part = self.read(size-len(data))
            assert part, 'truncated tar'
            data.extend(part)
        return bytes(data)

def octal(field):
    stripped = field.strip(b'\x00 ')
    assert stripped and all(48 <= x <= 55 for x in stripped)
    return int(stripped, 8)

def header(raw):
    assert len(raw) == 512
    assert sum(raw[:148]) + 8*32 + sum(raw[156:]) == octal(raw[148:156])
    assert raw[257:263] == b'ustar\0' and raw[263:265] == b'00'
    assert raw[156:157] == b'0' and not any(raw[157:257])
    assert not any(raw[345:500]), 'unexpected prefix'
    name = raw[:100].split(b'\0',1)[0].decode('ascii')
    safe_name(name)
    assert octal(raw[100:108]) == 0o600
    assert octal(raw[108:116]) == octal(raw[116:124]) == octal(raw[136:148]) == 0
    return name, octal(raw[124:136])

def read_cas(archive, master, output, restore):
    xz = verify_xz(archive)
    logical = None
    blobs, restored = [], []
    with lzma.LZMAFile(archive, 'rb') as stream:
        reader = TarReader(stream)
        name, size = header(reader.exact(512))
        assert name == 'index.json' and size == master['index']['bytes']
        raw = reader.exact(size)
        match(raw, master['index'])
        assert reader.exact((-size)%512) == b'\0'*((-size)%512)
        (output/'complete-originals-index.json').write_bytes(raw)
        index = json.loads(raw)
        assert index['original_physical_identities_are_historical'] is True
        assert all(index[k] is False for k in ('source33_qualified','original35_qualified','default_qualified'))
        logical, unique = index['members'], {}
        assert len({r['path'] for r in logical}) == len(logical) == index['members_count']
        by_digest = {}
        for row in logical:
            safe_name(row['path'])
            assert isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o7777
            assert re.fullmatch('[0-9a-f]{64}', row['sha256'])
            assert isinstance(row['bytes'], int) and row['bytes'] >= 0
            assert isinstance(row['physical'], list) and len(row['physical']) == 7
            prior = unique.setdefault(row['sha256'], row['bytes'])
            assert prior == row['bytes']
            by_digest.setdefault(row['sha256'], []).append(row)
        assert len(unique) == index['unique_bodies'] == master['sealer_report']['unique_bodies']
        assert sum(unique.values()) == index['unique_bytes'] == master['sealer_report']['unique_bytes']
        assert sum(r['bytes'] for r in logical) == index['original_bytes'] == master['sealer_report']['original_bytes']
        assert len(logical) == master['sealer_report']['members']
        seen = set()
        if restore:
            (output/'restored').mkdir()
        while True:
            raw_header = reader.exact(512)
            if raw_header == b'\0'*512:
                assert reader.exact(512) == b'\0'*512
                while True:
                    tail = reader.read(65536)
                    if not tail:
                        break
                    assert not any(tail), 'nonzero data after tar EOF'
                break
            name, size = header(raw_header)
            assert name.startswith('blobs/')
            digest = name[6:]
            assert digest in unique and digest not in seen and size == unique[digest]
            sink = None
            if restore:
                first = output/'restored'/by_digest[digest][0]['path']
                first.parent.mkdir(parents=True, exist_ok=True)
                sink = first.open('xb')
            h, count = hashlib.sha256(), 0
            try:
                while count < size:
                    data = reader.exact(min(65536,size-count))
                    h.update(data); count += len(data)
                    if sink is not None: sink.write(data)
            finally:
                if sink is not None: sink.close()
            assert count == size and h.hexdigest() == digest
            assert reader.exact((-size)%512) == b'\0'*((-size)%512)
            seen.add(digest)
            blobs.append(dict(sha256=digest, bytes=size))
            if restore:
                for row in by_digest[digest]:
                    target = output/'restored'/row['path']
                    if target != first:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        with first.open('rb') as src, target.open('xb') as dest:
                            shutil.copyfileobj(src,dest,65536)
                    target.chmod(row['mode'])
                    got = pin(target)
                    assert all(got[k] == row[k] for k in ('bytes','sha256','mode'))
                    restored.append(dict(path=row['path'], **got))
        assert seen == set(unique)
        assert reader.count == xz['bytes'] and reader.h.hexdigest() == xz['sha256']
    if restore:
        assert len(restored) == len(logical)
        for row in restored:
            assert pin(output/'restored'/row['path']) == {k:row[k] for k in ('bytes','sha256','mode','physical')}
        (output/'new-restoration-ledger.json').write_bytes(encoded(restored))
    (output/'unique-bodies-readback.json').write_bytes(encoded(blobs))
    return dict(members=len(logical), original_bytes=sum(r['bytes'] for r in logical),
                unique_bodies=len(blobs), unique_bytes=sum(r['bytes'] for r in blobs),
                original_bytes_and_modes_recoverable=True, restored_new_physical_files=len(restored),
                historical_physical_identity_not_recreated=True, tar=xz)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--restore',action='store_true')
    a=parser.parse_args()
    package, output=a.package.resolve(),a.output.resolve()
    assert package != output and package not in output.parents
    output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    report=dict(status='FAIL',source33_qualified=False,original35_qualified=False,
                default_qualified=False,native_executed=False)
    code=1
    try:
        manifest_path=package/'publication-manifest.json'
        manifest_raw=stable_read(manifest_path)
        manifest=json.loads(manifest_raw)
        rows=manifest['members']
        assert len({r['path'] for r in rows}) == len(rows)
        expected={r['path'] for r in rows}|{'publication-manifest.json'}
        actual={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file() or p.is_symlink()}
        assert actual == expected, dict(missing=sorted(expected-actual),extra=sorted(actual-expected))
        before={'publication-manifest.json':pin(manifest_path)}
        for row in rows:
            safe_name(row['path'])
            path=package/row['path']
            got=pin(path)
            assert got['bytes']==row['bytes'] and got['sha256']==row['sha256']
            if 'git_blob' in row:
                h=hashlib.sha1(b'blob '+str(got['bytes']).encode()+b'\0')
                with path.open('rb') as f:
                    for b in iter(lambda:f.read(65536),b''):h.update(b)
                assert h.hexdigest()==row['git_blob']
            before[row['path']]=got
        master=json.loads(stable_read(package/'transport/master.json'))
        groups=json.loads(stable_read(package/'transport/groups.json'))
        assert len(groups)==master['groups']
        assert [g['index'] for g in groups]==list(range(len(groups)))
        archive=output/'complete-originals.cas.tar.xz'
        dictionaries=[]
        with archive.open('xb') as dest:
            for group in groups:
                body=stable_read(package/group['path'])
                match(body,group)
                assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==group['git_blob']
                lines=body.splitlines(keepends=True)
                assert len(lines)==len(group['parts'])
                for line, part in zip(lines,group['parts']):
                    match(line,part)
                    assert line.endswith(b'\n') and line.count(b'\n')==1
                    raw=base64.b64decode(line[:-1],validate=True)
                    assert base64.b64encode(raw)+b'\n'==line
                    assert len(raw)==part['decoded_bytes'] and hashlib.sha256(raw).hexdigest()==part['decoded_sha256']
                    dest.write(raw)
                dictionaries.append(verify_dictionary(package,group,body))
        got=pin(archive)
        assert got['bytes']==master['archive']['bytes'] and got['sha256']==master['archive']['sha256']
        report['custody']=read_cas(archive,master,output,a.restore)
        after={name:pin(package/name) for name in before}
        assert after==before
        (output/'public-inputs-before.json').write_bytes(encoded(before))
        (output/'public-inputs-after.json').write_bytes(encoded(after))
        (output/'complete-sdk-readback.json').write_bytes(encoded(dictionaries))
        report.update(status='PASS_COMPLETE_PUBLIC_CUSTODY_READBACK',
            public_files=len(before),public_inputs_physically_unchanged=True,
            archive=got,sdk_records=len(dictionaries),complete_sdk_bytes=sum(x['bytes'] for x in dictionaries),
            publication_manifest_sha256=hashlib.sha256(manifest_raw).hexdigest())
        code=0
    except BaseException:
        report['error']=traceback.format_exc()
    report['elapsed_seconds']=time.monotonic()-started
    (output/'report.json').write_bytes(encoded(report))
    print(json.dumps(report,sort_keys=True))
    return code

if __name__=='__main__':
    raise SystemExit(main())
