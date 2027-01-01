#!/usr/bin/env python3
"""Derive fixed d42 custody tools from completed fb49 tools; no native/model execution."""
import argparse,ast,hashlib,json,re,struct
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1/custody-controls-v1'
R=B/'source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1'
C=R/'custody-controls-v1'
S={'bytes':16105630,'sha256':'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'}
P={'bytes':36380,'sha256':'b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34'}
I={'bytes':16662528,'sha256':'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134'}
NR={'bytes':235386,'sha256':'ade3ff2d694115579209882c476426adb79e97193793b2c61a075b8a23b829da'}
MR={'bytes':199866,'sha256':'769f6bd78fa6721e05d8325088e66b0a5dcd727fa3bab8b7a81166a2f8213b0b'}
COUNTS={'blocks':45024,'functions':4633,'instructions':213059,'units_planned':64}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def short(b):return {k:v for k,v in pin(b).items() if k!='git_blob_sha'}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 with (C/n).open('xb') as f:assert f.write(b)==len(b)
 assert (C/n).read_bytes()==b;return pin(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['capture','restore']);a=ap.parse_args()
 sn=(C/'FIXED_SNAPSHOT.json').read_bytes();assert short(sn)=={'bytes':600713,'sha256':'b90bd35b9f3ba49783896ccfdf5be76a37ab28013ba3505cf5c342a8d220946b'};snapshot=json.loads(sn)
 assert snapshot['file_count']==373 and snapshot['decoded_bytes']==130421424 and snapshot['native_session']==71925 and snapshot['machine_session']==35011
 name='CAPTURE_COMPLETE_ORIGINALS.py' if a.phase=='capture' else 'RESTORE_COMPLETE_ORIGINALS.py'
 before=(OLD/name).read_text()
 expected={'capture':(15775,'edcc2b14b034a8aeabe089c9c99c09c00cfc427c899417b9ff41dbd53cd9cc14'),'restore':(14747,'d32ea1c97309f0db36afe4c7979efa31147b82bb72c747c25af87d505ab69b8a')}[a.phase]
 assert (len(before.encode()),hashlib.sha256(before.encode()).hexdigest())==expected
 after=before;steps=[]
 def replace(old,new):
  nonlocal after
  n=after.count(old);assert n and old!=new,(old,new);after=after.replace(old,new);steps.append({'type':'exact_text','before':old,'after':new,'occurrences':n})
 def assignment(k,v):
  line=re.findall('^'+re.escape(k)+'=.*$',after,re.M);assert len(line)==1;replace(line[0],k+'='+v)
 numbers={385:snapshot['file_count'],130129864:snapshot['decoded_bytes'],44985:45024,4627:4633,212917:213059,27230:27261,122880:114688,83016:71925,37865:35011,110171:112143,84.45170335099829:71.49336506800319}
 transport=None
 if a.phase=='restore':
  transport=json.loads((R/'custody-v1/TRANSPORT.json').read_bytes())
  numbers.update({123:transport['part_count'],387:transport['members'],131048252:transport['decoded_bytes']})
 tree=ast.parse(after);lines=after.splitlines(keepends=True);offsets=[0]
 for line in lines:offsets.append(offsets[-1]+len(line))
 changes=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Constant) and type(n.value) in (int,float) and n.value in numbers and n.value!=numbers[n.value]:
   start=offsets[n.lineno-1]+n.col_offset;end=offsets[n.end_lineno-1]+n.end_col_offset
   changes.append({'start':start,'end':end,'before':after[start:end],'after':repr(numbers[n.value]),'value_before':n.value,'value_after':numbers[n.value]})
 numbered=after
 for c in sorted(changes,key=lambda x:x['start'],reverse=True):numbered=numbered[:c['start']]+c['after']+numbered[c['end']:]
 # The numeric edit is applied simultaneously to immutable original spans.
 rebuilt=[];cursor=0
 for c in sorted(changes,key=lambda x:x['start']):assert after[c['start']:c['end']]==c['before'];rebuilt.extend((after[cursor:c['start']],c['after']));cursor=c['end']
 rebuilt.append(after[cursor:]);assert ''.join(rebuilt)==numbered
 steps.append({'type':'simultaneous_original_AST_number_literals','before_complete':after,'after_complete':numbered,'edits':changes});after=numbered
 replace('fb49ad9f','d42bfcd2')
 for k,v in [('SOURCE',S),('PROFILE',P),('IMAGE',I)]:assignment(k,json.dumps(v,separators=(',',':')))
 if a.phase=='capture':
  assignment('SNAPSHOT_PIN',json.dumps(short(sn),separators=(',',':')))
  for k,v in [('NR',NR),('MR',MR)]:assignment(k,json.dumps(v,separators=(',',':')))
  count_node=next(n for n in ast.parse(after).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COUNTS' for t in n.targets));assert ast.literal_eval(count_node.value)==COUNTS
  replace('75d1073f80ddce11869cbe52dd297862d84a8f72c6a07ffaf7dfa9356d0317cc','b4f39976805fb27e63f72af7656da439154d5eb9baac0d2bdef86a04953aff3c')
  replace('actual/machine-process-v1/','actual/machine-v1/actual-process-v1/')
 else:
  for k,v in [('ARCHIVE',transport['archive']),('TRANSPORT',short((R/'custody-v1/TRANSPORT.json').read_bytes())),('MANIFEST',short(sn)),('BINDINGS',short((R/'custody-v1/COMPLETE_INPUT_BINDINGS.json').read_bytes()))]:assignment(k,json.dumps(v,separators=(',',':')))
  zr=(R/'custody-v1/COMPLETE_ORIGINALS.zip').read_bytes();assert pin(zr)==transport['archive']
  footer=struct.unpack_from('<IHHHHIIH',zr,len(zr)-22)
  match=re.findall(r'footer==(\([0-9, ]+\))',after);assert len(match)==1;replace(match[0],repr(footer))
  replace('PASS_ALL123_PARTS_AND387_MEMBERS_COMPLETE_INVERSE','PASS_ALL'+str(transport['part_count'])+'_PARTS_AND'+str(transport['members'])+'_MEMBERS_COMPLETE_INVERSE')
 ast.parse(after)
 oldfunc={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)}
 newfunc={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(after).body if isinstance(x,ast.FunctionDef)}
 assert set(oldfunc)==set(newfunc) and all(newfunc[k]==v for k,v in oldfunc.items() if k!='main')
 trial=after
 for e in reversed(steps):
  if e['type']=='exact_text':assert trial.count(e['after'])==e['occurrences'];trial=trial.replace(e['after'],e['before'])
  else:assert trial==e['after_complete'];trial=e['before_complete']
 assert trial==before
 result=put(name,after.encode())
 relation={'schema':'heptatorch.d42bfcd2.complete-custody-controller-inverse.v1','phase':a.phase,'before':pin(before.encode()),'after':result,'before_complete_utf8':before,'after_complete_utf8':after,'edits':steps,'complete_forward_reverse':True,'all_original_helpers_unchanged':True,'original60CPU90wall512MiB_limits_unchanged':True,'source_native_machine_models_reexecuted':False}
 rel=put('COMPLETE_'+a.phase.upper()+'_CONTROLLER_INVERSE.json',enc(relation))
 print(json.dumps({'status':'PASS_EXACT_CUSTODY_BINDING_DERIVATION','phase':a.phase,'controller':result,'relation':rel},sort_keys=True))
if __name__=='__main__':main()
