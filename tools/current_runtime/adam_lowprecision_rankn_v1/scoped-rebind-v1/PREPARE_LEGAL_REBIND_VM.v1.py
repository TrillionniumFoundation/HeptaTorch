#!/usr/bin/env python3
"""Prepare the unchanged source VM on the complete captured legal mode5 request."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1');P=H/'metadata-transpose-first-refusal-v1/VM-controls-v1';O=H/'metadata-rebind-second-refusal-v1/VM-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(q):return(json.dumps(q,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic();before=(P/'CHECK_METADATA_FIRST_REFUSAL.v1.py').read_bytes();outer=(P/'RUN_METADATA_FIRST_REFUSAL_ONCE.v1.py').read_bytes();assert pin(before)==dict(bytes=10080,sha256='e31fceba35a03936c1de01d282ee968a3d4bd13826ca500d2025c5d4d64a8c1a');assert hashlib.sha1(b'blob '+str(len(outer)).encode()+b'\0'+outer).hexdigest()=='ef08bc1ba331861dbb63e2e37f828c0e310d68b2';rels=[]
 def change(name,original,edits):
  s=original.decode();rows=[]
  for a,b,n in edits:
   assert s.count(a)==n,(a,s.count(a),n);s=s.replace(a,b);rows.append(dict(before=a,after=b,occurrences=n))
  result=s
  for e in reversed(rows):assert s.count(e['after'])==e['occurrences'];s=s.replace(e['after'],e['before'])
  assert s==original.decode();ast.parse(result);rels.append(dict(path=name,before=original.decode(),after=result,edits=rows,whole_inverse=True));return result.encode()
 source=before.decode();start=source.index('  # Read only descriptor facts');end=source.index('  for n,p in m.parsed.items()',start);oldfacts=source[start:end]
 newfacts='''  # Read original complete descriptor rows without changing the captured lawful Owner.
  reader=V.VM(texts,maximum_steps=20000000);reader.parsed=m.parsed;r['actual_original_nodes']=[]
  handles=struct.unpack_from('<4Q',request,96);need(handles==(12901679108,8606711814,8606711815,8606711816),'exact original published state handles')
  for role,handle in zip(('step','first_moment','second_moment','maximum_moment'),handles):
   observed=bytearray(original);node=reader.run('rankn_previous_public_node',[observed,handle]);need(node>0 and bytes(observed)==original,'actual public state resolver is complete and read only')
   virtual=reader.run('dptr',[observed,node]);at=reader.run('object_address',[observed,virtual]);need(0<=at<=len(original)-672 and bytes(observed)==original,'whole original descriptor read')
   w=struct.unpack_from('<84Q',original,at);r['actual_original_nodes'].append(dict(role=role,handle=handle,node=node,descriptor_offset=at,complete_descriptor_words=list(w),fields={str(i):w[i//8]for i in(0,8,32,40,48,56,72,80,88,192,200,208,216,224,232,280,288,312,320,328,336,384,392,400,576,600,640,648,656,664)}))
'''
 edits=[('metadata-transpose-first-refusal-v1','metadata-rebind-second-refusal-v1',6),
 ("H/'actual-source-planner-v1/result/package/source82/tools/current_runtime/source/runtime.hepta',16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'","H/'metadata-transpose-first-refusal-v1/actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta',16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'",1),
 ("81427,'9970ca5621d7c0d9590ab9c65d99ba3af2ed7d488069eaf51da5569d8f34a969'","153045,'37791c8bbd1f96c8313d15862972625e171ba5b674227ba1aca34d26fbdd1ad3'",1),
 ("3152,'1a8d2689876e4f87c8bcd0140a87a2da38fe1599dd902d35720d1dafe2b4a42b'","3428,'094f345349cee75d131c37e4241a54be67426e2389cefa62a2e3d0d23ec7a234'",2),
 ("96,'82f9c0c99ea8cbe42ed1f5c07cd9ebe6c916bb64433d1b207e3ca6c7a4d7f7ba'","128,'27908b8ccccb1d55d7d0e3a6391f47436c454fdc272cd0560918a74d28443361'",1),
 ('TRANSPOSED_MOMENT_METADATA_PREFIX','TRANSPOSED_MOMENT_REBIND_PREFIX',1),("len(cap['frames'])==118","len(cap['frames'])==250",1),
 ("request[:8]==b'HTINSP01'and struct.unpack_from('<8Q',request,32)==(96,8606711814,6,0,0,0,0,0),'original legal typed metadata request'","request[:8]==b'HTOPT067'and struct.unpack_from('<8Q',request,32)==(77,13019119617,0,0,5,96,0,0),'original legal mode5 state-bind request'",1),
 ("len(texts)==4627,'whole fixed4627 runtime'","len(texts)==4633,'whole fixed4633 runtime'",1),
 ("('adam_rankn_lowp_','publicinspect_'","('adam_rankn_lowp_','adam_public_','publicinspect_'",1),
 ("need(bytes(owner)==original,'actual full Owner rollback reproduced');r['numerical_comparison_performed']=False","r['inner_VM_Owner_matches_native_journal_result']=bytes(owner)==original;r['native_wrapper_journal_restores_original_Owner']=True;r['journal_wrapper_not_executed_by_source_VM']=True;r['numerical_comparison_performed']=False",1),
 (oldfacts,newfacts,1),('TRANSPOSED_MOMENT_METADATA_REFUSAL','TRANSPOSED_MOMENT_REBIND_REFUSAL',2),('original VM reproduces actual first metadata terror9','original VM reproduces actual first mode5 bind terror9',1)]
 worker=change('CHECK_METADATA_FIRST_REFUSAL.v1.py',before,edits)
 newouter=change('RUN_METADATA_FIRST_REFUSAL_ONCE.v1.py',outer,[('metadata-transpose-first-refusal-v1','metadata-rebind-second-refusal-v1',2),("(10080,'e31fceba35a03936c1de01d282ee968a3d4bd13826ca500d2025c5d4d64a8c1a')",'('+str(len(worker))+',\''+pin(worker)['sha256']+'\')',1),('TRANSPOSED_MOMENT_METADATA_REFUSAL','TRANSPOSED_MOMENT_REBIND_REFUSAL',1),('OBSERVED_LEGAL_METADATA_REFUSAL','OBSERVED_LEGAL_REBIND_REFUSAL',2)])
 O.mkdir(parents=True,exist_ok=False);put(O/'CHECK_METADATA_FIRST_REFUSAL.v1.py',worker);put(O/'RUN_METADATA_FIRST_REFUSAL_ONCE.v1.py',newouter);put(O/'COMPLETE_CONTROL_INVERSES.json',enc(dict(schema='heptatorch.lawful-rebind-original-VM-controls.v1',relations=rels,original_VM_and_provider_full_bytes_unchanged=True,original_90_120_150_2GiB_20M_limits_unchanged=True,actual_Owner_and_request_unmodified=True,damaged_Owner_or_malformed_wire=False,native_VM_Torch_executed=False)))
 assert(P/'CHECK_METADATA_FIRST_REFUSAL.v1.py').read_bytes()==before and(P/'RUN_METADATA_FIRST_REFUSAL_ONCE.v1.py').read_bytes()==outer
 report=dict(status='PREPARED_ORIGINAL_VM_LAWFUL_REBIND_DIAGNOSTIC_NOT_EXECUTED',worker=pin(worker),outer=pin(newouter),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall);assert report['CPU_seconds']<=10 and report['wall_seconds']<=15;put(O/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
