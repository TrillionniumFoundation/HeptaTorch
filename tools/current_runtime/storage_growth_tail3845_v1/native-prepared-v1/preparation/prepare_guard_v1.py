#!/usr/bin/env python3
from pathlib import Path
import ast,hashlib,importlib.util,json
W=Path(__file__).resolve().parent;OLD=Path('/run/heptatorch-root-float-cumprod3844-v1')
spec=importlib.util.spec_from_file_location('complete_successor_edits',W/'prepare_native_v1.py');E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
pin,encode,save,edit=E.pin,E.encode,E.save,E.edit
def main():
 old=(OLD/'prepare_projection.py').read_bytes()
 extra='''    serialization_before = updated.decode()
    updated = (json.dumps(changed, sort_keys=True, indent=2, allow_nan=False) + '\\n').encode()
    need(json.loads(updated) == changed, 'complete serialization preserves exactly two changed values')
    edits.append(dict(before=serialization_before, after=updated.decode(), key='complete_serialization'))
    text = updated.decode()
'''
 lock_extra='''    lock_record = json.loads(newlock)
    policy_row = next(row for row in lock_record['files'] if row['path'] == 'policy.json')
    old_git = policy_row['git_blob']
    new_git = hashlib.sha1(b'blob ' + str(len(updated)).encode() + b'\\0' + updated).hexdigest()
    policy_row['git_blob'] = new_git
    newlock = (json.dumps(lock_record, sort_keys=True, indent=2, allow_nan=False) + '\\n').encode()
    recovered = newlock.decode().replace(newsha, oldsha, 1).replace(new_git, old_git, 1).encode()
    need(recovered == files['source-lock.json'], 'whole source lock SHA and actual Git blob inverse')
'''
 edits=[('9fa5a8e17cfb2dbc16c69b5a5354537758c07702511d574f44b90dd0ffedc9c0','f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d',1),
 ('fixed whole Saved3840 projection lock','fixed whole cumprod3844 projection lock',1),('cumprod3844_','storagegrowth3845_',3),
 ('expected, old, current, derivations = D.derived(parent)','expected, old, current = D.derive(parent)',1),('D.NAME','D.TARGET',3),
 ("'functions': 3844","'functions': 3845",1),('    for edit in reversed(edits):\n',extra+'    for edit in reversed(edits):\n',1),
 ('    args.output.mkdir(parents=True)\n',lock_extra+'    args.output.mkdir(parents=True)\n',1)]
 preparer,pinv=edit(old,edits)
 oldguard=(OLD/'guard.py').read_bytes()
 guard_edits=[('cumprod3844 successor','storagegrowth3845 successor',1),
 ('HeptaTorch-float-cumprod3844-paired-native-H-v1','HeptaTorch-storage-growth3845-paired-native-H-v1',1),
 ('HeptaTorch-f32-saved-binary-retains3840-H-v1/actual','HeptaTorch-float-cumprod3844-paired-native-H-v1/actual',1),
 ("SOURCE = dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')","SOURCE = dict(bytes=12613081, sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')",1),
 ("PARENT_SOURCE = dict(bytes=12592828, sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')","PARENT_SOURCE = dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')",1),
 ("PARENT / 'source/grafted/aggregate.hepta'","PARENT / 'source/aggregate.hepta'",1),
 ("(PARENT / 'report.json', dict(bytes=20623, sha256='926b39113c56230a28e692845195a76eb40df6f7dba01847ad00049772197121'))","(PARENT.parent / 'report.json', dict(bytes=19573, sha256='97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af'))",1),
 ("(PARENT / 'source/report.json', dict(bytes=4319746, sha256='f7c22a14026de1bbc15bcf01a610a556a446220480bc1f7c224f60d0a6e82322'))","(Path('/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1/actual/admission.json'), dict(bytes=9835129, sha256='328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1'))",1),
 ('heptatorch.float-cumprod3844.paired-native-controller.v1','heptatorch.storagegrowth3845.paired-native-controller.v1',1),
 ("PARENT / 'source/projection-package'","PARENT / 'projection-package'",1),
 ("gate['external_calls'] == 30931","gate['external_calls'] == 30961",1),
 ('PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY','PASS_COMPLETE_3845_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY',1),('external_calls=30931','external_calls=30961',1)]
 guard,ginv=edit(oldguard,guard_edits)
 for raw in(preparer,guard):ast.parse(raw.decode())
 before=next(n for n in ast.walk(ast.parse(oldguard))if isinstance(n,ast.FunctionDef)and n.name=='run');after=next(n for n in ast.walk(ast.parse(guard))if isinstance(n,ast.FunctionDef)and n.name=='run');assert ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False)
 out=W/'runtime-package-v2';assert not out.exists()
 for p in(W/'runtime-package-v1').rglob('*'):
  if p.is_file()and p.name!='runtime-source-index.json':
   rel=p.relative_to(W/'runtime-package-v1');parts=rel.parts
   if parts[0]=='projection-package':rel=Path('expected-projection-package',*parts[1:])
   save(out/rel,p.read_bytes())
 save(out/'guard.py',guard);save(out/'prepare_projection.py',preparer)
 supervisor=(OLD/'projection-package/basis-process.py').read_bytes();assert pin(supervisor)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523');save(out/'basis-process.py',supervisor)
 files={p.relative_to(out).as_posix():pin(p.read_bytes())for p in out.rglob('*')if p.is_file()};assert len(files)==36
 save(out/'runtime-source-index.json',encode(dict(schema='heptatorch.storagegrowth3845.runtime-controller-source.v1',files=files)))
 for name,before,after,inv in [('guard.py',oldguard,guard,ginv),('prepare_projection.py',old,preparer,pinv)]:
  save(W/'guard-preparation-v1'/('basis-'+name),before);save(W/'guard-preparation-v1'/(name+'-inverse.json'),encode(inv))
 report=dict(status='PASS_COMPLETE_COLD_CONTROLLER_AND_PREPARER_INVERSES',source=pin((W/'derived-v1/aggregate.hepta').read_bytes()),files=files,unchanged_original_supervisor=pin(supervisor),all_original_guard_run_AST_unchanged=True,phase_timeout_seconds=1200,outer_timeout_seconds=3600,compiler_executed=False,native_executed=False)
 save(W/'guard-preparation-v1/report.json',encode(report));print(json.dumps({k:v for k,v in report.items()if k!='files'},sort_keys=True))
if __name__=='__main__':main()
