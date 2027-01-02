#!/usr/bin/env python3
"""Correct the wire observer while retaining the original application failure."""
import ast
import hashlib
import json
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-integrated-runtime-v4'
OLD = D / 'training4-controls-v1/CHECK_TRAINING4.py'
OUT = D / 'training4-audit-v2-controls'


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())


def main():
    OUT.mkdir(exist_ok=False)
    old = OLD.read_text()
    new = old
    edits = []
    def change(a, b):
        nonlocal new
        assert new.count(a) == 1, (a, new.count(a))
        new = new.replace(a, b)
        edits.append(dict(before=a, after=b))
    change('if opcode == 3 and command[1] == 61131:', 'if opcode == 61131:')
    change("                schedulers.append(item)\n",
           "                C.need(command[1] == value == 2 and len(payload) >= 32,\n"
           "                       'actual native scheduler protocol v2')\n"
           "                result_epoch, result_count, semantic_error, groups = struct.unpack_from('<q3Q', payload)\n"
           "                C.need(semantic_error == 0 and len(payload) == 32 + 16 * groups,\n"
           "                       'complete successful typed scheduler response')\n"
           "                item.update(result_epoch=result_epoch, result_count=result_count, groups=groups)\n"
           "                schedulers.append(item)\n")
    change("    C.need(len(schedulers) >= len(row['spec']['training']), 'actual native scheduler updates')\n",
           "    C.need(len(schedulers) == 3 * (1 + len(row['spec']['training'])),\n"
           "           'all original initialization and three native scheduler commands per step')\n"
           "    for cycle in range(1 + len(row['spec']['training'])):\n"
           "        triple = schedulers[3 * cycle:3 * cycle + 3]\n"
           "        C.need([item['fields'][2] for item in triple] == [2, 3, 0],\n"
           "               'native count, epoch and learning-rate operation order')\n"
           "        for item, mode in zip(triple, [2, 3, 0]):\n"
           "            command = item['fields']\n"
           "            epoch = cycle if mode == 0 else cycle - 1\n"
           "            count = cycle if mode == 2 else cycle + 1\n"
           "            C.need(command[3] == (epoch & 0xffffffffffffffff) and command[4] == count,\n"
           "                   'exact original epoch and step-count request words')\n"
           "            C.need(item['result_epoch'] == (cycle - 1 if mode == 2 else cycle) and\n"
           "                   item['result_count'] == cycle + 1 and\n"
           "                   item['groups'] == (len(row['spec']['lr_words']) if mode == 0 else 0),\n"
           "                   'exact native count and epoch state transition')\n"
           "            C.need(command[5] == (row['spec']['step_size'] if mode == 0 else 1) and\n"
           "                   command[6] == (row['spec']['gamma_word'] if mode == 0 else 4607182418800017408),\n"
           "                   'exact declared scheduler period and scalar words')\n")
    inverse = new
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == 1
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == old
    before = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(old).body if isinstance(n, ast.FunctionDef)}
    after = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)}
    assert set(before) == set(after)
    assert [name for name in before if before[name] != after[name]] == ['audit_wire']
    compile(new, str(OUT / 'CHECK_TRAINING4_AUDIT.v2.py'), 'exec', dont_inherit=True)
    (OUT / 'CHECK_TRAINING4_AUDIT.v2.py').write_text(new)
    relation = dict(schema='heptatorch.training4.scheduler-opcode-observer.inverse.v2',
                    before=dict(path=str(OLD), content=pin(old.encode()), text=old),
                    after=dict(content=pin(new.encode()), text=new), edits=edits,
                    whole_inverse_equal=True, only_function_changed='audit_wire',
                    original_native86442_status='FAIL_ACTUAL_TRAINING_COHORT',
                    original_run_case_and_numeric_differences_unchanged=True,
                    HIA_client_reference_case_plan_and_resource_limits_unchanged=True)
    raw=(json.dumps(relation,indent=2,sort_keys=True)+'\n').encode()
    (OUT / 'COMPLETE_OBSERVER_RELATION.json').write_bytes(raw)
    print(json.dumps(dict(status='PASS_COMPLETE_OBSERVER_INVERSE',worker=pin(new.encode()),
                          relation=pin(raw)),sort_keys=True))


if __name__ == '__main__':
    main()
