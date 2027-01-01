#!/usr/bin/env python3
"""Rebuild all 113 exact e157 files from d42 and the complete seven-part source relation."""
import argparse,base64,hashlib,json,re,resource,signal,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ENCODED=(403905,'00e8a8464cff79596eacff762e81b3ec6e0d0684753ccc9c1fb869c192ebf2ad')
DECODED=(2461883,'e7857a0b5987e6b6e7e0239bd5361518faacac98a707963225c919c80b4ef6a4')
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'
UP='source82/tools/current_runtime/source/units/'
CHANGED={'to_view_base_node','to_view_base_release'}
ADDED={'adam_rankn_lowp_view_private_base_v1'}
TOUCHED={'scan3920v1_01.hepta','scan3920v1_04.hepta'}
BODY_PINS={'to_view_base_node': {'before': {'bytes': 5062, 'sha256': '7950f8f815f20edad6bfbbcce57fd4a35a1d274b9456a09bc9e48b91fc750d2d'}, 'after': {'bytes': 5066, 'sha256': '26be8b1d03faf0b2e5ca2045f0378b866c207dc313993a4eda9babfecc84df1c'}}, 'to_view_base_release': {'before': {'bytes': 4270, 'sha256': '2d8e4267b35d33effd840facb36768eef660de65f4244e58f21fe13f65e05d36'}, 'after': {'bytes': 4274, 'sha256': 'd25ef384695c8dc87e63cdcd61e4ed3cb48268027341107b0f655db9eb768916'}}}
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
def relation(row):
 before=row['before'].encode();after=row['after'].encode();check(before,BODY_PINS[row['source']]['before']);check(after,BODY_PINS[row['source']]['after']);value=before
 for e in row['edits']:
  a,b=e['before'].encode(),e['after'].encode();assert value.count(a)==e['occurrences']==1;value=value.replace(a,b)
 assert value==after
 for e in reversed(row['edits']):
  a,b=e['before'].encode(),e['after'].encode();assert value.count(b)==e['occurrences']==1;value=value.replace(b,a)
 assert value==before;return before,after
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent','frozen','output'):ap.add_argument('--'+n,required=True,type=Path)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
 parent=a.parent.resolve(strict=True);frozen=a.frozen.resolve(strict=True);out=a.output.absolute();assert not out.exists()and parent not in out.parents and out not in parent.parents
 index_raw=read(frozen/'INDEX.json');index=json.loads(index_raw);assert index['encoded']['bytes']==ENCODED[0]and index['encoded']['sha256']==ENCODED[1]and len(index['parts'])==7
 chunks=[];part_raws=[];at=0
 for i,row in enumerate(index['parts']):
  assert row['path']=='part-%04d.json'%i and row['offset']==at
  raw=read(frozen/row['path']);check(raw,row['content']);part_raws.append((row['path'],raw));v=json.loads(raw);assert v['index']==i and v['offset']==at
  b=base64.b64decode(v['base64'],validate=True);check(b,row['decoded']);assert len(b)==v['bytes']and pin(b)['sha256']==v['sha256'];chunks.append(b);at+=len(b)
 carrier=b''.join(chunks);assert(len(carrier),pin(carrier)['sha256'])==ENCODED
 d=zlib.decompressobj();body=d.decompress(carrier,DECODED[0]+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and(len(body),pin(body)['sha256'])==DECODED
 proof=json.loads(body);assert proof['whole_runtime_inverse_equal']is True and proof['all4633_old_ABI_headers_unchanged']is True and proof['all4631_other_old_bodies_unchanged']is True and proof['all_other62_units_byte_identical']is True
 assert len(proof['body_relations'])==2 and len(proof['clone_relations'])==0 and set(proof['new_bodies'])==ADDED and list(proof['new_bodies'])==sorted(ADDED)
 old={}
 for row in proof['all113_before']:
  name=row['path'];q=PurePosixPath(name);assert not q.is_absolute()and str(q)==name and '..'not in q.parts and '\\'not in name and name not in old
  old[name]=read(parent/name);check(old[name],row)
 assert len(old)==113 and len(proof['all113_after'])==113 and set(old)=={x['path']for x in proof['all113_after']};check(old[RUNTIME],proof['parent_runtime'])
 data=dict(old);runtime=old[RUNTIME];edits=[]
 assert {r['source']for r in proof['body_relations']}==CHANGED
 for row in proof['body_relations']:
  assert row['source']==row['target']and len(row['edits'])==1
  before,after=relation(row);assert runtime.count(before)==1;runtime=runtime.replace(before,after);edits.append((before,after))
 additions={n:b.encode()for n,b in proof['new_bodies'].items()}
 for row in proof['clone_relations']:
  before,after=relation(row);assert row['source']!=row['target']and old[RUNTIME].count(before)==runtime.count(before)==1 and additions[row['target']]==after
 for n,b in additions.items():assert b.startswith(('fn '+n+'(').encode())and b.endswith(b'\nend\n')and ('fn '+n+'(').encode()not in old[RUNTIME]
 suffix=b''.join(additions.values());runtime+=suffix;inverse=runtime[:-len(suffix)]
 for before,after in reversed(edits):assert inverse.count(after)==1;inverse=inverse.replace(after,before)
 assert inverse==old[RUNTIME];check(runtime,proof['runtime']);data[RUNTIME]=runtime
 assert {r['unit']for r in proof['unit_relations']}==TOUCHED
 for row in proof['unit_relations']:
  name=UP+row['unit'];before=row['before'].encode();after=row['after'].encode();assert old[name]==before;check(before,row['before_pin']);check(after,row['after_pin']);data[name]=after
 for key,name in(('PROFILE','PROFILE.json'),('MANIFEST',MANIFEST)):
  assert old[name]==proof[key+'_before'].encode();data[name]=proof[key+'_after'].encode()
 assert {n for n in data if data[n]!=old[n]}=={'PROFILE.json',RUNTIME,MANIFEST,*[UP+u for u in TOUCHED]}
 for row in proof['all113_after']:check(data[row['path']],row)
 entry=proof['ENTRY_after'].encode();oldentry=proof['ENTRY_before'].encode();check(oldentry,dict(bytes=11421,sha256='a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73'))
 neutral=lambda b:re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = PIN\n',b,count=1,flags=re.M)
 assert neutral(entry)==neutral(oldentry);check(entry,dict(bytes=11421,sha256='63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda'))
 out.mkdir(parents=True);package=out/'package'
 for name,b in data.items():write(package/name,b)
 write(out/'ENTRY.py',entry);E=types.ModuleType('fixed_new_original_entry');E.__file__=str(out/'ENTRY.py');exec(compile(entry,E.__file__,'exec'),E.__dict__)
 assert E.EXPECTED_PROFILE==pin(data['PROFILE.json']);ctx=E.load(package);report=E.check(ctx);E.recheck(ctx)
 assert ctx['profile']['source_counts']==dict(functions=4634,blocks=45030,instructions=213070,units_planned=64)
 assert ctx['profile']['original14_limits']==json.loads(old['PROFILE.json'])['original14_limits']==ctx['builder'].LIMITS
 for n,b in old.items():assert read(parent/n)==b
 for n,b in part_raws:assert read(frozen/n)==b
 assert read(frozen/'INDEX.json')==index_raw
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;assert used<=60 and elapsed<=90
 result=dict(schema='heptatorch.scoped-view-root.exact113-restoration.v1',status='PASS_EXACT113_AND_ORIGINAL64_SOURCE',runtime=pin(data[RUNTIME]),profile=pin(data['PROFILE.json']),entry=pin(entry),complete113=113,complete_relation=pin(body),all_original_inputs_unchanged=True,whole_runtime_inverse=True,original_SOURCE=report,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=2147483648),native_VM_Torch_executed=False,aggregate_cgroup_qualification=False,application_qualification=False)
 write(out/'REPORT.json',enc(result));print(json.dumps({k:result[k]for k in('status','runtime','profile','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
