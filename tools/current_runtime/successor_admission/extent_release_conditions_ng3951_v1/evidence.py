#!/usr/bin/env python3
"""Verify preserved release evidence, withdrawal, exact source bindings and complete controls."""
import hashlib
import json
import lzma
from pathlib import Path
import re
import stat
import tarfile

GOLD = {
    1: {'source-proof.json': (240324, 'ea452c764490eb4562dd4b205de1116c25668c43ab89d69f1a12fec87bdc251d'),
        'integer-bounds.json': (16814, '9ea9dace372272995a61a47ef9da5242864bfbbaa0e99e04ddd12118d79f566e'),
        'controls/report.json': (18137, '72c80a64d8a901a23f3bee05dca041a1e9939709769ba9f9d5bb241708bc839b')},
    2: {'source-proof.json': (240687, 'fa80863a1dcd64bbfdf47b66814ad581ac301d6c6c9758c2d8d56e733bd6ae37'),
        'integer-bounds.json': (16814, '9ea9dace372272995a61a47ef9da5242864bfbbaa0e99e04ddd12118d79f566e'),
        'controls/report.json': (19033, '3b8e29cc174d486c1ac2c5fb161d7e57a41dfe8a0cce8d8b08c1aca3fa9346df')},
}
FALSE_FLAGS = ('native_executed', 'Torch_executed', 'source33_admitted', 'whole_original35_qualified',
               'global_memory_induction_complete', 'default_runtime_promoted', 'full_rewrite_complete')


def need(value, message):
    if not value:
        raise ValueError('release evidence: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'ordinary canonical evidence file')
    value = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'complete unchanged read')
    return value


def obj(path):
    return json.loads(read(path))


def check_pin(value, row):
    need(pin(value) == {k: row[k] for k in ('bytes', 'sha256')}, 'complete expected byte identity')


def exact(raw, name):
    found = re.findall(rb'^fn ' + name.encode() + rb'\([^\n]*\n.*?^end\n', raw, re.M | re.S)
    need(len(found) == 1, 'complete unique named source body')
    return found[0]


def validate_record(source, actual, control, version, *, live_identity=False):
    source, actual, control = [Path(p).resolve(strict=True) for p in (source, actual, control)]
    report = obj(actual / 'report.json')
    need(report['status'] == 'PASS_CONDITIONAL_RELEASE_SOURCE_AND_BOUNDS'
         and report['complete_blocks'] == 33 and report['complete_instructions'] == 210
         and report['source_controls'] == 15 and report['interval_cases'] == 12
         and report['integer_identities'] == report['perturbed_integer_identities_rejected'] == 25
         and report['current_projected_direct_callers'] == 3
         and report['caller_ownership_composition_complete'] is False
         and report['all_inputs_bytes_and_physical_identity_unchanged'] is True,
         'complete original release run population and conditional boundary')
    need(all(report[k] is False for k in FALSE_FLAGS), 'all original nonqualification flags')
    request, terminal = obj(control / 'request.json'), obj(control / 'terminal.json')
    need(terminal['exit_code'] == 0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True,
         'actual complete original terminal')
    if 'timed_out' in terminal:
        need(terminal['timed_out'] is False and terminal['timeout_seconds'] == 300,
             'unchanged actual 300-second limit')
    if 'timeout_seconds' in request:
        need(request['timeout_seconds'] == 300, 'original request limit')
    if 'argv' in terminal:
        need(terminal['argv'] == request['argv'], 'executed and requested argv')
    argv = request['argv']
    need(argv[1:4] == ['-I', '-S', '-B'] and Path(argv[4]).name == 'run_proof.py'
         and argv[5] == '--basis' and argv[7] == '--output' and len(argv) == 9,
         'unmodified isolated original runner invocation')
    for name in ('stdout', 'stderr'):
        need(pin(read(control / name)) == terminal[name], 'whole actual original stream')
    need(terminal['stderr'] == pin(b'') and json.loads(read(control / 'stdout')) == report,
         'complete original stdout result and empty stderr')
    before, after = obj(actual / 'inputs-before.json'), obj(actual / 'inputs-after.json')
    need(before == after and len(before) == 22 and len({x['path'] for x in before}) == 22,
         'all twenty-two source inputs unchanged')
    roots = [Path(x['path']).parent for x in before if Path(x['path']).name == 'run_proof.py']
    need(len(roots) == 1, 'original absolute source root recorded exactly once')
    relative_paths = set()
    for row in before:
        relative = Path(row['path']).relative_to(roots[0]).as_posix()
        relative_paths.add(relative)
        path = source / relative
        check_pin(read(path), row)
        need(stat.S_IMODE(path.stat().st_mode) == stat.S_IMODE(row['physical'][2]), 'input file mode')
        if live_identity:
            need(identity(path.lstat()) == row['physical'], 'fresh input identity unchanged')
    wanted = {'run_proof.py', 'PROOF.md'} | {
        p.relative_to(source).as_posix() for folder in ('source', 'inputs')
        for p in (source / folder).iterdir() if p.is_file()}
    need(relative_paths == wanted, 'whole original runner source/input census')
    current, previous = read(source / 'inputs/runtime.hepta'), read(source / 'inputs/previous.hepta')
    need(pin(current) == dict(bytes=11882484, sha256='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
         and pin(previous) == dict(bytes=11423800, sha256='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'),
         'entire current and predecessor native sources')
    for name in ('so_extent_release', 'so_extent_remove', 'so_uget', 'so_uput'):
        need(exact(current, name) == exact(previous, name)
             == read(source / 'inputs' / (name + '-runtime.hepta'))
             == read(source / 'inputs' / (name + '-previous.hepta')),
             'whole unchanged native helper source')
    original = exact(current, 'so_extent_release')
    need(pin(original) == dict(bytes=9986, sha256='613cdb472be97b32c56080117fbf7c1bff244e966919795a4ed281d66ffffd3b'),
         'unchanged complete native release body')
    for name, (size, digest) in GOLD[version].items():
        need(pin(read(actual / name)) == dict(bytes=size, sha256=digest), 'whole exact original proof output')
    for field, name in [('source_proof', 'source-proof.json'), ('integer_bounds', 'integer-bounds.json'),
                        ('controls', 'controls/report.json')]:
        need(report[field] == pin(read(actual / name)), 'aggregate result binds whole proof object')
    controls = obj(actual / 'controls/report.json')
    rows = controls['semantic_source_mutations']
    need(len(rows) == 15 and len({x['name'] for x in rows}) == 15
         and controls['interval_rule_case_count'] == len(controls['interval_rules']) == 12
         and controls['perturbed_universal_integer_conclusions_rejected'] == 25,
         'all original semantic, interval and affine controls')
    for i, row in enumerate(rows):
        directory = actual / 'controls' / ('%02d-%s' % (i, row['name']))
        old, new = read(directory / 'original.hepta'), read(directory / 'mutated.hepta')
        need(old == original and old.count(row['old_fragment'].encode()) == 1
             and new == old.replace(row['old_fragment'].encode(), row['new_fragment'].encode(), 1)
             and row['original'] == pin(old) and row['mutated'] == pin(new)
             and obj(directory / 'report.json') == row
             and row['source_identity_lock_intentionally_bypassed'] is True
             and row['status'] == 'REJECTED_BY_SOURCE_SEMANTICS' and row['rejection'],
             'complete actual semantic mutation and rejection')
    need(all(x['actual_disjoint'] is x['expected_disjoint'] for x in controls['interval_rules']),
         'complete retained interval observations')
    proof = obj(actual / 'source-proof.json')
    need(set(proof['complete_segments']) == {'entry', 'overlap-loop', 'adjacency-loop',
                                            'insertion-loop', 'coalescing-loop'}
         and proof['source_transition_step_budget'] == 4096 and proof['source_guard_depth_budget'] == 128
         and proof['all_typed_source_instructions_covered'] is True
         and proof['global_memory_induction_complete'] is False,
         'all original typed segments and unchanged proof budgets')
    if version == 2:
        need(proof['induction_domains']['generic_counter'] == [0, 65537]
             and proof['induction_domains']['free_count'] == [0, 65537]
             and proof['induction_domains']['slots'] == [4, 65536]
             and report['maximum_exhausted_scan_checked'] is True
             and report['narrowed_counter_model_rejected'] is True,
             'repaired complete generic scan domain')
        maximum = controls['maximum_exhausted_scan']
        need(maximum['S'] == 65536 and maximum['F'] == 65537
             and maximum['all_65537_free_rows_checked'] is True
             and maximum['no_exhausted_row_memory_access'] is True
             and controls['narrowed_model_domain_rejected']['rejection']
                 == 'scan-index domain includes the maximum exhausted counter',
             'actual maximum boundary and old-model rejection')
        for name in ('b5', 'b10'):
            need(pin(read(actual / 'controls' / ('exhausted-' + name + '.json')))
                 == maximum['complete_actual_source_cut_segments'][name], 'complete boundary source trace')
    return dict(version=version, terminal=pin(read(control / 'terminal.json')),
                report=pin(read(actual / 'report.json')), complete_input_files=22,
                qualified_complete_domain=version == 2, conditional_only=True,
                source33_admitted=False, native_executed=False)


def validate_old_capsule(root):
    capsule = root / 'retained-independent-v1-capsule'
    manifest_raw = read(capsule / 'manifest.json')
    manifest, proof = json.loads(manifest_raw), obj(capsule / 'readback.json')
    archive = capsule / 'complete-originals.tar.xz'
    need(pin(read(archive)) == proof['archive'] and pin(manifest_raw) == proof['manifest']
         and manifest['logical_files'] == proof['logical_files'] == 192,
         'entire immutable original independent v1 archive')
    decoder, digest, length = lzma.LZMADecompressor(format=lzma.FORMAT_XZ), hashlib.sha256(), 0
    with archive.open('rb') as source:
        while not decoder.eof:
            chunk = source.read(65536) if decoder.needs_input else b''
            need(chunk or not decoder.needs_input, 'complete nested XZ stream')
            part = decoder.decompress(chunk, max_length=1048576)
            digest.update(part); length += len(part)
        need(not decoder.unused_data and not source.read(1) and decoder.check == lzma.CHECK_CRC64,
             'single complete nested CRC64 stream')
    need(dict(bytes=length, sha256=digest.hexdigest()) == proof['raw_tar'], 'entire nested raw tar including padding')
    by_sha = {}
    for row in manifest['files']:
        by_sha.setdefault(row['sha256'], []).append(row)
    wanted, seen = {'manifest.json'} | {'blobs/' + x for x in by_sha}, set()
    with lzma.LZMAFile(archive) as compressed, tarfile.open(fileobj=compressed, mode='r|') as tar:
        for member in tar:
            need(member.name in wanted and member.name not in seen and member.isfile()
                 and member.mode == 0o644 and not member.linkname, 'complete ordinary nested member census')
            value = tar.extractfile(member).read()
            need(len(value) == member.size, 'entire nested member')
            if member.name == 'manifest.json':
                need(value == manifest_raw, 'exact nested archived manifest')
            else:
                for row in by_sha[member.name[6:]]:
                    check_pin(value, row)
                    path = root / 'independent-v1' / row['path']
                    need(read(path) == value and stat.S_IMODE(path.stat().st_mode) == row['mode'],
                         'every one of 192 retained original logical files matches complete historical capsule')
            seen.add(member.name)
    need(seen == wanted, 'entire old archive read back')
    return dict(archive=proof['archive'], logical_files=192, logical_bytes=manifest['logical_bytes'],
                all_members_and_logical_files_verified=True, old_complete_domain_qualification_transferred=False)


def validate(root):
    root = Path(root).resolve(strict=True)
    selection = obj(root / 'selection-ledger.json')
    need(selection['populations'] == {'root-v1':129, 'root-v2':85, 'independent-v1':193,
                                      'independent-v2':147, 'retained-independent-v1-capsule':5}
         and len(selection['copied']) == 559 and selection['v1_complete_domain_claim_withdrawn'] is True,
         'complete original publication population and withdrawal')
    copies = {x['path']: x for x in selection['copied']}
    need(len(copies) == 559, 'unique complete original publication paths')
    for name, row in copies.items():
        path = root / name
        value = read(path)
        for identity_row in (row['actual_original'], row['publication_copy']):
            check_pin(value, identity_row)
            need(stat.S_IMODE(path.stat().st_mode) == identity_row['mode'], 'complete original and copy file modes')
    for version, population in [(1,129), (2,85)]:
        independent = root / ('independent-v%d' % version)
        original = root / ('root-v%d' % version)
        snapshot = obj(independent / 'snapshot.json')
        need(snapshot['count'] == len(snapshot['files']) == population, 'complete independently copied source population')
        for row in snapshot['files']:
            name = row['relative']
            need(read(independent / 'source-snapshot' / name) == read(original / name),
                 'all complete original/independent snapshot bytes')
            check_pin(read(original / name), row)
            original_record = copies['root-v%d/' % version + name]['actual_original']
            copied_record = copies['independent-v%d/source-snapshot/' % version + name]['actual_original']
            need(original_record['physical'] == row['original_physical']
                 and copied_record['physical'] == row['copy_physical'], 'complete historical physical snapshot bridge')
    records = [
        validate_record(root/'root-v1', root/'root-v1/actual-v1', root/'root-v1/actual-control-v1',1),
        validate_record(root/'independent-v1/source-snapshot',root/'independent-v1/actual',root/'independent-v1/control',1),
        validate_record(root/'root-v2',root/'root-v2/actual-v2',root/'root-v2/actual-control-v2',2),
        validate_record(root/'independent-v2/source-snapshot',root/'independent-v2/independent-actual/actual',
                        root/'independent-v2/independent-actual',2),
    ]
    need(obj(root/'root-v2/actual-control-v2/request.json')['executed_supervisor']
         == pin(read(root/'root-v2/supervise.py')), 'actual root v2 supervisor source')
    history = obj(root/'root-v2/previous-model-status.json')
    need(history['status'] == 'SUPERSEDED_MODEL_SCAN_COUNTER_DOMAIN_GAP'
         and history['previous_complete_domain_coverage_claim_withdrawn'] is True
         and history['original_native_source_changed'] is False
         and history['previous_actual_report'] == obj(root/'root-v1/actual-v1/report.json')
         and history['previous_full_source_proof'] == pin(read(root/'root-v1/actual-v1/source-proof.json')),
         'full original v1 execution retained while its complete-domain conclusion is withdrawn')
    finding = obj(root/'independent-v1/index-domain-diagnostic/report.json')
    need(finding['status'] == 'CONFIRMED_ADMITTED_EXHAUSTED_INDEX_OUTSIDE_DECLARED_PROOF_DOMAIN'
         and finding['declared_generic_index_range'] == [0,65536]
         and finding['actual_exhausted_index'] == 65537, 'actual independently found prior domain gap')
    for name in ('b5','b10'):
        need(read(root/'independent-v1/index-domain-diagnostic'/(name+'.json'))
             == read(root/'root-v2/actual-v2/controls'/('exhausted-'+name+'.json'))
             == read(root/'independent-v2/independent-actual/actual/controls'/('exhausted-'+name+'.json')),
             'exact original discovery/current regression source traces')
    review = obj(root/'independent-v2/independent-review.json')
    need(review['status'] == 'PASS_CORRECTED_CONDITIONAL_MODEL_COMPLETE_REPLAY_AND_BOUNDARY_REGRESSION'
         and review['caller_ownership_and_pending_state_composition_complete'] is False
         and all(review[k] is False for k in FALSE_FLAGS), 'complete independent corrected-model review limits')
    need(obj(root/'independent-v1/review.json')['status']
         == 'REPLAY_PASS_WITH_CUTPOINT_DOMAIN_COMPLETENESS_FINDING'
         and obj(root/'independent-v1/caller-premises-review.json')['status']
         == 'SOURCE_REVIEW_ONLY_CALLER_COMPOSITION_NOT_PROVED', 'original complete logic and caller reviews')
    old_capsule = validate_old_capsule(root)
    return dict(schema='heptatorch.extent-release.complete-preserved-evidence.v1',
        status='PASS_COMPLETE_RELEASE_V1_V2_CUSTODY_CORRECTION_AND_CONDITIONAL_REVIEW',
        actual_record_sets=records, complete_original_files=559, separately_included_producer_and_ledger_files=3,
        old_independent_capsule=old_capsule, old_complete_domain_claim_withdrawn=True,
        current_counter_domain=[0,65537], accessed_row_domain_still_requires_guards=True,
        original_source_controls=15, interval_cases=12, exact_affine_identities=25,
        perturbed_affine_identities_rejected=25, maximum_free_rows_checked=65537,
        exhausted_segments=2, old_narrow_counter_model_rejected=True,
        native_executed=False, Torch_executed=False, source33_admitted=False,
        whole_original35_qualified=False, global_memory_induction_complete=False,
        caller_ownership_composition_complete=False, default_runtime_promoted=False,
        full_rewrite_complete=False)
