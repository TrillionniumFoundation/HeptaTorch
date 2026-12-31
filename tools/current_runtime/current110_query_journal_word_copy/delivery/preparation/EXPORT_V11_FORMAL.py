"""Export exact isolated v11 install targets and complete source-only execution evidence."""
import base64,gzip,hashlib,json,zlib
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-word-copy-formal-v1')
PREPARED=Path('/tmp/heptatorch-owner-word-copy-formal-v1/formal-v11')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 out=ROOT/'delivery';out.mkdir(exist_ok=False);rows=[]
 def put(name,raw,target=None,encoding='utf-8',target_identity=None):
  raw.decode('utf-8');p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(raw)
  assert p.read_bytes()==raw
  row=dict(name=name,path=str(p),**pin(raw),git_blob_sha1=gitsha(raw),encoding=encoding)
  if target:row['target']=target
  if target_identity:row['target_identity']=target_identity
  rows.append(row)
 report=json.loads((PREPARED/'REPORT.json').read_bytes());assert len(report['files'])==19
 for row in report['files']:
  target=row['path'];raw=(PREPARED/'package'/target).read_bytes();assert pin(raw)=={k:row[k]for k in('bytes','sha256')}
  if target.endswith('.gz'):
   d=zlib.decompressobj(31);decoded=d.decompress(raw,16000001)
   assert d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''and len(decoded)<=16000000
   envelope=enc(dict(schema='heptatorch.query-journal.binary-envelope.v1',encoding='base64',target=target,binary=pin(raw),decoded=pin(decoded),data_base64=base64.b64encode(raw).decode()))
   put('COMPLETE_OVERLAY_INVERSES.json.gz.envelope.json',envelope,target,'binary-envelope',pin(raw))
  else:put('package/'+target,raw,target)
 target='tests/current110_query_journal_word_copy/CHECK_FORMAL.py';put('package/'+target,(PREPARED/'package'/target).read_bytes(),target)
 for name in ['PREPARE_V11_CONTROLS.py','PREPARE_FORMAL_QUERY_JOURNAL_WORD_COPY.py','FINALIZE_FORMAL_QUERY_JOURNAL_WORD_COPY.py','CHECK_FORMAL_WORD_COPY.template.py','V10_TO_V11_PREPARATION_INVERSES.json','COMPLETE_PREPARATION_INVERSES.json','PREPARATION_INPUTS.json','EXACT_ORIGINAL23_RESTORATION.json','RUN_LOCAL_BRIDGE_CHECKS.py','BRIDGE_LOCAL_WRAPPER_INVERSE.json','RUN_PREPARATION_COMMAND.py','CHECK_V11_RELATION_REFUSALS.py','CHECK_COMPLETE_TRANSPLANT.py','EXPORT_V11_FORMAL.py']:
  put('preparation/'+name,(ROOT/name).read_bytes())
 for name in ['DELIVERY_V10.json','DELIVERY_V11_SOURCE.json','PRIOR_COMPLETE_SOURCE_RELATION.json']:
  put('original-preparation/'+name,(ROOT/'original-preparation'/name).read_bytes())
 put('actual/PREPARATION_REPORT.json',(PREPARED/'REPORT.json').read_bytes())
 for name in ['ACTUAL_SOURCE_PREFLIGHT.json','V11_RELATION_REFUSALS.json','COMPLETE_TRANSPLANT_REPLAY.json']:
  put('actual/'+name,(ROOT/name).read_bytes())
 for stage in ['prepare','finalize','source']:
  for name in ['PROCESS.json','stdout.log','stderr.log']:put('actual/'+stage+'/'+name,(ROOT/('actual-'+stage+'-process')/name).read_bytes())
 for name in ['PROCESS.json','stdout.log','stderr.log']:put('actual/original-bridge/'+name,(ROOT/'actual-original-bridge-checks'/name).read_bytes())
 for p in sorted((ROOT/'published-v11').rglob('*')):
  if p.is_file():put('published-v11/'+str(p.relative_to(ROOT/'published-v11')),p.read_bytes())
 assert len([r for r in rows if 'target'in r])==20
 source=json.loads((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes());bridge=json.loads((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes());refusals=json.loads((ROOT/'V11_RELATION_REFUSALS.json').read_bytes())
 assert source['status']=='PASS_SOURCE_AND_BINDINGS_ONLY'and bridge['status']=='PASS_ORIGINAL12_AND91_PURE_CHECKS_ONLY'
 summary=dict(schema='heptatorch.word-copy-v11.formal-local-delivery.v1',files=rows,install_targets=20,source_only_actual=source['status'],source_preflight=pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),original_bridge_actual=pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),original_bridge_tests=12,original_bridge_checks=91,new_source_relation_refusals=len(refusals['negative_controls']),original_inverse_refusals=len(source['negative_controls']),full110_transplant_operations=61,formal65_qualification=None,formal64_qualification=None,formal_original3043_qualification=None,canonical_PROFILE_modified=False,local_full_package=str(PREPARED/'package'))
 with (out/'LOCAL_DELIVERY.json').open('xb')as f:f.write(enc(summary))
 print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes']for r in rows),install_targets=20,local_ledger=pin(enc(summary))),sort_keys=True))
if __name__=='__main__':main()
