#!/usr/bin/env python3
"""Restore the exact reviewed source successor from its complete parent and four proof parts."""
import argparse,base64,hashlib,json,os,re,resource,signal,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ENCODED=(238210,'674026d5af05a46ba500bbec616b053d4a2f62b6828edb2d62e2d68816d7e593')
DECODED=(1347503,'c6750dbbb2bcaa5909c354af0d5dfcd8267acf5a6e3bf9ba08f1e6fbc3f9d2da')
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(b,p):assert pin(b)=={k:p[k]for k in('bytes','sha256')}
def read(p):
 assert not p.is_symlink()and all(not x.is_symlink()for x in p.parents)
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 with p.open('rb')as f:b=f.read();assert f.read()==b''
 keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns');assert tuple(getattr(s,k)for k in keys)==tuple(getattr(p.lstat(),k)for k in keys);return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert read(p)==b
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent','frozen','output'):ap.add_argument('--'+n,required=True,type=Path)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
 parent=a.parent.resolve(strict=True);frozen=a.frozen.resolve(strict=True);out=a.output.absolute();assert not out.exists()and parent not in out.parents and out not in parent.parents
 index_raw=read(frozen/'INDEX.json');index=json.loads(index_raw);assert index['encoded']['bytes']==ENCODED[0]and index['encoded']['sha256']==ENCODED[1]and len(index['parts'])==4
 chunks=[];at=0
 for i,row in enumerate(index['parts']):
  assert row['path']=='part-%04d.json'%i and row['offset']==at
  raw=read(frozen/row['path']);check(raw,row['content']);v=json.loads(raw);assert v['index']==i and v['offset']==at
  b=base64.b64decode(v['base64'],validate=True);check(b,row['decoded']);assert len(b)==v['bytes']and pin(b)['sha256']==v['sha256'];chunks.append(b);at+=len(b)
 carrier=b''.join(chunks);assert(len(carrier),pin(carrier)['sha256'])==ENCODED
 d=zlib.decompressobj();body=d.decompress(carrier,DECODED[0]+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and(len(body),pin(body)['sha256'])==DECODED
 proof=json.loads(body);assert proof['complete_body_inverses']is True and proof['whole_runtime_inverse_equal']is True and len(proof['body_relations'])==2
 old={};paths=[]
 for row in proof['all113_before']:
  name=row['path'];q=PurePosixPath(name);assert not q.is_absolute()and str(q)==name and '..'not in q.parts and '\\'not in name and name not in old
  old[name]=read(parent/name);check(old[name],row);paths.append(name)
 assert len(old)==113 and set(paths)=={x['path']for x in proof['all113_after']}
 data=dict(old);runtime=old[RUNTIME];changes=[];added=[]
 for row in proof['body_relations']:
  before=row['before'].encode();after=row['after'].encode();assert runtime.count(before)==1;value=before
  for e in row['edits']:
   assert value.count(e['before'].encode())==e['occurrences']==1;value=value.replace(e['before'].encode(),e['after'].encode())
  assert value==after
  for e in reversed(row['edits']):value=value.replace(e['after'].encode(),e['before'].encode())
  assert value==before
  if row['source']==row['target']:runtime=runtime.replace(before,after);changes.append((before,after))
  else:added.append(after)
 assert len(changes)==len(added)==1;runtime+=b''.join(added);inverse=runtime[:-len(added[0])]
 for before,after in reversed(changes):assert inverse.count(after)==1;inverse=inverse.replace(after,before)
 assert inverse==old[RUNTIME];data[RUNTIME]=runtime;check(runtime,proof['runtime_after'])
 for row in proof['whole_changed_members']:
  name=row['path'];assert name in old and old[name]==row['before'].encode();after=row['after'].encode();check(after,row['after_pin']);data[name]=after
 assert set(n for n in data if data[n]!=old[n])=={'PROFILE.json',RUNTIME,'source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/source/units/scan3920v1_26.hepta'}
 for row in proof['all113_after']:check(data[row['path']],row)
 # Full original entry, not a reconstructed selected validator.
 entry=proof['ENTRY_after'].encode();neutral=lambda b:re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = PIN\n',b,count=1,flags=re.M)
 assert neutral(entry)==neutral(proof['ENTRY_before'].encode())
 out.mkdir(parents=True);package=out/'package'
 for name,b in data.items():write(package/name,b)
 write(out/'ENTRY.py',entry);E=types.ModuleType('fixed_new_original_entry');E.__file__=str(out/'ENTRY.py');exec(compile(entry,E.__file__,'exec'),E.__dict__)
 assert E.EXPECTED_PROFILE==pin(data['PROFILE.json']);ctx=E.load(package);report=E.check(ctx);E.recheck(ctx)
 for n,b in old.items():assert read(parent/n)==b
 assert read(frozen/'INDEX.json')==index_raw
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;assert used<=60 and elapsed<=90
 result=dict(schema='heptatorch.scoped-planner.exact113-restoration.v1',status='PASS_EXACT113_AND_ORIGINAL64_SOURCE',runtime=pin(data[RUNTIME]),profile=pin(data['PROFILE.json']),entry=pin(entry),complete113=113,complete_relation=pin(body),all_original_inputs_unchanged=True,whole_runtime_inverse=True,original_SOURCE=report,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=2147483648),native_VM_Torch_executed=False,aggregate_cgroup_qualification=False,application_qualification=False)
 write(out/'REPORT.json',enc(result));print(json.dumps({k:result[k]for k in('status','runtime','profile','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
