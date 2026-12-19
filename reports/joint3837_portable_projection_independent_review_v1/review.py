"""Read-only independent full-source review of the portable projection preparer."""
import ast
import hashlib
import json
import stat
import sys
from pathlib import Path

ROOT = Path('/run/heptatorch-root-joint3837-portable-v1')
PACKAGE = ROOT / 'projection-preparer-package'
OUT = Path(__file__).resolve().parent
audit = {'process_attempts': 0, 'Torch_import_attempts': 0}


def hook(event, args):
    if event.startswith('subprocess') or event in ('os.system', 'os.posix_spawn', 'os.fork', 'os.forkpty', 'os.exec'):
        audit['process_attempts'] += 1
        raise RuntimeError('review may not run any producer or workload')
    if event == 'import' and args and (str(args[0]) == 'torch' or str(args[0]).startswith('torch.')):
        audit['Torch_import_attempts'] += 1
        raise RuntimeError('review may not import Torch')


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def inverse(before, after, record):
    assert pin(before) == record['original'] and pin(after) == record['derived']
    x = before
    for e in record['changes']:
        a, b = e['before'].encode(), e['after'].encode()
        assert x.count(a) == e['count']
        x = x.replace(a, b)
    assert x == after
    for e in reversed(record['changes']):
        a, b = e['before'].encode(), e['after'].encode()
        assert x.count(b) == e['count']
        x = x.replace(b, a)
    assert x == before
    return len(record['changes'])


assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
sys.addaudithook(hook)
files = {p.name: p.read_bytes() for p in PACKAGE.iterdir() if p.is_file()}
assert len(files) == 8 and not any(p.is_symlink() for p in PACKAGE.rglob('*'))
lock = json.loads(files['source-lock.json'])
assert len(lock['files']) == 7 and {r['path'] for r in lock['files']} == set(files) - {'source-lock.json'}
for row in lock['files']:
    path = PACKAGE / row['path']
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and stat.S_IMODE(s.st_mode) == row['mode'] == 0o644
    assert pin(files[row['path']]) == {k: row[k] for k in ('bytes', 'sha256')}
new_count = inverse(files['basis-current-prepare.py'], files['prepare.py'], json.loads(files['portable-prepare-inverse.json']))
old_count = inverse(files['basis-prepare-reshape113.py'], files['basis-current-prepare.py'], json.loads(files['prepare-inverse.json']))
assert new_count == 7 and old_count == 16
original_lock = json.loads(files['basis-current-source-lock.json'])
for row in original_lock['files']:
    name = 'basis-current-prepare.py' if row['path'] == 'prepare.py' else row['path']
    assert pin(files[name]) == {k: row[k] for k in ('bytes', 'sha256')}
derive = (ROOT / 'derive_projection.py').read_bytes()
tree = ast.parse(derive)
stops = [i for i, node in enumerate(tree.body) if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'output' for t in node.targets)]
assert len(stops) == 1
prefix = ast.Module(body=tree.body[:stops[0]], type_ignores=[])
namespace = {'__file__': str(ROOT / 'derive_projection.py'), '__name__': 'independent_readonly_derivation'}
exec(compile(prefix, 'independent-full-original-derivation-prefix', 'exec'), namespace)
assert namespace['files'] == files and len(namespace['pairs']) == 7
before = files['basis-current-prepare.py'].decode()
after = files['prepare.py'].decode()
anchor = ' proof=json.loads(read(SOURCE_ROOT/"source-admission.json",PROOF))\n'
assert before.count(anchor) == after.count(anchor) == 1
assert before[before.index(anchor):] == after[after.index(anchor):]
def read_ast(source):
    functions = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == 'read']
    assert len(functions) == 1
    return ast.dump(functions[0], include_attributes=False)
assert read_ast(before) == read_ast(after)
assert 'p.add_argument(\'--source-proof-bytes\',type=int,required=True)' in after
assert 'p.add_argument(\'--source-proof-sha256\',required=True)' in after
assert 'for path,row in proof["inputs"].items():read(Path(path),row,row["mode"],row["physical"])' in after
assert 'len(status_proof["negative_controls"])==7' in after
assert 'len(lock["files"])==13' in after and 'unchanged_12_files=' in after
assert 'all_original_budgets_unchanged=derived["budgets"]==policy["budgets"]' in after
assert 'outer_timeout_seconds=3600,original_phase_seconds=1200' in after
assert pin(files['old_admit_readonly.py']) == dict(bytes=10435, sha256='462c57eddb8ce000a967bf36667b4abf1c70fc53f7de868e348b34187bec807f')
for name, raw in files.items():
    assert (PACKAGE / name).read_bytes() == raw
assert (ROOT / 'derive_projection.py').read_bytes() == derive
assert audit == {'process_attempts': 0, 'Torch_import_attempts': 0}
report = dict(schema='heptatorch.joint3837.portable_projection.independent_whole_source_review.v1',
              status='PASS_COMPLETE_TWO_LAYER_INVERSES_AND_PRESERVED_PROJECTION_GATES',
              inputs={name: pin(raw) for name, raw in files.items()}, derivation=pin(derive),
              new_whole_inverse_edits=7, original_whole_inverse_edits=16,
              exact_original5_source_lock_validated=True, entire8_source_rederived_without_writing=True,
              complete_post_source_proof_gate_tail_unchanged=True, physical_reader_AST_unchanged=True,
              explicit_actual_source_proof_pin_required=True, complete_source_proof_input_reread_loop_preserved=True,
              unchanged_old_admit_source_and7_controls=True, original14_projection_closed_package_gate_preserved=True,
              original12_projection_unchanged_body_gate_preserved=True, original1200_3600_budgets_preserved=True,
              review_kind='complete source read, both whole inverses, and exact source derivation; no physical producer output admission',
              path_resolution_note='CLI roots and files are canonicalized with resolve(strict=True) before admission. The unchanged lstat/single-link/mode/physical predicates apply to those resolved targets; this review does not claim rejection of a symlink alias supplied as a new CLI argument.',
              audit=audit, source_producer_executed=False, projection_producer_executed=False,
              native_executed=False, Torch_executed=False, numeric_qualification_granted=False)
text = json.dumps(report, sort_keys=True, indent=2) + '\n'
with (OUT / 'report-v2.json').open('x') as f:
    f.write(text)
print(text, end='')
