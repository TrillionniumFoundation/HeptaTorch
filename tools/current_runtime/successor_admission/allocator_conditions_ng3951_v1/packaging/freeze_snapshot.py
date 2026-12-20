"""Archive the completed development checks without advancing admission."""
from pathlib import Path
import hashlib
import json
import shutil
import os

Q = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1')
W = Path('/run/heptatorch-ng3951-allocator-conditions-v1')
NAMESPACE = 'tools/current_runtime/successor_admission/allocator_conditions_ng3951_v1'
R = W / 'publication-v1/repository' / NAMESPACE
PARENT = '3c62d127cd6829f49497ff4a9c69a49903a7f6a7'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()

def dump(relative, value):
    target = R / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + '\n')
    os.chmod(target, 0o644)

def copy(source, relative):
    target = R / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = source.read_bytes()
    target.write_bytes(raw)
    os.chmod(target, source.stat().st_mode & 0o777)
    need(target.read_bytes() == raw, 'whole copy ' + relative)

def pin(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw), 'mode': path.stat().st_mode & 0o777}

need(not R.exists(), 'fresh non-overlapping publication namespace')
R.mkdir(parents=True)
for section in ('source', 'inputs'):
    for path in sorted((Q / section).iterdir()):
        if path.is_file():
            copy(path, section + '/' + path.name)
copy(Path(__file__), 'packaging/freeze_snapshot.py')

REPORTS = [
    ('development-v1/core.json', 228242, '45d348b45adc9f8150144d69cb252698e604e67bb7a41d3348a75b8b35109ba7'),
    ('development-v2/new-contracts.json', 742592, '10cdbf9ec2afa8144e743a1e8217099e249af72727d775251a73ff84c825ea2a'),
    ('development-v3/integers.json', 47826, 'c3d8d95a5603ebaaabeed6613b7ac2e62f9c75e019da1a7376057e908002091d'),
    ('development-v4/caller-lookup.json', 725889, 'eb07f363575c2220ddaebdc6c2c0bb2ebfdd8d4429b6cb51547e5f930d2e5863')]
actual = []
for relative, size, digest in REPORTS:
    data = (W / relative).read_bytes()
    need(len(data) == size and sha(data) == digest, 'unchanged complete executed report ' + relative)
    copy(W / relative, 'actual/' + relative)
    actual.append({'original_path': str(W / relative), 'publication_path': 'actual/' + relative,
                   'bytes': size, 'sha256': digest, 'whole_copy_verified': True})

# This is a new freeze-time full-source binding, not a retrospective claim
# that the development processes pinned every module before running.
source_bindings = []
aggregates = [
    ('current', 'runtime.hepta', 11882484, '0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'),
    ('previous', 'previous.hepta', 11423800, '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')]
aggregate_rows = []
for version, filename, size, digest in aggregates:
    path = W / 'inputs' / filename
    data = path.read_bytes()
    need(len(data) == size and sha(data) == digest, 'whole immutable runtime source identity')
    wanted = {p.name.removesuffix('-' + version + '.hepta'): p
              for p in (Q / 'inputs').glob('*-' + version + '.hepta')}
    found = {}
    active, lines = None, []
    for line in data.splitlines(keepends=True):
        if line.startswith(b'fn '):
            candidate = line[3:line.index(b'(')].decode()
            active = candidate if candidate in wanted else None
            lines = []
        if active is not None:
            lines.append(line)
        if active is not None and line == b'end\n':
            need(active not in found, 'unique complete aggregate function name')
            body = b''.join(lines)
            need(body == wanted[active].read_bytes(), 'complete extracted function equality')
            found[active] = {'name': active, 'version': version, 'bytes': len(body), 'sha256': sha(body),
                             'path': 'inputs/' + wanted[active].name, 'whole_aggregate_match': True}
            active = None
    need(set(found) == set(wanted), 'complete frozen function population')
    source_bindings.extend(found[n] for n in sorted(found))
    aggregate_rows.append({'version': version, 'original_path': str(path), 'bytes': size, 'sha256': digest,
                           'frozen_function_count': len(found)})
dump('source-binding.json', {'schema': 'heptatorch.allocator.freeze-time-source-binding.v1',
    'status': 'PASS_COMPLETE_SELECTED_FUNCTIONS_MATCH_PINNED_AGGREGATES',
    'executed_before_publication': True, 'is_historical_execution_pin': False,
    'aggregate_sources': aggregate_rows, 'complete_functions': source_bindings})

dump('dependencies.json', {
    'repository': 'TrillionniumFoundation/HeptaTorch', 'immutable_ref': PARENT,
    'full_aggregate_source_archive': {
        'namespace': 'tools/current_runtime/successor_admission/command_domains_ng3951_v1',
        'index_path': 'archive-index.json', 'parts': 'archive/part-0000.b64 through part-0107.b64',
        'bytes': 5168519, 'sha256': 'bb10eaf784d7d17b898943ebd77911aabe00764f740032541e6c7062a1ac1ed3',
        'current_member': 'inputs/actual.hepta', 'previous_member': 'inputs/previous.hepta'},
    'already_published_primitive_equations': {
        'namespace': 'tools/current_runtime/successor_admission/owner_address_conditions_ng3951_v1',
        'unreferenced_source_commit': 'd7b14242467e0ec63d03b1ebb074c96965630952',
        'manifest_bytes': 12262, 'manifest_sha256': '643d1d38e12a88faef60e9668c6d939826a85a1cb16363be97e4b4be3bcaad39',
        'new_allocator_qualification_inherited': False},
    'full_linkage_and_original_request_population': {
        'namespace': 'tools/current_runtime/successor_admission/command_kind_population_ng3951_v1',
        'unreferenced_source_commit': '11cf69de9a62bbc5730dcd3440179c5de0616634',
        'whole_owner_memory_induction_inherited': False}})

dump('status.json', {
    'schema': 'heptatorch.allocator.completed-work-snapshot.v1',
    'status': 'ARCHIVED_DEVELOPMENT_CHECKS_PASSED_WITH_UNDISCHARGED_INDUCTION_PREMISES',
    'namespace': NAMESPACE, 'actual_complete_outputs': actual,
    'completed_checks': [
        {'name': 'core complete source transitions', 'status': 'PASS_ACTUAL_DEVELOPMENT_EXECUTION',
         'report': 'actual/development-v1/core.json', 'scope': '13 segments; all instructions of five loops; no whole-owner admission'},
        {'name': 'initialization, readonly growth, capacity source diagnostics', 'status': 'PASS_ACTUAL_DEVELOPMENT_EXECUTION',
         'report': 'actual/development-v2/new-contracts.json', 'scope': 'Initial capacity input used the bounded request domain; retained unchanged'},
        {'name': 'integer and interval identities', 'status': 'PASS_ACTUAL_25_EXACT_INTEGER_CERTIFICATES',
         'report': 'actual/development-v3/integers.json', 'scope': 'Explicit legal-state and branch premises; written loop/set induction remains conditional'},
        {'name': 'generic slot lookup and complete alloc callsite, full-u64 capacity input', 'status': 'PASS_ACTUAL_DEVELOPMENT_EXECUTION',
         'report': 'actual/development-v4/caller-lookup.json', 'scope': 'Eight lookup control paths, five caller paths; caller opaque callee effects are not asserted pure'}],
    'open_obligations': [
        'Establish the legal free-list and live/pending allocation invariant at every relevant caller, not merely from a header check.',
        'Prove release and clone/resize relocation preserve ownership and free/live interval separation.',
        'Bind descriptor placement and every other owner writer to the complete 43 kind-read memory induction.',
        'Independently review the new symbolic checker and written loop/interval-set induction.',
        'New allocator semantic mutation controls have not been executed.',
        'No independent replay of this final combined source snapshot is claimed.'],
    'full_source33_admission': 'HOLD', 'whole_owner_kind_induction': 'HOLD',
    'native_or_numeric_suite_executed_in_this_increment': False,
    'historical_qualification_transferred': False, 'original_assertions_or_population_changed': False,
    'main_ref_changed': False,
    'source_version_note': 'The five complete Python modules are the final frozen draft. Earlier development outputs are preserved in their own versions; their processes did not pre-hash all imported module files. This packet does not retroactively bind earlier execution to later source additions.',
    'stream_note': 'The four original exec_command results exposed a combined output string. Their visible result fields are transcribed separately; no separately measured stderr length is claimed.',
    'earlier_equality_observation': {
        'status': 'ALL_HELPERS_IDENTICAL_ASSUMPTION_REJECTED',
        'fact': 'storage_capacity differs by the explicit growth-helper replacement; all current/previous bytes are retained.',
        'original_failure_sdk_in_this_packet': False,
        'limitation': 'Only the earlier observation and complete source inequality are available here; an unavailable raw failure transcript is not fabricated.'}})

dump('frozen-file-inventory.json', {'schema': 'heptatorch.allocator.frozen-working-files.v1',
    'files': [pin(path) for section in ('source', 'inputs') for path in sorted((Q / section).iterdir()) if path.is_file()],
    'reports': actual})
print(json.dumps({'status': 'FROZEN_EXISTING_SOURCE_AND_REPORT_BYTES', 'namespace_root': str(R),
                  'complete_functions': len(source_bindings), 'report_count': len(actual),
                  'full_source33_admission': 'HOLD'}, sort_keys=True))
