import base64,hashlib,io,json,os,resource,stat,tarfile,time,zipfile,zlib
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(90,90))
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(r):
 p=Path(r['local_path']);a=p.lstat();assert stat.S_ISREG(a.st_mode)and not p.is_symlink();b=p.read_bytes();z=p.lstat();fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
 assert tuple(getattr(a,k)for k in fields)==tuple(getattr(z,k)for k in fields) and pin(b)=={k:r[k]for k in('bytes','sha256')}and git(b)==r['sha'];return b
start=time.monotonic();root=Path(__file__).parent;x=json.loads((root/'INPUT.json').read_bytes());rows=x['rows'];by={r['path']:r for r in rows};assert len(by)==len(rows)==632
for r in rows:read(r)
assert sum(r['bytes']for r in rows)==293420654
p='tools/current_runtime/current110_capacity_souget_physical_cursor/ci-original3043-failure-52979186692-v1/';s='reports/scalar_result_contract_v1/formal-runtime-52999943024/'
def obj(name):return json.loads(read(by[name]))
env=obj(p+'audit-document-capsule/CAPSULE.envelope.json');manifest_raw=read(by[p+'audit-document-capsule/CAPSULE.MANIFEST.json']);assert pin(manifest_raw)==env['complete_manifest'];manifest=json.loads(manifest_raw);compressed=b''
for i,row in enumerate(env['parts']):
 b=read(by[p+'audit-document-capsule/'+row['name']]);assert pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'];j=json.loads(b);d=base64.b64decode(j['data_base64'],validate=True);assert j['index']==i and j['offset']==len(compressed)and pin(d)==j['raw'];compressed+=d
assert pin(compressed)==env['compressed'];d=zlib.decompressobj(31);tarbytes=d.decompress(compressed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(tarbytes)==env['decoded_tar'];documents={}
with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:')as t:
 names=[r.name for r in t.getmembers()];assert len(names)==len(set(names))==5 and set(names)=={'MANIFEST.json',*[r['member']for r in manifest['files']]};assert t.extractfile('MANIFEST.json').read()==manifest_raw
 for r in manifest['files']:
  b=t.extractfile(r['member']).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')} and git(b)==r['git_blob_sha'];documents[r['logical']]=json.loads(b)
assert len(documents)==4
chain=obj(p+'complete-original-ZIP-custody-v3/COMPLETE_GIT_JOURNAL_CHAIN_V3.json');prev=None;offset=0
for row in chain['journals']:
 b=row['raw'].encode();assert git(b)==row['git_blob_sha'];j=json.loads(b)
 if j['schema']=='heptatorch.physical-failure.complete-Git-readback-batch.v1':assert set(j)=={'schema','offset','previous','files'} and j['previous']==prev and j['offset']==offset
 elif j['schema']=='heptatorch.original-artifact-complete-git-transport-batch-journal.v1':assert set(j)=={'schema','run_id','artifact_id','start_offset','previous_journal','files'} and j['previous_journal']==prev and j['start_offset']==offset and j['run_id']==52979186692 and j['artifact_id']==18337414349
 else:raise ValueError('undeclared historical journal schema')
 for r in j['files']:
  want=by[r['install_target']];assert r['git_blob_sha']==want['sha'] and r['bytes']==want['bytes'] and r['sha256']==want['sha256']
 offset+=len(j['files']);prev=row['git_blob_sha']
assert len(chain['journals'])==93 and offset==371 and prev==chain['head']==x['physical']['last_journal_git']
summaries={}
for group,prefix,census,archive_pin,nparts,expected_members,expected_total in [('physical',p+'original-ZIP-transport/',documents['COMPLETE_ZIP_CENSUS.json'],x['physical']['original_ZIP'],355,9750,908521129),('scalar',s,obj(s+'CENSUS.json'),{k:x['scalar']['complete_original_archive'][k]for k in('bytes','sha256')},234,897,355757347)]:
 partrows=sorted([r for r in rows if r['group']==group and (('/original-ZIP-transport/parts/part-'in r['path'])if group=='physical'else('/transport/part'in r['path']and r['path'].endswith('.json')))],key=lambda r:r['path']);assert len(partrows)==nparts
 target=root/(group+'-COMPLETE_ORIGINAL.zip');total=0;h=hashlib.sha256()
 with target.open('xb')as out:
  for i,r in enumerate(partrows):
   j=json.loads(read(r));b=base64.b64decode(j['data_base64']if group=='physical'else j['base64'],validate=True);want=j['raw']if group=='physical'else{k:j[k]for k in('bytes','sha256')};assert j['index']==i and j['offset']==total and pin(b)==want;out.write(b);h.update(b);total+=len(b)
  out.flush();os.fsync(out.fileno())
 assert {'bytes':total,'sha256':h.hexdigest()}==archive_pin==census['archive'];seen=set();decoded=0;assert len(census['members'])==expected_members
 with zipfile.ZipFile(target)as z:
  infos=z.infolist();assert len(infos)==expected_members
  for info,row in zip(infos,census['members']):
   name=row['name']if group=='physical'else row['path'];path=PurePosixPath(name);assert info.filename==name and name not in seen and not path.is_absolute()and'..'not in path.parts and'\\'not in name and not stat.S_ISLNK(info.external_attr>>16);seen.add(name);body=z.read(info)
   assert len(body)==info.file_size and pin(body)=={k:row[k]for k in('bytes','sha256')}and git(body)==row['git_blob_sha']and info.compress_size==row['compressed_bytes'];assert(info.CRC==int(row['crc32'],16))if group=='physical'else(info.CRC==row['CRC32']);decoded+=len(body)
 assert decoded==expected_total and len(seen)==expected_members;summaries[group]={'archive':archive_pin,'transport_parts':nparts,'all_original_members':expected_members,'all_decoded_member_bytes':decoded,'every_member_CRC_SHA256_GitSHA_and_EOF_checked':True,'recompressed':False,'members_filtered':False}
report={'schema':'heptatorch.root.two-complete-original-formal-artifacts-review.v1','status':'PASS_ALL632_WHOLE_INPUTS_AND_BOTH_COMPLETE_ORIGINAL_ZIPS','elapsed_seconds':time.monotonic()-start,'payloads':len(rows),'payload_bytes':sum(r['bytes']for r in rows),'whole_current_local_bytes_equal_declared_Git_SHA_and_SHA256':True,'complete_original_journal_bodies':len(chain['journals']),'journal_component_population':offset,'all93_whole_journals_and_chain_equal':True,'whole_original_document_count':len(documents),'whole_original_document_bytes':manifest['all_original_bytes'],'archives':summaries,'original3043_success':False,'original3043_two_failure_outcomes_retained':True,'formal_Scalar_source_run':52999943024,'native_executed':False,'runtime_qualified':False,'full_pytorch_rewrite_complete':False,'limits':{'CPU_seconds':90,'address_space_bytes':1073741824},'note':'This independent local review reconstructs every original byte. Main publication separately reads each complete immutable Git body before the expected-head update.'}
body=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(root/'REPORT.json').write_bytes(body);assert(root/'REPORT.json').read_bytes()==body;print(json.dumps({'status':report['status'],'seconds':report['elapsed_seconds'],'report':pin(body),'archives':summaries}))
