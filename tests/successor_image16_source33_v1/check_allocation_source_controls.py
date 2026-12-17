#!/usr/bin/env python3
"""Exercise complete R3 source joins on a preserved literal Owner, not an OOM run."""
import argparse
import copy
import gzip
import hashlib
import json
import lzma
from pathlib import Path
import sys
import types


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--repository', required=True, type=Path)
    p.add_argument('--preserved-control', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    repo = a.repository.resolve(strict=True)
    original = a.preserved_control.resolve(strict=True)
    out = a.output.absolute()
    assert out.resolve() == out and not out.exists()
    out.mkdir(parents=True)
    fixed_inputs = {}
    def bind(path, expected=None):
        raw = Path(path).read_bytes()
        assert expected is None or sha(raw) == expected
        return raw
    def fixed(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = bind(path, expected)
        row = dict(bytes=len(raw), sha256=sha(raw))
        assert str(path) not in fixed_inputs or fixed_inputs[str(path)] == row
        fixed_inputs[str(path)] = row
        return raw
    def load(path, name):
        raw = fixed(path)
        m = types.ModuleType(name); m.__file__ = str(path); sys.modules[name] = m
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
        return m
    fixed(Path(__file__).resolve())
    base = repo/'tools/current_runtime/successor_image16_v1'
    reader = load(base/'resource_allocation_binding.py','complete_allocation_source_controls')
    marker = load(base/'resource_mark_owner_binding.py','complete_original_marker_controls')
    for path in reader.source_paths():
        fixed(path)
    source = gzip.decompress(fixed(original/'sources/actual.hepta.gz'))
    canonical = gzip.decompress(fixed(original/'sources/canonical.hepta.gz'))
    budget = fixed(original/'sources/original-r3-budget.json')
    fixture = fixed(original/'sources/original-r3-fixture.py')
    raw = gzip.decompress(fixed(original/'owner/raw.owner.gz'))
    assert len(raw) == 699024 and sha(raw) == '5b90c16dd537b27a472012c1fa28f5d5113b5cdb0d901aee3af6c87e7d6703c9'
    owner_dir = out/'derived-owner'; owner_dir.mkdir()
    old = fixed(repo/marker.OWNER_RELATIVE, marker.OWNER)
    derived = fixed(original/'owner/derived-owner.py')
    owner_proof = json.loads(fixed(original/'owner/derivation.json'))
    owner_proof['original_path'] = str(repo/marker.OWNER_RELATIVE)
    marker.owner_inverse(old,derived,owner_proof)
    (owner_dir/'owner_view05.py').write_bytes(derived)
    owner = load(owner_dir/'owner_view05.py','complete_original_source_control_owner')
    snapshot = owner.decode_owner(raw,0)
    verified = owner.verify_snapshot(snapshot)
    nodes = [int(key) for key,words in snapshot['nodes'].items() if words[38]]
    assert len(nodes) == 1
    case_dir = out/'synthetic-original-mark'; case_dir.mkdir()
    snapshot_raw = owner.canonical(snapshot)
    snapshot_name = '000.snapshot.json.gz'
    (case_dir/snapshot_name).write_bytes(gzip.compress(snapshot_raw,1,mtime=0))
    owner_name = sha(raw)+'.owner.xz'
    packed = lzma.compress(raw,preset=1)
    (case_dir/owner_name).write_bytes(packed)
    event = dict(label=reader.LABEL, owner=dict(path=owner_name,bytes=len(raw),sha256=sha(raw),archive_sha256=sha(packed)),
                 result=verified,snapshot_file=snapshot_name,snapshot_sha256=sha(snapshot_raw))
    case = dict(name=reader.CASE,snapshots=[event])
    target = case_dir/'actual-allocation-source-proof'
    positive = reader.capture(repo,target,source,canonical,budget,fixture,raw,nodes,snapshot,case_dir,case,bind,
        original_owner_derivation=owner_proof,owner_directory=owner_dir)
    assert reader.readback(target,bind,case_directory=case_dir,case_row=case) == positive
    (out/'synthetic-original-case.json').write_bytes(encoded(case))
    baseline = {path.relative_to(case_dir).as_posix():(path.read_bytes(),path.stat().st_mode&511)
                for path in case_dir.rglob('*') if path.is_file()}
    controls = []
    def edit_proof(fn):
        path=target/'proof.json'; value=json.loads(path.read_bytes());fn(value);path.write_bytes(encoded(value))
    def corrupt_original_snapshot():
        value=json.loads(gzip.decompress((case_dir/snapshot_name).read_bytes()))
        value['header']['next'] += 1
        changed=owner.canonical(value)
        (case_dir/snapshot_name).write_bytes(gzip.compress(changed,1,mtime=0))
        case['snapshots'][0]['snapshot_sha256']=sha(changed)
        def update(proof):
            proof['original_mark_and_state']['whole_marked_snapshot']=value
            proof['original_mark_and_state']['original_mark']=copy.deepcopy(case['snapshots'][0])
            proof['original_mark_and_state']['complete_marked_snapshot_bytes']=len(changed)
        edit_proof(update)
    def corrupt_original_result():
        case['snapshots'][0]['result']['unregistered_control_field']=1
        edit_proof(lambda proof:proof['original_mark_and_state'].update(original_mark=copy.deepcopy(case['snapshots'][0])))
    def wrong_pointer():
        value=json.loads(gzip.decompress((case_dir/snapshot_name).read_bytes()));value['pointer']=-1
        changed=owner.canonical(value);(case_dir/snapshot_name).write_bytes(gzip.compress(changed,1,mtime=0))
        case['snapshots'][0]['snapshot_sha256']=sha(changed)
        def update(proof):
            proof['original_mark_and_state']['whole_marked_snapshot']=value
            proof['original_mark_and_state']['original_mark']=copy.deepcopy(case['snapshots'][0])
            proof['original_mark_and_state']['complete_marked_snapshot_bytes']=len(changed)
        edit_proof(update)
    mutations = [
        ('whole typed proof field changed',lambda:edit_proof(lambda v:next(x for x in v['functions'] if x['name']=='typed_descriptor')['complete_typed_descriptor_proof'].update(whole_original_allocator_inverse=False))),
        ('one original allocation body missing',lambda:(target/'actual-allocation-bodies/alloc.hepta').unlink()),
        ('extra allocation body added',lambda:(target/'actual-allocation-bodies/extra.hepta').write_bytes(b'extra\n')),
        ('complete original body changed',lambda:(target/'actual-allocation-bodies/alloc.hepta').write_bytes(b'changed\n')),
        ('declared graph omits the actual node',lambda:edit_proof(lambda v:v.update(actual_reachable_nodes=[]))),
        ('original complete snapshot forged with refreshed outer snapshot pins',corrupt_original_snapshot),
        ('original complete verifier result forged with refreshed outer record',corrupt_original_result),
        ('original host pointer changed outside unsigned word domain',wrong_pointer),
        ('wrong original mark label',lambda:case['snapshots'][0].update(label='different original phase')),
        ('undeclared allocation-root output',lambda:(target/'extra').write_bytes(b'extra\n')),
        ('claimed final qualification inserted',lambda:edit_proof(lambda v:v.update(full_original35_qualified=True))),
    ]
    baseline_case=copy.deepcopy(case)
    for label, mutate in mutations:
        mutate()
        try:
            reader.readback(target,bind,case_directory=case_dir,case_row=case)
        except (AssertionError,ValueError,KeyError,OSError,EOFError) as error:
            controls.append(dict(label=label,status='PASS_REFUSED',refusal=repr(error)))
        else:
            raise AssertionError('mutation accepted: '+label)
        for path in sorted(case_dir.rglob('*'),reverse=True):
            if path.is_file() or path.is_symlink():path.unlink()
        for name,(contents,mode) in baseline.items():
            path=case_dir/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(contents);path.chmod(mode)
        case=copy.deepcopy(baseline_case)
    try:
        reader.capture(repo,out/'mismatched-state',source,canonical,budget,fixture,raw+b'\0',nodes,snapshot,
                       case_dir,case,bind,original_owner_derivation=owner_proof,owner_directory=owner_dir)
    except (AssertionError,ValueError) as error:
        controls.append(dict(label='source-loop state differs from original mark',status='PASS_REFUSED',refusal=repr(error)))
    else:
        raise AssertionError('mismatched original state accepted')
    final=reader.readback(target,bind,case_directory=case_dir,case_row=case)
    assert final==positive and len(controls)==12
    for path,row in list(fixed_inputs.items()):fixed(Path(path),row['sha256'])
    report=dict(status='PASS_COMPLETE_ALLOCATION_JOIN_AND_TWELVE_REFUSAL_CONTROLS',
        source_reader=dict(bytes=(base/'resource_allocation_binding.py').stat().st_size,
                           sha256=sha(bind(base/'resource_allocation_binding.py'))),
        positive_full_proof=positive, controls=controls, complete_original_inputs_before_and_after=fixed_inputs,
        sample_scope='previously captured single literal Owner; original mark record created solely as an explicit source control',
        reused_sample_is_not_actual_OOM_recipe=True, actual_original7_executed=False,
        native_or_Torch_executed=False, family_trace_pending=True, full_original35_qualified=False)
    (out/'report.json').write_bytes(encoded(report))
    (out/'report.json.gz').write_bytes(gzip.compress(encoded(report),9,mtime=0))
    print(json.dumps(dict(status=report['status'],negative_controls=len(controls),native_or_Torch_executed=False),sort_keys=True))


if __name__=='__main__':
    main()
