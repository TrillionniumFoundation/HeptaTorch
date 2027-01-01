import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
a=(R.parent/'integration88f4-mov32-v1/CAPTURE_INSTALL.py').read_text()
assert hashlib.sha256(a.encode()).hexdigest()=='fef692f65b6e345f9ab7d9b5e33448b02aa8858f5fb47430702986e238f74c07'
begin=a.index("    for name in ('BUILD_RELEASE.py'")
end=a.index(':\n        path = BASE / name',begin)+1
names=('BUILD_RELEASE.py','INSTALL_TEMPLATE.py','CHECK_INSTALL.py','CAPTURE_INSTALL.py','REQUEST_INSTALLED_SMOKE.json','REQUEST_INSTALLED_SMOKE.v2.json','DERIVE_RELEASE_CONTROLS.py','DERIVE_RELEASE_CONTROLS.v2.py','FIX_CLIENT_RECORD_ROLE_COUNT.py','COMPLETE_DERIVER_ROLE_COUNT_INVERSE.json','COMPLETE_RELEASE_BUILDER_RELATION.json','VALIDATED_CLIENT14_BINDING.json','DERIVE_SMOKE_CONTROLS.py','COMPLETE_SMOKE_RELATION.json','BIND_ORIGINAL_SMOKE_REQUEST.py','COMPLETE_SMOKE_REQUEST_ROLE_RELATION.json','DERIVE_CAPTURE_CONTROLS.py','COMPLETE_CAPTURE_RELATION.json','basis/ENTRY.py')
anchor="    attrs = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')\n    for path, physical, expected in watched:"
extra="    for local, target in [('PREPARE_COMPACT_RUNTIME.py', 'PREPARE_COMPACT_RUNTIME.py'), ('RUN_COMPACT_NATIVE65_ONCE.py', 'RUN_COMPACT_NATIVE65_ONCE.py'), ('COMPLETE_COMPILER_BINDING_INVERSE.json', 'COMPLETE_COMPILER_BINDING_INVERSE.json'), ('PREPARATION_REPORT.json', 'PREPARATION_REPORT.json'), ('package/PROFILE.json', 'package/PROFILE.json'), ('native38b5a8b2-mov32-local-v1/REPORT.json', 'native65/REPORT.json'), ('native38b5a8b2-mov32-local-v1/cold/build.json', 'native65/build.json')]:\n        path = BASE / local\n        raw = read(path, watched)\n        raw.decode('utf-8')\n        publications.append({'path': 'tools/current_runtime/current38b5_mov32_build_v1/' + target, 'local_path': str(path), **pin(raw)})\n"
changes=[('integration88f4-mov32-v1','integration38b5-mov32-v1'),('current88f4_mov32_release_v1','current38b5_mov32_release_v1'),('current88f4-mov32-release-install-v1','current38b5-mov32-release-install-v1'),('== 28','== 32'),("'original_files': 28","'original_files': 32"),('PASS_COMPLETE28_ORIGINAL_FILES','PASS_COMPLETE32_ORIGINAL_FILES'),('50352162','50370719'),(a[begin:end],'    for name in '+repr(names)+':'),(anchor,extra+anchor)]
b=a;edits=[]
for x,y in changes:
 n=b.count(x);assert n>0 and y not in b,x
 b=b.replace(x,y);edits.append(dict(before=x,after=y,count=n))
v=b
for e in reversed(edits):assert v.count(e['after'])==e['count'];v=v.replace(e['after'],e['before'])
assert v==a;ast.parse(b)
relation=dict(schema='heptatorch.adam38b5-release-complete-capture-inverse.v1',before_utf8=a,after_utf8=b,edits=edits,complete_forward_and_reverse=True,original30CPU_60wall_512MiB_and_all_readback_algorithms_unchanged=True,original_failed_v1_derivation_retained=True,native_executed=False)
for n,s in [('CAPTURE_INSTALL.py',b),('COMPLETE_CAPTURE_RELATION.json',json.dumps(relation,sort_keys=True,indent=2)+'\n')]:
 with(R/n).open('x')as f:assert f.write(s)==len(s)
 assert(R/n).read_text()==s
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_INVERSE',capture=dict(bytes=len(b.encode()),sha256=hashlib.sha256(b.encode()).hexdigest())),sort_keys=True))
