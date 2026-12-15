import hashlib,json,pathlib,stat
home=pathlib.Path('/home/qian-qi')
run=home/'heptatorch-1b03-generator131-current2019-run-v2'
oldrun=home/'heptatorch-1b03-generator131-current2019-run-v1'
out=home/'heptatorch-1b03-generator131-complete-publication-v1'
assert out.is_dir()
def read(path):
 p=pathlib.Path(path);st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink()
 raw=p.read_bytes();assert len(raw)==st.st_size
 return raw
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw))
required=[
 dict(path=str(run/'report.json'),status='PASS_COMMON2019_ORIGINAL_GENERATOR131'),
 dict(path=str(run/'native-original131/report.json'),status='PASS_CURRENT2019_GENERATOR131'),
 dict(path=str(run/'pure-readback.json'),status='PASS_COMPLETE_ORIGINAL131_PURE_READBACK'),
 dict(path=str(oldrun/'report.json'),status='FAIL'),
 dict(path=str(oldrun/'native-original131/report.json'),status='PASS_CURRENT2019_GENERATOR131'),
 dict(path=str(home/'heptatorch-1b03-generator131-prepare-v1/report.json'),status='FAIL'),
 dict(path=str(home/'heptatorch-1b03-generator131-prepare-v2/report.json'),status='FAIL'),
 dict(path=str(home/'heptatorch-1b03-generator131-source-v4-finalize.json'),status='PASS_CURRENT2019_WHOLE_SOURCE_ORIGINAL_CG_CLOSURE_OWNER_INVERSE_AND_ABI_TOOL_PAIR'),
 dict(path=str(home/'heptatorch-1b03-generator131-source-v5-stage.json'),status='PASS_CURRENT2019_WHOLE_SOURCE_ORIGINAL_CG_CLOSURE_OWNER_INVERSE_AND_ABI_TOOL_PAIR'),
 dict(path='/data/heptatorch-1b03-generator131-toolchain-v1/abi32-pair-v1.json',status='PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR')]
for item in required:
 raw=read(item['path']);value=json.loads(raw);assert value['status']==item['status']
 item['sha256']=sha(raw)
subjects=[run,oldrun,home/'heptatorch-1b03-generator131-path-diagnostic-v1',
 home/'heptatorch-1b03-generator131-prepare-v1',home/'heptatorch-1b03-generator131-prepare-v2',
 home/'heptatorch-1b03-generator131-source-v2-stage.json',
 home/'heptatorch-1b03-generator131-source-v4-finalize.json',
 home/'heptatorch-1b03-generator131-source-v5-stage.json',
 home/'heptatorch-1b03-generator131-transfer-v1',out/'source',out/'authority',
 pathlib.Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native'),
 pathlib.Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/source'),
 pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-cold-a-v1'),
 pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-cold-b-v1'),
 pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-source'),
 pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-pair-v1.json'),
 pathlib.Path('/data/heptatorch-1b03-original35/private-copy-manifest-v2.json')]
subjects += [home/('heptatorch-1b03-generator131-current2019-src-v'+str(i)) for i in range(1,6)]
bound={}
reports=[oldrun/'native-original131/report.json',run/'native-original131/report.json',run/'pure-readback.json',pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-pair-v1.json')]
for report in reports:
 value=json.loads(read(report))
 for name,pin in value['inputs'].items():
  p=pathlib.Path(name);assert p.is_absolute() and p.resolve(strict=True)==p
  raw=read(p);assert len(raw)==pin['bytes'] and sha(raw)==pin['sha256']
  if name in bound:assert bound[name]==dict(bytes=len(raw),sha256=sha(raw))
  bound[name]=dict(bytes=len(raw),sha256=sha(raw))
  if not any(p==q or p.is_relative_to(q) for q in subjects):subjects.append(p)
seen=set();includes=[]
for p in sorted(subjects,key=lambda p:str(p)):
 assert p.exists() and p.resolve(strict=True)==p
 assert not any(p==q or p.is_relative_to(q) or q.is_relative_to(p) for q in seen)
 seen.add(p);includes.append('machine/'+str(p)[1:])
plan=dict(roots={'machine':'/'},includes=includes,required_reports=required)
(out/'plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
proof=dict(schema='heptatorch.generator131.complete-archive-input-proof.v1',status='PASS_EXACT_COMPLETE_ORIGINAL_GENERATOR131_ARCHIVE_PLAN',bound_inputs=bound,rootselections=[str(p) for p in sorted(seen)],required_reports=required,preserved_all_prior_source_stages=True,preserved_full_failed_native_run=True,full_original131_native_and_pure_required=True,missing_or_overlapping_inputs_allowed=False)
(out/'authority/archive-input-proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=proof['status'],selections=len(includes),bound_inputs=len(bound),plan=identity(out/'plan.json'),proof=identity(out/'authority/archive-input-proof.json')),sort_keys=True))
