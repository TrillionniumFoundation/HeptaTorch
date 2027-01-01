#!/usr/bin/env python3
"""Explicit complete inverse for the new e157 custody tools. No original execution is rerun."""
import argparse,ast,hashlib,json,re,struct
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1/custody-controls-v1'
R=B/'source/adam-lowp-rankn-e157e693-native65-machine64-v1'
C=R/'custody-controls-v1'
S={'bytes':16107085,'sha256':'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'}
P={'bytes':38681,'sha256':'7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8'}
I={'bytes':16666624,'sha256':'186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6'}
NR={'bytes':234933,'sha256':'fe9ac2fad5153f5edb1dc6cbd8c8f94d7cfc3f85344d7e74ff7845efce1a577d'}
MR={'bytes':199415,'sha256':'6492ddf061640db9cbbe44cb54736c661899b0f48cb62b5e4abd60489d1ab706'}
COUNTS={'blocks':45030,'functions':4634,'instructions':213070,'units_planned':64}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def short(b):return {k:v for k,v in pin(b).items() if k!='git_blob_sha'}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 with (C/n).open('xb') as f:assert f.write(b)==len(b)
 assert (C/n).read_bytes()==b;return pin(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['snapshot','capture','restore']);a=ap.parse_args();C.mkdir(parents=True,exist_ok=True)
 name={'snapshot':'PREPARE_FIXED_SNAPSHOT.py','capture':'CAPTURE_COMPLETE_ORIGINALS.py','restore':'RESTORE_COMPLETE_ORIGINALS.py'}[a.phase]
 raw=(OLD/name).read_bytes()
 expected={'snapshot':(4818,'e82df68599a267a8ad9bf094af7c802e867946c4d09862d396b3f0a8a0f8b3ec'),'capture':(15795,'51a0f0ed997fd7ddfa675169e1256bd6e7f65e94a6dc748a2ad46e1ef2041536'),'restore':(14747,'ff6463de4a5cb30c46d612eb79052a4701275093984ee0383449479a9c3c721d')}
 assert (len(raw),hashlib.sha256(raw).hexdigest())==expected[a.phase]
 before=raw.decode('utf-8');after=before;steps=[]
 def replace(old,new):
  nonlocal after
  n=after.count(old);assert n and old!=new,(old,new);after=after.replace(old,new);steps.append({'type':'exact_text','before':old,'after':new,'occurrences':n})
 def assignment(k,v):
  line=re.findall('^'+re.escape(k)+'=.*$',after,re.M);assert len(line)==1;replace(line[0],k+'='+v)
 replace('d42bfcd2','e157e693')
 if a.phase=='snapshot':
  replace('metadata-transpose-first-refusal-v1/actual-source-v4/result','metadata-rebind-second-refusal-v1/actual-source-v1/result')
  replace(" native=json.loads(read(R/"," for n in ('REQUEST.json','TERMINAL.json','stdout.bin','stderr.bin'):chosen['input/source-gate-process/'+n]=P.parent/n\n native=json.loads(read(R/")
  replace("'source_gate_files':7,","'source_gate_files':7,'source_gate_process_files':4,")
  replace("'native_session':71925","'native_session':8726");replace("'machine_session':35011","'machine_session':93987")
 else:
  sn=(C/'FIXED_SNAPSHOT.json').read_bytes();snapshot=json.loads(sn)
  assert snapshot['native_session']==8726 and snapshot['machine_session']==93987 and snapshot['source_gate_process_files']==4
  numbers={373:snapshot['file_count'],130421424:snapshot['decoded_bytes'],45024:45030,4633:4634,213059:213070,27261:27263,470704:471696,466608:467600,114688:110592,71925:8726,35011:93987,112143:112006,71.49336506800319:82.23357209200185}
  transport=None
  if a.phase=='restore':
   transport=json.loads((R/'custody-v1/TRANSPORT.json').read_bytes())
   numbers.update({124:transport['part_count'],375:transport['members'],131360886:transport['decoded_bytes']})
  tree=ast.parse(after);lines=after.splitlines(keepends=True);offsets=[0]
  for line in lines:offsets.append(offsets[-1]+len(line))
  changes=[]
  for n in ast.walk(tree):
   if isinstance(n,ast.Constant) and type(n.value) in (int,float) and n.value in numbers and n.value!=numbers[n.value]:
    start=offsets[n.lineno-1]+n.col_offset;end=offsets[n.end_lineno-1]+n.end_col_offset
    changes.append({'start':start,'end':end,'before':after[start:end],'after':repr(numbers[n.value]),'value_before':n.value,'value_after':numbers[n.value]})
  chunks=[];cursor=0
  for c in sorted(changes,key=lambda x:x['start']):
   assert cursor<=c['start'] and after[c['start']:c['end']]==c['before'];chunks.extend((after[cursor:c['start']],c['after']));cursor=c['end']
  chunks.append(after[cursor:]);numbered=''.join(chunks)
  steps.append({'type':'simultaneous_original_AST_number_literals','before_complete':after,'after_complete':numbered,'edits':changes});after=numbered
  for k,v in [('SOURCE',S),('PROFILE',P),('IMAGE',I)]:assignment(k,json.dumps(v,separators=(',',':')))
  if a.phase=='capture':
   assignment('SNAPSHOT_PIN',json.dumps(short(sn),separators=(',',':')))
   for k,v in [('NR',NR),('MR',MR)]:assignment(k,json.dumps(v,separators=(',',':')))
   count=next(n for n in ast.parse(after).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COUNTS' for t in n.targets));assert ast.literal_eval(count.value)==COUNTS
   replace('b4f39976805fb27e63f72af7656da439154d5eb9baac0d2bdef86a04953aff3c','2b8ae2a7cf6fe1af0688b977e9e15c8ec56dc582e2dfa79524f462c82de7ef2f')
  else:
   for k,v in [('ARCHIVE',transport['archive']),('TRANSPORT',short((R/'custody-v1/TRANSPORT.json').read_bytes())),('MANIFEST',short(sn)),('BINDINGS',short((R/'custody-v1/COMPLETE_INPUT_BINDINGS.json').read_bytes()))]:assignment(k,json.dumps(v,separators=(',',':')))
   zr=(R/'custody-v1/COMPLETE_ORIGINALS.zip').read_bytes();assert pin(zr)==transport['archive']
   footer=struct.unpack_from('<IHHHHIIH',zr,len(zr)-22)
   match=re.findall(r'footer==(\([0-9, ]+\))',after);assert len(match)==1;replace(match[0],repr(footer))
   replace('PASS_ALL124_PARTS_AND375_MEMBERS_COMPLETE_INVERSE','PASS_ALL'+str(transport['part_count'])+'_PARTS_AND'+str(transport['members'])+'_MEMBERS_COMPLETE_INVERSE')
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
 relation={'schema':'heptatorch.e157e693.complete-custody-controller-inverse.v1','phase':a.phase,'before':pin(raw),'after':result,'before_complete_utf8':before,'after_complete_utf8':after,'edits':steps,'complete_forward_reverse':True,'all_original_helpers_unchanged':True,'original60CPU90wall512MiB_limits_unchanged':True,'source_native_machine_models_reexecuted':False}
 rel=put('COMPLETE_'+a.phase.upper()+'_CONTROLLER_INVERSE.json',enc(relation))
 print(json.dumps({'status':'PASS_EXACT_CUSTODY_BINDING_DERIVATION','phase':a.phase,'controller':result,'relation':rel},sort_keys=True))
if __name__=='__main__':main()
