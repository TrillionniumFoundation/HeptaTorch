import base64,gzip,hashlib,io,json,pathlib,stat,tarfile
ROOT=pathlib.Path('/run/heptatorch-scan3924-audit-relocation-v1')
OUT=ROOT/'actual-evidence-v2'
PUB=OUT/'publication-v3'
assert not PUB.exists()
PUB.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
files={}
def add(name,path):
 p=pathlib.Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 b=p.read_bytes();assert p.stat().st_size==len(b)
 assert name not in files
 files[name]=dict(content=b,source=str(p),mode=stat.S_IMODE(s.st_mode))
for p in sorted((OUT/'original').rglob('*')):
 if p.is_file():add(str(p.relative_to(OUT/'original')),p)
streams=json.loads(files['H/streams-sdk.json']['content'])['content'][0]['text']
streams=json.loads(streams)
for stream in ['stdout','stderr']:
 d=streams[stream];assert d['eof'] and d['offset']==0 and d['next_offset']==d['size']
 b=bytes.fromhex(d['bytes_hex']);assert len(b)==d['size'] and b.decode()==d['text']
 if 'H/'+stream in files:assert files['H/'+stream]['content']==b
 else:save(OUT/'original'/'H'/stream,b);add('H/'+stream,OUT/'original'/'H'/stream)
for n in ['report.json','plan.json','whole-unit-inverses.json']:
 add('Primary/'+n,ROOT/'actual-source-v2'/n)
for n in ['single-move-v1-failure.json','reconstruct.py','reconstruct32.py','diagnose-v1.py','find-relief.py']:
 add('diagnostic-and-reconstruction/'+n,ROOT/n)
add('diagnostic-and-reconstruction/fast-plan-report.json',ROOT/'fast-plan-v1/report.json')
for label,tree in [('before31','reconstructed-old31-v1'),('before32','reconstructed-original32-v1'),('after31','actual-source-v2/partition')]:
 add(label+'/manifest.json',ROOT/tree/'manifest.json')
 if label!='after31':add(label+'/reconstruction.json',ROOT/tree/'reconstruction.json')
 if label!='before32':
  for unit in ['scan3920v1_16','scan3920v1_20']:add(label+'/'+unit+'.hepta',ROOT/tree/'units'/(unit+'.hepta'))
for n in ['parent-source-proof.json','parent-carry-report.json','old-repair-report.json','old-carry.py','rng03.hepta','owners.hepta']:
 add('basis/'+n,ROOT/'basis'/n)
for p in sorted((ROOT/'package-v2').iterdir()):
 assert p.is_file();add('source-package/'+p.name,p)
assert files['H/plan.json']['content']==files['Primary/plan.json']['content']
a=json.loads(files['H/report.json']['content']);b=json.loads(files['Primary/report.json']['content'])
for j in [a,b]:
 assert j['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SINGLE_FUNCTION_RELOCATION'
 assert j['unit_count']==31 and j['external_calls']==31897
 assert j['changed_units']==['scan3920v1_16','scan3920v1_20']
 assert j['compiler_executed'] is False and j['native_executed'] is False and j['numerical_qualification'] is False
 assert j['audit']=={'Torch_import_attempts':0,'process_attempts':0}
 assert j['all_input_bytes_modes_identities_rechecked'] is True
plan=json.loads(files['Primary/plan.json']['content'])
assert plan['moved_function']=='native_f32_glu_word' and plan['all_other_function_positions_order_and_bytes_equal'] is True
records=[dict(path=n,source=d['source'],mode=d['mode'],**pin(d['content'])) for n,d in sorted(files.items())]
index=dict(schema='heptatorch.audit-layout-originals.v1',scope='SOURCE_ONLY_ACTUAL_PRIMARY_AND_DESKTOP',records=records,record_count=len(records),original_bytes=sum(r['bytes'] for r in records),complete_changed_units_before_after=True,complete_31_and_32_unmodified_trees_included=False,full_aggregate_included=False,external_reconstruction_inputs=dict(original_full_source=dict(bytes=12852747,sha256='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69'),corrected_full_source=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')),qualification=dict(source_only=True,native=False,numerical=False,old_480_unknown_9e83_unchanged=True))
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode='w',format=tarfile.PAX_FORMAT) as tf:
 for n,d in sorted(files.items()):
  info=tarfile.TarInfo(n);info.size=len(d['content']);info.mode=d['mode'];info.uid=info.gid=0;info.mtime=0
  tf.addfile(info,io.BytesIO(d['content']))
raw=buf.getvalue();compressed=gzip.compress(raw,mtime=0)
parts=[]
for i,at in enumerate(range(0,len(compressed),49152)):
 v=compressed[at:at+49152];name='parts/%04d.b64'%i;wire=base64.b64encode(v)+b'\n';save(PUB/name,wire);parts.append(dict(path=name,compressed_offset=at,decoded=pin(v),encoded=pin(wire)))
index['archive']=dict(gzip=pin(compressed),tar=pin(raw),parts=parts)
save(PUB/'archive-index.json',enc(index))
summary=dict(status='PASS_ACTUAL_SOURCE_ONLY_TWO_HOSTS',records=len(records),original_bytes=index['original_bytes'],archive=index['archive'],source=a['source'],projected=a['projected'],manifest=a['manifest'],changed_units=a['changed_units'],source_unit=a['source_unit'],target_unit=a['target_unit'],external_calls=31897,moved_function=plan['moved_function'],moved_body=plan['moved_body'],functions=3924,projected_functions=3720,unit_count=31,primary_report=pin(files['Primary/report.json']['content']),desktop_report=pin(files['H/report.json']['content']),identical_plan=pin(files['H/plan.json']['content']),original_single_audit_move_failure_preserved=True,raw_authority_and_streams_preserved=True,native_executed=False,numerical_qualification=False)
save(PUB/'summary.json',enc(summary))
print(json.dumps(dict(records=len(records),original_bytes=index['original_bytes'],gzip=pin(compressed),tar=pin(raw),parts=len(parts),publication=str(PUB)),sort_keys=True))
