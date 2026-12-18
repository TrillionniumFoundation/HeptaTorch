#!/usr/bin/env python3
"""Save the two unchanged original XZ files through the normal GitHub blob API.

Uses only the desktop's existing gh authentication. No credentials are read,
copied or printed; no refs are created or moved; no numerical program runs.
"""
import base64
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import time
import traceback

ROOT = Path('/tmp/heptatorch-original131-api-transport-c10d-v1')
REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
BASIS = Path('/tmp/heptatorch-original131-dict64-transport-c10d-v1/recompress.py')
BASIS_SHA = '89f962498d52f0871f701f396765d0e2d426dce5f099d16e0df885c7318f252a'
FLOOR = 20 * 1024**3
START = time.monotonic()
DEADLINE = START + 880
ROWS = [
    dict(tag='original96', path='/tmp/heptatorch-generator131-lookup-hoist-preserved-xz-c10d-v2/HeptaTorch_Generator131_LookupHoist_DesktopOriginal96_CompleteOriginals_v2.tar.xz', bytes=17228048, sha256='47de50ee215b99696cff4a656bd5375e89cc7a8c4ed6836697f1b94973644e39', version='2050:37394684:17228048:1797528104097227439:1797528104097227439', members=1589, manifest_bytes=63475, manifest_sha256='aff02d26a5ad375082951857d8dc65d32c882866d98e11f7bc2e313879d6476b', manifest_raw_sha256='9ba8475a6ebf3c07f268bba137a0386104a235d370b0c5380ad9d6d101a5edda', tar_bytes=396943360, tar_sha256='93ffed18d35d0df95568581c3146ee11afedec4ce96dc3ed81f18a82c5828ea8'),
    dict(tag='remaining35', path='/tmp/heptatorch-generator131-lookup-remaining35-xz-c10d-v1/results-v1/HeptaTorch_Generator131_LookupRemaining35_CompleteOriginals_v1.tar.xz', bytes=25427884, sha256='283e8b53b47ed981f535dec95e21c496ddbcfecdf0d286b4a2920feb11b9892a', version='2050:37015925:25427884:1797530594429715050:1797530594429715050', members=49153, manifest_bytes=1393800, manifest_sha256='0bee533dd2a20fb3dbe390fc6f0566134d22a05a4aa02a2185cae054d860c53e', manifest_raw_sha256='a445dc886fe1cd3a076323baae9b7a3831dc1e15c2e1388573460f6e4d2269d8', tar_bytes=548116480, tar_sha256='257745ec0f75513d46764aa0ace090556cfa6899937eb3fa01b709b69d8bde3c'),
]

def need(value, message):
    if not value:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def write(path, raw):
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def file_pin(path):
    with path.open('rb') as f:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(f, 'sha256').hexdigest())

def run_api(name, argv):
    directory = ROOT / name
    directory.mkdir()
    need(shutil.disk_usage(ROOT).free >= FLOOR + 100*1024**2, '20 GiB floor before API transfer')
    remaining = DEADLINE-time.monotonic()
    need(remaining > 0, 'fixed whole-transport budget remains')
    request = dict(argv=argv, timeout_seconds=remaining, credentials_read_or_printed=False,
                   existing_gh_authentication_only=True, automatic_retry=False)
    write(directory/'request.json', encoded(request))
    environment = dict(os.environ)
    environment.pop('GH_DEBUG', None)
    started = time.monotonic()
    error = None
    result = None
    try:
        with (directory/'stdout').open('xb') as out, (directory/'stderr').open('xb') as err:
            result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                    timeout=remaining, env=environment, check=False)
    except BaseException:
        error = traceback.format_exc()
        raise
    finally:
        terminal = dict(argv=argv, exit_code=None if result is None else result.returncode,
                        elapsed_seconds=time.monotonic()-started,
                        timed_out=error is not None and 'TimeoutExpired' in error,
                        error=error, automatic_retry=False,
                        stdout=file_pin(directory/'stdout'), stderr=file_pin(directory/'stderr'),
                        stdout_EOF=True, stderr_EOF=True)
        write(directory/'terminal.json', encoded(terminal))
    need(result.returncode == 0, 'ordinary gh API returned nonzero; preserved without retry: '+name)
    return directory

def verify_archive(path, row, members, basis):
    with lzma.open(path, 'rb') as stream:
        actual_members, actual_tar = basis['census'](basis['Reader'](stream))
    expected_tar = dict(bytes=row['tar_bytes'], sha256=row['tar_sha256'])
    need(actual_tar == expected_tar, 'every decompressed original TAR byte')
    need(actual_members == members and len(actual_members) == row['members'],
         'every complete original member SHA, mode, metadata and exact population')
    basis['strict_xz'](path, expected_tar)
    return actual_tar

def one(row, gh, basis):
    source = Path(row['path'])
    need(source.resolve(strict=True) == source, 'canonical original source path')
    before = basis['physical'](source)
    need(basis['version'](before) == row['version'], 'exact original source version')
    raw = source.read_bytes()
    need(len(raw) == row['bytes'] and digest(raw) == row['sha256'], 'entire original XZ bytes')
    need(basis['physical'](source) == before, 'original source unchanged during first whole read')
    manifest_path = BASIS.parent/(row['tag']+'-all-original-members.json.gz')
    packed_manifest = manifest_path.read_bytes()
    need(len(packed_manifest) == row['manifest_bytes'] and digest(packed_manifest) == row['manifest_sha256'],
         'complete fixed independently verified member census gzip')
    manifest_raw = gzip.decompress(packed_manifest)
    need(digest(manifest_raw) == row['manifest_raw_sha256'], 'full member census bytes')
    members = json.loads(manifest_raw)
    verified_tar = verify_archive(source, row, members, basis)
    manifest_copy = ROOT/(row['tag']+'-all-original-members.json.gz')
    write(manifest_copy, packed_manifest)
    wanted_git = git_blob(raw)
    payload_path = ROOT/(row['tag']+'-git-blob-request.json')
    write(payload_path, encoded(dict(encoding='base64', content=base64.b64encode(raw).decode('ascii'))))
    upload = run_api(row['tag']+'-create', [gh, 'api', '--hostname', 'github.com', '--method', 'POST',
                      'repos/'+REPOSITORY+'/git/blobs', '--input', str(payload_path)])
    response = json.loads((upload/'stdout').read_bytes())
    need(response['sha'] == wanted_git, 'server created exact Git blob of every original compressed byte')
    readback = run_api(row['tag']+'-readback', [gh, 'api', '--hostname', 'github.com', '--method', 'GET',
                        'repos/'+REPOSITORY+'/git/blobs/'+wanted_git])
    returned = json.loads((readback/'stdout').read_bytes())
    need(returned['sha'] == wanted_git and returned['size'] == len(raw) and returned['encoding'] == 'base64',
         'complete immutable blob metadata')
    fetched = base64.b64decode(''.join(returned['content'].split()), validate=True)
    need(fetched == raw and digest(fetched) == row['sha256'] and git_blob(fetched) == wanted_git,
         'whole server readback byte equality, SHA256 and Git SHA1')
    restored = ROOT/(row['tag']+'-complete-api-readback.tar.xz')
    write(restored, fetched)
    verify_archive(restored, row, members, basis)
    need(source.read_bytes() == raw and basis['physical'](source) == before,
         'entire original XZ and physical identity unchanged at end')
    need(shutil.disk_usage(ROOT).free >= FLOOR, '20 GiB retained free floor')
    result = dict(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_GITHUB_BLOB_AND_FULL_READBACK',
                  original=row, original_physical=before, git_blob=wanted_git,
                  complete_tar=verified_tar, members=len(members), manifest=file_pin(manifest_copy),
                  full_server_readback=file_pin(restored), every_member_and_mode_rechecked=True,
                  full_XZ_CRC64_EOF=True, source_unchanged=True, refs_modified=False,
                  numerical_reexecution=False, old_partial_transport_retained=True)
    write(ROOT/(row['tag']+'-report.json'), encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return result

def main():
    need(not ROOT.exists(), 'new independent ordinary API transport root')
    need(shutil.disk_usage(ROOT.parent).free >= FLOOR + 512*1024**2, '20 GiB floor and bounded transfer space')
    ROOT.mkdir()
    write(ROOT/'upload_originals.py', globals()['_transport_source'].encode())
    report = dict(schema='heptatorch.original131.existing-gh-blob-transport.v1',
                  status='RUNNING', repository=REPOSITORY, originals=ROWS, completed=[],
                  refs_modified=False, credentials_read_or_forwarded=False, numerical_reexecution=False)
    try:
        raw_basis = BASIS.read_bytes()
        need(digest(raw_basis) == BASIS_SHA, 'complete fixed source of original member/XZ verifier')
        write(ROOT/'basis-recompress.py', raw_basis)
        basis = {'__name__':'original_archive_verifier_only'}
        exec(compile(raw_basis, str(BASIS), 'exec'), basis)
        gh = shutil.which('gh')
        need(gh is not None, 'existing gh executable is available')
        repo = run_api('repository-permissions', [gh, 'api', '--hostname', 'github.com', '--method', 'GET',
                                               'repos/'+REPOSITORY])
        permission = json.loads((repo/'stdout').read_bytes())
        need(permission['full_name'] == REPOSITORY and permission.get('permissions',{}).get('push') is True,
             'existing authenticated repository push permission; no fallback credentials')
        for row in ROWS:
            report['completed'].append(one(row, gh, basis))
        need(BASIS.read_bytes() == raw_basis, 'original complete verification source unchanged')
        report['status'] = 'PASS_BOTH_COMPLETE_ORIGINAL_XZ_GIT_BLOBS_AND_ALL_MEMBER_READBACKS'
    except BaseException:
        report['status'] = 'FAIL_ORDINARY_API_TRANSPORT_NO_RETRY_NO_REF_CHANGE'
        report['error'] = traceback.format_exc()
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic()-START
        write(ROOT/'report.json', encoded(report))

if __name__ == '__main__':
    main()
