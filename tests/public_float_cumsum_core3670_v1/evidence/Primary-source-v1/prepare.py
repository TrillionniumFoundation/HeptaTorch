import ast,hashlib,json,re,shutil,stat,subprocess,sys,time
from pathlib import Path
OLD=Path('/tmp/heptatorch-public-metadata3606-v1/observer-v2')
OUT=Path('/tmp/heptatorch-public-cumsum-core3670-v1')
PACKAGE=OUT/'native'
PRODUCTION=Path('/run/heptatorch-combined-core3670-v3/package')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
old_lock=(OLD/'source-lock.json').read_bytes()
assert pin(old_lock)==dict(bytes=3551,sha256='817387ff22a355eba1752217ee465f5b8388e0702612e082114a4bfd3d1e6e35')
old_index=json.loads(old_lock)
assert len(old_index['files'])==25
original={'source-lock.json':old_lock}
for name,want in old_index['files'].items():
 raw=(OLD/name).read_bytes();assert pin(raw)==want;original[name]=raw
manifest=(PRODUCTION/'native-source-manifest.json').read_bytes()
assert pin(manifest)==dict(bytes=8049,sha256='5ba9b7f7b9158dac296727007fd376d4bf7a831f5880ce903a1a22b45ea10a20')
production_index=json.loads(manifest)
assert len(production_index['files'])==50 and production_index['functions']==3670
production={}
for name,want in production_index['files'].items():
 path=PRODUCTION/name;a=path.stat();raw=path.read_bytes();b=path.stat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
 assert pin(raw)==want;production[name]=raw
OUT.mkdir(exist_ok=False);PACKAGE.mkdir()
for name,raw in original.items():
 path=PACKAGE/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
records=[]
def derive(name,changes):
 old=original[name];text=old.decode();rows=[]
 for before,after,count in changes:
  assert before!=after and text.count(before)==count,(name,before[:100],text.count(before),count)
  text=text.replace(before,after);rows.append(dict(before=before,after=after,count=count))
 raw=text.encode();value=text
 for row in reversed(rows):
  assert value.count(row['after'])==row['count'],(name,row['after'][:100])
  value=value.replace(row['after'],row['before'])
 assert value.encode()==old
 basis='basis/'+name.replace('.py','_v2.py').replace('.md','_v2.md')
 (PACKAGE/basis).write_bytes(old);(PACKAGE/name).write_bytes(raw)
 records.append(dict(basis_file=basis,derived_file=name,basis=pin(old),derived=pin(raw),changes=rows))
derive('common.py',[
 ('b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed','a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5',1),
 ('SOURCE_BYTES=11633942','SOURCE_BYTES=11813908',1),
 ('heptatorch.public-cumsum224.native-source.v2','heptatorch.public-cumsum224.native-source.core3670.v1',1),
])
derive('cold_admission.py',[
 ('CANDIDATE=dict(bytes=11633942,sha256=common.SOURCE)','CANDIDATE=dict(bytes=11813908,sha256=common.SOURCE)',1),
 ('PACKAGE_MANIFEST=dict(bytes=6646,sha256="cbbebf83d2f5930c9b3856857373ca1368ec94d50d06647a706288c29eb68fdf")','PACKAGE_MANIFEST=dict(bytes=8049,sha256="5ba9b7f7b9158dac296727007fd376d4bf7a831f5880ce903a1a22b45ea10a20")',1),
 ('3607','3670',8),
 ('len(manifest["files"])==41','len(manifest["files"])==50',1),
 ('public_cumsum_API_qualified','combined_public_APIs_qualified',2),
 ('PASS_COMPLETE_CUMSUM_PAIRED_COLD_READBACK','PASS_COMPLETE_CORE3670_PAIRED_COLD_READBACK',1),
])
derive('README.md',[
 ('# Public float cumsum and rank-N typed metadata, ordinary224 gate v2','# Public cumsum224 on combined core3670',1),
 ('complete3607-function aggregate (11,633,942 bytes, SHA256 b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed)','complete3670-function aggregate (11,813,908 bytes, SHA256 a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5)',1),
])
old_verify=re.search(r'(?ms)^def verify\(sources\):\n.*?(?=^def main\(\):)',original['check_source.py'].decode())
assert old_verify
new_verify='''def verify(sources):
 outer=json.loads(sources["combined-inverse.json"])["records"]
 common.need(len(outer)==4,"all four complete combined-core consumer inverses")
 proofs=[inverse(sources,row) for row in outer]
 old_index_raw=sources["basis/source-lock-v2.json"]
 common.need(common.pin(old_index_raw)==dict(bytes=3551,sha256="817387ff22a355eba1752217ee465f5b8388e0702612e082114a4bfd3d1e6e35"),"complete original3607 observer source index")
 old_index=json.loads(old_index_raw)
 mapping={row["derived_file"]:row["basis_file"] for row in outer}
 inherited={name:sources[mapping.get(name,name)] for name in old_index["files"]}
 for name,want in old_index["files"].items():common.need(common.pin(inherited[name])==want,"all25 complete original3607 observer files retained")
 prior=common.module(HERE/"basis/check_source_v2.py",sources["basis/check_source_v2.py"],"public_cumsum_complete_original3607_source_check")
 result=prior.verify(inherited)
 common.need(len(result["negative_controls"])==18,"all eighteen original whole-source rejection controls executed")
 controls=[]
 for index,row in enumerate(outer):
  for target in (row["basis_file"],row["derived_file"]):
   bad=dict(sources);bad[target]+=b"# changed input\\n"
   try:inverse(bad,row)
   except ValueError:controls.append(dict(record=index,changed=target,rejected=True))
   else:raise ValueError("combined consumer inverse accepted changed complete source")
 common.need(len(controls)==8,"all eight additional complete-source rejection controls")
 result.update(complete_original3607_source_preserved=True,combined_whole_file_inverses=proofs,
               inherited_source_files=len(inherited),source_files=len(sources),
               combined_negative_controls=controls,all26_source_controls_preserved=True,
               combined_core_numerical_qualification_transferred=False)
 return result
'''
derive('check_source.py',[(old_verify.group(),new_verify,1)])
(PACKAGE/'basis/source-lock-v2.json').write_bytes(old_lock)
(PACKAGE/'combined-inverse.json').write_bytes(js(dict(schema='heptatorch.public-cumsum224.core3670-consumer.v1',records=records,original_source_lock=pin(old_lock),candidate=production_index['source'],whole_production_manifest=pin(manifest),all224_reference_and_engine_unchanged=True,all_original_resources_and_cold_predicates_unchanged=True,native_identity_must_be_actual=True,numerical_qualification_transferred=False)))
for name in ('engine.py','run.py','wrapper.py','transport.py','wire.py','reference_admission.py','runtime_admission.py','abi_checks.py','observer-inverse.json','derivations.json'):
 assert (PACKAGE/name).read_bytes()==original[name]
paths={p.relative_to(PACKAGE).as_posix():pin(p.read_bytes()) for p in sorted(PACKAGE.rglob('*')) if p.is_file() and p.name!='source-lock.json'}
assert len(paths)==31
(PACKAGE/'source-lock.json').write_bytes(js(dict(schema='heptatorch.public-cumsum224.native-source.core3670.v1',files=paths)))
for path in PACKAGE.rglob('*.py'):compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0)
for name,raw in production.items():assert (PRODUCTION/name).read_bytes()==raw
(OUT/'exact-production-manifest.json').write_bytes(manifest)
(OUT/'preparation.json').write_bytes(js(dict(status='PASS_COMPLETE_CONSUMER_DERIVATION_ONLY',source_lock=pin((PACKAGE/'source-lock.json').read_bytes()),source_files=32,whole_consumer_inverses=records,production_manifest=pin(manifest),production_paths_all50_whole_bytes_read=True,actual_native_pending=True,source_reference_cold_runtime_admission_pending=True,new_Torch=False,new_native=False)))
print(json.dumps(dict(status='PASS_COMPLETE_CONSUMER_DERIVATION_ONLY',source_lock=pin((PACKAGE/'source-lock.json').read_bytes()),source_files=32,actual_native_pending=True),sort_keys=True))
