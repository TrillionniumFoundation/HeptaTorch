#!/usr/bin/env python3
"""Create and fully read back immutable Git blobs; never change a ref or commit."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
DESTINATION = 'reports/rankn_clone_retain_grad_common2662_v1/'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated whole immutable-blob publication')
    root = args.package.resolve(strict=True)
    restoration = json.loads((root / 'archive-readback-original.json').read_bytes())
    need(restoration['status'] == 'PASS_COMPLETE_COMMON2662_CLONE720_ARCHIVE_RESTORATION', 'full original restoration precedes upload')
    journal = root / 'upload-journal'
    journal.mkdir(exist_ok=True)
    paths = [path for path in sorted(root.iterdir()) if path.is_file() and
             ('.base64-part' in path.name or path.name in
              {'README.md', 'collect.py', 'basis-collect.py', 'pack.py', 'read_originals.py', 'upload_blobs.py', 'archive-source-derivation.json',
               'archive-index.json', 'qualification-original.json', 'archive-readback-original.json',
               'reader-process.json', 'reader-stdout.bin', 'reader-stderr.bin'})]
    need(len(paths) >= 12, 'all complete publication artifacts')

    def create(name, raw):
        request = journal / (name + '.request.json')
        expected = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        payload = dict(encoding='base64', content=base64.b64encode(raw).decode())
        encoded = (json.dumps(payload, separators=(',', ':')) + '\n').encode()
        if request.exists():
            need(request.read_bytes() == encoded, 'unchanged exact immutable blob request on resume')
        else:
            request.write_bytes(encoded)
        receipt = journal / (name + '.receipt.json')
        if receipt.exists():
            previous = json.loads(receipt.read_bytes())
            need(previous['git_blob'] == expected and previous['original'] == pin(raw), 'exact prior immutable object')
            blob = expected
        else:
            argv = ['gh', 'api', '--method', 'POST', 'repos/' + REPOSITORY + '/git/blobs', '--input', str(request)]
            result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=180, check=False)
            (journal / (name + '.create-stdout.bin')).write_bytes(result.stdout)
            (journal / (name + '.create-stderr.bin')).write_bytes(result.stderr)
            need(result.returncode == 0, 'Git blob creation terminal exit0; original failure streams retained')
            blob = json.loads(result.stdout)['sha']
            need(blob == expected, 'actual immutable Git object digest')
        result = subprocess.run(['gh', 'api', 'repos/' + REPOSITORY + '/git/blobs/' + blob],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=180, check=False)
        need(result.returncode == 0 and not result.stderr, 'entire immutable Git blob readback terminal0')
        remote = json.loads(result.stdout)
        need(remote['encoding'] == 'base64' and remote['sha'] == blob, 'complete Git blob response identity')
        restored = base64.b64decode(''.join(remote['content'].splitlines()), validate=True)
        need(restored == raw and remote['size'] == len(raw), 'every complete original remote Git byte')
        proof = dict(git_blob=blob, original=pin(raw), complete_remote_byte_equality=True,
                     refs_changed=False, commits_created=False)
        if receipt.exists():
            need(json.loads(receipt.read_bytes()) == proof, 'previous full readback receipt agrees')
        else:
            receipt.write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
        return blob

    files = []
    for index, path in enumerate(paths):
        need(not path.is_symlink(), 'ordinary complete publication file')
        raw = path.read_bytes()
        blob = create('file-%03d' % index, raw)
        need(path.read_bytes() == raw, 'entire local publication file unchanged after Git readback')
        files.append(dict(path=DESTINATION + path.name, local_path=str(path), **pin(raw), git_blob=blob, blob=blob))
        with (journal / 'progress.jsonl').open('a') as stream:
            stream.write(json.dumps(files[-1], sort_keys=True) + '\n')
        print(json.dumps(dict(uploaded=index + 1, planned=len(paths), file=path.name, git_blob=blob)), flush=True)
    value = dict(schema='heptatorch.clone720.common-complete-qualification-publication.v1',
        status='COMPLETE_NATIVE_PURE_AND_READER_NEGATIVES_ORIGINALS_READY_FOR_ROOT_PUBLICATION',
        runtime_qualified=True, image='common2662', files=files,
        complete_original_files=restoration['complete_original_files'],
        complete_original_bytes=restoration['complete_original_bytes'],
        raw_owner_cas_archived=False, original_common_terminals_preserved=True,
        whole_remote_git_byte_readback=True, refs_changed=False, commits_created=False,
        full_pytorch_rewrite_complete=False, common_image_qualified=True, previous_image_qualification_transferred=False)
    raw = (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()
    map_blob = create('publication-map', raw)
    path = root / 'publication-map-created.json'
    if path.exists():
        need(path.read_bytes() == raw, 'immutable publication map unchanged on resume')
    else:
        path.write_bytes(raw)
    result = dict(map_blob=map_blob, map_path=str(path), files=len(files),
                  complete_original_files=restoration['complete_original_files'],
                  complete_original_bytes=restoration['complete_original_bytes'])
    result_path = root / 'publication-result.json'
    if not result_path.exists():
        result_path.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
