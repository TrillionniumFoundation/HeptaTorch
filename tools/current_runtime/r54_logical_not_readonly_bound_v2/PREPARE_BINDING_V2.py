"""Bind the frozen readonly template to complete actual logical-not machine evidence."""
import base64, hashlib, json, runpy, zlib
from pathlib import Path
ROOT=Path('/tmp/heptatorch-root-logical-not-readonly-v2')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing exact local preparation input')
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole local output')
bundle=(ROOT/'INPUT_BUNDLE.json').read_bytes()
need(pin(bundle)=={'bytes': 2734364, 'sha256': 'c146df1eb43dfc513f6e1c6612762512f476de5d77444859b5a933084cca0d45'},'complete frozen input bundle')
for name,row in json.loads(bundle)['files'].items():
 b=row['whole_utf8'].encode();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole frozen file');put(name,b)
report=json.loads((ROOT/'actual-machine/REPORT.json').read_bytes());handoff=json.loads((ROOT/'actual-machine/HANDOFF.json').read_bytes())
need(report['complete_machine_proof']==handoff['complete_machine_proof'],'actual complete proof binding')
proofrow=report['complete_machine_proof'];packed=b'';pages=[];version=None
for i in range(7):
 raw=(ROOT/('actual-machine/proof-pages/'+str(i)+'.json')).read_bytes();r=json.loads(raw)
 chunk=base64.b64decode(r['data_base64'],validate=True)
 if version is None:version=r['version']
 need(r['version']==version and r['path']==proofrow['compressed']['path'] and r['size']==proofrow['compressed']['bytes'],'one original version and file')
 need(r['offset']==len(packed)and r['next_offset']==len(packed)+len(chunk)and hashlib.sha256(chunk).hexdigest()==r['chunk_sha256'],'whole exact original page')
 need(r['eof']is(r['next_offset']==r['size']),'actual complete EOF')
 packed+=chunk;pages.append(raw.decode())
need(pin(packed)=={k:proofrow['compressed'][k]for k in('bytes','sha256')},'complete compressed original proof')
d=zlib.decompressobj();decoded=d.decompress(packed,proofrow['decoded']['bytes']+1)
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==proofrow['decoded'],'strict whole decoded proof')
envelope=dict(schema='r54.logical-not.complete-actual-machine-proof-envelope.v1',compressed=proofrow['compressed'],decoded=proofrow['decoded'],native=report['native'],source_index=report['source_index'],data_base64=base64.b64encode(packed).decode(),all_original_pages=pages)
put('actual-machine/COMPLETE64_MACHINE_STACK_PROOF.envelope.json',enc(envelope))
actual={}
for name in('REPORT.json','HANDOFF.json','COMPLETE64_MACHINE_STACK_PROOF.envelope.json','H_START.raw','H_STATUS.raw','H_STREAMS.raw'):
 b=(ROOT/'actual-machine'/name).read_bytes();actual[name]=(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),len(b),hashlib.sha256(b).hexdigest())
original=(ROOT/'original/BIND_ACTUAL_UNIFIED_READONLY.py').read_bytes();value=original;steps=[]
def replace(old,new):
 global value
 a,b=old.encode(),new.encode();need(value.count(a)==1,'unique complete binder edit');at=value.index(a)
 after=value[:at]+b+value[at+len(a):]
 steps.append(dict(offset=at,before=old,after=new,input=pin(value),output=pin(after)));value=after
start=value.index(b'ACTUAL = {\n');end=value.index(b'\nactual = {}\n',start)
replace(value[start:end].decode(),'ACTUAL = '+repr(actual))
replace('M = ROOT.parent / "unified-machine-next-v1"','M = ROOT / "machine"')
replace('N = H + "/r54-unified-page-stack-readonly-machine-controls-v1"','N = H + "/r54-logical-not-readonly-machine-controls-v2"')
replace('A = H + "/r54-unified-page-stack-readonly-machine-actual-v1"','A = H + "/r54-logical-not-readonly-machine-actual-v2"')
replace('MA = H + "/r54-unified-page-stack-machine-readback-actual-v1"','MA = H + "/r54-logical-not-machine-readback-actual-v1"')
replace('JOB = "1a2c7f6322b-49c7-25351"','JOB = "1a2c85d6857-49c7-268a2"')
need(len(report['watched_inputs'])==792,'complete actual watched population')
replace('len(report["watched_inputs"]) == 865','len(report["watched_inputs"]) == 792')
replace('b"WATCHED_INPUT_COUNT = 865\\n"','b"WATCHED_INPUT_COUNT = 792\\n"')
replace('current_watched_population=865','current_watched_population=792')
replace('ROOT.parents[1] / "precision-logical-not-v1/inputs/current110/source82/tools/stack_budget/inspect_stack.py"','Path("/workspace/scratch/d5c0a953b5f8/precision-logical-not-v1/inputs/current110/source82/tools/stack_budget/inspect_stack.py")')
replace('idempotency_key="r54-unified-page-stack-original64-readonly-replay-v1"','idempotency_key="r54-logical-not-original64-readonly-replay-v2"')
replace('U.whole_inverse(factory_original, factory, factory_whole, 26)', 'U.whole_inverse(factory_original, factory, factory_whole, 30)')
replace('factory_whole_edits=26', 'factory_whole_edits=30')
restored=value
for step in reversed(steps):
 a,b,at=step['before'].encode(),step['after'].encode(),step['offset']
 need(restored[at:at+len(b)]==b,'entire binder inverse');restored=restored[:at]+a+restored[at+len(b):]
need(restored==original,'whole original binder restored')
put('BIND_ACTUAL_LOGICAL_NOT_READONLY.py',value)
put('ROOT_BINDER_WHOLE_INVERSE.json',enc(dict(before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps)))
runpy.run_path(str(ROOT/'BIND_ACTUAL_LOGICAL_NOT_READONLY.py'),run_name='__main__')
