import hashlib,json,pathlib,stat
home=pathlib.Path('/home/qian-qi');data=pathlib.Path('/data')
base=home/'heptatorch-1b03-numeric485-complete-publication-v1'
run=home/'heptatorch-1b03-numeric485-current2019-run-v3'
old=home/'heptatorch-1b03-numeric485-current2019-run-v2'
first=data/'heptatorch-1b03-numeric485-current2019-run-v1'
def read(p):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 raw=p.read_bytes();assert len(raw)==s.st_size
 return raw
def pin(p):
 raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
required=[
 dict(path=str(run/'driver-report.json'),status='PASS_COMPLETE_ORIGINAL_NUMERIC485_COMMON2019',sha256='c618c0719b2be4df07a9d2f8c838e5ece77c684eefe546bb743a66343243e456'),
 dict(path=str(run/'numeric485/report.json'),status='PASS',sha256='ef510e09f67f874a48ab62b2e8725bf1fc54293554cce5e3262331aedf43ea15'),
 dict(path=str(run/'independent-physical-qualification.json'),status='PASS_ALL_ORIGINAL485_PHYSICAL_PREDICATES',sha256='b85f2d40e6209504fa01c1e9f305799c86f158907ea091975a91b21246b3b645'),
 dict(path=str(old/'driver-report.json'),status='FAIL',sha256='cefb886ce9abc34d2fb40801dcfbcf86aff9d440dd57e802f06fd51adb2e5047'),
 dict(path=str(old/'numeric485/report.json'),status='FAIL',sha256='96903a640192328a24e15a2070aaca371ce28cb013e356aa33336bccbd29b1ae'),
 dict(path=str(first/'driver-report.json'),status='FAIL',sha256='9c6b8ad90f746d738484072f32a649d954c5cb174d3133c44098a0da442aaa58'),
 dict(path=str(home/'heptatorch-1b03-numeric485-current2019-src-v2/derivation.json'),status='PREPARED_NUMERIC485_COMMON2019_NOT_RUN',sha256='ac657c946ba3575f1e1e622f34dd2484626ba6594230e3ab9afe91cc6b393424'),
 dict(path=str(data/'heptatorch-1b03-numeric485-current2019-src-v1/derivation.json'),status='PREPARED_NUMERIC485_COMMON2019_NOT_RUN',sha256='f9fb49a81dedcd482aced2e0860fd0e63bfe5d5c1738e3001e953b15b874e6f7')]
for item in required:
 raw=read(item['path']);assert hashlib.sha256(raw).hexdigest()==item['sha256'] and json.loads(raw)['status']==item['status']
driver=json.loads(read(run/'driver-report.json'));pure=json.loads(read(run/'independent-physical-qualification.json'))
assert not driver['failures'] and driver['source_before']==driver['source_after']
assert driver['all117_build_artifacts_and_all_source_ancestry_unchanged'] and driver['all17482_private_file_bytes_modes_physical_identities_unchanged']
assert driver['gate']==pure['qualification'] and driver['gate']['cases']==485 and driver['gate']['native_sessions']==496 and driver['gate']['frames']==11244 and driver['gate']['assertions']==42645
subjects=[run,old,first,home/'heptatorch-1b03-numeric485-current2019-src-v2',
 data/'heptatorch-1b03-numeric485-current2019-src-v1',data/'heptatorch-1b03-numeric485-original-src-v1',
 pathlib.Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native'),
 pathlib.Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/source'),
 pathlib.Path('/data/heptatorch-1b03-original35/private-copy-manifest-v2.json'),
 base/'source',base/'git-source',base/'authority']
bound={}
for report in [run/'numeric485/report.json',old/'numeric485/report.json']:
 value=json.loads(read(report));assert isinstance(value['inputs'],dict)
 for name,item in value['inputs'].items():
  p=pathlib.Path(name);assert p.is_absolute() and p.resolve(strict=True)==p
  actual=pin(p);assert actual=={k:item[k] for k in ('bytes','sha256')}
  if name in bound:assert bound[name]==actual
  bound[name]=actual
  if not any(p==q or p.is_relative_to(q) for q in subjects):subjects.append(p)
seen=set();includes=[]
for p in sorted(subjects,key=str):
 assert p.exists() and p.resolve(strict=True)==p
 assert not any(p==q or p.is_relative_to(q) or q.is_relative_to(p) for q in seen)
 seen.add(p);includes.append('machine/'+str(p)[1:])
plan=dict(roots={'machine':'/'},includes=includes,required_reports=required)
(base/'plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
proof=dict(schema='heptatorch.numeric485.complete-archive-plan.v1',status='PASS_EXACT_COMPLETE_ORIGINAL_NUMERIC485_ARCHIVE_PLAN',source_commit='1c31b6678cd324bf7c2dbacff9efbd02e3d386b7',gate=driver['gate'],source_sha256=driver['source_sha256'],native_sha256=driver['native_sha256'],bound_inputs=bound,required_reports=required,all_prior_failures_preserved=True,unknown_opcode_control_change='125->65535 only; expected original status and rollback unchanged',native_qualification_inferred_by_archive=False)
(base/'authority/archive-input-proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=proof['status'],selections=len(includes),bound_inputs=len(bound),plan=pin(base/'plan.json'),proof=pin(base/'authority/archive-input-proof.json')),sort_keys=True))
