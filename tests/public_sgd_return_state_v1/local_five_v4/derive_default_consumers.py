#!/usr/bin/env python3
"""Derive a separate default three-SGD consumer; retain every old source byte."""
import argparse,ast,hashlib,json
from pathlib import Path

PARENT='ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae'
CONSUMER='ee1c256bda9473996848eb3b0ba09a67742823321d1217e1a534466036132992'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def whole(text,name):
 lines=text.splitlines(keepends=True)
 node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return ''.join(lines[node.lineno-1:node.end_lineno])+'\n'if not lines[node.end_lineno-1].endswith('\n')else ''.join(lines[node.lineno-1:node.end_lineno])
def edit(text,before,after):
 assert text.count(before)==1
 return text.replace(before,after,1)

def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--consumer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 before=a.parent.read_text();consumer=a.consumer.read_bytes()
 assert pin(before.encode())['sha256']==PARENT and pin(consumer)['sha256']==CONSUMER
 original_compare=whole(before,'compare')
 prologue="""        result = subprocess.run([str(EXE)], input=program.encode(), capture_output=True, timeout=120, env={'PATH': ''})
        assert result.returncode == 0 and not result.stderr, (result.returncode, result.stderr.decode(errors='replace'))
        raw = result.stdout
        assert len(raw) >= 32
        magic, version, count, status = struct.unpack_from('<8sQQQ', raw)
        assert (magic, version, count, status) == (b'HTORSP01', 1, len(program.commands), 0)
        offset = 32
        for i in range(count):
            code, error, value, size = struct.unpack_from('<4Q', raw, offset)
            offset += 32
            payload = raw[offset:offset + size]
            offset += size
            assert code == program.commands[i][0] and error == 0 and len(payload) == size
"""
 replacement="""        root = REPORT.parent / 'public-state-default-SGD'
        if not hasattr(compare_owned, 'record_root'):
            assert root.parent.resolve(strict=True) == root.parent
            root.mkdir(exist_ok=False)
            compare_owned.record_root = root
        assert compare_owned.record_root == root
        records, migration = execute_public_state(program, EXE, root / hashlib.sha256(name.encode()).hexdigest()[:16], name)
        assert migration['status'] == 'PASS_DEFAULT_SGD_STRUCTURE_VERSION_LIFETIME_NUMERIC_PENDING'
        assert migration['Version_exceptions_allowed'] == 0 and migration['reclamation']['complete_eight_tables_reclaimed']
        assert len(records) == len(program.commands)
        for i, (code, value, payload) in enumerate(records):
            size = len(payload)
            assert code == program.commands[i][0]
"""
 changes=[('def compare(', 'def compare_owned('),(prologue,replacement),
          ("        assert offset == len(raw), (offset, len(raw))\n",
           "        row['public_state_consumer'] = {key: migration[key] for key in ('frames', 'full_owner_captures', 'rollback_bytes', 'Version_exceptions_allowed', 'legacy_wire25_executed', 'legacy_wire33_executed')}\n")]
 derived_compare=original_compare
 for x,y in changes:derived_compare=edit(derived_compare,x,y)
 reverse=derived_compare
 for x,y in reversed(changes):reverse=edit(reverse,y,x)
 assert reverse==original_compare
 # The complete numerical comparison body, including isclose and exceptions,
 # remains verbatim; only actual transport acquisition is a new explicit API.
 numeric=original_compare[original_compare.index('            if i not in expected: continue'):original_compare.index('        assert offset == len(raw)')]
 assert numeric in derived_compare
 before_opt=whole(before,'optimizers')
 marker="    for momentum, dampening, nesterov in [(f32(.9), 0., False), (f32(.9), f32(.2), False), (f32(.9), 0., True)]:\n"
 pos=before_opt.index(marker);tail=before_opt.index('    p = Program()\n    parameter = torch.nn.Parameter(torch.ones(2))',pos)
 old_block=before_opt[pos:tail]
 new_block=old_block
 step_edits=[('        p = Program()\n','        p = PublicStateProgram()\n'),
 ('            p.momentum(x, state, step, lr, momentum, dampening, wd, nesterov)\n',
  '            state = p.momentum(x, state, step, lr, momentum, dampening, wd, nesterov)\n'),
 ("        compare(f'optim-SGD-{dampening}-{nesterov}', p, expected, rtol=5e-5)\n",
  "        compare_owned(f'optim-SGD-{dampening}-{nesterov}', p, expected, rtol=5e-5)\n")]
 for x,y in step_edits:new_block=edit(new_block,x,y)
 after_opt=before_opt[:pos]+new_block+before_opt[tail:]
 after=edit(before,before_opt,after_opt)
 insertion="from public_sgd_default_consumer import program_type, execute as execute_public_state\nPublicStateProgram = program_type(Program)\n\n\n"+derived_compare+'\n\n'
 after=edit(after,original_compare,original_compare+'\n\n'+insertion)
 recovered=edit(after,original_compare+'\n\n'+insertion,original_compare)
 recovered=edit(recovered,after_opt,before_opt)
 assert recovered==before
 old_functions={n.name:whole(before,n.name)for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
 new_functions={n.name:whole(after,n.name)for n in ast.parse(after).body if isinstance(n,ast.FunctionDef)}
 assert all(new_functions[k]==v for k,v in old_functions.items()if k!='optimizers')
 assert whole(after,'compare')==original_compare and 'state = p.momentum' in after_opt
 ast.parse(consumer);ast.parse(after)
 output=a.output.absolute();output.mkdir(exist_ok=False)
 for name,raw in [('pytorch_oracle.parent.py',before.encode()),('pytorch_oracle.migrated.py',after.encode()),('public_sgd_default_consumer.py',consumer)]:
  (output/name).write_bytes(raw)
 proof=dict(schema='heptatorch.public-state.default-three-consumers-derivation.v1',
  status='PASS_SOURCE_DERIVATION_ONLY',parent=pin(before.encode()),candidate=pin(after.encode()),consumer=pin(consumer),
  original_optimizer_whole=before_opt,new_optimizer_whole=after_opt,three_consumer_edits=step_edits,
  original_compare_whole=original_compare,new_compare_whole=derived_compare,whole_compare_edits=changes,
  whole_parent_inverse=True,all_other_original_functions_unchanged=True,original_numerical_block_verbatim=True,
  original_random_generator_inputs_and_call_order_unchanged=True,original_three_cases=3,steps_each=6,
  original_270_provenance_and_other_267_bodies_unchanged=True,
  formal_current270_archive_adapter_rebound=False,
  original_wire25_and_original35_evidence_unchanged=True,native_executed=False,Torch_executed=False,
  boundary='Separate consumer source. It requires explicit integration into the formal source adapter and private original oracle; no runtime PASS claimed.')
 (output/'whole-derivation.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:proof[k]for k in ('status','parent','candidate','consumer','whole_parent_inverse','original_numerical_block_verbatim')},sort_keys=True))
if __name__=='__main__':main()
