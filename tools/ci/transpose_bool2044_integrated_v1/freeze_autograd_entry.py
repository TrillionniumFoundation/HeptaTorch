#!/usr/bin/env python3
"""Bind the unchanged fixed4/fixed12 gates to one actual Bool2044 ELF.

The caller first runs the complete original15-source derivation. This program
only reads those exact fifteen sources and nine fixed reference/reader sources.
It changes explicit source/ELF/reader pins, writes new isolated source roots,
and never executes a candidate, imports Torch, or changes numerical predicates.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

SOURCE = '7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
SOURCE_BYTES = 6413558
PARENT_SOURCE = 'c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26'
PARENT_ELF = '97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349'
PARENT_RUNTIME = {
  "fixed4/qualify.py": {
    "bytes": 15340,
    "sha256": "0dd1aa6efa5abd1902e7b5f673be8e15e91880f7a35aac29955ae71a2ae1420b",
    "git_blob_sha1": "08c280e765d4a10414c82b2851eb28d4525708ae"
  },
  "fixed4/support/native.py": {
    "bytes": 11299,
    "sha256": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "git_blob_sha1": "43e2febb29e8934b90752ac278585158f385f4e1"
  },
  "fixed4/support/observer.py": {
    "bytes": 6156,
    "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "git_blob_sha1": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e"
  },
  "fixed4/support/arena.py": {
    "bytes": 7010,
    "sha256": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
    "git_blob_sha1": "7aa2fdc71ebb4edb3bd5bd99a04ec60ce4d30579"
  },
  "fixed4/support/wire/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "git_blob_sha1": "89bae4e52991554e40824eb4abdafe2f6f9a29b7"
  },
  "fixed4/support/wire/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "git_blob_sha1": "be3c2f608bea3971be3e0bd72a1322f5f64f2106"
  },
  "fixed4/original-audit-memory.py": {
    "bytes": 2296,
    "sha256": "826fe2e4a18cab011225aa62114c992f0ecaa2b0113da5a748b642026a165891",
    "git_blob_sha1": "b617d96d80d2196da073db834e1f98db0e2cd0ef"
  },
  "fixed4/support-lineage.json": {
    "bytes": 1519,
    "sha256": "9989b2244a9fcf5e01aefaccefff4599605d2fb0b25705a600b8dc7e8e4c2df0",
    "git_blob_sha1": "cf498b56766d622b2347932c1515ddae05d19f95"
  },
  "boundary12/qualify.py": {
    "bytes": 21666,
    "sha256": "858789cfbbf087ca97c3ff26e7ddec9adc758d264dda5b6d9595954e1e24c8fe",
    "git_blob_sha1": "81a11bdf8987fd2e7bfa0b97d64c98155b067831"
  },
  "boundary12/projection.py": {
    "bytes": 3194,
    "sha256": "fd20330d2f3145ec0e52a7af27836a248031aeefff86dd5e97d72b84138589d9",
    "git_blob_sha1": "13926ebfc2320d3b51c85a4167840f7664dc6bb7"
  },
  "boundary12/reader_support.py": {
    "bytes": 2671,
    "sha256": "e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191",
    "git_blob_sha1": "0f0d6cdd93a1ea70bc9fd4c35c28bd5a995a3feb"
  },
  "boundary12/replay_transport.py": {
    "bytes": 2984,
    "sha256": "20584453d0804f411bf9267832d35abd0201f11196eeb64d3ed1088f6f36d779",
    "git_blob_sha1": "0294f98b2ef0e94e55b35fe112f035f5d872d391"
  },
  "boundary12/replay.py": {
    "bytes": 13340,
    "sha256": "11ffd2b1f7e3abdf500b8dd15bde348a276155ec4ed3835fe55dc01dd9c36c05",
    "git_blob_sha1": "427f0bc4117336acc52de2a926befd82cac5c347"
  },
  "boundary12/fixed-layout-boundary-plan.json": {
    "bytes": 12697,
    "sha256": "c2eadb3c079d77a37f6d4e4688349836daf9820d2eccd366c0eab15706619584",
    "git_blob_sha1": "ba2659a96b2445aceae36343cc621023d7d8eefe"
  },
  "boundary12/actual-reference12.jsonl": {
    "bytes": 420122,
    "sha256": "284da2cbc29d2e281c077741d925f9e6156dffdf190fa7b2d85c43d39c3c60eb",
    "git_blob_sha1": "26ba4ad8a920d5b5339491d977738a288e7b135f"
  }
}
PARENT_REFERENCE = {
  "collect.py": {
    "bytes": 8202,
    "sha256": "4a165e62153a09b28b17f697aedd39f3007d99784dc17f266bdd15ba5b4c5669",
    "git_blob_sha1": "95faff2c38e4899de5cc78213ec5efe559985a81"
  },
  "fixed-four-plan.json": {
    "bytes": 24470,
    "sha256": "3a6744e20407b6e9b3fd05d073a9a06e7bb5929b15216412b581d87182bc6173",
    "git_blob_sha1": "bcd45dddb4feabc5040fa24fb6b37725bad8e93b"
  },
  "reference-observer.py": {
    "bytes": 12583,
    "sha256": "496bfcb4bea108c4694be7b0ee4c4ea40390bb41ccd581e33e4f0036b2e6e3d8",
    "git_blob_sha1": "dcaaa07a1463b15bebfb93aaaaed49a59f0e2b3e"
  },
  "reference.py": {
    "bytes": 4570,
    "sha256": "c33be2569256c4c057e0a78f5b585a187b66809b490586e268e23caeafb8b038",
    "git_blob_sha1": "97150ea315f88e9bb039c70c48152c5d832da80e"
  },
  "reference_support.py": {
    "bytes": 5224,
    "sha256": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f",
    "git_blob_sha1": "0c14565aa4842c361555c4f6b14eda2b330ae2e4"
  },
  "reader_support.py": {
    "bytes": 2671,
    "sha256": "e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191",
    "git_blob_sha1": "0f0d6cdd93a1ea70bc9fd4c35c28bd5a995a3feb"
  },
  "native_records.py": {
    "bytes": 11539,
    "sha256": "c71f5b2ac3ed8667bdaca1ec4ade242966bc7db1dc703f2684af1a1512a30780",
    "git_blob_sha1": "d1821d0cdffd416f4a1daa36afb1eac99ef16e93"
  },
  "reference_records.py": {
    "bytes": 16356,
    "sha256": "54d05b4ddc9bbc3af0e2bce44ea768765ceecbf0ddf6495f27ee0b6af4d0316d",
    "git_blob_sha1": "2c4577c947bf3934a6d7052088beb6367840c2f0"
  },
  "compare-reference.py": {
    "bytes": 18357,
    "sha256": "67695e82e861b0313e6852056b99e51de988eca82d610980bc4b0654439db10d",
    "git_blob_sha1": "39ff49a224f8282b2907c848b8e62253a533e66e"
  }
}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def signature(row):
    return [row.st_dev, row.st_ino, row.st_size, row.st_mode,
            row.st_mtime_ns, row.st_ctime_ns, row.st_nlink, row.st_uid, row.st_gid]

def within(root, name):
    relative = PurePosixPath(name)
    need(not relative.is_absolute() and '..' not in relative.parts
         and str(relative) == name, ('canonical input name', name))
    path = root.joinpath(*relative.parts)
    need(path.parent.resolve(strict=True).is_relative_to(root), ('input parent', name))
    return path

def read(path, expected, ledger):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         ('ordinary single-link source', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), 'same opened input')
        raw = stream.read(expected['bytes'] + 1)
        need(len(raw) == expected['bytes'] and stream.read(1) == b'', 'whole expected source and EOF')
        need(signature(os.fstat(stream.fileno())) == signature(before), 'unchanged opened input')
    need(signature(path.lstat()) == signature(before) and pin(raw) == expected,
         ('entire original source pin', str(path)))
    row = dict(pin=expected, physical_metadata=signature(before))
    name = str(path)
    if name in ledger:
        need(ledger[name] == row, ('original source identity unchanged', name))
    ledger[name] = row
    return raw

def write_new(path, raw):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o444)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), 0o444)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    current = path.lstat()
    need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1
         and stat.S_IMODE(current.st_mode) == 0o444 and path.read_bytes() == raw,
         ('complete new immutable source', str(path)))

def changed(before, edits):
    current = before.decode('utf-8')
    for item in edits:
        need(current.count(item['before']) == 1, ('unique complete binding', item['label']))
        current = current.replace(item['before'], item['after'], 1)
    inverse = current
    for item in reversed(edits):
        need(inverse.count(item['after']) == 1, ('unique inverse binding', item['label']))
        inverse = inverse.replace(item['after'], item['before'], 1)
    need(inverse.encode('utf-8') == before, 'complete source inverse')
    ast.parse(current)
    return current.encode('utf-8')

def top_bodies(raw):
    text = raw.decode('utf-8')
    tree = ast.parse(text)
    lines = text.splitlines(keepends=True)
    rows = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in rows, 'unique top-level source body')
            rows[node.name] = ''.join(lines[node.lineno - 1:node.end_lineno])
    return rows

def derive(runtime, reference, digest, byte_count):
    sha_literal = repr(digest)
    byte_literal = str(byte_count)
    runtime_out = dict(runtime)
    reference_out = dict(reference)
    changes = []
    def edit(group, name, declarations, allowed_bodies=()):
        before = group[name]
        after = changed(before, declarations)
        old_functions, new_functions = top_bodies(before), top_bodies(after)
        need(set(old_functions) == set(new_functions), 'entire function/class population')
        altered = [key for key in old_functions if old_functions[key] != new_functions[key]]
        need(altered == list(allowed_bodies), ('only explicit code-bound size location', name, altered))
        group[name] = after
        changes.append(dict(group='typed' if group is runtime_out else 'reference4', path=name,
            before=dict(**pin(before), text=before.decode('utf-8')),
            after=dict(**pin(after), text=after.decode('utf-8')),
            edits=declarations, changed_function_bodies=altered))
    def declaration(label, before, after):
        return dict(label=label, before=before, after=after)
    edit(runtime_out, 'fixed4/qualify.py', [
        declaration('candidate source identity', "SOURCE='" + PARENT_SOURCE + "'", "SOURCE='" + SOURCE + "'"),
        declaration('actual new cold ELF SHA', "ELF='" + PARENT_ELF + "'", 'ELF=' + sha_literal),
        declaration('actual new cold ELF bytes', 'ELF_BYTES=7860224', 'ELF_BYTES=' + byte_literal)])
    finite = pin(runtime_out['fixed4/qualify.py'])
    old_finite = PARENT_RUNTIME['fixed4/qualify.py']
    edit(runtime_out, 'boundary12/qualify.py', [
        declaration('candidate source identity', "SOURCE='" + PARENT_SOURCE + "'", "SOURCE='" + SOURCE + "'"),
        declaration('whole candidate source bytes', 'SOURCE_BYTES=6412437', 'SOURCE_BYTES=' + str(SOURCE_BYTES)),
        declaration('same actual new cold ELF SHA', "ELF='" + PARENT_ELF + "'", 'ELF=' + sha_literal),
        declaration('same actual new cold ELF bytes', 'ELF_BYTES=7860224', 'ELF_BYTES=' + byte_literal),
        declaration('entire fixed4 gate identity',
            "FIXED4_GATE=(" + str(old_finite['bytes']) + ",'" + old_finite['sha256'] + "')",
            "FIXED4_GATE=(" + str(finite['bytes']) + ",'" + finite['sha256'] + "')")])
    boundary = pin(runtime_out['boundary12/qualify.py'])
    old_boundary = PARENT_RUNTIME['boundary12/qualify.py']
    edit(runtime_out, 'boundary12/replay.py', [
        declaration('whole bound twelve gate identity',
            "'qualify.py':(" + str(old_boundary['bytes']) + ",'" + old_boundary['sha256'] + "')",
            "'qualify.py':(" + str(boundary['bytes']) + ",'" + boundary['sha256'] + "')")])
    edit(reference_out, 'native_records.py', [
        declaration('candidate source identity', "SOURCE = '" + PARENT_SOURCE + "'", "SOURCE = '" + SOURCE + "'"),
        declaration('same actual new cold ELF SHA', "ELF = '" + PARENT_ELF + "'", 'ELF = ' + sha_literal),
        declaration('whole fixed4 gate identity', "GATE = '" + old_finite['sha256'] + "'", "GATE = '" + finite['sha256'] + "'"),
        declaration('same actual new cold ELF bytes', 'len(elf) == 7860224', 'len(elf) == ' + byte_literal)
    ], allowed_bodies=('read_all',) if byte_count != 7860224 else ())
    native_reader = pin(reference_out['native_records.py'])
    old_reader = PARENT_REFERENCE['native_records.py']
    edit(reference_out, 'compare-reference.py', [
        declaration('whole bound native record reader identity',
            "'native_records.py': (" + str(old_reader['bytes']) + ", '" + old_reader['sha256'] + "')",
            "'native_records.py': (" + str(native_reader['bytes']) + ", '" + native_reader['sha256'] + "')")])
    need(len(runtime_out) == 15 and len(reference_out) == 9 and len(changes) == 5
         and sum(len(row['edits']) for row in changes) == 14, 'complete exact finite binding changes')
    need(all(runtime_out[name] == raw for name, raw in runtime.items()
             if name not in ('fixed4/qualify.py', 'boundary12/qualify.py', 'boundary12/replay.py')),
         'all other twelve original runtime/data sources unchanged')
    need(all(reference_out[name] == raw for name, raw in reference.items()
             if name not in ('native_records.py', 'compare-reference.py')),
         'all seven original official reference/custody/reader sources unchanged')
    return runtime_out, reference_out, changes

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--binary-sha256', required=True)
    parser.add_argument('--binary-bytes', type=int, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated source-only binding')
    need(re.fullmatch('[0-9a-f]{64}', args.binary_sha256) is not None
         and 0 < args.binary_bytes <= 8 << 20, 'explicit actual cold ELF identity')
    parent = args.parent.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    output = Path(os.path.abspath(args.output))
    need(output.parent.resolve(strict=True) == output.parent and not os.path.lexists(output)
         and all(not output.is_relative_to(p) and not p.is_relative_to(output)
                 for p in (parent, reference)), 'fresh independent binding output')
    ledger = {}
    runtime = {name: read(within(parent, name), expected, ledger)
               for name, expected in PARENT_RUNTIME.items()}
    need({str(p.relative_to(parent)) for p in parent.rglob('*') if p.is_file()}
         == set(PARENT_RUNTIME), 'complete original derived15 population, not repository package')
    references = {name: read(within(reference, name), expected, ledger)
                  for name, expected in PARENT_REFERENCE.items()}
    runtime_out, reference_out, changes = derive(runtime, references, args.binary_sha256, args.binary_bytes)
    parsed = []
    for group, bodies in (('typed', runtime_out), ('reference4', reference_out)):
        for name, raw in bodies.items():
            if name.endswith('.py'):
                ast.parse(raw, filename=group + '/' + name)
                parsed.append(group + '/' + name)
    output.mkdir(mode=0o700, exist_ok=False)
    for group, bodies in (('typed', runtime_out), ('reference4', reference_out)):
        for name, raw in bodies.items():
            write_new(output / group / name, raw)
        need({str(p.relative_to(output / group)) for p in (output / group).rglob('*') if p.is_file()}
             == set(bodies), ('exact complete derived source population', group))
    for name, row in list(ledger.items()):
        read(Path(name), row['pin'], ledger)
    report = dict(schema='heptatorch.bool2044.autograd-entry-binding.v1',
        status='PASS_SOURCE_BINDING_ONLY', source=dict(bytes=SOURCE_BYTES, sha256=SOURCE),
        actual_ELF=dict(bytes=args.binary_bytes, sha256=args.binary_sha256),
        original_candidate=dict(bytes=6412437, sha256=PARENT_SOURCE),
        original_ELF=dict(bytes=7860224, sha256=PARENT_ELF),
        parent_runtime=PARENT_RUNTIME, parent_reference=PARENT_REFERENCE,
        output_files={group + '/' + name: pin(raw) for group, bodies in
                      (('typed', runtime_out), ('reference4', reference_out)) for name, raw in bodies.items()},
        changed_files=changes, parsed_python=parsed, inputs=ledger,
        exact_original4=dict(cases=4, frames=118, owners=384, physical_snapshots=106,
                             common_checkpoints=98, common_snapshots=466, fields=7922),
        exact_separate12=dict(cases=12, frames=168, owners=588, checkpoints=168, snapshots=564, fields=9588),
        numeric_predicates_unchanged=True, original17_fields_unchanged=True,
        native_executed=False, Torch_executed=False, no_old_candidate_qualification_transferred=True)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    write_new(output / 'derivation.json', raw)
    print(json.dumps(dict(status=report['status'], files=len(report['output_files']),
        changed_files=[r['group'] + '/' + r['path'] for r in changes], changes=14,
        source=report['source'], actual_ELF=report['actual_ELF'],
        native_executed=False, Torch_executed=False), sort_keys=True), flush=True)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
