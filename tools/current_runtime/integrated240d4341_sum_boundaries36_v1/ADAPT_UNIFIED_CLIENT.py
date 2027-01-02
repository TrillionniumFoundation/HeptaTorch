#!/usr/bin/env python3
"""Keep the prepared D7 worker; bind the root-authorized b7 client16 exactly."""
import ast, hashlib, json
from pathlib import Path
D = Path(__file__).resolve().parent
B = Path('/workspace/library-files/heptatorch-execution-cp175')
NEW = B/'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def row(path):
    return dict(path=str(path), content=pin(path.read_bytes()))

def put(path, raw):
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw

def main():
    pre_raw = (D/'PREDECLARED.json').read_bytes()
    assert (len(pre_raw), pin(pre_raw)['sha256']) == (5998, '39a0056364af9e4263fe987878abd9596d72d4abdf15e4b0e9113a1474ece93e')
    pre = json.loads(pre_raw)
    old_root = Path(pre['client'])/'heptatorch'
    old_manifest_raw = Path(pre['client_manifest']['path']).read_bytes()
    assert pin(old_manifest_raw) == pre['client_manifest']['content']
    new_manifest_raw = (NEW/'MANIFEST.json').read_bytes()
    assert (len(new_manifest_raw), pin(new_manifest_raw)['sha256']) == (3088, 'b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d')
    old_manifest, new_manifest = json.loads(old_manifest_raw), json.loads(new_manifest_raw)
    assert old_manifest.keys() == new_manifest.keys() and len(new_manifest) == 16
    new_root = NEW/'client/heptatorch'
    assert {p.relative_to(new_root).as_posix() for p in new_root.rglob('*.py')} == set(new_manifest)
    unchanged, changes = [], []
    for name in sorted(old_manifest):
        before, after = (old_root/name).read_bytes(), (new_root/name).read_bytes()
        assert pin(before) == old_manifest[name] and pin(after) == new_manifest[name]
        if before == after:
            unchanged.append(dict(name=name, content=pin(before)))
        else:
            assert name == 'optim/lr_scheduler.py'
            a, b = ast.parse(before), ast.parse(after)
            old_defs = {n.name: ast.dump(n, include_attributes=False) for n in a.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
            new_defs = {n.name: ast.dump(n, include_attributes=False) for n in b.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
            assert all(old_defs[k] == new_defs[k] for k in old_defs)
            assert set(new_defs)-set(old_defs) == {'ConstantLR'}
            changes.append(dict(name=name, before=dict(source=before.decode(), **pin(before)),
                after=dict(source=after.decode(), **pin(after)), all_old_class_and_function_AST_unchanged=True,
                added_definitions=['ConstantLR']))
    assert len(unchanged) == 15 and len(changes) == 1
    candidate = dict(pre)
    candidate['client'] = str(NEW/'client')
    candidate['client_manifest'] = row(NEW/'MANIFEST.json')
    for key in pre:
        if key not in ('client', 'client_manifest'):
            assert enc(pre[key]) == enc(candidate[key])
    pre_new_raw = enc(candidate)
    put(D/'PREDECLARED.v2.json', pre_new_raw)
    identity_raw = (D/'FIXED_NATIVE_IDENTITY.json').read_bytes()
    assert (len(identity_raw), pin(identity_raw)['sha256']) == (2401, 'bef22400be2804549f2adb2119d790ca7ee2b609dd3b1d4ed9df60b5d45cb48f')
    identity = json.loads(identity_raw)
    candidate_identity = dict(identity)
    candidate_identity['predeclared'] = row(D/'PREDECLARED.v2.json')
    identity_new_raw = enc(candidate_identity)
    put(D/'FIXED_NATIVE_IDENTITY.v2.json', identity_new_raw)
    source = (D/'PREPARE_NATIVE_REQUEST.py').read_bytes()
    assert pin(source)['sha256'] == '9abc2ba3ed7cd904fe290c40601fbe3526667bc345a3c4263110ddfec723969c'
    before, after = b"identity_path = D/'FIXED_NATIVE_IDENTITY.json'", b"identity_path = D/'FIXED_NATIVE_IDENTITY.v2.json'"
    assert source.count(before) == 1
    new_source = source.replace(before, after)
    assert new_source.count(after) == 1 and new_source.replace(after, before) == source
    compile(new_source, 'PREPARE_NATIVE_REQUEST.v2.py', 'exec', dont_inherit=True)
    put(D/'PREPARE_NATIVE_REQUEST.v2.py', new_source)
    relation = dict(schema='heptatorch.D7.sum36.unified-client.complete-adaptation.v2',
        authorization='Root explicitly selected the b7 unified client16; no native request existed or application had started under the previous prepared client binding.',
        unchanged_complete_client_files=unchanged, changes=changes,
        predeclaration=dict(before=dict(source=pre_raw.decode(), **pin(pre_raw)), after=dict(source=pre_new_raw.decode(), **pin(pre_new_raw)), changed_keys=['client', 'client_manifest']),
        identity=dict(before=dict(source=identity_raw.decode(), **pin(identity_raw)), after=dict(source=identity_new_raw.decode(), **pin(identity_new_raw)), changed_keys=['predeclared']),
        request_preparer=dict(before=dict(source=source.decode(), **pin(source)), after=dict(source=new_source.decode(), **pin(new_source)), edit=dict(before=before.decode(), after=after.decode(), occurrences=1)),
        numerical_comparator_worker_and_outer_byte_identical=True, original36_reference_plan_unchanged=True,
        new_Torch_native_VM_execution=False, old_prepared_controls_preserved=True)
    put(D/'COMPLETE_CLIENT_CONTROL_RELATION.json', enc(relation))
    print(json.dumps(dict(status='PASS_EXACT_UNIFIED_CLIENT16_INPUT_ADAPTATION_ONLY',
        same_complete_files=15, old_scheduler_definitions_unchanged=True, added_class='ConstantLR',
        native_identity=pin(identity_new_raw), references_rerun=False, native_executed=False)))

if __name__ == '__main__':
    main()
