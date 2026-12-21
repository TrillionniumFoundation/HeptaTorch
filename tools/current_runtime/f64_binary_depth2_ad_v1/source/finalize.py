"""Freeze the complete publication file table after the successful public entry."""
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path
import stat

P = Path(__file__).resolve().parent
Q = P / 'repository/tools/current_runtime/f64_binary_depth2_ad_v1'
V = Path('/tmp/HeptaTorch-f64-depth2-public-record-verify-v1')


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def main():
    rows = []
    for scope in ('entry-seal-control-v1', 'entry-record-verify-control-v1'):
        for path in sorted((P / scope).iterdir()):
            raw = path.read_bytes(); name = 'evidence/' + scope + '/' + path.name
            put(Q / name, raw); rows.append({'path': name, **pin(raw)})
    for name in ('report.json', 'input-identities.json'):
        raw = (V / name).read_bytes()
        destination = name if len(raw) < 100000 else name + '.xz.b64'
        encoded = raw if destination == name else base64.b64encode(lzma.compress(raw, preset=1)) + b'\n'
        name = 'evidence/record-verification/' + destination
        put(Q / name, encoded)
        rows.append({'path': name, **pin(encoded), 'decoded': pin(raw),
                     'encoding': 'raw' if destination == (V / destination).name and encoded == raw else 'base64-xz'})
    put(Q / 'evidence/record-verification/index.json', enc(rows))
    publication = {
        'schema': 'heptatorch.f64-depth2.publication.v1',
        'status': 'ACTUAL_PUBLIC_ENTRY_AND_COMPLETE_EXECUTION_RECORD_VERIFIED',
        'namespace': 'tools/current_runtime/f64_binary_depth2_ad_v1',
        'public_entry_report': pin((Q / 'evidence/public-entry/report.json').read_bytes()),
        'public_entry_terminal': pin((Q / 'evidence/public-entry/terminal.json').read_bytes()),
        'public_entry_elapsed_seconds': 13.289818634999392,
        'all_main_archive_originals_compared': 2919, 'all_main_archive_bytes_compared': 231977115,
        'actual_execution_files_recoverable': 3081, 'actual_execution_bytes_recoverable': 278319965,
        'record_verifier_report': pin((V / 'report.json').read_bytes()),
        'public_entry_original_input_manifest_unchanged': True,
        'later_added_publication_records_do_not_claim_prior_execution': True,
        'base_commit': '77427ff2510085309cccd7bf6a6d4e9ff63a3379',
        'only_new_namespace': True, 'native_executed_by_public_entry': False,
        'compiler_executed_by_public_entry': False, 'Torch_executed_by_public_entry': False,
        'source33_qualified': False, 'original35_qualified': False,
        'default_promoted': False, 'full_rewrite_complete': False,
    }
    put(Q / 'PUBLICATION.json', enc(publication))
    observation = {
        'scope': 'publication metadata preparation; not numerical execution',
        'transport': 'exec_command stdin Python source', 'chunk_id': '6dc530',
        'actual_exit_code': 1, 'actual_wall_time_seconds': 0.243670437,
        'actual_diagnostic': "SyntaxError: ':' expected after dictionary key",
        'source_line': 17,
        'cause': "missing : True after later_added_publication_records_do_not_claim_prior_execution",
        'python_compilation_failed_before_any_statement_executed': True,
        'native_or_Torch_executed': False,
        'record_type': 'observation transcribed from the actual tool response; not a replacement raw process stream',
        'corrected_source': 'finalize.py',
    }
    put(Q / 'evidence/publication-preparation-syntax-error.json', enc(observation))
    put(Q / 'source/finalize.py', Path(__file__).read_bytes())
    prepared = []
    for path in sorted(Q.rglob('*')):
        if not path.is_file():
            continue
        s = path.lstat(); assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
        raw = path.read_bytes()
        prepared.append({'index': len(prepared),
                         'path': path.relative_to(P / 'repository').as_posix(),
                         'relative_path': path.relative_to(Q).as_posix(),
                         'source_path': str(path), 'mode': '100755' if s.st_mode & 0o111 else '100644',
                         **pin(raw), 'git_blob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(),
                         'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]})
    put(P / 'prepared-rows.json', enc(prepared))
    tree_map = {}
    for row in prepared:
        current = tree_map
        parts = row['relative_path'].split('/')
        for component in parts[:-1]:
            current = current.setdefault(component, {})
        current[parts[-1]] = (row['mode'], row['git_blob'])
    tree_rows = []
    def make_tree(node, name=''):
        entries = []
        for key, value in node.items():
            mode, digest = ('40000', make_tree(value, name + key + '/')) if isinstance(value, dict) else value
            entries.append((key, mode, digest))
        entries.sort(key=lambda x: (x[0] + ('/' if x[1] == '40000' else '')).encode())
        raw = b''.join(mode.encode() + b' ' + key.encode() + b'\0' + bytes.fromhex(digest) for key, mode, digest in entries)
        digest = hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        tree_rows.append({'path': name.rstrip('/'), 'sha': digest,
                          'entries': [{'path': key, 'mode': mode, 'type': 'tree' if mode == '40000' else 'blob', 'sha': oid}
                                      for key, mode, oid in entries]})
        return digest
    expected = make_tree(tree_map)
    put(P / 'expected-trees.json', enc(tree_rows))
    report = {'status': 'PASS_PUBLICATION_ROWS_FROZEN', 'files': len(prepared),
              'bytes': sum(row['bytes'] for row in prepared), 'rows': pin(enc(prepared)),
              'namespace_tree': expected, 'namespace': publication['namespace']}
    put(P / 'prepared-report.json', enc(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
