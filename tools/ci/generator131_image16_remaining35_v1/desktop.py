#!/usr/bin/env python3
"""Deploy the frozen original24+11 entry once, then exec its full coordinator."""
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tarfile
import time

ROOT = Path('/tmp/heptatorch-generator131-lookup-remaining35-c10d-v1')
ARCHIVE_BYTES = 36376
ARCHIVE_SHA = 'ebe8249a82d54438d786c863c98fd7141fe35969db5c94a9ce5d448de866213b'
TAR_BYTES = 174080
TAR_SHA = 'df6ebce99cd205fc0c69d407fac1cca74784960cd40482da477826bfd9239355'
MANIFEST_BYTES = 3516
MANIFEST_SHA = '1841a287db12b96a040f6e3d708c52e9a5c7c5a9bf054be3db3a9423c60d1eef'
SOURCE_COMMIT = '7ec438c79d4af5ea95b20e9e75da5eb1a4615c0b'
SOURCE_PREFIX = 'repo/tools/current_runtime/generator131_image16_remaining35_v1/'
ORIGINAL = Path('/tmp/heptatorch-generator131-image16-c10d-v1/inputs-v1/original-source')
PRODUCTION = Path('/tmp/heptatorch-generator131-lookup-hoist-c10d-v1/results-v1/production')
ABI = Path('/tmp/heptatorch-generator131-lookup-hoist-c10d-v1/repo/tools/current_runtime/generator131_image16_lookup_v1/entry_abi_audit.py')
FIXED = Path('/data/heptatorch-view2831-c10d/HeptaTorch/tests/fixed_torch_ci_v2')
ENVIRONMENT = Path('/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/environment.json')
ENVIRONMENT_SHA = '3dc1bc7a817c64bdb3a56b096745f8c68c559d6ae537fff193133d6ce1895153'
FREE_FLOOR = 20 * (1 << 30)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, raw):
    need(not path.exists() and not path.is_symlink(), 'new output only')
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, 'complete newly written bytes')

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def decode(payload):
    envelope = json.loads(payload)
    need(set(envelope) == {'schema', 'bytes', 'sha256', 'base64'}
         and envelope['schema'] == 'heptatorch.generator35.frozen-desktop-source-input.v1'
         and type(envelope['bytes']) is int and envelope['bytes'] == ARCHIVE_BYTES
         and envelope['sha256'] == ARCHIVE_SHA
         and type(envelope['base64']) is str, 'complete frozen transport declaration')
    packed = base64.b64decode(envelope['base64'], validate=True)
    need(len(packed) == ARCHIVE_BYTES and sha(packed) == ARCHIVE_SHA,
         'whole exact source transport')
    decoder = lzma.LZMADecompressor()
    expanded = decoder.decompress(packed, max_length=TAR_BYTES + 1)
    need(decoder.eof and not decoder.unused_data and len(expanded) == TAR_BYTES
         and sha(expanded) == TAR_SHA, 'whole original XZ and TAR bytes through EOF')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(expanded), mode='r:') as archive:
        members = archive.getmembers()
        need(len(members) == 16 and len({m.name for m in members}) == 16,
             'complete unique source member population')
        for member in members:
            path = PurePosixPath(member.name)
            need(member.isfile() and member.mode == 0o644
                 and not path.is_absolute() and '..' not in path.parts
                 and str(path) == member.name and '\\' not in member.name,
                 'canonical ordinary source member')
            raw = archive.extractfile(member).read()
            need(len(raw) == member.size, 'complete source member EOF')
            files[member.name] = raw
    manifest_raw = files['deploy-manifest.json']
    need(len(manifest_raw) == MANIFEST_BYTES and sha(manifest_raw) == MANIFEST_SHA,
         'entire independent fixed source manifest')
    manifest = json.loads(manifest_raw)
    need(manifest['schema'] == 'heptatorch.generator35.frozen-desktop-source-transport.v1'
         and manifest['source_commit'] == SOURCE_COMMIT
         and type(manifest['source_files']) is int and manifest['source_files'] == 15
         and manifest['native_executed'] is False and manifest['Torch_executed'] is False
         and set(files) == set(manifest['files']) | {'deploy-manifest.json'},
         'exact source-only full manifest and every member')
    for name, row in manifest['files'].items():
        need(name.startswith(SOURCE_PREFIX)
             and set(row) == {'bytes', 'sha256', 'mode'}
             and type(row['bytes']) is int and type(row['mode']) is int
             and row['mode'] == 0o644 and len(files[name]) == row['bytes']
             and sha(files[name]) == row['sha256'], 'all complete source bytes and modes')
    return envelope, files, manifest

def check_inputs():
    for path in (ORIGINAL, PRODUCTION, ABI, FIXED, ENVIRONMENT):
        need(path.resolve(strict=True) == path, 'canonical existing frozen input: ' + str(path))
    need(ORIGINAL.is_dir() and PRODUCTION.is_dir() and FIXED.is_dir()
         and ABI.is_file() and ENVIRONMENT.is_file(), 'complete actual input locations')
    need(sha((ORIGINAL / 'package-manifest.json').read_bytes())
         == 'e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f',
         'complete original62 source manifest before preparation')
    environment_raw = ENVIRONMENT.read_bytes()
    need(len(environment_raw) == 1856 and sha(environment_raw) == ENVIRONMENT_SHA,
         'fixed original physical environment metadata before full custody')
    need(sha(ABI.read_bytes()) == '6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10',
         'fixed complete54 object and relocation reader')
    # The full original source, new one-link record, 54 objects, and all 17,467
    # private files are reverified by the frozen coordinator before numerical use.

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'actual isolated assertion-enabled bootstrap')
    payload = sys.stdin.buffer.read((1 << 20) + 1)
    need(len(payload) <= (1 << 20), 'bounded complete transport stdin')
    envelope, files, manifest = decode(payload)
    need(ROOT.absolute() == ROOT and ROOT.resolve() == ROOT
         and not ROOT.exists() and ROOT.parent.is_dir(), 'fresh canonical independent execution root')
    need(shutil.disk_usage(ROOT.parent).free >= FREE_FLOOR, 'original20GiB free-space floor')
    check_inputs()
    ROOT.mkdir()
    for name, raw in sorted(files.items()):
        path = ROOT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        need(path.parent.resolve() == path.parent, 'no symlink in new output ancestry')
        save(path, raw)
        path.chmod(0o644)
        need(stat.S_IMODE(path.stat().st_mode) == 0o644, 'original declared source mode')
    save(ROOT / 'transport-input.json', payload)
    if '-c' in sys.orig_argv:
        index = sys.orig_argv.index('-c')
        producer = sys.orig_argv[index + 1].encode()
    else:
        producer = Path(__file__).read_bytes()
    save(ROOT / 'desktop-bootstrap.py', producer)
    source = ROOT / SOURCE_PREFIX
    prepared = ROOT / 'prepared-source-v1'
    command = [sys.executable, '-I', '-S', '-B', str(source / 'prepare.py'),
               '--original-source', str(ORIGINAL), '--output', str(prepared)]
    capture = ROOT / 'prepare-process'
    capture.mkdir()
    save(capture / 'request.json', encoded(dict(argv=command, cwd=str(ROOT), timeout_seconds=60)))
    started = time.monotonic()
    result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, cwd=ROOT, timeout=60)
    save(capture / 'stdout', result.stdout)
    save(capture / 'stderr', result.stderr)
    save(capture / 'terminal.json', encoded(dict(
        argv=command, exit_code=result.returncode, elapsed_seconds=time.monotonic() - started,
        stdout=dict(bytes=len(result.stdout), sha256=sha(result.stdout)),
        stderr=dict(bytes=len(result.stderr), sha256=sha(result.stderr)),
        stdout_EOF=True, stderr_EOF=True, native_executed=False, Torch_executed=False)))
    need(result.returncode == 0 and not result.stderr, 'full original source preparation succeeded')
    admission_raw = (prepared / 'source-admission.json').read_bytes()
    admission = json.loads(admission_raw)
    need(admission['status'] == 'PASS_ALL62_SOURCE_INVERSES_PREPARED_NOT_EXECUTED'
         and admission['native_executed'] is False and admission['Torch_executed'] is False,
         'actual new source preparation only')
    for name, raw in files.items():
        need((ROOT / name).read_bytes() == raw
             and stat.S_IMODE((ROOT / name).stat().st_mode) == 0o644,
             'every transferred source remains unchanged before actual execution')
    need(shutil.disk_usage(ROOT).free >= FREE_FLOOR, 'original20GiB floor before original35')
    command = [
        sys.executable, '-I', '-S', '-B', str(source / 'run.py'),
        '--prepared', str(prepared), '--expected-preparation-sha256', sha(admission_raw),
        '--production-cold', str(PRODUCTION), '--abi-reader', str(ABI),
        '--fixed-torch-package', str(FIXED), '--environment', str(ENVIRONMENT),
        '--environment-sha256', ENVIRONMENT_SHA, '--output', str(ROOT / 'results-v1')]
    save(ROOT / 'execution-intent.json', encoded(dict(
        schema='heptatorch.generator35.desktop-single-execution-intent.v1',
        status='PREPARED_NUMERICAL_EXECUTION_NOT_YET_STARTED', argv=command,
        source_commit=SOURCE_COMMIT, transport_sha256=ARCHIVE_SHA,
        bootstrap_sha256=sha(producer), original_cases=dict(oracle24=24, native11=11),
        production_build_claim='one new link of all54 original objects; no cold qualification transfer',
        original_native_deadline_seconds=30, original_free_space_floor_bytes=FREE_FLOOR,
        original_full_private_custody_files=17467, original_official_members=12567,
        full_pytorch_rewrite_complete=False)))
    os.chdir(ROOT)
    print(json.dumps(dict(status='SOURCE_PREPARED_EXECUTING_ORIGINAL24_PLUS11',
                          output=str(ROOT / 'results-v1')), sort_keys=True), flush=True)
    os.execv(sys.executable, command)

if __name__ == '__main__':
    main()
