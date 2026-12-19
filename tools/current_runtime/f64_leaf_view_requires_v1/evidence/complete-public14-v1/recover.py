#!/usr/bin/env python3
"""Restore every original and independently replay saved public14; no HIA execution."""
import argparse,hashlib,importlib.util,io,json,lzma,re,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(b):return {m[1].decode():m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',b,re.M)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('archive','index','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);index=json.loads(a.index.read_bytes());packed=a.archive.read_bytes();assert pin(packed)==index['xz']
 decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed);assert decoder.eof and not decoder.unused_data and pin(raw)==index['tar']
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
  members=t.getmembers();names=[m.name for m in members];assert len(names)==len(set(names))==index['members']
  for m in members:
   q=PurePosixPath(m.name);assert m.isfile() and not q.is_absolute() and '..' not in q.parts and str(q)==m.name
  manifest=json.loads(t.extractfile('archive-manifest.json').read());rows={r['path']:r for r in manifest['files']}
  assert set(names)==set(rows)|{'archive-manifest.json'} and len(rows)==index['files']
  for m in members:
   b=t.extractfile(m).read()
   if m.name in rows:
    r=rows[m.name];assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and m.mode==r['mode']
   target=a.output/'files'/m.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);target.chmod(m.mode)
 F=a.output/'files';native=json.loads((F/'actual-native/report.json').read_bytes());pure=json.loads((F/'actual-pure/report.json').read_bytes());reference=json.loads((F/'fixed-reference/report.json').read_bytes());pair=json.loads((F/'actual-build/paired.json').read_bytes())
 assert native['status']=='PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS' and pure['status']=='PASS_EXACT_FIXED_PUBLIC14_FIELDS' and pure['difference_count']==0
 assert reference['cases']==native['cases']==pure['cases']==8 and reference['snapshots']==native['snapshots']==pure['snapshots']==1552
 source=(F/'actual-source/source/aggregate.hepta').read_bytes();parent=(F/'fixed-build-inputs/source3786/aggregate.hepta').read_bytes();proof=json.loads((F/'actual-source/source/source-admission.json').read_bytes())
 assert pin(source)==pair['source']==proof['source']==index['source'] and pin(parent)==proof['parent']
 actual=functions(source);old=functions(parent);assert len(actual)==3790 and len(old)==3786
 changed={r['name']:r for r in proof['changed_functions']};added=proof['new_functions'];assert len(changed)==3 and len(added)==4 and set(actual)==set(old)|set(added)
 assert all(actual[n]==b for n,b in old.items() if n not in changed)
 restored=parent[:parent.index(b'fn ')]+b''.join(old[n] if n in changed else actual[n] for n in old);assert restored==parent
 for name,r in changed.items():assert pin(actual[name])==r['after'] and pin(old[name])==r['before']
 for name,want in added.items():assert pin(actual[name])==want
 assert len(pair['products'])==66 and pair['unit_count']==31 and pair['all_products_byte_identical']
 for row in pair['products']:
  first=(F/'actual-build/native-first'/row['path']).read_bytes();second=(F/'actual-build/native-second'/row['path']).read_bytes()
  assert first==second and pin(first)=={k:row[k] for k in ('bytes','sha256')}
 assert pin((F/'actual-build/native-first/heptatorch').read_bytes())==pair['native']==index['native']
 processes=0
 for side in ('native-first','native-second'):
  r=json.loads((F/'actual-build'/side/'build.json').read_bytes());assert r['status']=='PASS_NATIVE_BUILD_ONLY' and r['link_exit']==0 and r['all_inputs_unchanged']
  assert len(r['units'])==31 and len(r['processes'])==32
  for item in r['processes']:assert item['exit_code']==0 and item['stdout_EOF'] and item['stderr_EOF'] and item['stderr_bytes']==0
  processes+=len(r['processes'])
 spec=importlib.util.spec_from_file_location('independent_complete_public14_reader',F/'basis-public14/reader.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 plan=json.loads((F/'basis-public14/cases.json').read_bytes());replays=[];snapshots=0;fields=0
 def compare(x,y,path):
  nonlocal snapshots,fields
  if isinstance(x,dict) and 'logical_hex' in x:
   assert set(x)==set(C.FIELDS) and set(y)==set(C.FULL),path
   for k in C.FIELDS:assert type(x[k]) is type(y[k]) and x[k]==y[k],(path,k)
   snapshots+=1;fields+=14
  elif isinstance(x,dict):
   assert isinstance(y,dict) and set(x)==set(y),path
   for k in x:compare(x[k],y[k],path+'/'+k)
  elif isinstance(x,list):
   assert isinstance(y,list) and len(x)==len(y),path
   for i,(xx,yy) in enumerate(zip(x,y,strict=True)):compare(xx,yy,path+'/'+str(i))
  else:assert type(x) is type(y) and x==y,path
 keys=('name','spec','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots','default_dtype_trace')
 for i,(case,nrow,rrow) in enumerate(zip(plan['cases'],native['rows'],reference['rows'],strict=True)):
  folder=F/'actual-native'/f'{i:02d}';terminal=json.loads((folder/'transport.json').read_bytes());ledger=json.loads((folder/'frames.json').read_bytes())
  assert terminal==nrow['transport'] and terminal['exit_code']==0 and terminal['stdin_closed_normally'] and terminal['stdout_EOF'] and terminal['stderr_EOF']
  requests=(folder/'requests.frames.bin').read_bytes();responses=(folder/'responses.frames.bin').read_bytes()
  assert pin(requests)==terminal['requests'] and pin(responses)==terminal['responses'] and (folder/'stderr.bin').read_bytes()==(folder/'stdout-after-eof.bin').read_bytes()==b''
  decoded=C.decode_saved_frames(requests,responses,ledger,terminal['pid'])
  result=C.SavedAdamDefaultReader(decoded,nrow,case).run();assert result['frames']==terminal['frames']==nrow['frames'];replays.append(dict(index=i,**result))
  compare({k:nrow[k] for k in keys},{k:rrow[k] for k in keys},case['name'])
 assert snapshots==1552 and fields==21728 and sum(r['frames'] for r in replays)==9756 and C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_INDEPENDENT_COMPLETE_ARCHIVE_SOURCE_BUILD_AND_PUBLIC14_REPLAY',xz=index['xz'],tar=index['tar'],members=len(members),files=len(rows),all_members_sha_and_mode_verified=True,source=pin(source),native=pair['native'],whole_parent_inverse=True,paired_units=31,paired_products=66,compiler_linker_processes=processes,cases=8,cycles=64,snapshots=snapshots,fields=fields,frames=9756,difference_count=0,replays=replays,pure_audit=C.AUDIT,original_owner_tables_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='replays'},sort_keys=True))
if __name__=='__main__':main()
