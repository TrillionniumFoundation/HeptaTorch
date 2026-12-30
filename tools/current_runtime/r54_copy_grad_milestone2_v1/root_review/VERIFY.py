"""Verify full archived source inverses, original bodies, traces and Owner states."""
import base64, hashlib, json, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'precision-logical-not-v1/inputs/current110'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
lr=(ROOT/'FROZEN_LEDGER.json').read_bytes()
need(pin(lr)==dict(bytes=53104,sha256='4146cad5081cc0cac00854ddc06d60b2986e1fda097946d7e088f5fe7b695a7c'),'whole delivered ledger')
ledger=json.loads(lr);files={}
for r in ledger['files']:
 b=Path(r['path']).read_bytes();need(pin(b)==ident(r),'whole local archive '+r['name'])
 need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha1'],'whole Git identity')
 files[r['name']]=b
need(len(files)==128,'whole128 delivery')
gate=json.loads(files['build-v4/COMPLETE_SOURCE_CHECK.json'])
runtime=(BASE/'source82/tools/current_runtime/source/runtime.hepta').read_bytes()
need(pin(runtime)==gate['baseline_runtime'],'complete original runtime')
relations=[];latest={}
for name,v in gate['source_file_inverses'].items():
 old=(BASE/name).read_bytes();need(pin(old)==v['before'],'whole before file '+name)
 if 'before_utf8'in v:
  need(old==v['before_utf8'].encode(),'whole original manifest');new=v['after_utf8'].encode();back=v['before_utf8'].encode()
 else:
  new=old
  for e in v['steps']:
   a,b,at=e['before_utf8'].encode(),e['after_utf8'].encode(),e['offset']
   need(pin(new)==e['whole_before']and new[at:at+len(a)]==a,'whole step preimage')
   new=new[:at]+b+new[at+len(a):];need(pin(new)==e['whole_after'],'whole step result')
   if name.endswith('/runtime.hepta'):
    for fn in gate['changed_functions']:
     if ('fn '+fn+'(').encode()in b:latest[fn]=pin(b)
  back=new
  for e in reversed(v['steps']):
   a,b,at=e['before_utf8'].encode(),e['after_utf8'].encode(),e['offset']
   need(back[at:at+len(b)]==b,'whole reverse step');back=back[:at]+a+back[at+len(b):]
 need(pin(new)==v['after']and back==old,'complete forward and reverse endpoint')
 relations.append(dict(name=name,before=pin(old),after=pin(new),entire_inverse=True))
def decode(name):
 e=json.loads(files[name]);z=base64.b64decode(e['data_base64'],validate=True)
 need(pin(z)==ident(e['compressed']),'whole compressed envelope')
 d=zlib.decompressobj();b=d.decompress(z,e['decoded']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,'one complete stream')
 need(pin(b)==ident(e['decoded'])and e['native_executed']is False,'whole decoded envelope and execution scope')
 return b
bodies=json.loads(decode('envelopes/EXECUTED_ORIGINAL_BODIES.json'))
need(bodies['runtime']==pin(runtime)and len(bodies['functions'])==540,'whole original540 bodies')
for name,v in bodies['functions'].items():
 b=v['whole_utf8'].encode();need(pin(b)==ident(v)and runtime.count(b)==1,'complete original function '+name)
traces=[]
for name in sorted(files):
 if not name.startswith('envelopes/')or not name.endswith('.trace.json'):continue
 label=name.removeprefix('envelopes/').removesuffix('.trace.json');meta=json.loads(files['trace-metadata/'+label+'.json'])
 b=decode(name);need(pin(b)==meta['complete_record'],'whole trace metadata identity');t=json.loads(b)
 owner=decode('envelopes/'+label+'.owner.json');need(pin(owner)==meta['owner_after']==t['owner_after'],'whole Owner after')
 need(t['runtime']==pin(runtime)and t['external_cuts']==meta['external_cuts']==[],'whole original runtime and no external cuts')
 need(set(t['calls'])<=set(bodies['functions']),'every called body present')
 for key in('steps','request_hex','response_hex','response_status','error_word','exception','overrides'):
  if key in meta:need(t[key]==meta[key],'complete semantic metadata '+key)
 if label=='second-backward-v4':
  need(latest==t['overrides'],'all seven complete final overrides')
  need(t['exception']is None and t['error_word']==t['response_status']==0,'actual second backward result')
 traces.append(dict(label=label,trace=pin(b),owner=pin(owner),calls=len(t['calls']),steps=t['steps'],error_word=t['error_word'],response_status=t.get('response_status'),external_cuts=[]))
need(len(traces)==16 and len(relations)==6,'complete populations')
for r in ledger['files']:need(Path(r['path']).read_bytes()==files[r['name']],'all128 final entire reads')
report=dict(status='PASS_ROOT_COMPLETE128_SOURCE_AND16_TRACE_ARCHIVE_REVIEW',files=128,bytes=sum(map(len,files.values())),source_file_inverses=relations,traces=traces,original_functions=540,native_executed=False,original112_executed=False,full_SOURCE_admission=None,third_backward_full_trace_available=False,missing_independent_records_not_recreated=ledger['missing_local_payloads_not_recreated'])
b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with(ROOT/'ROOT_REVIEW.json').open('xb')as f:f.write(b)
print(json.dumps(dict(status=report['status'],files=128,inverses=6,traces=16,bodies=540,report=pin(b)),sort_keys=True))
