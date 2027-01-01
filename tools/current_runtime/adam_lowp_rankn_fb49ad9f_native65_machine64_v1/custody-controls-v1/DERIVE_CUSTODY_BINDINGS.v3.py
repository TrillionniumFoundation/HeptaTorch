#!/usr/bin/env python3
"""Explicit complete-byte derivation of read-only fb49 original-custody controls."""
import argparse,ast,hashlib,json,re,struct
from pathlib import Path
BASE=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=BASE/'source/adam-lowp-rankn-bcf7293-native65-machine64-v1'
NEW=BASE/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1'
OUT=NEW/'custody-controls-v1'
PINS={
'snapshot':('PREPARE_FIXED_SNAPSHOT.py',4745,'150d639642dc820cfb20f86a503e26b851428425b0d5135bc3425c449777f068'),
'capture':('CAPTURE_COMPLETE_ORIGINALS.py',15766,'8832ad75ff838960adea2a68594feef2e13e8a9d5febb8c9a2d768fb61a269f2'),
'restore':('RESTORE_COMPLETE_ORIGINALS.py',14732,'faf76a67f69fc73ed6545965684f176417bd14ed1615aad18e2a77a1b6888871')}
SOURCE={'bytes':16095469,'sha256':'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'}
PROFILE={'bytes':33807,'sha256':'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0'}
IMAGE={'bytes':16654336,'sha256':'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb'}
NR={'bytes':228963,'sha256':'8bcaf0a8f5f833b0996d841a4a495b5f64a718df54c383fb9799b2c4172e637f'}
MR={'bytes':193493,'sha256':'95a6af39c1ed9e39b362033a4094112ea939ed277ebbdcd097b27a40e1afe116'}
COUNTS={'functions':4627,'blocks':44985,'instructions':212917,'units_planned':64}
def pin(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def short(p):return {k:p[k] for k in ('bytes','sha256')}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def emit(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:assert f.write(b)==len(b)
 assert path.read_bytes()==b
 return pin(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=PINS);a=ap.parse_args()
 name,size,digest=PINS[a.stage];before=(OLD/'custody-controls-v1'/name).read_bytes()
 assert len(before)==size and hashlib.sha256(before).hexdigest()==digest
 text=before.decode('ascii');edits=[]
 def edit(old,new,expected=None):
  nonlocal text
  assert old!=new
  positions=[m.start() for m in re.finditer(re.escape(old),text)]
  assert positions and (expected is None or len(positions)==expected),(old,len(positions),expected)
  original=text;pieces=[];offset=0
  for pos in positions:pieces.extend((text[offset:pos],new));offset=pos+len(old)
  pieces.append(text[offset:]);text=''.join(pieces)
  reverse=[];offset=0
  new_positions=[pos+i*(len(new)-len(old)) for i,pos in enumerate(positions)]
  for pos in new_positions:
   assert text[pos:pos+len(new)]==new
   reverse.extend((text[offset:pos],old));offset=pos+len(new)
  reverse.append(text[offset:]);assert ''.join(reverse)==original
  edits.append({'old':old,'new':new,'old_positions':positions,'new_positions':new_positions})
 def number(old,new):
  nonlocal text
  if old==new:return
  matches=list(re.finditer(r'\b'+str(old)+r'\b',text));assert matches,(old,new)
  for m in reversed(matches):
   oldline=text[m.start():m.end()]
   original=text;text=text[:m.start()]+str(new)+text[m.end():]
   assert text[:m.start()]+oldline+text[m.start()+len(str(new)):]==original
   edits.append({'old':oldline,'new':str(new),'old_positions':[m.start()],'new_positions':[m.start()]})
 def numbers(rows):
  nonlocal text
  mapping={str(old):str(new) for old,new in rows if old!=new}
  matches=list(re.finditer(r'\b(?:'+'|'.join(re.escape(k) for k in mapping)+r')\b',text))
  assert set(m.group() for m in matches)==set(mapping)
  for m in reversed(matches):
   old=m.group();new=mapping[old];prior=text
   text=text[:m.start()]+new+text[m.end():]
   assert text[:m.start()]+old+text[m.start()+len(new):]==prior
   edits.append({'old':old,'new':new,'old_positions':[m.start()],'new_positions':[m.start()]})
 def constant(key,value):
  m=re.search(r'^'+re.escape(key)+r'=.*$',text,re.M);assert m
  edit(m.group(),key+'='+json.dumps(value,sort_keys=True,separators=(',',':')),1)
 for old,new in [('Adam bcf7293','Adam fb49ad9f'),('rankn-bcf7293','rankn-fb49ad9f'),('nativebcf7293-','nativefb49ad9f-')]:
  if old in text:edit(old,new)
 number(71300,83016);number(2127,37865)
 if a.stage=='snapshot':
  edit("actual-source-v2/result","actual-source-planner-v1/result",1)
  edit("'ALL64_CENSUS.json','COMPLETE_SOURCE_RELATION.json.zlib'","'ALL64_CENSUS.json','COMPLETE_SOURCE_RELATION.json.zlib','COMPLETE_BODY_RELATIONS.json'",1)
  edit("'source_gate_files':6","'source_gate_files':7",1)
 elif a.stage=='capture':
  raw=(OUT/'FIXED_SNAPSHOT.json').read_bytes();s=json.loads(raw);n=len(s['files']);total=sum(r['bytes'] for r in s['files'])
  assert s['native_session']==83016 and s['machine_session']==37865 and s['source_gate_files']==7 and n==len({r['original_path'] for r in s['files']})
  constant('SNAPSHOT_PIN',short(pin(raw)))
  for key,value in [('SOURCE',SOURCE),('PROFILE',PROFILE),('IMAGE',IMAGE),('NR',NR),('MR',MR),('COUNTS',COUNTS)]:constant(key,value)
  number(387,n);number(130846428,total)
  edit('68.50389010999788','84.45170335099829',1)
  for old,new in [(27227,27230),(470272,470704),(466176,466608),(126976,122880),(4626,4627)]:number(old,new)
  edit("{'bytes':109628,'sha256':'2ad2cba601fcee5b7ccd32e9a7f074c14d204975c1e1d714bbe4e6d1178837cd'}","{'bytes':110171,'sha256':'75d1073f80ddce11869cbe52dd297862d84a8f72c6a07ffaf7dfa9356d0317cc'}",1)
 else:
  tr=(NEW/'custody-v1/TRANSPORT.json').read_bytes();t=json.loads(tr)
  assert t['native_session']==83016 and t['machine_session']==37865 and t['source']==SOURCE and t['profile']==PROFILE and t['image']==IMAGE
  for key,value in [('ARCHIVE',t['archive']),('TRANSPORT',short(pin(tr))),('MANIFEST',t['manifest']),('BINDINGS',t['bindings']),('SOURCE',SOURCE),('IMAGE',IMAGE),('PROFILE',PROFILE)]:constant(key,value)
  oldfooter='(0x06054b50,0,0,389,389,44737,24728016,0)'
  zpath=NEW/'custody-v1/COMPLETE_ORIGINALS.zip'
  with zpath.open('rb') as f:f.seek(-22,2);footer=struct.unpack('<IHHHHIIH',f.read())
  assert footer[0]==0x06054b50 and footer[3]==footer[4]==t['members'] and footer[1:3]==(0,0) and footer[-1]==0
  edit(oldfooter,'__FIXED_FB49_FOOTER__',1)
  edit('"source_gate_files"]==6','"source_gate_files"]==7',1)
  edit('PASS_ALL127_PARTS_AND389_MEMBERS_COMPLETE_INVERSE','PASS_ALL'+str(t['part_count'])+'_PARTS_AND'+str(t['members'])+'_MEMBERS_COMPLETE_INVERSE',1)
  numbers([(127,t['part_count']),(389,t['members']),(387,t['payload_files']),(131755141,t['decoded_bytes']),(130846428,t['payload_bytes']),(4626,4627),(44972,44985),(212856,212917),(27227,27230),(470272,470704)])
  edit('__FIXED_FB49_FOOTER__',repr(footer),1)
 after=text.encode('ascii');ast.parse(after);compile(after,name,'exec')
 backward=text
 for e in reversed(edits):
  pieces=[];offset=0
  for pos in e['new_positions']:
   assert backward[pos:pos+len(e['new'])]==e['new']
   pieces.extend((backward[offset:pos],e['old']));offset=pos+len(e['new'])
  pieces.append(backward[offset:]);backward=''.join(pieces)
 assert backward.encode()==before
 apin=emit(OUT/name,after)
 relation={'schema':'heptatorch.fb49.complete-custody-control-inverse.v1','stage':a.stage,'before':pin(before),'after':apin,'before_utf8':before.decode(),'after_utf8':text,'ordered_exact_edits':edits,'whole_forward_inverse_equal':True,'original_algorithms_and_budgets_preserved':True,'source_gate_complete_body_relations_added':a.stage=='snapshot','archived_programs_executed':False}
 rpin=emit(OUT/('COMPLETE_'+a.stage.upper()+'_DERIVATION.json'),enc(relation))
 print(json.dumps({'status':'PASS_COMPLETE_FIXED_CONTROL_DERIVATION','stage':a.stage,'controller':apin,'relation':rpin,'edits':len(edits)},sort_keys=True))
if __name__=='__main__':main()
