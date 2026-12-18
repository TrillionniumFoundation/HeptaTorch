#!/usr/bin/env python3
"""Independently read every original source-proof member without executing it."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile

PINS = {
    'archive-manifest.json': (1238, '94cd0473e4cd777e256a7b64f308410401f5554bde42279d13d8370b9aa550ea'),
    'complete-selected-functions.json': (348984, 'd51ed918ac4b9638f138642076b29a59d79a15376860c96ef17dd764957c991e'),
    'complete-source-inverse.json': (291889, '8da766fe41bf2cc1eb4167b3e908349a660a84a0ee98475d5beb3ae044f01fe5'),
    'report.json': (351893, 'c3f03e1b1d0930fa1a8d59e8ed74250e005dc5113fb1548859de48e739e1dd47'),
}

def need(value, label):
    if not value:
        raise ValueError(label)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    before = a.archive.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary whole archive')
    raw = a.archive.read_bytes()
    after = a.archive.stat()
    need(tuple(getattr(before, k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) ==
         tuple(getattr(after, k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')),
         'archive unchanged during independent whole read')
    need(pin(raw) == dict(bytes=245491, sha256='55b0067b84885a857f69b237d11f6eea231ac6c026a7b7404a47732b75bf57f0'),
         'complete original compressed bytes')
    tar_raw = gzip.decompress(raw)
    need(pin(tar_raw) == dict(bytes=1003520, sha256='dbbf4b78c68289db63404323c57333b60651f317c45b707d3110e2567d528f1c'),
         'complete uncompressed original tar')
    members = {}
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode='r:') as t:
        entries = t.getmembers()
        need(len(entries) == 4 and len({e.name for e in entries}) == 4 and
             {e.name for e in entries} == set(PINS), 'every member and no duplicate or extra')
        for e in entries:
            need(e.isfile() and e.mode == 0o644 and '/' not in e.name and e.name not in ('.','..'),
                 'regular fixed member and mode without any path escape')
            content = t.extractfile(e).read()
            need((len(content), pin(content)['sha256']) == PINS[e.name] and e.size == len(content),
                 'complete pinned member: ' + e.name)
            members[e.name] = content
    manifest, selected, inverse, report = (json.loads(members[n]) for n in
        ('archive-manifest.json','complete-selected-functions.json','complete-source-inverse.json','report.json'))
    need(manifest['schema'] == 'heptatorch.full35.actual3395.input-proof-custody.v1'
         and manifest['source_job_id'] == '1a2873c5267-774e-4277', 'fixed original observed source identity')
    for n, item in manifest['original_files'].items():
        need({k:item[k] for k in ('bytes','sha256')} == pin(members[n]), 'every original file matches manifest')
    need(report['status'] == 'PASS_COMPLETE_ACTUAL3395_TO800_AND_FROZEN_SOURCE_INVENTORY_ONLY'
         and report['original_inputs_before'] == report['original_inputs_after']
         and len(report['original_inputs_before']) == 311, 'whole observed original source input inventory')
    need(report['all_original_68_numerical_core_bodies_exact'] is True
         and report['full33_source_gate_not_yet_executed'] is True
         and report['outer_command_route_not_yet_qualified'] is True,
         'original scope and outstanding source predicates remain explicit')
    need(inverse['whole_actual_to_original800_source_chain_verified'] is True
         and inverse['whole_forward_roundtrip_verified'] is True
         and inverse['all_68_original_numerical_bodies_byte_identical'] is True
         and inverse['functions'] == 3395 and inverse['canonical_functions'] == 800,
         'complete original textual inverse and forward records')
    need(selected['source_body_subset_is_not_route_qualification'] is True
         and len(selected['current']) == 119 and len(selected['canonical']) == 12,
         'all original selected full function bodies and their original scope')
    body_pins = {}
    for side in ('current','canonical'):
        body_pins[side] = {}
        for name, item in selected[side].items():
            body = item['body'].encode()
            need(body.startswith(('fn '+name+'(').encode()) and body.endswith(b'end\n'),
                 'complete declaration and end: ' + name)
            need(pin(body) == {k:item[k] for k in ('bytes','sha256')}, 'entire body pin: ' + name)
            body_pins[side][name] = pin(body)
    for obj in (report, inverse):
        need(obj['numerical_qualification_transferred'] is False, 'no numerical qualification inherited')
    result = dict(schema='heptatorch.full35.actual3395.independent-archive-readback.v1',
        status='PASS_ALL_FOUR_ORIGINAL_MEMBERS_AND_131_COMPLETE_FUNCTION_BODIES',
        archive=pin(raw),tar=pin(tar_raw),members={n:pin(v) for n,v in members.items()},
        complete_body_pins=body_pins,original_inputs=311,original_numerical_core_bodies=68,
        original33_source_gate_executed=False,original35_numeric_executed=False,
        outer_command_route_qualified=False,native_executed=False,Torch_executed=False,
        original_source_report_fields_preserved=True,numerical_qualification_transferred=False)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open('xb') as stream:
        stream.write((json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
    need(a.archive.read_bytes() == raw, 'complete original archive unchanged after all checks')
    print(json.dumps(dict(status=result['status'],archive=result['archive'],members=len(members),
                          bodies=sum(len(x) for x in body_pins.values()),report=pin(a.output.read_bytes()))))

if __name__ == '__main__':
    main()
