#!/usr/bin/env python3
"""Restore and fully join the exact unified2611 boundary16 original reports."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys

SOURCE = '46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
NATIVE = '499f880d7d61bcc81c8410aba3278f8b5e9b9ca871a24de9aedbbf28e38365c5'

def need(value, rule):
    if not value:
        raise ValueError(rule)

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key')
        result[key] = value
    return result

def read_json(raw):
    return json.loads(raw, object_pairs_hook=unique)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def validate(decoded):
    def raw(name):
        need(name in decoded, ('complete original present', name))
        return decoded[name]
    def doc(name):
        return read_json(raw(name))
    n = doc('native/report.json')
    p = doc('pure/report.json')
    q = doc('qualification/qualification.json')
    outer = doc('execution/report.json')
    need(n['status'] == 'PASS_RETAINED_PUBLIC_BOUNDARIES16'
         and p['status'] == 'PASS_COMPLETE_RETAINED_PUBLIC_BOUNDARIES16_RAW_REPLAY'
         and q['status'] == 'PASS_COMPLETE_UNIFIED2611_PUBLIC_BOUNDARIES16_QUALIFICATION'
         and outer['status'] == 'PASS_COMPLETE_UNIFIED2611_BOUNDARIES16_NATIVE_AND_PURE',
         'all original actual/native/pure/qualification statuses')
    need(q['source_sha256'] == SOURCE and q['native_sha256'] == NATIVE
         and q['route_constants'] == dict(retained=60024, layout=60021),
         'exact frozen2611 image and explicit old retained route')
    need(n['failures'] == p['failures'] == [] and n['results'] == p['results']
         and len(n['results']) == q['cases'] == n['cases'] == p['cases'] == 16,
         'all sixteen complete original case results')
    need(n['source_proof'] == p['source_proof'] == q['source_proof']
         and n['sources'] == p['sources'] == q['sources']
         and n['reference'] == p['reference'] == q['reference'],
         'complete original source, inverse and actual-reference joins')
    need(n['build'] == n['post_execution_build'] == p['build'] == p['post_execution_build'] == q['build'],
         'every original pre/post full build proof equals final qualification proof')
    need(q['originals']['native_report'] == identity(raw('native/report.json'))
         and q['originals']['pure_report'] == identity(raw('pure/report.json'))
         and q['originals']['native_files'] == p['original_inventory'],
         'complete native report, pure report and every original native file identity')
    need(len(p['original_inventory']) == p['complete_original_files'] == q['complete_native_files'] == 723
         and sum(v['bytes'] for v in p['original_inventory'].values()) == p['complete_original_bytes'] == q['complete_native_bytes'],
         'whole original native file census and byte denominator')
    need(len(q['originals']['pure_files']) == q['complete_pure_files'] == 27
         and sum(v['bytes'] for v in q['originals']['pure_files'].values()) == q['complete_pure_bytes'],
         'whole original pure file census and byte denominator')
    totals = dict(backwards=0, actual=0, lifetime=0, refusals=0, queries=0)
    profiles, statuses = {}, {}
    for result in n['results']:
        observed, kind = result['observation'], result['profile']
        need(result['status'] == 'PASS' and observed['all_owners_reclaimed'] is True
             and len(observed['backward']) == 4, 'all four backwards and complete reclamation per original case')
        profiles[kind] = profiles.get(kind, 0) + 1
        totals['backwards'] += 4
        if kind == 'private-intermediate':
            need(observed['private_branch_is_native_lifetime_control'] is True, 'native lifetime branch scope')
            totals['lifetime'] += 4
        else:
            need(observed['actual_differences'] == [], 'unaltered actual Torch comparison results')
            totals['actual'] += 4
        if kind != 'public-protocol-boundaries':
            continue
        b = observed['boundaries']
        need(b['internal_corrupt_rows_injected'] is False and b['malformed_stored_version_claimed'] is False,
             'no internal corrupted-row or malformed stored-Version coverage invented')
        errors = b['refusals']
        need(len(errors) == observed['public_request_errors'] == 74, 'all boundary requests preserved')
        for x, y in zip(errors[::2], errors[1::2]):
            need(x['name'] == y['name'] and x['request'] == y['request']
                 and x['mutating_clear_prefix'] is False and y['mutating_clear_prefix'] is True,
                 'same invalid request alone and after actual clear prefix')
        for value in errors:
            need(value['actual_status'] == value['expected_status'] in (1, 7)
                 and value['replies'] == 0 and value['before'] == value['after']
                 and value['all_owner_bytes_equal'] is True, 'actual full-Owner refusal')
            key = str(value['actual_status'])
            statuses[key] = statuses.get(key, 0) + 1
        for value in b['queries']:
            need(value['before'] == value['after'] and value['all_owner_bytes_equal'] is True,
                 'all successful readonly queries preserve every Owner byte')
        need(len(b['queries']) == observed['successful_readonly_query_frames'] == 3, 'all three declared queries')
        totals['refusals'] += len(errors)
        totals['queries'] += len(b['queries'])
    need(profiles == q['profile_counts'] == {'held-public-gradient':8,'private-intermediate':4,'public-protocol-boundaries':4},
         'exact original profile distribution')
    need(totals == dict(backwards=64, actual=48, lifetime=16, refusals=296, queries=12)
         and statuses == q['exact_public_status_counts'] == {'1':200,'7':96},
         'all fixed numerical, lifetime and protocol denominators recomputed')
    need(q['backwards'] == 64 and q['actual_torch_comparison_backwards'] == 48
         and q['native_lifetime_only_backwards'] == 16 and q['new_public_error_rollbacks'] == 296
         and q['successful_readonly_query_frames'] == 12, 'qualified counts agree')
    for name, expected in (('frames',856),('owner_observations',1892),('rollback_frames',488)):
        need(n[name] == p[name] == q[name] == expected
             and sum(x[name] for x in n['sessions']) == expected
             and sum(x[name] for x in p['sessions']) == expected, 'complete session counts agree')
    need(len(n['sessions']) == len(p['sessions']) == 16
         and all(x['exit_code'] == 0 and x['stdout_EOF'] is True and x['stderr_EOF'] is True for x in n['sessions']),
         'all original native children terminated at both EOFs')
    need(sum(x['complete_owner_bytes_read'] for x in p['sessions']) == p['complete_owner_bytes_read']
         == q['complete_owner_bytes_read'] == 1322553408, 'all logical Owner bytes read')
    for prefix, report in (('execution/native', 'execution/native-process.json'),
                           ('execution/pure', 'execution/pure-process.json'),
                           ('qualification/run', 'qualification/process.json'),
                           ('qualification/final-build/run', 'qualification/final-build/process.json')):
        proc = doc(report)
        status_key = 'returncode' if report == 'qualification/final-build/process.json' else 'exit_code'
        need(proc[status_key] == 0 and proc['stdout_EOF'] is True and proc['stderr_EOF'] is True
             and proc['stdout'] == identity(raw(prefix+'.stdout'))
             and proc['stderr'] == identity(raw(prefix+'.stderr'))
             and proc['stderr']['bytes'] == 0, 'whole original process termination and complete streams')
    inverse = doc('qualification/qualifier-inverse.json')
    original = base64.b64decode(inverse['original']['base64'], validate=True)
    need(identity(original) == {k:inverse['original'][k] for k in ('bytes','sha256')},
         'entire original qualifier bytes')
    complete = raw('qualification/qualify.py')
    need(identity(complete) == inverse['successor'], 'entire actually executed successor qualifier')
    text = complete.decode()
    for edit in reversed(inverse['edits']):
        need(text.count(edit['new']) == edit['count'], 'complete qualifier inverse edit cardinality')
        text = text.replace(edit['new'], edit['old'])
    need(text.encode() == original and inverse['all_numerical_owner_source_process_and_recheck_predicates_preserved'] is True,
         'entire original qualification source recovered with all original predicates')
    need(doc('qualification/final-build/proof.json') == q['build']['complete_build_recheck'], 'entire final build reader original')
    source_manifest = doc('execution/source-manifest.json')
    for path, pin in source_manifest.items():
        need(identity(raw('producer/gate/'+Path(path).name)) == pin, 'every actually executed gate source byte')
    need(q['numerical_qualification_reexecuted'] is True and q['old2504_only'] is False
         and q['unified60024_native_qualified'] is True
         and q['internally_inconsistent_row_or_stored_version_qualified'] is False,
         'same-image qualification and explicit internal-storage coverage boundary')
    return dict(status='PASS_COMPLETE_UNIFIED2611_BOUNDARIES_ORIGINAL_REPORTS_RESTORED',
                source_sha256=SOURCE, native_sha256=NATIVE, cases=16,
                actual_torch_comparison_backwards=48, native_lifetime_only_backwards=16,
                frames=856, owner_observations=1892, rollback_frames=488,
                complete_owner_bytes_read=1322553408, exact_public_status_counts=statuses,
                raw_owner_archive_included=False, whole_original_reports_restored=True,
                native_reexecuted=False, actual_torch_reexecuted=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete restoration process')
    compressed = args.bundle.read_bytes()
    bundle = read_json(compressed)
    need(bundle['schema'] == 'heptatorch.unified2611-boundaries16.complete-original-reports.v1'
         and bundle['complete_reports_without_field_projection'] is True
         and bundle['raw_owner_archive_included'] is False, 'complete original report-bundle schema and scope')
    args.output.mkdir(parents=True, exist_ok=False)
    decoded, inventory = {}, {}
    for item in bundle['originals']:
        name = item['name']
        rel = Path(name)
        need(name == rel.as_posix() and not rel.is_absolute() and '..' not in rel.parts
             and name not in decoded, 'unique safe complete original member')
        raw = gzip.decompress(base64.b64decode(item['gzip_base64'], validate=True))
        need(identity(raw) == item['identity'], 'whole original decompressed length and SHA256')
        path = args.output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        need(path.read_bytes() == raw, 'complete on-disk restored original bytes')
        decoded[name], inventory[name] = raw, item['identity']
    need(len(decoded) == bundle['files'] and sum(len(v) for v in decoded.values()) == bundle['original_bytes'],
         'complete original member census and byte sum')
    result = validate(decoded)
    need(args.bundle.read_bytes() == compressed, 'entire compressed source unchanged')
    result.update(bundle=identity(compressed), files=len(decoded), original_bytes=bundle['original_bytes'],
                  original_inventory=inventory)
    (args.output/'restoration.json').write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps({key:result[key] for key in ('status','files','original_bytes','cases')}, sort_keys=True))

if __name__ == '__main__':
    main()
