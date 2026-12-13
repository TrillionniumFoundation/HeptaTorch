#!/usr/bin/env python3
"""Validate recorded whole bytes locally; execute no remote or Tensor operation."""
from pathlib import Path
import base64, collections, hashlib, json, stat, zlib

D = Path(__file__).resolve().parent
E = D.parent / 'prereq14d17-actual'
WATCH = {}

def need(value, label):
    if not value:
        raise ValueError(label)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def read(path, expected=None):
    raw = path.read_bytes()
    if expected:
        need(len(raw) == expected['bytes'] and sha(raw) == expected['sha256'], 'whole original pin ' + str(path))
    WATCH[str(path)] = pin(raw)
    return raw

def js(raw):
    return json.loads(raw)

def emit(path, raw):
    if path.exists():
        need(path.read_bytes() == raw, 'unchanged local derived evidence ' + str(path))
    else:
        with path.open('xb') as stream:
            stream.write(raw)

def main():
    idxraw = read(D / 'small/transport-index.json', dict(bytes=12913, sha256='09bfebd87920fb64f2beca0afa6c29f59fab20a1b29cd048b75f7ccf54d61999'))
    idx = js(idxraw)
    need(len(idx['members']) == 1, 'one exact restored census')
    member = idx['members'][0]
    need(member['role'] == 'restored_pool_census' and len(member['parts']) == 37, 'original 37-part transport')
    pieces = [read(D / 'parts' / Path(row['path']).name, row) for row in member['parts']]
    encoded = b''.join(pieces)
    need(len(encoded) == member['base64_bytes'] == 2196688 and sha(encoded) == member['base64_sha256'], 'whole original base64')
    compressed = base64.b64decode(encoded, validate=True)
    need(len(compressed) == member['compressed']['bytes'] == 1647516 and sha(compressed) == member['compressed']['sha256'], 'whole original compressed bytes')
    decoder = zlib.decompressobj()
    raw = decoder.decompress(compressed, member['original']['bytes'] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, 'complete bounded original zlib stream')
    raw += decoder.flush()
    need(len(raw) == member['original']['bytes'] == 13014962 and sha(raw) == member['original']['sha256'], 'complete exact original restored census')
    emit(D / 'restored-pool-census.json', raw)
    emit(D / 'restored-pool-census.original.zlib', compressed)
    census = js(read(D / 'restored-pool-census.json', member['original']))
    original_raw = read(E / 'originals/original-pool-member-index.json', dict(bytes=10166923, sha256='9f983b9322ad9b1c839d4e22bee2452fa8b73b3bea87e7467172a3248aba2f5a'))
    original = js(original_raw)
    rows = original['records']
    need(len(rows) == 25026 and len({r['name'] for r in rows}) == 25026, 'whole original unique 25026 archive rows')
    need(census['members'] == 25026 and census['same_staged_inodes'] is True and census['original_index_sha256'] == sha(original_raw), 'published census exact identity')
    actual = census['records']
    need([r['name'] for r in actual] == [r['name'] for r in rows], 'every original path and original order; no omitted or extra rows')
    counts = collections.Counter()
    total_bytes = 0
    for before, after in zip(rows, actual):
        name = before['name']
        for field in ('name', 'kind', 'mode', 'uid', 'gid'):
            need(after[field] == before[field], 'original published field ' + name + ':' + field)
        need(after['same_staged_inode'] is True, 'actual producer same-staged-inode result ' + name)
        sig = after['signature']
        need(len(sig) == 7 and all(type(v) is str and v.isdigit() for v in sig), 'lossless decimal signature ' + name)
        need(int(sig[2]) & 0o7777 == after['mode'] and int(sig[3]) == after['links'] and int(sig[4]) == after['bytes'], 'signature agrees with whole row ' + name)
        kind = after['kind']
        if kind == 'regular':
            need(stat.S_ISREG(int(sig[2])) and after['links'] == 1 and after['bytes'] == before['bytes'] and after['sha256'] == before['sha256'], 'all whole published payloads ' + name)
            total_bytes += after['bytes']
        elif kind == 'directory':
            need(stat.S_ISDIR(int(sig[2])), 'published directory type ' + name)
        elif kind == 'symlink':
            need(stat.S_ISLNK(int(sig[2])) and after['links'] == 1 and after['linkname'] == before['linkname'] and after['bytes'] == len(after['linkname'].encode()), 'exact original internal symlink ' + name)
        else:
            raise ValueError('unexpected published kind ' + name)
        counts[kind] += 1
    need(dict(counts) == dict(directory=2020, regular=23005, symlink=1) and total_bytes == 1090372062, 'complete original member census')
    before_raw = read(E / 'originals/current-pool-census.json', dict(bytes=16380076, sha256='6aafbebd8d30b94d43ade8c754837f08ec985a24fb9c078ba278f27f254ed71d'))
    prior = js(before_raw)
    need(prior['current']['root']['status'] == 'missing' and prior['current']['root']['error']['errno'] == 2, 'actual original absent root')
    cmp = prior['comparison']
    need(cmp['counts'] == {'missing': 25026} and cmp['extra_entries'] == {} and set(cmp['rows']) == {r['name'] for r in rows}, 'complete actual missing-before census')
    for row in rows:
        fact = cmp['rows'][row['name']]
        need(fact['status'] == 'missing' and fact['actual'] is None and fact['expected'] == row, 'every before row tied to full original archive ' + row['name'])
    report_raw = read(D / 'small/report.json', dict(bytes=5031, sha256='00156a1df1693f2dfb2b6b8439d497df96ee87d0e758e6ac0b5c10b1facab566'))
    report = js(report_raw)
    preserved = js(read(D / 'small/preserved-prerequisites.json', report['preserved_prerequisites']))
    original_fixed = js(read(E / 'originals/fixed-input-census.json', dict(bytes=27745, sha256='0c89820c915425379583285d63c0c5443d9480832a651cf9ba8201b7c446557a')))
    pre = js(read(D / 'small/source-prerequisites-before.json', dict(bytes=36808, sha256='9ba7da9c06fce820ce9d8be03343efae684140eb1d8ddd2b5063379090ae71e1')))
    need(preserved['original_fixed'] == pre['fixed'] == original_fixed, 'all original37 physical observations retained exactly')
    fixed = preserved['fixed']
    need(set(fixed) == set(original_fixed) and len(fixed) == 37, 'exact37 roles after restoration')
    restored = []
    byname = {row['name']: row for row in actual}
    base = Path(census['target']).parent
    for label, row in fixed.items():
        old = original_fixed[label]
        need(row['status'] == 'matching' and row['whole_payload_read'] is True and row['different_fields'] == [], 'all original source/custody matches ' + label)
        need(row['expected'] == old['expected'] and row['path'] == old['path'], 'no substituted source/custody identity ' + label)
        for key, expected in row['expected'].items():
            need(row[key] == expected, 'independent fixed expected field ' + label + ':' + key)
        if old['status'] == 'missing':
            restored.append(label)
            relative = str(Path(row['path']).relative_to(base))
            exact = byname[relative]
            for key in ('bytes', 'sha256', 'mode', 'uid', 'gid', 'links', 'signature'):
                need(row[key] == exact[key], 'restored custody whole published row ' + label + ':' + key)
        else:
            need(old['status'] == 'matching' and row == old, 'unmodified whole fixed observation ' + label)
    need(sorted(restored) == preserved['restored_custody_roles'] and len(restored) == 9, 'only nine missing pool custody entities restored')
    need(sum(k.startswith('custody:') for k in fixed) == 15 and sum(k.startswith('source:') for k in fixed) == 14, 'all15 custody and14 source identities')
    old_intent_raw = read(D.parent / 'restoration14a4d-complete-local-v1/fixed3-reference-intent.json', dict(bytes=9606, sha256='8d6ebeb1c60ea47a17b0f8c416de6236570b1c8ae5094c734e7bc2c93b129a8e'))
    old_intent = js(old_intent_raw)
    for source in old_intent['complete_unchanged_source_pins']:
        row = fixed['source:' + source['path']]
        need(row['bytes'] == source['bytes'] and row['sha256'] == source['sha256'], 'all six exact reference sources remain unchanged')
    need(len(old_intent['complete_unchanged_source_pins']) == 6, 'original six-source denominator')
    need(pre['loader'] == preserved['loader'] and pre['lock'] == preserved['lock'], 'loader and lock identities retained across publication')
    need(preserved['lock']['links'] == 2 and preserved['lock']['bytes'] == 0 and preserved['lock']['mode'] == 0o600, 'original two-link strict lock')
    need(preserved['loader']['entity']['path'] == '/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2' and preserved['loader']['entity']['bytes'] == 254864 and preserved['loader']['entity']['sha256'] == '8ca1a184ad6a9326fa2a9aca9b21e78ee73b74eaf2970ee92131e17b1ba531df', 'explicit current loader chain exact bytes')
    base_raw = read(E / 'originals/current-python-base-census.json', dict(bytes=3201240, sha256=preserved['external_base_current_snapshot_sha256']))
    shared_raw = read(E / 'originals/current-shared-installed-census.json', dict(bytes=11246942, sha256=preserved['shared_installed_current_snapshot_sha256']))
    base_census, shared = js(base_raw), js(shared_raw)
    need(len(base_census['entries']) == 4951 and base_census['regular_bytes'] == 103490508 and base_census['enumeration_complete'] is True, 'complete original observed external base')
    need(len(shared['members']) == 12567 and all(r['status'] == 'matching' and r['whole_payload_read'] is True for r in shared['members'].values()), 'complete observed12567 shared bytes')
    need(sum(r['bytes'] for r in shared['members'].values()) == 751277549, 'original shared payload extent')
    for key in ('all12567_shared_bytes_modes_identities_unchanged', 'all_other_fixed_inputs_unchanged', 'external_base_all_current_bytes_modes_links_identities_unchanged', 'original_failed_reference_preserved'):
        need(preserved[key] is True, 'actual complete recheck assertion ' + key)
    need(preserved['external_base_historical_manifest_available'] is False, 'no invented historical base manifest')
    startup = js(read(D / 'small/python-startup.stdout', report['startup']['stdout']))
    need(startup == report['startup']['observed'] and startup['version_info'][:3] == [3, 12, 16] and startup['isolated'] == startup['no_site'] == 1 and startup['dont_write_bytecode'] is True, 'actual isolated original interpreter startup')
    need(read(D / 'small/python-startup.stderr', report['startup']['stderr']) == b'', 'complete empty startup stderr')
    need(report['startup']['exit_code'] == 0 and report['target'] == census['target'] and report['restored_pool_census'] == member['original'], 'actual report and census')
    h = js(read(D / 'actual-H.json', dict(bytes=267041, sha256='866002357751257a7d16b834157a6f2836ecf9a5346677b2ae36598ed7e61ece')))
    emitted = js(h['stdout_raw'])
    need(emitted['result'] == report and h['stderr_raw'] == '' and len(h['stdout_raw'].encode()) == 4870, 'physical report exactly emitted by original14e69')
    need(h['job_id'] == '1a2712f9700-10ced-14e69' and h['request_digest'] == '2881805098119cde38aa4f29e523cc000c5f3193bf278056dea43e822d7a8b4b', 'original job identity')
    for key in ('HIA_native_executed', 'Torch_executed', 'numerical_qualification_reexecuted', 'reference_qualification_advanced', 'reference_request_replayed'):
        need(report[key] is False, 'metadata-only restoration scope')
    need(report['failed_reference_job_id'] == '1a270e9a214-10ced-14b3f' and report['failed_reference_exit_code'] == 127 and report['original_inspection_status'] == 'launch_unknown', 'unchanged original failure/unknown history')
    for path, expected in list(WATCH.items()):
        need(pin(Path(path).read_bytes()) == expected, 'all local evidence remains unchanged')
    result = dict(schema='heptatorch.nativeops.restoration14e69-local-whole-verification.v1', status='PASS_RECORDED_WHOLE_RESTORATION_EVIDENCE', job_id=h['job_id'], original_read_SDK_capsule=dict(git_blob_sha1='07347243140fff170007d753a8d5dace949cccf2', bytes=2235905, sha256='0681e6f6ebf0df8dae3e9186d077ca6e52ef66effc7f96f29a77650edeb64d82'), parts=37, transport=member, members=25026, member_counts=dict(counts), regular_bytes=total_bytes, before_missing_members=25026, every_original_path_and_order_unchanged=True, every_regular_size_and_SHA256_equal=True, every_mode_uid_gid_and_link_equal=True, actual_producer_same_staged_inode_rows=25026, fixed_roles=37, restored_custody_roles=restored, unchanged_fixed_roles=28, custody_roles=15, source_roles=14, six_reference_sources_unchanged=True, base_entries=4951, shared_files=12567, strict_lock_links=2, actual_complete_loader_before_after_equal=True, current_loader_history_not_rewritten=True, historical_base_manifest_claimed=False, base_and_shared_after_assertions_bound_to_actual_full_rechecking_controller=True, direct_new_remote_read=False, Tensor_or_Torch_executed=False, new_reference_executed=False, all_local_originals_rechecked=True, inputs=WATCH)
    output=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    emit(D / 'whole-restoration-verification.json', output)
    print(json.dumps(dict(status=result['status'], members=25026, parts=37, census=pin(raw), report=pin(output)), sort_keys=True))

if __name__ == '__main__':
    main()
