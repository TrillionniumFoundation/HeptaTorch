"""Recover all three original current35 replay files before admitting this successor."""
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE_SHA = '37ded3b1cc2a5102e013821eb8077478eff8bda691bad83b23d15d2b5529a9b2'

def need(ok, rule):
    if not ok:
        raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def definitions(raw):
    tree = ast.parse(raw)
    return {node.name: ast.dump(node, include_attributes=False)
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def verify():
    packed = (HERE / 'basis-complete-source.json.gz').read_bytes()
    need(pin(packed)['sha256'] == ARCHIVE_SHA, 'whole pinned three-file predecessor archive')
    original = json.loads(gzip.decompress(packed))
    plan_raw = (HERE / 'successor-inverse.json').read_bytes()
    plan = json.loads(plan_raw)
    names = {'read.py', 'negative.py', 'original-inputs.json'}
    need(set(original) == set(plan['original_files']) == names, 'complete original replay source census')
    changed = {name: (HERE / name).read_bytes() for name in names}
    need({name: pin(raw) for name, raw in changed.items()} == plan['derived_files'], 'every complete derived file')
    inverse = dict(changed)
    for edit in reversed(plan['edits']):
        before, after = edit['before'].encode(), edit['after'].encode()
        raw = inverse[edit['file']]
        need(raw.count(after) == edit['count'], 'explicit complete inverse with exact occurrence count')
        inverse[edit['file']] = raw.replace(after, before)
    raw_original = {}
    for name, row in original.items():
        raw = base64.b64decode(row['base64'])
        need(pin(raw) == plan['original_files'][name] == {key: row[key] for key in ('bytes', 'sha256')},
             'whole original source bytes and SHA')
        need(inverse[name] == raw, 'every predecessor file recovered byte for byte')
        raw_original[name] = raw
    before, after = definitions(raw_original['read.py']), definitions(changed['read.py'])
    pure = {'need', 'sha', 'dump', 'Inputs', 'census', 'original_node', 'wire_tools',
            'build_original_program', 'replay_case'}
    need(pure <= before.keys() and all(before[name] == after[name] for name in pure),
         'all complete Owner, transition, wire and record-custody definitions remain unchanged')
    control_edits = [
        ('heptatorch.exact2350.current35.journal-integrity-controls.v1', 'heptatorch.unified2662.current35.journal-integrity-controls.v2', 1),
        ('PASS_COMPLETE_EXACT2350_CURRENT35_RECORDED_OWNER_AND_WIRE_REPLAY', 'PASS_COMPLETE_UNIFIED2662_CURRENT35_RECORDED_OWNER_AND_WIRE_REPLAY', 1),
        ('FAIL_EXACT2350_CURRENT35_RECORDED_JOURNAL_REPLAY', 'FAIL_UNIFIED2662_CURRENT35_RECORDED_JOURNAL_REPLAY', 1),
        ('records / "original-suite/original-report.json"', 'records / "original-report.json"', 1),
        ('"original-suite/observer/owners/"', '"observer/owners/"', 2),
    ]
    wanted_control = raw_original['negative.py']
    for before, after, count in control_edits:
        need(wanted_control.count(before.encode()) == count, 'only the fixed current control profile or record path changes')
        wanted_control = wanted_control.replace(before.encode(), after.encode())
    need(wanted_control == changed['negative.py'], 'entire original two-control program unchanged apart from explicit profile and path selection')
    for name, row in plan['additional_source_pins'].items():
        need(pin((HERE / name).read_bytes()) == row, 'whole added source file')
    need({p.name for p in HERE.iterdir()} == names | {'basis-complete-source.json.gz', 'derivation.py',
            'successor-inverse.json', 'README.md'}, 'complete current seven-file census')
    lock = json.loads(changed['original-inputs.json'])
    gate = Path(lock['current_gate'])
    need({p.name for p in gate.iterdir()} == set(lock['gate_sources']), 'complete selected seventeen-file native gate census')
    for name, expected in lock['gate_sources'].items():
        need(pin((gate / name).read_bytes()) == expected, 'whole selected native gate source')
    need((HERE / 'successor-inverse.json').read_bytes() == plan_raw, 'whole inverse plan remains unchanged')
    return dict(status='PASS_COMPLETE_ORIGINAL3_REPLAY_SOURCE_INVERSE_CURRENT7_AND_FIXED17_NATIVE_GATE',
        whole_predecessor_files=3, whole_current_files=7, complete_native_gate_files=17,
        complete_original_Owner_wire_transition_and_custody_definitions_unchanged=sorted(pure),
        original_two_corruption_predicates_unchanged=True,
        complete_original_private_copy_controls_preserved=True,
        current_inputs={p.name: pin(p.read_bytes()) for p in sorted(HERE.iterdir())},
        native_gate_inputs=lock['gate_sources'], native_executed=False, Torch_executed=False,
        full_private_installation_before_and_after_claimed=False,
        unrecorded_heap_payload_reconstruction_claimed=False,
        numerical_qualification_transferred_from_predecessor=False)
