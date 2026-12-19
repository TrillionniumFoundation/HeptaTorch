from pathlib import Path,PurePosixPath
import json,hashlib,base64,stat
ROOT=Path('/run/heptatorch-root-workbench')
P=ROOT/'wave49-evidence/checkout/tests/class_index_common3692_reference_generation3_v1/evidence/complete-original-fourteen-records-v1'
O=ROOT/'nd-generation3-original-fourteen'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def sdk(p):
 r=rd(p);assert not r.get('isError')
 return r.get('structuredContent') or json.loads(''.join(x['text'] for x in r['content'] if x['type']=='text'))
m=rd(P/'archive/reassembly.json');g=b''.join(base64.b64decode((P/r['path']).read_bytes(),validate=False) for r in m['parts'])
assert pin(g)==m['compressed']
chunks=[];offset=0;versions=set()
pages=sorted((P/'original-read-sdk').glob('*.json'));assert len(pages)==31
for page in pages:
 r=sdk(page);b=base64.b64decode(r['data_base64'],validate=True)
 assert r['offset']==offset and r['size']==len(g) and r['chunk_sha256']==hashlib.sha256(b).hexdigest()
 offset+=len(b);assert r['next_offset']==offset and r['eof']==(offset==len(g))
 versions.add(r['version']);chunks.append(b)
assert b''.join(chunks)==g and len(versions)==1
original=rd(P/'readback-report.json');assert original['files']==m['files']
for f in m['files']:
 p=O/f['name'];assert pin(p.read_bytes())=={k:f[k] for k in ['bytes','sha256']}
 assert p.lstat().st_nlink==1 and stat.S_IMODE(p.lstat().st_mode)==f['mode']==0o600
 identity=f['identity'];assert len(identity)==6 and all(type(x)is int for x in identity)
 assert identity[2]==f['bytes'] and stat.S_IMODE(identity[3])==f['mode'] and stat.S_ISREG(identity[3])
custody_names=['environment-v1/initial-complete-custody.json','original-eleven-v1/complete-private-before.json','original-eleven-v1/complete-private-after.json']
bs=[(O/n).read_bytes() for n in custody_names]
assert bs[0]==bs[1]==bs[2] and pin(bs[0])=={'bytes':13179663,'sha256':'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'}
d=json.loads(bs[0]);restore=rd(O/'environment-v1/restoration-report.json')
assert d['whole_source_inputs']==restore['complete_source_inputs']
assert d['original_restoration_report']==pin((O/'environment-v1/restoration-report.json').read_bytes())
assert d['config_sha256']==pin((O/'environment-v1/environment.json').read_bytes())['sha256']
private=d['whole_private_installation'];official=d['whole_official_member_comparisons'];source=d['whole_source_inputs']
assert len(private)==d['files']==17467 and len(official)==d['official_members']==12567 and len(source)==499
assert sum(x['bytes'] for x in private.values())==d['logical_bytes']==1143467578
for name,f in list(private.items())+list(source.items()):
 ident=f['identity'];assert len(ident)==6 and all(type(x)is int for x in ident)
 assert ident[2]==f['bytes'] and stat.S_ISREG(ident[3]) and stat.S_IMODE(ident[3])==f['mode'] and f['nlink']==1
 assert len(f['sha256'])==64 and int(f['sha256'],16)>=0
 if name in private:
  rel=PurePosixPath(name);assert not rel.is_absolute() and '..' not in rel.parts
  assert f['path']==d['private_prefix']+'/'+name
 else:assert f['path']==name
for name,f in official.items():
 installed=private['lib/python3.12/site-packages/'+name]
 assert (f['bytes'],f['sha256'],f['installed_original_CI_mode'])==(installed['bytes'],installed['sha256'],installed['mode'])
probe=rd(O/'original-eleven-v1/actual-provenance/report.json')
outer=rd(O/'original-eleven-v1/report.json')
assert outer['actual_reference_report']==pin((O/'original-eleven-v1/actual-provenance/report.json').read_bytes())
checks=probe['oracle_provenance']['checks']
assert len(checks)==11 and all(x is True for x in checks.values())
assert outer['entire_before_after_custody_equal'] and outer['all_inputs_unchanged']
assert outer['mathematical_cases']==probe['mathematical_cases']==0
assert not outer['HeptaTorch_native_executed'] and not probe['HeptaTorch_native_executed']
assert d['all_complete_inputs_unchanged'] and d['original_file_modes_and_all_single_links_checked'] and not d['historical_physical_prefix_impersonated']
authority=sdk(P/'readback-authority-sdk.json');streams=sdk(P/'readback-streams-sdk.json')
assert authority['job_id']==streams['job_id']=='1a28c544793-774e-725e'
assert authority['state']=='succeeded' and authority['exit_code']==0 and authority['output_complete'] and authority['output_durable'] and authority['terminal_publication_confirmed']
assert not authority['timed_out'] and not authority['cancelled']
for name,size in [('stdout',406),('stderr',0)]:
 r=streams[name];b=bytes.fromhex(r['bytes_hex'])
 assert b==r['text'].encode() and len(b)==r['size']==r['next_offset']==size and r['offset']==0 and r['eof']
 assert authority['log_bytes'][name]=={'seen':size,'stored':size} and authority['log_synced'][name] and not authority['log_truncated'][name] and authority['log_errors'][name] is None
summary=json.loads(streams['stdout']['text'])
assert summary['report']==pin((P/'readback-report.json').read_bytes())
assert summary['gzip']==m['compressed'] and summary['raw']==m['uncompressed']
report={'schema':'heptatorch.root-ND-generation3-complete-original14-review.v1','status':'PASS_COMPLETE14_ORIGINALS_ALL_CUSTODY_ROWS_AND_ACTUAL_ARCHIVE_JOB','original_files':14,'unique_objects':12,'source_inputs':499,'private_files':17467,'official_members':12567,'installed_logical_bytes':1143467578,'complete_custody':pin(bs[0]),'three_custody_originals_byte_equal':True,'whole_archive':m['compressed'],'whole_raw':m['uncompressed'],'actual_original_eleven_checks':checks,'all_original_integer_physical_identities_preserved':True,'whole_source_rows_equal_actual_restoration':True,'all_official_members_joined_to_private_rows':True,'actual_archive_job':authority['job_id'],'whole_single_version_read_pages':31,'actual_archive_stdout_bytes':406,'actual_archive_stderr_bytes':0,'old_physical_environment_restored':False,'new_mathematical_qualification':False}
(O/'root-review.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
