#!/usr/bin/env python3
"""Restore the public H current12 records by byte references; execute no producer."""
import argparse
import base64
import collections
import gzip
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile
import time

FILES_SHA = 'd743bbd61cd70ec605dd8a77061cbc6f812172f7cdafcdf35fedfd856b35b9f4'
FILES_BYTES = 68059
ORIGINALS_SHA = '0d7cd9094f6b595de5576e798f47b8b8be349dde58ceafbd9561bf9c53880709'
ARCHIVE_SHA = 'a151c2776dbc5f4d9140dde2494897bbdb8b3f30f6ece859d1bc83fd46fead66'
ARCHIVE_BYTES = 32564568
PHYSICAL = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')


def physical(path):
    s = os.lstat(path)
    return {k: str(getattr(s, k)) for k in PHYSICAL}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))+'\n').encode()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canonical(value)
    with path.open('xb') as f:
        assert f.write(data) == len(data)
    return {'bytes': len(data), 'sha256': sha(data)}


def regular(path):
    assert stat.S_ISREG(os.lstat(path).st_mode), ('not regular', str(path))


def digest(path):
    regular(path)
    before = physical(path)
    h = hashlib.sha256()
    n = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            n += len(b)
            h.update(b)
    assert physical(path) == before, ('changed while read', str(path))
    assert n == int(before['st_size'])
    return {'bytes': n, 'sha256': h.hexdigest(), 'physical': before,
            'mode': stat.S_IMODE(int(before['st_mode']))}


def safe_relative(value):
    p = PurePosixPath(value)
    assert str(p) == value and value and not p.is_absolute()
    assert all(x not in ('', '.', '..') for x in p.parts)
    return p


def checked_path(root, relative):
    p = Path(root).joinpath(*safe_relative(relative).parts)
    # The complete restore target is newly created and has no symlinks yet.
    return p


def exact_equal(a, b):
    with open(a, 'rb') as x, open(b, 'rb') as y:
        while True:
            xb, yb = x.read(1 << 20), y.read(1 << 20)
            assert xb == yb, ('byte mismatch', str(a), str(b))
            if not xb:
                return


def load_base(package, objects):
    package, objects = Path(package).resolve(), Path(objects).resolve()
    info = digest(package/'files.json')
    assert (info['bytes'], info['sha256']) == (FILES_BYTES, FILES_SHA)
    index = json.loads((package/'files.json').read_bytes())
    prows = list(index['files']) + [{'path':'files.json','bytes':FILES_BYTES,'sha256':FILES_SHA,'mode':'100644'}]
    assert len(prows) == 286 and len({r['path'] for r in prows}) == 286
    package_by_sha, package_by_path, snapshots = {}, {}, []
    for row in prows:
        p = checked_path(package, row['path'])
        got = digest(p)
        assert (got['bytes'], got['sha256']) == (row['bytes'], row['sha256']), str(p)
        if 'git_oid' in row:
            data = p.read_bytes()
            oid = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
            assert oid == row['git_oid'], ('git oid', str(p))
        package_by_sha.setdefault(got['sha256'], []).append(row['path'])
        package_by_path[row['path']] = got
        snapshots.append({'source':str(p), **got})
    assert digest(package/'originals.json.gz.b64')['sha256'] == ORIGINALS_SHA
    original_index = json.loads(gzip.decompress(base64.b64decode((package/'originals.json.gz.b64').read_bytes())))
    assert original_index['file_count'] == 3127 and len(original_index['files']) == 3127
    object_sizes = {}
    for row in original_index['files']:
        old = object_sizes.setdefault(row['sha256'], row['bytes'])
        assert old == row['bytes']
    assert len(object_sizes) == 1397
    object_info = {}
    for key, n in sorted(object_sizes.items()):
        assert len(key) == 64 and all(c in '0123456789abcdef' for c in key)
        p = objects/key
        got = digest(p)
        assert (got['bytes'], got['sha256']) == (n, key), str(p)
        object_info[key] = got
        snapshots.append({'source':str(p), **got})
    return {'package':package,'objects':objects,'package_by_sha':package_by_sha,
            'package_by_path':package_by_path,'object_info':object_info,'snapshots':snapshots}


def verify_snapshots(rows):
    for row in rows:
        assert physical(row['source']) == row['physical'], ('input physical changed', row['source'])


def rebuild_archive(base, output):
    spec = json.loads((base['package']/'archive.json').read_bytes())
    assert spec['archive'] == {'bytes':ARCHIVE_BYTES,'sha256':ARCHIVE_SHA}
    h, n = hashlib.sha256(), 0
    with Path(output).open('xb') as dst:
        for row in spec['parts']:
            raw = (base['package']/row['path']).read_bytes()
            assert sha(raw) == row['sha256'] and len(raw) == row['bytes']
            assert raw.endswith(b'\n') and b'\n' not in raw[:-1]
            chunk = base64.b64decode(raw[:-1], validate=True)
            assert len(chunk) == row['decoded_bytes'] and sha(chunk) == row['decoded_sha256']
            assert dst.write(chunk) == len(chunk)
            n += len(chunk)
            h.update(chunk)
    assert (n,h.hexdigest()) == (ARCHIVE_BYTES,ARCHIVE_SHA)


def extract_atoms(packet, output):
    packet = Path(packet)
    transport = json.loads((packet/'transport.json').read_bytes())
    archive = output/'new-atoms.tar.xz'
    h, n = hashlib.sha256(), 0
    with archive.open('xb') as dst:
        for row in transport['parts']:
            raw = (packet/row['path']).read_bytes()
            assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
            assert raw.endswith(b'\n') and b'\n' not in raw[:-1]
            b = base64.b64decode(raw[:-1], validate=True)
            assert len(b) == row['decoded_bytes'] and sha(b) == row['decoded_sha256']
            assert dst.write(b) == len(b)
            h.update(b)
            n += len(b)
    assert {'bytes':n,'sha256':h.hexdigest()} == transport['archive']
    atoms = output/'atoms'
    atoms.mkdir()
    manifest = None
    seen = set()
    with tarfile.open(archive, 'r:xz') as tf:
        for member in tf:
            assert member.isfile() and member.name not in seen
            seen.add(member.name)
            assert member.name == 'manifest.json' or member.name.startswith('atoms/')
            safe_relative(member.name)
            inp = tf.extractfile(member)
            assert inp is not None
            if member.name == 'manifest.json':
                data = inp.read()
                assert len(data) == member.size
                assert {'bytes':len(data),'sha256':sha(data)} == transport['manifest']
                manifest = json.loads(data)
                (output/'manifest.json').write_bytes(data)
            else:
                key = member.name.split('/')[1]
                assert len(key) == 64 and member.name == 'atoms/'+key
                h, size = hashlib.sha256(), 0
                with (atoms/key).open('xb') as dst:
                    while True:
                        b = inp.read(1 << 20)
                        if not b:
                            break
                        assert dst.write(b) == len(b)
                        h.update(b)
                        size += len(b)
                assert size == member.size and h.hexdigest() == key
    assert manifest is not None
    assert len(seen)-1 == manifest['new_atoms']['count']
    assert sum(p.stat().st_size for p in atoms.iterdir()) == manifest['new_atoms']['bytes']
    assert set(p.name for p in atoms.iterdir()) == set(manifest['new_atoms']['sha256'])
    return manifest, atoms


def restore(packet, package, objects, output, compare_originals=False):
    started = time.monotonic()
    out = Path(output).absolute()
    out.mkdir(parents=True, exist_ok=False)
    base = load_base(package, objects)
    manifest, atoms = extract_atoms(packet, out)
    assert manifest['schema'] == 'heptatorch.loadstate.current12.reference-cas.v1'
    assert manifest['basis']['files_sha256'] == FILES_SHA
    root = out/'restored'
    root.mkdir()
    paths = set()
    for row in manifest['directories']:
        assert row['path'] not in paths
        paths.add(row['path'])
        checked_path(root,row['path']).mkdir(parents=True, exist_ok=True)
    archive_cache = None
    new_identity = []
    for row in manifest['files']:
        rel = row['path']
        assert rel not in paths
        paths.add(rel)
        p = checked_path(root,rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        recipe = row['recipe']
        if recipe['kind'] == 'object':
            src = base['objects']/recipe['sha256']
        elif recipe['kind'] == 'package':
            src = checked_path(base['package'],recipe['path'])
        elif recipe['kind'] == 'atom':
            src = atoms/recipe['sha256']
        elif recipe['kind'] == 'original_archive':
            if archive_cache is None:
                archive_cache = out/'base-complete-originals.tar.xz'
                rebuild_archive(base,archive_cache)
            src = archive_cache
        else:
            raise AssertionError(('unknown recipe',recipe))
        with src.open('rb') as inp, p.open('xb') as dst:
            shutil.copyfileobj(inp,dst,1<<20)
        os.chmod(p,row['mode'])
        got = digest(p)
        assert (got['bytes'],got['sha256'],got['mode']) == (row['bytes'],row['sha256'],row['mode'])
        exact_equal(src,p)
        if compare_originals:
            assert physical(row['source']) == row['physical'], ('original changed',row['source'])
            exact_equal(row['source'],p)
        new_identity.append({'path':rel,'historical':row['physical'],'restored':got['physical'],
                             'same_bytes_and_mode':True,'identity_is_new':got['physical'] != row['physical']})
    link_identities = []
    for row in manifest['symlinks']:
        assert row['path'] not in paths
        paths.add(row['path'])
        p = checked_path(root,row['path'])
        p.parent.mkdir(parents=True,exist_ok=True)
        m = row['target_mapping']
        if m['kind'] == 'selected':
            target = checked_path(root,m['path'])
        elif m['kind'] == 'package':
            target = checked_path(base['package'],m['path'])
        else:
            raise AssertionError(m)
        assert target.is_dir() == row['target_is_directory']
        assert target.exists()
        new_target = os.path.relpath(target,p.parent)
        os.symlink(new_target,p,target_is_directory=row['target_is_directory'])
        assert p.resolve() == target.resolve()
        assert os.readlink(p) == new_target
        if compare_originals:
            assert physical(row['source']) == row['physical']
            assert os.readlink(row['source']) == row['link_text']
        link_identities.append({'path':row['path'],'historical':row['physical'],
                               'historical_link_text':row['link_text'],'restored':physical(p),
                               'restored_link_text':new_target,'resolved_target':str(target.resolve()),
                               'new_identity_link_record':True})
    dir_identities = []
    for row in sorted(manifest['directories'],key=lambda x:len(PurePosixPath(x['path']).parts),reverse=True):
        p = checked_path(root,row['path'])
        os.chmod(p,row['mode'])
        assert stat.S_IMODE(p.stat().st_mode) == row['mode']
        if compare_originals:
            assert physical(row['source']) == row['physical']
        dir_identities.append({'path':row['path'],'historical':row['physical'],'restored':physical(p)})
    verify_snapshots(base['snapshots'])
    write_json(out/'inputs-before-after.json',{'files':base['snapshots'],'all_unchanged':True})
    write_json(out/'new-identities.json',{'files':new_identity,'directories':dir_identities,'symlinks':link_identities})
    report={'schema':'heptatorch.loadstate.current12.reference-cas.restore.v1','status':'PASS',
            'files':len(manifest['files']),'bytes':sum(r['bytes'] for r in manifest['files']),
            'directories':len(manifest['directories']),'symlinks':len(manifest['symlinks']),
            'new_atoms':manifest['new_atoms'],'excluded_private_records':len(manifest['excluded']),
            'all_restored_bytes_mode_verified':True,'all_base_inputs_physical_unchanged':True,
            'all_original_bytes_mode_physical_compared':compare_originals,
            'symlinks_use_explicit_new_identity_mapping':True,
            'native_executed':False,'Torch_executed':False,'compiler_executed':False,
            'passed_readers_reexecuted':False,'seconds':time.monotonic()-started}
    # The report's atom SHA set remains in the manifest, avoiding noisy stdout.
    report['new_atoms']={k:v for k,v in manifest['new_atoms'].items() if k!='sha256'}
    write_json(out/'report.json',report)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',required=True)
    p.add_argument('--package',required=True,help='Original 286-file immutable public package')
    p.add_argument('--objects',required=True,help='Original 1,397 verified content-addressed objects')
    p.add_argument('--output',required=True,help='New output directory; must not exist')
    p.add_argument('--compare-originals',action='store_true',help='Additionally compare the original H paths and physical identities')
    a=p.parse_args()
    print(json.dumps(restore(a.packet,a.package,a.objects,a.output,a.compare_originals),sort_keys=True))


if __name__=='__main__':
    main()
