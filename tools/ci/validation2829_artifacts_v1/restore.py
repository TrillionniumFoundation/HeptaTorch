#!/usr/bin/env python3
"""Restore all original2829 inputs from the seven exact completed GitHub artifacts."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import types
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError('complete original2829 restoration: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')


def identity(path):
    row = path.lstat()
    return {k: getattr(row, k) for k in
            ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')}


def complete_file(path, expected):
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical complete file')
    before = identity(path)
    need(stat.S_ISREG(before['st_mode']) and before['st_nlink'] == 1, 'independent regular input')
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    need(before == identity(path) and before['st_size'] == expected['bytes']
         and digest == expected['sha256'], 'complete unchanged length and SHA256')
    return before


def load(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value


def zip_members(path, expected):
    before = complete_file(path, expected)
    with path.open('rb') as stream:
        stream.seek(-22, 2)
        tail = stream.read()
    need(tail[:4] == b'PK\x05\x06' and tail[-2:] == b'\0\0', 'exact complete ZIP EOF')
    archive = zipfile.ZipFile(path)
    try:
        members = archive.infolist()
        names = [m.filename for m in members]
        need(len(set(names)) == len(names) and set(names) == {m['path'] for m in expected['members']},
             'every exact original ZIP member')
        for member in members:
            fixed = next(m for m in expected['members'] if m['path'] == member.filename)
            p = PurePosixPath(member.filename)
            need(p.as_posix() == member.filename and not p.is_absolute() and '..' not in p.parts
                 and not member.is_dir() and member.file_size == fixed['bytes']
                 and member.external_attr >> 16 == fixed['archive_mode'], 'exact original member path, size and mode')
        need(identity(path) == before, 'whole ZIP remains unchanged before streaming')
    except BaseException:
        archive.close()
        raise
    return archive, before


class GitHub:
    def __init__(self, lock, repository, output, token):
        self.lock, self.output = lock, output
        self.api = 'https://api.github.com/repos/' + lock['repository']
        source = repository / lock['redirect_source']['path']
        complete_file(source, lock['redirect_source'])
        raw = source.read_bytes()
        (output / 'fixed-redirect-source.py').write_bytes(raw)
        common = load(raw, source, 'original2829_fixed_redirect_policy')
        self.opener = urllib.request.build_opener(common.Redirect())
        self.headers = {'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
                        'User-Agent': 'HeptaTorch-complete-original2829/1'}
        if token:
            self.headers['Authorization'] = 'Bearer ' + token
        run = self.document('/actions/runs/' + str(lock['run_id']), 'original-run.json')
        need(run['id'] == lock['run_id'] and run['run_attempt'] == lock['attempt']
             and run['head_sha'] == lock['head_sha'] and run['status'] == 'completed'
             and run['conclusion'] == 'success' and run['repository']['full_name'] == lock['repository'],
             'exact completed original source transport run')
        listing = self.document('/actions/runs/' + str(lock['run_id']) + '/artifacts?per_page=100',
                                'original-artifacts.json')
        need(listing['total_count'] == len(listing['artifacts']) == 7, 'all seven original artifacts')
        by_id = {r['id']: r for r in listing['artifacts']}
        need(set(by_id) == {r['id'] for r in lock['artifacts']}, 'exact full original artifact population')
        for row in lock['artifacts']:
            actual = by_id[row['id']]
            need(actual['name'] == row['name'] and actual['size_in_bytes'] == row['bytes']
                 and actual['digest'] == 'sha256:' + row['sha256'] and actual['expired'] is False
                 and actual['workflow_run']['id'] == lock['run_id']
                 and actual['workflow_run']['head_sha'] == lock['head_sha']
                 and actual['archive_download_url'] == self.api + '/actions/artifacts/' + str(row['id']) + '/zip',
                 'every original artifact length, digest, endpoint and current retention')

    def document(self, relative, name):
        request = urllib.request.Request(self.api + relative, headers=self.headers)
        with self.opener.open(request, timeout=60) as response:
            need(response.status == 200, 'complete GitHub authority response')
            raw = response.read(4 * (1 << 20) + 1)
        need(len(raw) <= 4 * (1 << 20), 'whole bounded authority document')
        value = json.loads(raw)
        (self.output / name).write_bytes(raw)
        return value

    def fetch(self, row):
        target = self.output / 'cache' / row['local_name']
        need(not target.exists(), 'one fresh download of this exact artifact')
        request = urllib.request.Request(self.api + '/actions/artifacts/' + str(row['id']) + '/zip',
                                         headers=self.headers)
        count, digest = 0, hashlib.sha256()
        with self.opener.open(request, timeout=60) as response, target.open('xb') as stream:
            need(response.status == 200, 'complete original artifact response')
            length = response.headers.get('Content-Length')
            need(length is None or int(length) == row['bytes'], 'complete advertised original ZIP length')
            while block := response.read(1 << 20):
                count += len(block)
                need(count <= row['bytes'], 'no additional ZIP bytes')
                stream.write(block)
                digest.update(block)
            host = urllib.parse.urlparse(response.geturl()).hostname
        need(count == row['bytes'] and digest.hexdigest() == row['sha256'], 'every downloaded original ZIP byte')
        target.chmod(0o644)
        complete_file(target, row)
        save(self.output / (row['local_name'] + '.download.json'), dict(artifact_id=row['id'],
            bytes=count, sha256=digest.hexdigest(), final_response_host=host,
            authorization_or_signed_redirect_retained=False))
        return target, True


class Parts(io.RawIOBase):
    def __init__(self, index_raw, rows, provider, output):
        self.index_raw, self.index, self.rows = index_raw, json.loads(index_raw), rows
        self.provider, self.output = provider, output
        self.at, self.current, self.archive = 0, None, None
        self.full_hash, self.full_bytes, self.proof = hashlib.sha256(), 0, []
        offset = 0
        need(len(rows) == len(self.index['parts']) == 6, 'six complete fixed XZ transport parts')
        for number, part in enumerate(self.index['parts'], 1):
            need(type(part['index']) is int and type(part['offset']) is int and type(part['bytes']) is int
                 and part['index'] == number and part['offset'] == offset and part['bytes'] > 0,
                 'exact ordered part indices and contiguous byte ranges')
            offset += part['bytes']
        need(offset == self.index['archive']['bytes'], 'all declared compressed bytes')

    def readable(self):
        return True

    def seekable(self):
        return False

    def close(self):
        if self.current is not None:
            self.current.close()
        if self.archive is not None:
            self.archive.close()
        super().close()

    def begin(self):
        if self.at == len(self.rows):
            need(self.full_bytes == self.index['archive']['bytes']
                 and self.full_hash.hexdigest() == self.index['archive']['sha256'], 'whole original XZ byte identity')
            return False
        row, part = self.rows[self.at], self.index['parts'][self.at]
        self.path, self.owned_cache = self.provider(row)
        need(type(self.owned_cache) is bool, 'explicit private-download cache ownership')
        self.archive, self.physical = zip_members(self.path, row)
        need(self.archive.read('transport-index.json') == self.index_raw, 'whole identical original index in every part')
        info = self.archive.getinfo('complete-validation2829.part')
        need(info.file_size == part['bytes'] and info.external_attr >> 16 == 0o100644,
             'whole original compressed member length and mode')
        self.current = self.archive.open(info)
        self.part_hash, self.part_bytes = hashlib.sha256(), 0
        return True

    def finish(self):
        part, row = self.index['parts'][self.at], self.rows[self.at]
        self.current.close()
        self.archive.close()
        need(self.part_bytes == part['bytes'] and self.part_hash.hexdigest() == part['sha256']
             and identity(self.path) == self.physical, 'whole part SHA, ZIP CRC/EOF and unchanged original file')
        receipt = dict(index=part['index'], offset=part['offset'], bytes=self.part_bytes,
            sha256=self.part_hash.hexdigest(), artifact=row, complete_zip_identity=self.physical,
            all_member_CRC_EOF_verified=True, source='fixed GitHub artifact bytes',
            fresh_Library_materialization_claimed=False, temporary_download_cache_retired=self.owned_cache)
        save(self.output / ('part-%02d.complete.json' % part['index']), receipt)
        self.proof.append(receipt)
        if self.owned_cache:
            need(self.path.parent == self.output / 'cache', 'only this fresh private download cache can be retired')
            self.path.unlink()
        self.at += 1
        self.current, self.archive = None, None
        print(json.dumps(dict(stage='complete-original-part', part=part['index'], compressed_bytes=self.full_bytes)), flush=True)

    def read(self, size=-1):
        need(type(size) is int and 0 <= size <= 4 * (1 << 20), 'bounded compressed stream read')
        result = bytearray()
        while len(result) < size:
            if self.current is None and not self.begin():
                break
            raw = self.current.read(size - len(result))
            if not raw:
                self.finish()
                continue
            self.part_hash.update(raw)
            self.part_bytes += len(raw)
            self.full_hash.update(raw)
            self.full_bytes += len(raw)
            result.extend(raw)
        return bytes(result)


def restore_tar(decoded, target, pins, directories):
    need(target.resolve() == target and not target.exists(), 'fresh canonical validation tree')
    target.mkdir()
    files, seen_dirs, root_seen, directory_modes = {}, set(), False, {}
    with tarfile.open(fileobj=decoded, mode='r|') as archive:
        for member in archive:
            name = member.name
            relative = PurePosixPath(name)
            need(relative.as_posix() == name and not relative.is_absolute() and '..' not in relative.parts,
                 'canonical original TAR path')
            if member.isdir() and name == '.':
                need(not root_seen and member.mode == 0o755 and member.size == 0, 'one exact original root marker')
                root_seen = True
                target.chmod(member.mode)
                directory_modes['.'] = member.mode
                continue
            if member.isdir():
                need(name in directories and name not in seen_dirs and 0 <= member.mode <= 0o777 and member.size == 0,
                     'one complete declared directory and mode')
                (target / name).mkdir(parents=True, exist_ok=True)
                (target / name).chmod(member.mode)
                seen_dirs.add(name)
                directory_modes[name] = member.mode
                continue
            need(member.isfile() and name in pins and name not in files, 'every complete original regular file exactly once')
            fixed = pins[name]
            mode = int(fixed['mode'], 8) & 0o777
            need(member.size == fixed['size'] and member.mode == mode, 'whole original file length and mode')
            path = target / name
            need(path.resolve() == path and path.is_relative_to(target), 'confined canonical file before creation')
            path.parent.mkdir(parents=True, exist_ok=True)
            digest, git, count = hashlib.sha256(), hashlib.sha1(b'blob ' + str(member.size).encode() + b'\0'), 0
            with archive.extractfile(member) as source, path.open('xb') as stream:
                while block := source.read(1 << 20):
                    stream.write(block)
                    digest.update(block)
                    git.update(block)
                    count += len(block)
            path.chmod(mode)
            need(count == fixed['size'] and git.hexdigest() == fixed['sha'], 'every byte equals its original Git blob')
            files[name] = dict(bytes=count, sha256=digest.hexdigest(), git_blob_sha1=git.hexdigest(), mode=mode)
    while decoded.read(1 << 20):
        pass
    need(root_seen and set(files) == set(pins) and seen_dirs == set(directories), 'complete root, directories and file population')
    return files, directory_modes


def run(repository, output, token, local):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'Python -I -S -B')
    output = output.absolute()
    need(output.resolve() == output and not output.exists(), 'new independent complete restoration result')
    output.mkdir(parents=True)
    (output / 'cache').mkdir()
    report = dict(status='RUNNING', native_executed=False, Torch_executed=False,
                  numerical_qualification_transferred=False, full_original35_qualified=False)
    error = None
    try:
        lock_raw = (HERE / 'inputs.json').read_bytes()
        index_raw = (HERE / 'transport-index.json').read_bytes()
        lock, index = json.loads(lock_raw), json.loads(index_raw)
        need(lock['schema'] == 'heptatorch.original2829.fixed-hosted-transport.v1'
             and lock['files'] == index['original_files'] == 2829
             and lock['original_bytes'] == index['original_bytes'] == 708963896
             and lock['source_commit'] == index['source_commit'] == 'a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a'
             and lock['source_tree'] == index['source_tree'] == '1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544'
             and sha(index_raw) == '2c048590b2f7dd21179829a3803f85c54bc92845f852da511a381d4411553b6f',
             'whole fixed source tree, transport index and unchanged denominators')
        (output / 'inputs.json').write_bytes(lock_raw)
        (output / 'transport-index.json').write_bytes(index_raw)
        if local is None:
            client = GitHub(lock, repository.resolve(strict=True), output, token)
            provider = client.fetch
        else:
            root = local.resolve(strict=True)
            need(root != output and not root.is_relative_to(output), 'read-only fixed ZIP source is separate from output')
            provider = lambda row: (root / row['local_name'], False)
        summary, owned = provider(lock['artifacts'][0])
        archive, summary_identity = zip_members(summary, lock['artifacts'][0])
        with archive:
            for member in lock['artifacts'][0]['members']:
                raw = archive.read(member['path'])
                need(len(raw) == member['bytes'] and sha(raw) == member['sha256'], 'every complete original summary member')
                path = output / 'original-summary' / member['path']
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
                path.chmod(member['archive_mode'] & 0o777)
        need(identity(summary) == summary_identity, 'summary unchanged through all complete member reads')
        authority = output / 'original-summary/summary'
        need((authority / 'transport-index.json').read_bytes() == index_raw, 'summary retains the identical original transport index')
        reader_path = authority / 'validation_inputs.py'
        reader_raw = reader_path.read_bytes()
        need(sha(reader_raw) == '24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a',
             'whole unchanged original validation input reader')
        reader = load(reader_raw, reader_path, 'original2829_unchanged_inventory_reader')
        manifest_raw = (authority / 'frozen-validation-tree.json').read_bytes()
        need(sha(manifest_raw) == '95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd',
             'whole unchanged original Git tree manifest')
        manifest = json.loads(manifest_raw)
        pins = reader.verify_manifest(manifest)
        directories = {r['path'] for r in manifest['entries'] if r['type'] == 'tree'}
        with Parts(index_raw, lock['artifacts'][1:], provider, output) as compressed:
            with lzma.LZMAFile(compressed, 'rb') as decoded:
                files, directory_modes = restore_tar(decoded, output / 'validation-source', pins, directories)
        need(compressed.at == 6 and compressed.current is None and len(files) == 2829
             and sum(r['bytes'] for r in files.values()) == 708963896, 'all six parts, complete XZ EOF and all original files')
        _, matched, original = reader.inventory(output / 'validation-source')
        need(not original['missing'] and not original['mismatched'] and len(matched) == 2829,
             'unchanged original reader accepts every physical restored file')
        need((HERE / 'inputs.json').read_bytes() == lock_raw and (HERE / 'transport-index.json').read_bytes() == index_raw,
             'all original transport declarations remain unchanged')
        report.update(status='PASS_ALL_ORIGINAL2829_ARTIFACT_BYTES_AND_UNCHANGED_INVENTORY', files=files,
            directory_modes=directory_modes,
            file_count=len(files), original_bytes=708963896, archive=index['archive'], parts=compressed.proof,
            original_inventory=original, source_commit=reader.COMMIT, source_tree=reader.TREE,
            local_fixed_zip_source=local is not None, fresh_Library_materialization_claimed=False)
    except BaseException as exc:
        message = str(exc)
        error = dict(type=type(exc).__name__, message=message if 'http' not in message.lower() else 'URL-bearing transport detail redacted')
        report.update(status='FAIL_ORIGINAL2829_ATTEMPT_RETAINED', error=error)
    finally:
        save(output / 'report.json', report)
        print(json.dumps({k: report[k] for k in ('status', 'native_executed', 'Torch_executed', 'full_original35_qualified')}), flush=True)
    return 1 if error else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--local-fixed-zips', type=Path)
    args = parser.parse_args()
    raise SystemExit(run(args.repository, args.output, os.environ.pop('HEPTATORCH_ARTIFACT_TOKEN', ''), args.local_fixed_zips))
