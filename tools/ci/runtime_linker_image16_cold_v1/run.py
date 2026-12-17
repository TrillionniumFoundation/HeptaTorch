#!/usr/bin/env python3
"""Recover fixed original inputs and run two fresh, locked HIA tool builds.

The original archive is read in full. Only its 413 contract-listed upstream
files and 14 explicit support inputs are materialized. Historical reports and
the lost cloud outputs confer no execution qualification on this hosted run.
"""
import argparse
import base64
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import time
import traceback
import urllib.request

REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
COMMIT = 'a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a'
ROOT_TREE = '024fa76cef077f0ecdbb4de8796dc1f31a5b3580'
VALIDATION_TREE = '1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544'
HISTORY_TREE = '601eed5928f7a2065b7bbd97d1e1935434e87cda'
ARCHIVE_BLOB = 'f55c3b37f5ca5156d1bdefe001074d1f58adc49c'
ARCHIVE_SHA = '73d92a8e15b3f5fae7a6e5149227ca05e42d0d19c57c2e61b41a360d2f9c42ed'
MANIFEST_BLOB = 'c33f23f0e01c25c1e7c0e427b0b3eb4ed31c375e'
MANIFEST_SHA = '091db48eb6792b7f6def09c8080e067e22b32dc56243747b37a578669923d42c'
CONTRACT_SHA = '8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c'
NATIVE_SHA = '083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89'
PREFIX = 'executed/fixed-toolchain-cold02/hepta-stack-budget/'
PRODUCTION = 'tools/current_runtime/runtime_linker_image16_v1'
CI = 'tools/ci/runtime_linker_image16_cold_v1'
WORKFLOW = '.github/workflows/hia-runtime-linker-image16-cold.yml'
PRODUCER_PINS = {
    PRODUCTION + '/build.py': (18624, '122d67f6d630d8a083ed1d70928b2d4ae0c4bc23a092b46afdf9c66c54725c8f'),
    PRODUCTION + '/source.py': (4326, '57bbcd90b3d05b7a0f157527e6947a0cfeabb17b5f314a15ce78ace47a50ffa6'),
    PRODUCTION + '/native-lock.json': (587, '75feb61b9c401f183b6e34275e290102aaf65f5d45fa0e1fdaf6b457277ea0a6'),
}
STACK_INPUTS = (
    'native/stack-module-compiler', 'native/stack-linker-linker', 'native/stack-linker-runtime',
    'native/linkers-generation-1/runtime.hepta',
    'sources/linker-runtime/source.hepta', 'sources/linker-runtime/authoring.txt',
    'sources/linker-runtime/startup-prefix.bin', 'sources/linker-runtime/startup.json',
    'sources/linker-linker/source.hepta', 'sources/linker-linker/authoring.txt',
    'sources/linker-linker/startup-prefix.bin', 'sources/linker-linker/startup.json',
)
LABELS = ('01-compile-original-runtime', '02-link-original-runtime', '03-compile-bootstrap',
          '04-link-bootstrap', '05-compile-runtime-image16', '06-link-runtime-image16')
BLOCK = 1 << 20


def need(ok, message):
    if not ok:
        raise ValueError('runtime hosted cold: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def byte_identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def stable(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, 'canonical ordinary file path')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'independent regular file')
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, k) == getattr(after, k) for k in fields), 'whole physical file unchanged during read')
    return dict(bytes=before.st_size, sha256=digest, mode=stat.S_IMODE(before.st_mode),
                physical={k: getattr(before, k) for k in fields})


def save(path, value, exclusive=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x' if exclusive else 'w', encoding='utf-8') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def simple_name(name):
    p = PurePosixPath(name)
    need(name and str(p) == name and not p.is_absolute() and '..' not in p.parts
         and '\\' not in name and '\0' not in name, 'canonical relative archive name')
    return p


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        raise ValueError('fixed GitHub API request unexpectedly redirected')


def api_json(suffix, directory):
    directory.mkdir(parents=True, exist_ok=False)
    need(suffix.startswith(('git/commits/', 'git/trees/', 'git/blobs/')) and '?' not in suffix,
         'fixed read-only Git object API')
    url = 'https://api.github.com/repos/' + REPOSITORY + '/' + suffix
    headers = {'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
               'User-Agent': 'HeptaTorch-runtime-image16-fixed-source-recovery'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = 'Bearer ' + token
    save(directory / 'request.json', dict(method='GET', url=url, api_version='2022-11-28',
                                         authorization_value_recorded=False, timeout_seconds=60))
    start = time.monotonic()
    try:
        with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url, headers=headers), timeout=60) as response:
            need(response.status == 200 and response.geturl() == url, 'exact GitHub API origin and status')
            raw = response.read(16 * BLOCK + 1)
            need(len(raw) <= 16 * BLOCK, 'bounded complete API response')
        (directory / 'response.json').write_bytes(raw)
        result = json.loads(raw)
        save(directory / 'terminal.json', dict(status='PASS_COMPLETE_READ', elapsed_seconds=time.monotonic() - start,
                                              response=byte_identity(raw), complete_HTTP_body=True))
        return result
    except BaseException:
        save(directory / 'terminal.json', dict(status='FAIL_READ_ONLY_TRANSPORT',
             elapsed_seconds=time.monotonic() - start, error=traceback.format_exc()))
        raise


def tree(result, expected):
    need(result['sha'] == expected and result.get('truncated') is False, 'complete exact Git tree')
    entries = result['tree']
    need(len({r['path'] for r in entries}) == len(entries), 'unique complete tree entries')
    records = []
    for row in sorted(entries, key=lambda x: (x['path'] + ('/' if x['type'] == 'tree' else '')).encode()):
        simple_name(row['path'])
        need('/' not in row['path'] and row['type'] in ('blob', 'tree', 'commit'), 'one-level original Git tree')
        records.append(row['mode'].lstrip('0').encode()
                       + b' ' + row['path'].encode() + b'\0' + bytes.fromhex(row['sha']))
    raw = b''.join(records)
    need(hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == expected,
         'complete Git tree content hash independently recomputed')
    return {row['path']: row for row in entries}


def download(output):
    folder = output / 'downloads'
    folder.mkdir()
    commit = api_json('git/commits/' + COMMIT, folder / '01-original-commit')
    need(commit['sha'] == COMMIT and commit['tree']['sha'] == ROOT_TREE, 'fixed original commit root')
    root = tree(api_json('git/trees/' + ROOT_TREE, folder / '02-original-root'), ROOT_TREE)
    need(root['validation']['sha'] == VALIDATION_TREE, 'exact original validation subtree')
    validation = tree(api_json('git/trees/' + VALIDATION_TREE, folder / '03-validation-tree'), VALIDATION_TREE)
    need(validation['differentiable-view-r1-build-history']['sha'] == HISTORY_TREE, 'exact original history subtree')
    history = tree(api_json('git/trees/' + HISTORY_TREE, folder / '04-history-tree'), HISTORY_TREE)
    paths = {}
    for name, blob, size, digest in [('complete.tar.xz', ARCHIVE_BLOB, 7078076, ARCHIVE_SHA),
                                    ('manifest.json', MANIFEST_BLOB, 586300, MANIFEST_SHA)]:
        entry = history[name]
        need(entry['type'] == 'blob' and entry['mode'] == '100644' and entry['sha'] == blob
             and entry['size'] == size, 'fixed history file entry')
        item = api_json('git/blobs/' + blob, folder / ('blob-' + blob))
        need(item['sha'] == blob and item['size'] == size and item['encoding'] == 'base64', 'complete raw blob metadata')
        raw = base64.b64decode(''.join(item['content'].split()), validate=True)
        need(len(raw) == size and sha(raw) == digest and git_blob(raw) == blob, 'whole original blob SHA1 and SHA256')
        path = folder / name
        path.write_bytes(raw)
        path.chmod(0o600)
        paths[name] = path
    save(folder / 'source-chain.json', dict(commit=COMMIT, root_tree=ROOT_TREE, validation_tree=VALIDATION_TREE,
         history_tree=HISTORY_TREE, blobs={name: stable(path) for name, path in paths.items()},
         full_original_validation2829_restored=False, historical_qualification_transferred=False))
    return paths['complete.tar.xz'], paths['manifest.json']


def archive_pass(archive_path, manifest, selection=None, destination=None):
    expected, actual, directories, contract_raw = manifest['files'], {}, set(), None
    parents = {'.'}
    for name in expected:
        p = simple_name(name)
        parents.update(str(x) for x in p.parents)
    selected = {}
    with tarfile.open(archive_path, 'r|xz') as archive:
        for member in archive:
            name = member.name
            simple_name(name)
            if member.isdir():
                need(name in parents and name not in directories, 'ordinary unique parent directory')
                directories.add(name)
                continue
            need(member.isfile() and name in expected and name not in actual,
                 'all and only original regular archive members; no links or special files')
            row = expected[name]
            need(member.size == row['bytes'] and member.mode == row['mode'], 'entire original member size and mode')
            digest, length, capture = hashlib.sha256(), 0, []
            want_contract = name == 'captured-inputs/0140-HIA_SELFHOST_CORE_SUPPORT.json'
            target = destination / selection[name] if selection and name in selection else None
            writer = None
            if target is not None:
                target.parent.mkdir(parents=True, exist_ok=True)
                writer = target.open('xb')
            try:
                with archive.extractfile(member) as stream:
                    while raw := stream.read(BLOCK):
                        digest.update(raw)
                        length += len(raw)
                        if writer:
                            writer.write(raw)
                        if want_contract:
                            capture.append(raw)
                need(length == member.size and digest.hexdigest() == row['sha256'], 'full original member bytes')
            finally:
                if writer:
                    writer.close()
            actual[name] = dict(bytes=length, sha256=digest.hexdigest(), mode=member.mode)
            if want_contract:
                contract_raw = b''.join(capture)
            if target is not None:
                target.chmod(member.mode)
                observed = stable(target)
                need(all(observed[k] == actual[name][k] for k in ('bytes', 'sha256', 'mode')), 'independent extracted whole member')
                selected[selection[name]] = dict(archive_member=name, **observed)
    need(set(actual) == set(expected) and len(actual) == 1468
         and sum(row['bytes'] for row in actual.values()) == 144969113, 'complete original archive population')
    need(contract_raw is not None and sha(contract_raw) == CONTRACT_SHA, 'complete original source contract')
    if selection is not None:
        need(set(selected) == set(selection.values()), 'every selected original input materialized')
    digest, length = hashlib.sha256(), 0
    with lzma.open(archive_path, 'rb') as stream:
        while raw := stream.read(BLOCK):
            digest.update(raw)
            length += len(raw)
    need(length == manifest['archive']['tar_bytes'] == 146216960
         and digest.hexdigest() == manifest['archive']['tar_sha256']
         == '04697b90f145a363a590519e650cfee9d2ffdcac1d8f2ca3f88a5dc8f31f2a99',
         'complete uncompressed tar SHA and compressed checksum/EOF including tail padding')
    return dict(files=actual, directories=sorted(directories), selected=selected,
                complete_xz_checksum_and_EOF=True, uncompressed_tar= dict(bytes=length, sha256=digest.hexdigest())), contract_raw


def recover(archive_path, manifest_path, output):
    need(stable(archive_path)['sha256'] == ARCHIVE_SHA and archive_path.stat().st_size == 7078076,
         'whole original archive before recovery')
    raw = manifest_path.read_bytes()
    need(len(raw) == 586300 and sha(raw) == MANIFEST_SHA and git_blob(raw) == MANIFEST_BLOB,
         'entire original manifest')
    manifest = json.loads(raw)
    need(manifest['file_count'] == len(manifest['files']) == 1468
         and manifest['expanded_bytes'] == 144969113
         and manifest['archive']['sha256'] == ARCHIVE_SHA and manifest['archive']['bytes'] == 7078076,
         'whole fixed archive contract')
    first, contract_raw = archive_pass(archive_path, manifest)
    contract = json.loads(contract_raw)
    official = {path: digest for path, digest in contract['source_identity']['files'].items()
                if path.startswith(('hepta/', 'tools/'))}
    need(len(official) == 413, 'all original contract-listed support sources')
    mapped = {}
    for member, origin in manifest['origins'].items():
        prefix = '/home/qian-qi/heptatorch-continuation-20261116/toolchain/'
        if origin.startswith(prefix) and origin[len(prefix):] in official:
            relative = origin[len(prefix):]
            need(relative not in mapped and manifest['files'][member]['sha256'] == official[relative],
                 'unique original path and complete official source hash')
            mapped[relative] = member
    need(set(mapped) == set(official), 'all 413 official sources present in the original archive')
    selection = {member: 'upstream/' + relative for relative, member in mapped.items()}
    selection['captured-inputs/0140-HIA_SELFHOST_CORE_SUPPORT.json'] = 'upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json'
    selection['captured-inputs/0124-startup.py'] = 'startup.py'
    for relative in STACK_INPUTS:
        member = PREFIX + relative
        need(member in manifest['files'], 'explicit original bootstrap support member')
        selection[member] = 'stack-build/' + relative
    need(len(selection) == len(set(selection.values())) == 427, 'complete exact selected input population')
    destination = output / 'inputs'
    destination.mkdir(exist_ok=False)
    second, again = archive_pass(archive_path, manifest, selection, destination)
    need(first['files'] == second['files'] and first['directories'] == second['directories']
         and again == contract_raw, 'independent full original archive readback')
    report = dict(schema='heptatorch.runtime-image16.hosted-input-recovery.v1',
                  status='PASS_ALL_1468_ARCHIVE_MEMBERS_AND_EXACT_427_SELECTED_INPUTS_ONLY',
                  archive=stable(archive_path), manifest=stable(manifest_path), complete_archive=second,
                  official_source_count=413, selected_inputs=len(selection), source_map=selection,
                  complete_fixed_2829_tree_restored=False, numerical_qualification_transferred=False)
    save(output / 'recovery.json', report)
    return destination, report


def load_exact(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


def run_process(argv, directory, cwd):
    directory.mkdir(parents=True, exist_ok=False)
    save(directory / 'request.json', dict(argv=argv, cwd=str(cwd), timeout_seconds=1800,
                                        new_independent_execution=True, shell=False))
    row = dict(argv=argv, exit_code=None, stdout_EOF=False, stderr_EOF=False, timed_out=False)
    child, started, stdout, stderr = None, time.monotonic(), b'', b''
    try:
        child = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, start_new_session=True)
        row['pid'] = child.pid
        stdout, stderr = child.communicate(timeout=1800)
        row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired:
        row['timed_out'] = True
        os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate()
        row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True, forced_cleanup=True)
    except BaseException:
        row['error'] = traceback.format_exc()
        if child is not None and child.poll() is None:
            os.killpg(child.pid, signal.SIGKILL)
            stdout, stderr = child.communicate()
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True, forced_cleanup=True)
        raise
    finally:
        (directory / 'stdout.bin').write_bytes(stdout)
        (directory / 'stderr.bin').write_bytes(stderr)
        row.update(elapsed_seconds=time.monotonic() - started,
                   stdout=stable(directory / 'stdout.bin'), stderr=stable(directory / 'stderr.bin'))
        save(directory / 'terminal.json', row)
    need(row['exit_code'] == 0 and row['stdout_EOF'] and row['stderr_EOF']
         and not row['timed_out'] and row['stderr']['bytes'] == 0, 'actual cold builder complete success')
    return row


def inspect_cold(directory, expected_inputs):
    report = json.loads((directory / 'build.json').read_bytes())
    need(report['status'] == 'PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD'
         and report['original_runtime_reproduced'] is True and report['native_identity_locked'] is True
         and report['complete_inputs_unchanged'] is True and report['official_upstream_file_count'] == 413,
         'entire fresh locked cold build status')
    need(report['numerical_qualification_transferred'] is False and report['original35_qualification'] is False
         and report['full_pytorch_rewrite_complete'] is False, 'scope remains tool compilation only')
    processes = report['processes']
    need(len(processes) == 6 and [r['label'] for r in processes] == list(LABELS), 'all six actual native tool processes')
    proof = []
    for row in processes:
        process = directory / 'processes' / row['label']
        need(json.loads((process / 'terminal.json').read_bytes()) == row, 'complete original per-process terminal')
        need(row['started'] is True and row['exit_code'] == 0 and row['stdout_EOF'] is True
             and row['stderr_EOF'] is True and row.get('forced_cleanup') is not True
             and 'error' not in row and row['stderr']['bytes'] == 0, 'native process exits with both streams complete')
        for name, key in [('input.bin', 'input'), ('stdout.bin', 'stdout'), ('stderr.bin', 'stderr'),
                          ('actual-exe.bin', 'actual_proc_exe'), ('birth.proc-stat.bin', 'birth')]:
            observed = stable(process / name)
            need({k: observed[k] for k in ('bytes', 'sha256')} == row[key], 'whole actual process artifact: ' + name)
        exe = Path(row['argv'][0])
        need(exe.is_absolute() and byte_identity(exe.read_bytes()) == row['tool'] == row['actual_proc_exe'],
             'complete actual executable and pinned producer identity')
        birth = (process / 'birth.proc-stat.bin').read_bytes()
        fields = birth[birth.rfind(b')') + 2:].split()
        need(int(birth.split(b' ', 1)[0]) == row['pid'] and int(fields[1]) == row['parent_pid']
             and int(fields[19]) == row['start_ticks'], 'original independent process birth data')
        product = process / ('tool' if row['label'] in (LABELS[1], LABELS[3], LABELS[5]) else 'object.o')
        need(product.read_bytes() == (process / 'stdout.bin').read_bytes(), 'entire retained process product')
        proof.append(dict(label=row['label'], terminal=stable(process / 'terminal.json'),
                          product=stable(product), actual_process=(row['pid'], row['start_ticks'])))
    for name, row in report['inputs'].items():
        observed = stable(Path(name))
        need({k: observed[k] for k in ('bytes', 'sha256', 'mode')} == row, 'all complete native builder inputs read again')
    need(set(expected_inputs).issubset(set(report['inputs'])), 'all essential restored inputs consumed by builder')
    native = directory / 'stack-linker-runtime-image16'
    need(byte_identity(native.read_bytes()) == report['native'] == dict(bytes=421888, sha256=NATIVE_SHA)
         and native.read_bytes() == (directory / 'processes' / LABELS[-1] / 'stdout.bin').read_bytes(),
         'entire frozen successor executable')
    return dict(report=report, report_identity=stable(directory / 'build.json'),
                all_six_complete_processes=proof, native=stable(native))


def package_inventory(output):
    files, directories = {}, {}
    for path in sorted(output.rglob('*')):
        relative = path.relative_to(output).as_posix()
        need(not path.is_symlink(), 'no symbolic links in complete hosted evidence')
        if path.is_dir():
            directories[relative] = stat.S_IMODE(path.stat().st_mode)
        elif relative != 'custody.json':
            files[relative] = stable(path)
    need(files == {name: stable(output / name) for name in files}, 'every final evidence byte and physical file reread')
    save(output / 'custody.json', dict(schema='heptatorch.runtime-image16.hosted-complete-custody.v1',
         files=files, directories=directories, file_count=len(files),
         complete_bytes=sum(x['bytes'] for x in files.values()),
         self_exclusions=['custody.json'], all_files_read_twice=True,
         external_artifact_ZIP_created_by_GitHub=False, numerical_qualification_transferred=False))


def source_inputs(repository):
    names = list(PRODUCER_PINS) + [CI + '/run.py', CI + '/source_review.py', WORKFLOW]
    result = {}
    for name in names:
        row = stable(repository / name)
        if name in PRODUCER_PINS:
            size, digest = PRODUCER_PINS[name]
            need((row['bytes'], row['sha256']) == (size, digest), 'complete frozen production source: ' + name)
        result[name] = row
    return result


def execute(repository, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), 'isolated original Python3.12 with all assertions')
    need(output == output.resolve() and not output.exists(), 'new canonical independent output root')
    need(shutil.disk_usage(output.parent).free >= 20 * 1024 ** 3, '20GiB free-space floor before this hosted run')
    before = source_inputs(repository)
    output.mkdir()
    result = dict(schema='heptatorch.runtime-image16.independent-hosted-dual-cold.v1',
                  status='FAIL_NEW_HOSTED_DUAL_COLD', original35_qualified=False,
                  native_tensor_executed=False, Torch_executed=False,
                  historical_or_lost_cloud_qualification_transferred=False, full_pytorch_rewrite_complete=False,
                  environment={key: os.environ.get(key) for key in ('GITHUB_SHA', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT',
                                                                   'GITHUB_WORKFLOW', 'RUNNER_OS', 'RUNNER_ARCH')},
                  producer_inputs_before=before)
    try:
        for name in before:
            target = output / 'producers' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((repository / name).read_bytes())
            target.chmod(before[name]['mode'])
        archive, manifest = download(output)
        fixed, recovery = recover(archive, manifest, output)
        all_input_before = {row: stable(fixed / row) for row in recovery['complete_archive']['selected']}
        builder = output / 'producers' / PRODUCTION / 'build.py'
        lock = builder.with_name('native-lock.json')
        review = load_exact(output / 'producers' / CI / 'source_review.py', 'independent_runtime_capacity_source_review')
        helper = load_exact(builder.with_name('source.py'), 'frozen_runtime_capacity_producer')
        original = (fixed / 'stack-build/sources/linker-runtime/source.hepta').read_bytes()
        candidate, admission = helper.transform(original)
        source_review = review.verify(original, candidate)
        save(output / 'independent-source-review.json', source_review)
        (output / 'reviewed-candidate.hepta').write_bytes(candidate)
        save(output / 'reviewed-source-admission.json', admission)
        expected = {str((fixed / relative).resolve()) for relative in all_input_before
                    if not relative.endswith('/startup.json')}
        outer, cold = [], []
        for name in ('cold-a', 'cold-b'):
            argv = [sys.executable, '-I', '-S', '-B', str(builder), '--inputs', str(fixed),
                    '--output', str(output / name), '--lock', str(lock)]
            outer.append(run_process(argv, output / 'outer-processes' / name, output))
            checked = inspect_cold(output / name, expected)
            need((output / name / 'runtime-without-exports.hepta').read_bytes() == candidate,
                 'actual compiled candidate equals independent full source inverse')
            need(json.loads((output / name / 'source-admission.json').read_bytes()) == admission,
                 'complete original producer admission retained')
            cold.append(checked)
        a, b = (output / name / 'stack-linker-runtime-image16' for name in ('cold-a', 'cold-b'))
        need(a.read_bytes() == b.read_bytes() and (a.stat().st_dev, a.stat().st_ino) != (b.stat().st_dev, b.stat().st_ino),
             'whole equal tool images from two independent physical outputs')
        for relative in ('bootstrap-authoring.txt', 'bootstrap.hepta', 'tool-startup-prefix.bin',
                         'tool-startup-authoring.txt', 'runtime.hepta', 'runtime-without-exports.hepta', 'source-admission.json'):
            need((output / 'cold-a' / relative).read_bytes() == (output / 'cold-b' / relative).read_bytes(),
                 'both cold builds preserve every common generated source/startup artifact')
        for label in LABELS:
            for name in ('input.bin', 'stdout.bin', 'stderr.bin', 'actual-exe.bin'):
                need((output / 'cold-a/processes' / label / name).read_bytes()
                     == (output / 'cold-b/processes' / label / name).read_bytes(),
                     'both independent builds have equal complete native inputs, outputs and executables')
        need(all_input_before == {name: stable(fixed / name) for name in all_input_before},
             'every one of 427 selected inputs physically unchanged through both builds')
        need(before == source_inputs(repository), 'all producer sources unchanged after both builds')
        for name, row in before.items():
            need((output / 'producers' / name).read_bytes() == (repository / name).read_bytes(),
                 'complete frozen archived producer copies')
        result.update(status='PASS_NEW_HOSTED_TWO_LOCKED_RUNTIME_TOOL_COLD_BUILDS_ONLY',
                      complete_input_recovery='recovery.json', official_sources=413, selected_input_count=427,
                      archive_files=1468, actual_native_tool_processes=12, outer_processes=outer,
                      independent_source_review=source_review, all_selected_inputs_before=all_input_before,
                      all_selected_inputs_after={name: stable(fixed / name) for name in all_input_before},
                      cold_builds=cold, producer_inputs_after=source_inputs(repository),
                      equal_complete_native_images=True, independent_output_inodes=True,
                      probe_and_reordered_54_object_variants_executed=False)
        save(output / 'report.json', result)
    except BaseException:
        result['error'] = traceback.format_exc()
        save(output / 'report.json', result)
        raise
    finally:
        package_inventory(output)
    print(json.dumps({key: result[key] for key in ('status', 'official_sources', 'selected_input_count',
                                                  'actual_native_tool_processes', 'original35_qualified')}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--plan', action='store_true')
    args = parser.parse_args()
    repository, output = args.repository.resolve(strict=True), args.output.absolute()
    if args.plan:
        print(json.dumps(dict(status='PLAN_ONLY_NO_RECOVERY_OR_NATIVE_EXECUTION', producer_inputs=source_inputs(repository),
             original_commit=COMMIT, validation_tree=VALIDATION_TREE, history_tree=HISTORY_TREE,
             archive=dict(bytes=7078076, sha256=ARCHIVE_SHA, git_blob=ARCHIVE_BLOB),
             manifest=dict(bytes=586300, sha256=MANIFEST_SHA, git_blob=MANIFEST_BLOB),
             selected_input_count=427, official_sources=413, native_processes_to_execute=12,
             output=str(output), native_executed=False, original35_qualified=False), sort_keys=True))
    else:
        execute(repository, output)


if __name__ == '__main__':
    main()
