"""Recover whole source inputs and pure outputs; no H calls or native execution."""
import hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
O=W/'original'
NUMERIC=Path('/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge/numeric-local-restoration/candidate')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def recover():
 cache={};reads=[]
 def add(e,b):
  assert pin(b)=={k:e[k]for k in('bytes','sha256')},e
  assert e['path']not in cache or cache[e['path']]==b,e
  cache[e['path']]=b
 def read(e):
  b=cache[e['path']];assert pin(b)=={k:e[k]for k in('bytes','sha256')},e
  reads.append(dict(e));return b
 D=runpy.run_path(str(O/'NUMERIC_MATERIALIZE_SOURCE110.py'))
 packet_raw=(O/'NUMERIC_MATERIALIZER_PACKET.json').read_bytes();packet=json.loads(packet_raw);patch=json.loads(packet['patch_utf8'])
 current={n:(NUMERIC/n).read_bytes()for n in patch['all110_after']}
 assert {n:pin(b)for n,b in current.items()}==patch['all110_after']
 original=dict(current);mp='source82/tools/current_runtime/source/manifest.json'
 original[mp]=patch['manifest_before_utf8'].encode()
 for e in reversed(patch['whole_file_edits']):
  n=e['path'];at=e['offset'];a=e['before_utf8'].encode();b=e['after_utf8'].encode();v=original[n]
  assert pin(v)==e['whole_after']and v[at:at+len(b)]==b
  original[n]=v[:at]+a+v[at+len(b):];assert pin(original[n])==e['whole_before']
 assert {n:pin(b)for n,b in original.items()}==patch['all110_before']
 for key,name in [('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json')]:add(D['FROZEN'][key],(W.parent/name).read_bytes())
 idx=json.loads(read(D['FROZEN']['source_index']))
 for g,d,n in D['GROUPS']:
  for name,e in idx[g].items():add(e,original[d+'/'+name])
 files,proof=D['derive'](read,packet)
 assert set(files)==set(D['EXPECTED_OUTPUTS'])and all(pin(b)==D['EXPECTED_OUTPUTS'][n]for n,b in files.items())
 root=D['FROZEN']['output']
 for n,b in files.items():add(dict(path=root+'/'+n,**pin(b)),b)
 for name in ('REPORT.json','HANDOFF.json'):
  b=(W.parent/'materialization-v2-actual'/name).read_bytes();add(dict(path=root+'/'+name,**pin(b)),b)
 add(dict(path=root+'/REQUEST.original.json',**pin(packet_raw)),packet_raw)
 SB=runpy.run_path(str(O/'PAGE_STACK_SMALLINT_SOURCE_BINDING.py'))
 add(SB['FROZEN']['materializer'],(O/'NUMERIC_MATERIALIZE_SOURCE110.py').read_bytes());add(SB['FROZEN']['materializer_packet'],packet_raw)
 U=runpy.run_path(str(O/'UNIFIED_MATERIALIZE_SOURCE110.py'))
 upacket_raw=(O/'UNIFIED_MATERIALIZER_PACKET.json').read_bytes();ufiles,upro=U['derive'](read,json.loads(upacket_raw))
 assert set(ufiles)==set(U['EXPECTED_OUTPUTS'])and all(pin(b)==U['EXPECTED_OUTPUTS'][n]for n,b in ufiles.items())
 uroot=U['FROZEN']['output']
 for n,b in ufiles.items():add(dict(path=uroot+'/'+n,**pin(b)),b)
 for name,local in [('REPORT.json','UNIFIED_SOURCE_REPORT.actual.json'),('HANDOFF.json','UNIFIED_SOURCE_HANDOFF.actual.json')]:
  b=(O/local).read_bytes();add(dict(path=uroot+'/'+name,**pin(b)),b)
 add(dict(path=uroot+'/REQUEST.original.json',**pin(upacket_raw)),upacket_raw)
 def inventory(module,root,names):
  prefix=root+'/'
  actual={p[len(prefix):]for p in cache if p.startswith(prefix)}
  assert actual==set(names),(root,sorted(actual-set(names)),sorted(set(names)-actual))
  return sorted(actual)
 return dict(cache=cache,read=read,add=add,inventory=inventory,numeric_files=files,numeric_proof=proof,unified_files=ufiles,unified_proof=upro,read_records=reads)
if __name__=='__main__':
 x=recover();print(json.dumps(dict(status='PASS_WHOLE_LOCAL_SOURCE_RECONSTRUCTION',cached_inputs=len(x['cache']),numeric_outputs=len(x['numeric_files']),unified_outputs=len(x['unified_files']),reads=len(x['read_records']),H_operations=0,native_execution=False),sort_keys=True))
