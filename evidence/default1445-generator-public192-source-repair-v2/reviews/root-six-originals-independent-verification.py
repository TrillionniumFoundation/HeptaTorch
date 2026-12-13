import base64,collections,hashlib,json,pathlib,re,stat,zlib
base=pathlib.Path('/dev/shm/heptatorch-nativeops-96be4b2d/transport1194f-recovered-v1')
pub=base/'publication-v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def exact(b,p):
 assert len(b)==p['bytes'] and sha(b)==p['sha256']
 if 'git_sha1' in p:assert git(b)==p['git_sha1']
def strict(b):
 def pairs(xs):
  o={}
  for k,v in xs:
   assert k not in o
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=pairs)
mb=(pub/'publication-manifest-local-v1.json').read_bytes()
assert len(mb)==9688 and sha(mb)=='9b60a56cfe6511acc2a7dd3724544c260a2ff99e8599f8ac5e89b37ea66a45ef'
manifest=strict(mb)
ib=(pub/'actual-transport-index.json').read_bytes()
assert len(ib)==86733 and sha(ib)=='e4491c1764aca7ea9a99f940720bd9a0c946f835eaffd910ba5f2674719b1710'
idx=strict(ib);exact(ib,manifest['index'])
lb=(pub/'complete-read-SDK-lossless-ledger.json').read_bytes()
assert len(lb)==201226 and sha(lb)=='4f1fb53870ac86daa8726240fabeda08a1855e230c9357b0f5d19efd9dd386e7'
ledger=strict(lb)
assert len(manifest['files'])==len(idx['files'])==6
payloads={};originals={};parts={};sumcompressed=0;sumoriginal=0
for ordinal,(f,x) in enumerate(zip(manifest['files'],idx['files'])):
 assert f['ordinal']==ordinal and f['recompressed'] is False and f['newline_added'] is False
 b=pathlib.Path(f['base64']['local_path']).read_bytes();exact(b,f['base64'])
 assert b.decode('ascii')==b.decode() and b'\n' not in b
 comp=base64.b64decode(b,validate=True)
 assert base64.b64encode(comp)==b and len(comp)==x['compressed_bytes']==f['compressed']['bytes'] and sha(comp)==x['compressed_sha256']==f['compressed']['sha256']
 dz=zlib.decompressobj();raw=dz.decompress(comp)+dz.flush()
 assert dz.eof and not dz.unused_data and not dz.unconsumed_tail
 exact(raw,f['original'])
 assert len(raw)==x['original']['bytes'] and sha(raw)==x['original']['sha256'] and f['original_remote_path']==x['original']['path']
 assert pathlib.Path(f['original_local_path']).read_bytes()==raw
 assert stat.S_IMODE(pathlib.Path(f['original_local_path']).stat().st_mode)==384
 originals[ordinal]=strict(raw);payloads[f['base64']['name']]=b
 cursor=0
 for q in x['parts']:
  assert q['offset']==cursor
  chunk=comp[cursor:cursor+q['decoded_bytes']];encoded=base64.b64encode(chunk)
  assert len(encoded)==q['bytes'] and sha(encoded)==q['sha256'] and sha(chunk)==q['decoded_sha256']
  assert q['path'] not in parts
  parts[q['path']]={'body':encoded,'pin':q}
  cursor+=len(chunk)
 assert cursor==len(comp)
 sumcompressed+=len(comp);sumoriginal+=len(raw)
assert len(parts)==177 and sumcompressed==7791869 and sumoriginal==46919673
seen={};errors=0;success=0;original_sdk_bytes=0;tokens=set()
for entry in ledger['receipts']:
 compact=entry['compact_text'];exact(compact.encode(),entry['compact'])
 text=compact
 for sub in entry['substitutions']:
  assert sub['token'] not in tokens and text.count(sub['token'])==1
  tokens.add(sub['token'])
  b=payloads[sub['base64_name']][sub['base64_offset']:sub['base64_offset']+sub['bytes']]
  exact(b,sub);assert b==parts[sub['original_part_path']]['body']
  text=text.replace(sub['token'],b.decode())
 exact(text.encode(),entry['original'])
 assert (base/'sdk'/entry['name']).read_bytes()==text.encode()
 original_sdk_bytes+=len(text.encode())
 inverse=text
 for sub in reversed(entry['substitutions']):
  b=payloads[sub['base64_name']][sub['base64_offset']:sub['base64_offset']+sub['bytes']].decode()
  assert inverse.count(b)==1
  inverse=inverse.replace(b,sub['token'])
 assert inverse==compact
 sdk=strict(text)
 if sdk.get('isError'):
  errors+=1
  assert entry['outcome']=='ORIGINAL_READ_ERROR_RETAINED' and not entry['substitutions']
  continue
 success+=1
 assert entry['outcome']=='COMPLETE_ORIGINAL_READ_SDK'
 texts=[x['text'] for x in sdk['content'] if x['type']=='text'];assert len(texts)==1
 value=strict(texts[0]);assert value['truncated'] is False and value['atomic_snapshot'] is False
 for f in value['files']:
  b=f['text'].encode()
  assert f['eof'] is True and f['size']==len(b) and sha(b)==f['sha256'] and f['version']
  if f['path'] in parts:
   q=parts[f['path']]
   assert b==q['body'] and f['size']==q['pin']['bytes'] and f['sha256']==q['pin']['sha256']
   if f['path'] in seen:assert seen[f['path']]==f['version']
   seen[f['path']]=f['version']
  else:
   assert f['path'].endswith('/generator1194f-output-evidence-transport-v1/report.json')
   assert len(b)==626 and sha(b)=='62d35bd649e9a913f39266a144fc9f9d784a3898a510c98c82e59a87bfb041b7'
assert set(seen)==set(parts) and success==45 and errors==1 and original_sdk_bytes==10463765
report_path=pathlib.Path('/dev/shm/heptatorch-nativeops-96be4b2d/actual1194f/report.json')
rb=report_path.read_bytes();assert len(rb)==9522 and sha(rb)=='d0f2629c47a84f8a6cb44eb633a2230071b3c485b37d24b0c90fb5a13d111edd'
report=strict(rb);projection=originals[0];hist=originals[1];inv=originals[2];before=originals[3];public=originals[4];after=originals[5]
assert len(inv)==report['input_files']==63113
for path,pin in inv.items():
 assert path.startswith('/') and set(pin)=={'bytes','sha256','mode'} and type(pin['bytes']) is int and pin['bytes']>=0
 assert type(pin['mode']) is int and 0<=pin['mode']<=4095 and re.fullmatch('[a-f0-9]{64}',pin['sha256'])
for event in public['actual_source_read_events']:
 assert all(inv[event['path']][k]==event[k] for k in ('bytes','sha256'))
assert len(public['actual_source_read_events'])==13233
methods=collections.Counter()
inverse_modes=[]
for path,row in projection.items():
 assert row['original_path_physically_rechecked'] is False
 methods[row['method']]+=1
 physical=inv[row['physical_evidence_path']]
 assert all(physical[k]==row['original'][k] for k in ('bytes','sha256'))
 if row['method']=='whole_original1092a_inverse_reconstructed_bytes':
  inverse_modes.append({'logical_mode':row['original']['mode'],'actual_mode':physical['mode']})
 else:assert physical['mode']==row['original']['mode']
assert dict(methods)=={'actual1092a_unchanged_current_copy':11463,'whole_original1092a_inverse_reconstructed_bytes':9,'completed_phase_snapshot':4}
assert len(projection)==11476 and before['directories']==after['directories'] and len(before['directories'])==2447
for tree,n,total in [(before,24076,2284311060),(after,24077,2284445785)]:
 assert tree['file_count']==len(tree['files'])==n and tree['total_bytes']==sum(x['bytes'] for x in tree['files'].values())==total
for path in before['files']:assert path in after['files']
added=set(after['files'])-set(before['files'])
assert added=={'candidate/tests/current_runtime_generator_owners_source_inverse_v1.json'}
changed={path for path in before['files'] if before['files'][path]!=after['files'][path]}
assert changed==set(report['changed_files']) and len(changed)==11
for path in changed:
 old=before['files'][path];new=after['files'][path];declared=report['changed_files'][path]
 assert old['mode']==new['mode']
 assert old['bytes']==declared['before_bytes'] and old['sha256']==declared['before_sha256']
 assert new['bytes']==declared['after_bytes'] and new['sha256']==declared['after_sha256']
extra=after['files'][next(iter(added))]
assert extra['bytes']==55652 and extra['sha256']=='eeab45e6626abb017d2e6cb5b069e0b57e9ff02a7235c441a22f5bd5d476e2ab'
assert after['total_bytes']==report['copied_bytes'] and after['file_count']==report['copied_files']
result={'status':'PASS_ROOT_COMPLETE_SIX_ORIGINALS_177_PARTS_46_ORIGINAL_SDKS_AND_FULL_METADATA_BINDINGS','original_bytes':sumoriginal,'compressed_bytes':sumcompressed,'whole_original_sdk_responses':success+errors,'retained_original_read_errors':errors,'whole_original_sdk_bytes':original_sdk_bytes,'whole177_physical_parts_and_inverse_verified':True,'whole63113_input_inventory_bound':True,'whole13233_public_read_events_bound':True,'historical11476_physical_projection_methods':dict(methods),'historical_inverse_modes':inverse_modes,'predecessor_files':before['file_count'],'successor_files':after['file_count'],'unchanged_directories':len(after['directories']),'exact_changed_files':len(changed),'added_source_helpers':len(added),'copied_bytes':after['total_bytes'],'all_other_predecessor_file_identities_unchanged':True,'original33_not_executed_by_transport_or_root_review':True}
print(json.dumps(result,sort_keys=True))
