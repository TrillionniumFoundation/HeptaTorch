#!/usr/bin/env python3
"""Package only completed common1217 Expm source admission, without re-running validation."""
import hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/'HeptaTorch';T=R/'tools/current_runtime'
OUT=B/'publication-common1217-expm-source-binding-v3'
INV=B/'common1217-expm-publication-inventory-v2/report.json'
SOURCE=B/'common1217-expm-source-binding-v3'
PREP=B/'common1217-expm-identity-preparation-v3'
BINDER=T/'integrated_activation1217_expm1_binding_v3'
PREFIX='tools/current_runtime/integrated_activation1217_expm1_binding_v3/evidence/source-only-v3'
RESTORER="#!/usr/bin/env python3\n\"\"\"Restore the explicitly catalogued compact source-only increment; no runtime qualification.\"\"\"\nimport argparse,hashlib,json,os,stat,tarfile\nfrom pathlib import Path,PurePosixPath\ndef sha(raw):return hashlib.sha256(raw).hexdigest()\ndef main():\n p=argparse.ArgumentParser();p.add_argument('--index',type=Path,required=True);p.add_argument('--parts-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()\n index=json.loads(a.index.read_bytes());assert index['schema']=='heptatorch.expm-common1217.compact-source-archive-index.v1'\n assert not a.output.exists(),'create-only output'\n chunks=[]\n for row in index['parts']:\n  q=a.parts_directory/row['name'];s=q.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1\n  b=q.read_bytes();assert len(b)==row['bytes'] and sha(b)==row['sha256'];chunks.append(b)\n blob=b''.join(chunks);assert len(blob)==index['archive_bytes'] and sha(blob)==index['archive_sha256']\n import io\n with tarfile.open(fileobj=io.BytesIO(blob),mode='r:xz') as tf:\n  members=tf.getmembers();assert [x.name for x in members]==index['tar_member_order']\n  assert len({x.name for x in members})==len(members)\n  for m in members:\n   pos=PurePosixPath(m.name);assert m.isfile() and not pos.is_absolute() and '..' not in pos.parts and '\\\\\\\\' not in m.name\n  mf=tf.extractfile(members[0]).read();assert members[0].name=='MANIFEST.json' and sha(mf)==index['member_manifest_sha256']\n  catalog=json.loads(mf);assert [x['path'] for x in catalog['files']]==[x.name for x in members[1:]]\n  a.output.mkdir(parents=True)\n  count=0;total=0\n  for m,row in zip(members[1:],catalog['files']):\n   pos=PurePosixPath(m.name);assert m.isfile() and not pos.is_absolute() and '..' not in pos.parts and '\\\\' not in m.name\n   assert m.size==row['bytes'] and m.mode==row['mode']\n   raw=tf.extractfile(m).read();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']\n   target=a.output.joinpath(*pos.parts);target.parent.mkdir(parents=True,exist_ok=True)\n   with target.open('xb') as f:f.write(raw)\n   os.chmod(target,row['mode']);s=target.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']\n   assert target.read_bytes()==raw;count+=1;total+=len(raw)\n  result=dict(schema='heptatorch.expm-common1217.compact-source-restoration.v1',status='PASS_ALL_DECLARED_BYTES_AND_MODES',files=count,bytes=total,member_manifest_sha256=sha(mf),archive_sha256=index['archive_sha256'],native_qualification_transferred=False)\n  print(json.dumps(result,sort_keys=True))\nif __name__=='__main__':main()\n"
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+chr(10)).encode()
def read(p,h=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes()
 if h is not None:assert sha(b)==h,(str(p),sha(b),h)
 return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 os.chmod(p,mode)
def inverse(b,edits):
 s=b.decode()
 for e in reversed(edits):
  assert s.count(e['after'])==e.get('count',1),'exact whole-file inverse count'
  s=s.replace(e['after'],e['before'],e.get('count',1))
 return s.encode()
assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not OUT.exists() and 'torch' not in sys.modules
inv=json.loads(read(INV,'470881e4a0e0efac8310d296dccfb83e5b9cb72e0ea78c6b8c58fb72730b1580'))
actual=json.loads(read(SOURCE/'report.json','459212e1dcdbb0a652699617d8bc62712e099ccb98135e6cf64f077c54fde8ea'))
assert actual['status']=='PASS_COMMON1217_EXPM_THREE_WHOLE_IDENTITY_GATES_SOURCE_ONLY'
assert actual['functions']==1217 and actual['complete_source_files']==1474
assert actual['whole_actual_to_original800_source_chain_verified'] and not actual['native_executed'] and not actual['Torch_executed'] and not actual['cold_started']
authority=read(SOURCE/'authoritative-terminal.json','cc139fd175d5eb9cecd07054885062aa4caeef891dba7ebb6debded8839e1860')
term=json.loads(json.loads(authority)['content'][0]['text'])
assert term['job_id']=='1a264bae0dc-10ced-88b6' and term['state']=='succeeded' and term['exit_code']==0
assert all(term[k] for k in ('output_complete','output_durable','terminal_publication_confirmed'))
assert term['log_bytes']['stdout']['stored']==4667 and term['log_bytes']['stderr']['stored']==0
deriv=json.loads(read(PREP/'installation/whole-file-identity-derivation.json','651a0dd3e6e72b93bc00015baa52baa4468adb22dc9da363794c39a4c5d74193'))
basis=json.loads(read(BINDER/'basis.json','7787a5517058b2f62dae09152f021c16bfb35739266a542d788464f3b5a19768'))
OUT.mkdir();payload={};members={};production=[];parent_inverses=[]
def add_member(name,p,h=None):
 b=read(p,h);mode=stat.S_IMODE(p.lstat().st_mode)
 assert name not in members
 members[name]=dict(path=name,source_path=str(p),bytes=len(b),sha256=sha(b),mode=mode,raw=b)
 return b
def add_payload(path,b,source_path=None,mode=0o600):
 assert path not in payload and not Path(path).is_absolute() and '..' not in Path(path).parts
 target=OUT/'files'/path;write(target,b,mode)
 row=dict(path=path,physical_path=str(target),source_path=source_path,bytes=len(b),sha256=sha(b),git_blob_sha1=gitsha(b),mode='100755' if mode&0o111 else '100644',physical_mode=mode,type='blob')
 payload[path]=dict(row=row,raw=b);return row
for role,g in inv['groups'].items():
 directory=T/basis['groups'][role]['derived_directory']
 actual_paths=sorted(str(p) for p in directory.rglob('*') if p.is_file())
 assert actual_paths==sorted(x['path'] for x in g['production']),(role,'frozen production census')
 assert set(deriv['complete_original_files'][role])=={str(Path(x['path']).relative_to(directory)) for x in g['production']}
 for row in g['production']:
  p=Path(row['path']);name=str(p.relative_to(directory));b=read(p,row['sha256'])
  assert len(b)==row['bytes'] and stat.S_IMODE(p.lstat().st_mode)==row['mode']
  proof=deriv['complete_original_files'][role][name]
  assert sha(b)==proof['derived_sha256']
  original=read(Path(proof['original_path']),proof['original_sha256'])
  assert inverse(b,proof['edits'])==original and len(original)==proof['original_bytes']
  add_member('parents/'+role+'/'+name,Path(proof['original_path']),proof['original_sha256'])
  rel=str(p.relative_to(R));add_payload(rel,b,str(p),row['mode']);add_member('production/'+rel,p,row['sha256'])
  production.append(row);parent_inverses.append(dict(role=role,name=name,original_sha256=sha(original),derived_sha256=sha(b),complete_inverse=True))
assert len(production)==38
assert sorted(str(p) for p in BINDER.rglob('*') if p.is_file())==sorted(x['path'] for x in inv['binding_sources'])
for row in inv['binding_sources']:
 p=Path(row['path']);b=read(p,row['sha256']);assert len(b)==row['bytes']
 add_payload(str(p.relative_to(R)),b,str(p),row['mode']);add_member('production/'+str(p.relative_to(R)),p,row['sha256'])
assert len(payload)==44
bp=json.loads(read(BINDER/'preparer-v3-derivation.json','d9d8b16f2aa94cfaa59902e373796ef0d69f84ffd45fac7bed5cec03c1fa710b'))
for name,proof in bp['files'].items():
 b=read(BINDER/name,proof['derived_sha256']);origin=Path(proof['origin']);old=read(origin,proof['original_sha256'])
 assert inverse(b,proof['edits'])==old
 add_member('parents/binding-v2/'+name,origin,proof['original_sha256'])
vp=json.loads(read(BINDER/'validate-v3-derivation.json','9fcefa891a51fb218de5221d7f7fa477936a0eed87f8606606c734f9c046e80b'))
assert inverse(read(BINDER/'validate.py',vp['derived_sha256']),vp['edits'])==read(Path(vp['original_path']),vp['original_sha256'])
add_member('parents/binding-v2/validate.py',Path(vp['original_path']),vp['original_sha256'])
omitted=[]
for label,root in [('actual_source',SOURCE),('preparation',PREP)]:
 for row in inv['evidence_roots'][label]:
  p=Path(row['path']);rel=p.relative_to(root)
  if rel.parts[0]=='source-inputs' or rel.name.startswith('.hepta-lock-'):
   if rel.name.startswith('.hepta-lock-'):assert row['bytes']==0
   omitted.append(dict(**row,reason='physical source-input capture represented by complete source-inputs.json and whole proofs' if rel.parts[0]=='source-inputs' else 'zero-byte operator lock metadata'))
   continue
  add_member('evidence/'+label+'/'+str(rel),p,row['sha256'])
  if row['bytes']<=65536:
   add_payload(PREFIX+'/'+label+'/'+str(rel),read(p,row['sha256']),str(p),row['mode'])
assert len([x for x in omitted if x['reason'].startswith('physical')])==1293
add_payload(PREFIX+'/whole-file-identity-derivation.json',read(PREP/'installation/whole-file-identity-derivation.json'),'{}'.format(PREP/'installation/whole-file-identity-derivation.json'))
readme=('''# Expm1 common1217 inputs-v2 source binding

This increment publishes all 44 production files for the three Expm1 qualification adapters and their binding generator. It binds source 00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084, project 7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219, and contract abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9.

Actual source admission job 1a264bae0dc-10ced-88b6 succeeded with exit 0, complete 4667-byte stdout and empty stderr. It verified 1,474 source inputs through the complete original800 inverse, 99 original resource controls, 38 original batch controls, 11 tuple controls, and 14 explicit source-proof compatibility controls. The original control budgets remain unchanged.

The three adapters preserve the original 6,394 main cases and 42 lifecycle cases, the exact native255 batch 4080-4095, and all four C/F forward/backward resource cases. The packager rechecks all 38 original whole-file inverses and the three binder input/validator inverses against their actual complete original files. The compatibility adapter copies the common proof and adds the legacy false qualification key; it does not change original800 bytes or numerical predicates.

This is SOURCE_ONLY. There is no native ELF binding, no common native execution, and no transferred numerical qualification in this increment. The old 866b source-binding job has its own original identity and is not reclassified by the 88b6 result.

The compact archive includes the complete declared production files, the complete original files needed by the explicit inverses, every non-lock top-level/source-control admission report and original log, both full source proof JSON files, the full 1,474-input manifest, and the installation derivation. Its manifest names each included original file and mode. The 1,293 physical source-input capture files are inventoried by their original hashes but are not duplicated in this small increment; operator lock metadata is also excluded. This archive is not the separate full original1104 runtime archive. That runtime archive and all of its 51 transport objects retain their original identities and publication status.
''').encode()
add_payload(PREFIX+'/README.md',readme)
summary=dict(schema='heptatorch.expm-common1217.compact-source-publication-summary.v1',status='SOURCE_ONLY_ACTUAL_ADMISSION_PASS_NATIVE_PENDING',
candidate=dict(source_sha256=actual['source_sha256'],project_sha256=actual['project_sha256'],contract_sha256=actual['candidate_contract_sha256'],functions=1217),
actual_source_report=dict(path=str(SOURCE/'report.json'),sha256=sha(read(SOURCE/'report.json'))),actual_job_id=term['job_id'],
production_files=44,whole_original_file_inverses=38,binder_whole_file_inverses=3,controls=dict(resource99=99,target38=38,source_tuple=11,proof_adapter=14),
complete_original800_source_chain_verified=True,complete_source_inputs=1474,excluded_capture_files=1293,
archive_scope='complete explicitly declared compact increment; not all physical ancestry captures or prior native runtime streams',
native_executed=False,Torch_executed=False,cold_started=False,numerical_qualification_transferred=False)
add_payload(PREFIX+'/RESULTS.json',enc(summary))
add_payload(PREFIX+'/restore_compact.py',RESTORER.encode())
add_payload(PREFIX+'/package_compact.py',read(Path(__file__)),str(Path(__file__)))
catalog=dict(schema='heptatorch.expm-common1217.compact-source-members.v1',scope=summary['archive_scope'],files=[{k:v for k,v in members[n].items() if k!='raw'} for n in sorted(members)],omitted_original_files=omitted,parent_inverse_checks=parent_inverses,production_files=44)
catalog_raw=enc(catalog);archive=OUT/'compact-source-evidence.tar.xz'
with tarfile.open(archive,'x:xz',preset=6) as tf:
 for name,b,mode in [('MANIFEST.json',catalog_raw,0o600)]+[(n,members[n]['raw'],members[n]['mode']) for n in sorted(members)]:
  ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=mode;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname=''
  tf.addfile(ti,io.BytesIO(b))
blob=read(archive);parts=[];partsdir=OUT/'parts';partsdir.mkdir()
for i,start in enumerate(range(0,len(blob),9000000)):
 b=blob[start:start+9000000];name='compact-source-evidence.tar.xz.part%04d'%i
 p=partsdir/name;write(p,b);parts.append(dict(name=name,bytes=len(b),sha256=sha(b),git_blob_sha1=gitsha(b)))
 add_payload(PREFIX+'/parts/'+name,b,str(p))
index=dict(schema='heptatorch.expm-common1217.compact-source-archive-index.v1',archive_bytes=len(blob),archive_sha256=sha(blob),parts=parts,
 member_manifest_sha256=sha(catalog_raw),tar_member_order=['MANIFEST.json']+sorted(members),original_files=len(members),original_bytes=sum(x['bytes'] for x in members.values()),
 included_original_source_census_complete_for_declared_scope=True,excluded_capture_files=1293)
write(OUT/'archive-index.json',enc(index));write(OUT/'member-manifest.json',catalog_raw);write(OUT/'restore_compact.py',RESTORER.encode())
add_payload(PREFIX+'/archive-index.json',enc(index));add_payload(PREFIX+'/member-manifest.json.xz',lzma.compress(catalog_raw,preset=6))
restored=OUT/'restored-verification';command=[sys.executable,'-I','-S','-B',str(OUT/'restore_compact.py'),'--index',str(OUT/'archive-index.json'),'--parts-directory',str(partsdir),'--output',str(restored)]
done=subprocess.run(command,capture_output=True,timeout=300)
write(OUT/'roundtrip.stdout',done.stdout);write(OUT/'roundtrip.stderr',done.stderr)
assert done.returncode==0,(done.returncode,done.stderr.decode())
for n,row in members.items():
 p=restored/n;assert read(p)==row['raw'] and stat.S_IMODE(p.lstat().st_mode)==row['mode']
 assert read(Path(row['source_path']),row['sha256'])==row['raw'],'original bytes unchanged during packaging'
roundtrip=dict(schema='heptatorch.expm-common1217.compact-source-roundtrip.v1',status='PASS_EVERY_DECLARED_ORIGINAL_BYTE_MODE_AND_SINGLE_LINK',
archive_sha256=sha(blob),files=len(members),bytes=index['original_bytes'],stdout_sha256=sha(done.stdout),stderr_sha256=sha(done.stderr),whole_parent_inverses=41,new_native_or_cold_or_Torch_execution=False)
write(OUT/'roundtrip-report.json',enc(roundtrip));add_payload(PREFIX+'/roundtrip-report.json',enc(roundtrip))
rows=[payload[k]['row'] for k in sorted(payload)];inline=[];binary=[];entries=[]
for k in sorted(payload):
 row=payload[k]['row'];b=payload[k]['raw']
 if k.endswith('.xz') or '.tar.xz.part' in k:
  entry=dict(path=k,mode=row['mode'],type='blob',sha=row['git_blob_sha1'],physical_path=row['physical_path'],bytes=row['bytes'],sha256=row['sha256'])
  binary.append(entry);entries.append(dict(path=k,mode=row['mode'],type='blob',sha=row['git_blob_sha1']))
 else:
  text=b.decode('utf-8');entry=dict(path=k,mode=row['mode'],type='blob',content=text);inline.append(entry);entries.append(entry)
manifest=dict(schema='heptatorch.expm-common1217.compact-source-publication.v1',prefix=PREFIX,files=rows,production_files=44,
inline_files=len(inline),binary_files=len(binary),payload_bytes=sum(x['bytes'] for x in rows),original_files=len(members),
original_bytes=index['original_bytes'],original_archive_sha256=sha(blob),github_transport_performed=False,native_executed=False,cold_started=False,numerical_qualification_transferred=False)
for name,value in [('publication-manifest.json',manifest),('tree-entries.json',entries),('inline-entries.json',inline),('binary-entries.json',binary)]:write(OUT/name,enc(value))
report=dict(schema='heptatorch.expm-common1217.compact-source-packaging-report.v1',status='PASS_COMPLETE_DECLARED_SOURCE_INCREMENT_AND_RESTORATION',
production_files=44,payload_files=len(rows),inline_files=len(inline),binary_files=len(binary),payload_bytes=manifest['payload_bytes'],
archive_bytes=len(blob),archive_sha256=sha(blob),original_files=len(members),original_bytes=index['original_bytes'],
whole_parent_inverses=41,actual_source_job=term['job_id'],actual_source_report_sha256=sha(read(SOURCE/'report.json')),
publication_manifest_sha256=sha(enc(manifest)),tree_entries_sha256=sha(enc(entries)),roundtrip_report_sha256=sha(enc(roundtrip)),
new_native_or_cold_or_Torch_execution=False,git_tree_or_ref_written=False)
write(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
