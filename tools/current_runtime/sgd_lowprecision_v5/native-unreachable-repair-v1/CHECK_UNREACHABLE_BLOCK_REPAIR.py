#!/usr/bin/env python3
"""Change only an unreachable block in the uniquely refused helper probe."""
import hashlib
import json
from pathlib import Path
import re
import resource
import subprocess
import time

HERE = Path(__file__).resolve().parent
OLD = HERE / 'function-diagnostic-v1/case-11.hepta'
OUT = HERE / 'unreachable-block-diagnostic-v1'
TOOL = Path('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/native/result/cold/toolchain/stack-module-compiler')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def put(name, raw):
    with (OUT / name).open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete output')
    need((OUT / name).read_bytes() == raw, 'whole readback')


def limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))


def main():
    need(not OUT.exists(), 'new repair diagnostic identity')
    OUT.mkdir()
    original = OLD.read_bytes()
    planned = json.loads((HERE / 'function-diagnostic-v1/FROZEN_CASES.json').read_bytes())['cases'][11]
    need(planned['function'] == 'r57_sgd_lowp_node_valid_v5' and pin(original) == {k: planned['source'][k] for k in ('bytes', 'sha256', 'git_blob_sha')}, 'exact original refused helper')
    previous = json.loads((HERE / 'function-diagnostic-v1/case-11.TERMINAL.json').read_bytes())
    need(previous['exit_code'] == 2 and previous['stdout']['bytes'] == 0 and previous['stderr']['bytes'] == 0, 'preserved actual compiler refusal')
    text = original.decode()
    match = re.search(r'^block old\([^\n]*\)\n(?:(?!^block ).*\n)*?(?=^block )', text, re.M)
    need(match is not None, 'one old block')
    removed = match.group(0)
    need(text.count(removed) == 1 and len(re.findall(r'\bold\(', text)) == 1, 'old block has no incoming edges or entry reference')
    need('entry(start)' in text and 'jump extended(s,node,dtype,role,rank)' in text, 'fixed original reachable entry')
    after = text[:match.start()] + text[match.end():]
    need(after[:match.start()] + removed + after[match.start():] == text, 'complete single-block inverse')
    tool = TOOL.read_bytes()
    need(pin(tool)['sha256'] == 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f', 'original compiler')
    relation = {'schema': 'heptatorch.lowp015.node-valid.unreachable-block-repair.v1', 'before': pin(original), 'after': pin(after.encode()), 'before_utf8': text, 'after_utf8': after, 'removed_block_utf8': removed, 'removed_offset': match.start(), 'no_incoming_edges_or_entry_reference': True, 'all_reachable_blocks_and_operations_byte_identical': True, 'whole_inverse': True, 'original_failed_identity_reexecuted': False}
    put('SOURCE_RELATION.json', encode(relation))
    put('candidate.hepta', after.encode())
    start = time.monotonic()
    result = subprocess.run([str(TOOL)], input=after.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=OUT, env={'PATH': ''}, timeout=10, preexec_fn=limits)
    put('stdout.original', result.stdout)
    put('stderr.original', result.stderr)
    report = {'schema': 'heptatorch.lowp015.node-valid.actual-repaired-probe.v1', 'status': 'PASS_EXACT_UNREACHABLE_BLOCK_REPAIR' if result.returncode == 0 and not result.stderr else 'FAIL_REPAIRED_PROBE', 'exit_code': result.returncode, 'stdout': pin(result.stdout), 'stderr': pin(result.stderr), 'dual_EOF': True, 'normal_wait': True, 'elapsed_seconds': time.monotonic() - start, 'source_relation': pin(encode(relation)), 'new_runtime_compilation_or_link': False, 'original_failed_helper_reexecuted': False, 'native_application_executed': False}
    need(OLD.read_bytes() == original and TOOL.read_bytes() == tool, 'original complete inputs unchanged')
    put('REPORT.json', encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)
    return int(report['status'] != 'PASS_EXACT_UNREACHABLE_BLOCK_REPAIR')


if __name__ == '__main__':
    raise SystemExit(main())
