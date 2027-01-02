#!/usr/bin/env python3
"""Rebind the complete original native controller to the single-body F32 sum repair."""
import ast
import hashlib
import json
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-integrated-runtime-v5'
PACKAGE = Path('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package')
OUT = Path('/tmp/heptatorch-root-integrated-runtime-v5/native65')
OLD = B / 'root-integrated-runtime-v4/RUN_NATIVE65.v1.py'


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())


def main():
    old = OLD.read_text()
    new = old
    edits = []
    def change(a, b, count=1):
        nonlocal new
        assert new.count(a) == count, (a, new.count(a), count)
        new = new.replace(a, b)
        edits.append(dict(before=a, after=b, occurrences=count))
    source = PACKAGE / 'source82/tools/current_runtime/source/runtime.hepta'
    assert pin(source.read_bytes())['sha256'] == 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'
    profile = json.loads((PACKAGE / 'PROFILE.json').read_bytes())
    assert profile['source_counts'] == dict(functions=4668, blocks=45290, instructions=215006, units_planned=64)
    change('/tmp/heptatorch-root-integrated-runtime-v4/complete113-v1/package', str(PACKAGE))
    change('/tmp/heptatorch-root-integrated-runtime-v4/native65', str(OUT))
    for tag, path in [('EXPECTED_PROFILE', PACKAGE/'PROFILE.json'), ('SOURCE', source)]:
        line = next(line for line in new.splitlines() if line.startswith(tag+'='))
        wanted = pin(path.read_bytes())
        change(line, tag+'='+json.dumps({k:wanted[k] for k in ['bytes','sha256']}, separators=(',',':')))
    change('{"blocks":45286,"functions":4668,"instructions":214997,"units_planned":64}',
           '{"blocks":45290,"functions":4668,"instructions":215006,"units_planned":64}', 2)
    change('heptatorch.integrated42cc3d30-linear-join.new-local-original65-diagnostic.v1',
           'heptatorch.integratede5b9115d-sum-order.new-local-original65-diagnostic.v1')
    change('exact42cc3d30 integrated LinearLR and variable-parent runtime',
           'exacte5b9115d integrated LinearLR variable-parent and sum-order runtime')
    inverse = new
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['occurrences']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == old
    old_functions = {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    new_functions = {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert set(old_functions) == set(new_functions)
    changed = [name for name in old_functions if old_functions[name] != new_functions[name]]
    assert set(changed) <= {'inspect_inputs','audit_products','main'}
    assert old_functions['limited_child'] == new_functions['limited_child']
    compile(new,str(D/'RUN_NATIVE65.v1.py'),'exec',dont_inherit=True)
    with (D/'RUN_NATIVE65.v1.py').open('x') as stream:
        stream.write(new)
    relation = dict(schema='heptatorch.integratede5b9115d.original65.binding-inverse.v1',
                    before=dict(path=str(OLD),content=pin(old.encode()),text=old),
                    after=dict(content=pin(new.encode()),text=new), edits=edits,
                    whole_inverse_equal=True, changed_metadata_functions=changed,
                    original14_caps_600wall_120pertool_4GiB_unchanged=True,
                    original77806_not_replayed=True)
    (D/'NATIVE65_CONTROL_RELATION.json').write_text(json.dumps(relation,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status='PASS_COMPLETE_NATIVE_CONTROL_BINDING',controller=pin(new.encode()),
                          source_counts=profile['source_counts'],ENTRY=pin((PACKAGE.parent/'ENTRY.py').read_bytes())),sort_keys=True))


if __name__ == '__main__':
    main()
