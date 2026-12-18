from pathlib import Path
import base64,hashlib,json,stat,struct,zipfile
root=Path('/tmp/heptatorch-e891-creation-mode-offhost-controls-c10d-v1')
root.mkdir(exist_ok=False)
raw=base64.b64decode(B64,validate=True)
assert len(raw)==84512 and hashlib.sha256(raw).hexdigest()=='bcc361a2ee8410e9e5e3350abb7f99351a971a0afee986aac0411dea19c4db33'
p=root/'Complete_E891_CreationMode_Controls_Originals_v1.zip'
with p.open('xb') as f:f.write(raw)
p.chmod(0o644)
assert raw[-22:-18]==b'PK\x05\x06' and struct.unpack_from('<H',raw,len(raw)-2)[0]==0
rows=[]
with zipfile.ZipFile(p) as z:
 mraw=z.read('__complete_original_manifest__.json');m=json.loads(mraw)
 assert len(mraw)==41987 and hashlib.sha256(mraw).hexdigest()=='3eeb09ce20e85bf22c8990db10ca3303d604b3d77139d83c8e6d9c1d88121c5a'
 assert len(z.infolist())==len(m['entries'])+1==120
 assert set(z.namelist())=={r['path'] for r in m['entries']}|{'__complete_original_manifest__.json'}
 for r in m['entries']:
  i=z.getinfo(r['path']);v=z.read(i);mode=i.external_attr>>16
  assert stat.S_IMODE(mode)==r['mode'] and not i.flag_bits&1
  if r['type']=='file':
   assert stat.S_ISREG(mode) and not i.is_dir() and len(v)==r['bytes'] and hashlib.sha256(v).hexdigest()==r['sha256']
  else:
   assert r['type']=='directory' and stat.S_ISDIR(mode) and i.is_dir() and v==b''
  rows.append({'path':r['path'],'type':r['type'],'mode':r['mode'],'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest(),'crc_verified':True})
 assert z.testzip() is None
assert len([r for r in rows if r['type']=='file'])==m['files']==82
assert sum(r['bytes'] for r in rows)==m['original_bytes']==215725
assert p.read_bytes()==raw
(root/'manifest.json').write_bytes(mraw)
report={'schema':'heptatorch.e891.mode-controls.offhost-whole-archive.v1','status':'PASS_COMPLETE_CONTROL_ARCHIVE_REPLAY_ONLY','archive':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'manifest':{'bytes':len(mraw),'sha256':hashlib.sha256(mraw).hexdigest()},'entries':119,'original_files':82,'original_bytes':215725,'rows':rows,'all_original_bytes_modes_types_crc_and_population_checked':True,'new_source_controls_executed':False,'native_or_Torch_executed':False,'historical_remote_physical_identity_transferred':False}
rr=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(root/'readback.json').write_bytes(rr)
print(json.dumps({'root':str(root),'status':report['status'],'report_bytes':len(rr),'report_sha256':hashlib.sha256(rr).hexdigest()},sort_keys=True))
