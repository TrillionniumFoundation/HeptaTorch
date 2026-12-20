"""Mutations target exact fields or whole frames, never change stored originals."""
import copy,json
def check(C,reference,native,R,O,binary,native_root,cases,read):
 rows=[];baseline=C.compare(reference,native)
 first=next(C.tensors(native['observations'][0]))[0]
 C.need(first==('observations',0,'tensor'),'control snapshot path')
 for field in C.FIELDS:
  bad=dict(native);bad['observations']=list(native['observations']);case=dict(bad['observations'][0]);bad['observations'][0]=case
  case['observations']=list(case['observations']);stage=dict(case['observations'][0]);case['observations'][0]=stage;value=dict(stage['tensor']);stage['tensor']=value
  original=value[field]
  if type(original)is bool:value[field]=not original
  elif type(original)is int:value[field]=original+1
  elif type(original)is list:value[field]=original+[1]
  elif type(original)is str:value[field]=('01'+original[2:])if original.startswith('00')else('00'+original[2:])if original else'00'
  else:raise ValueError('control field type')
  target=['observations',0,'tensor',field]
  C.need(not any(x['index']==0 and x['path']==target for x in baseline['differences']),'baseline control field exact')
  result=C.compare(reference,bad)
  C.need(any(x['index']==0 and x['path']==target and x['native']==value[field]for x in result['differences']),'exact field corruption rejected '+field)
  rows.append('exact14/'+field)
 for name,edit in (
  ('case-order',lambda x:x['observations'].__setitem__(slice(0,2),list(reversed(x['observations'][:2])))),
  ('missing-case',lambda x:x['observations'].pop()),
  ('case-plan',lambda x:x['observations'][0]['case'].__setitem__('dim',999))):
  bad=copy.deepcopy(native);edit(bad)
  try:C.compare(reference,bad)
  except ValueError:rows.append(name)
  else:raise ValueError('accepted control '+name)
 bad=copy.deepcopy(reference);bad['rows'][0]['warnings']=['unexpected']
 try:C.compare(bad,native)
 except ValueError:rows.append('reference-warning')
 else:raise ValueError('accepted reference warning')
 bad=copy.deepcopy(native);bad['observations'][0]['backward']=[]
 result=C.compare(reference,bad)
 C.need(any(x['index']==0 and x['field']=='backward'for x in result['semantic_mismatches']),'actual backward events control');rows.append('backward-events')
 folder=native_root/'case-000';original=native['observations'][0]
 mutations=[
  ('request-byte','requests.frames.bin',lambda b:b[:-1]+bytes([b[-1]^1])),
  ('response-byte','responses.frames.bin',lambda b:b[:-1]+bytes([b[-1]^1])),
  ('truncated-request','requests.frames.bin',lambda b:b[:-1]),
  ('truncated-response','responses.frames.bin',lambda b:b[:-1]),
  ('frame-ledger','frames.json',lambda b:json.dumps([dict(json.loads(b)[0],opcodes=[999]),*json.loads(b)[1:]]).encode()),
  ('terminal-image','transport.json',lambda b:json.dumps(dict(json.loads(b),native=dict(bytes=0,sha256='0'*64))).encode())]
 for name,filename,change in mutations:
  def altered(path,want=None):
   raw=read(path,want)
   return change(raw)if path==folder/filename else raw
  try:R.replay_case(O,binary,folder,cases[0],original,altered)
  except ValueError:rows.append('raw/'+name)
  else:raise ValueError('accepted raw corruption '+name)
 C.need(len(rows)==25,'complete exact14/semantic/raw controls')
 return dict(schema='scan480.pure-controls.v1',status='PASS',count=len(rows),rejected=rows,stored_originals_changed=False)
