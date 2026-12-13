"""Source-only controls using two complete Owners from the old failed entry.

No synthetic positive Owner is accepted. Counterexamples alter actual captured
bytes only, and run the complete original reader plus the new physical checker.
"""
import base64,gzip,json,struct

def need(value,message):
 if not value:raise ValueError('dense detach observer control: '+message)

def run(root,c,inputs,support,checks):
 path=root/'origin/owner736.py';raw=support.pinned(inputs,path,c['local_inputs']['origin/owner736.py'])
 edits=[
  (b'    need(type(functions) is int and functions == 736, "sum02-actual-function-count-required")\n',
   b'    need(type(functions) is int and functions == 1445, "sum02-actual-function-count-required")\n'),
  (b'    need(source_sha256 == F64_SOURCE_SHA256 and functions == 736,\n         "f64-source-candidate-profile-required")\n',
   b'    need(source_sha256 == F64_SOURCE_SHA256 and functions == 1445,\n         "f64-source-candidate-profile-required")\n')]
 adapted=raw
 for before,after in edits:
  need(adapted.count(before)==1 and after not in adapted,'exact complete original current-profile edit')
  adapted=adapted.replace(before,after,1)
 inverse=adapted
 for before,after in reversed(edits):
  need(inverse.count(after)==1,'one complete original Owner inverse');inverse=inverse.replace(after,before,1)
 need(inverse==raw,'entire Owner reader inverse')
 owner=support.module(adapted,path,'dense_detach_original_owner_source_controls')
 owner.F64_SOURCE_SHA256=c['source_sha256'];owner.bind_profile(c['source_sha256'],c['native_sha256'],1445)
 fixture=json.loads(support.pinned(inputs,root/'evidence/old-half-detach-two-owner-fixture.json',
                                 c['local_inputs']['evidence/old-half-detach-two-owner-fixture.json']))
 states={};raws={}
 for name in('before','after'):
  row=fixture[name];meta=fixture['manifest_entries'][name]
  packed=base64.b64decode(row['data_base64'],validate=True)
  need(len(packed)==row['size']==meta['compressed_bytes']and row['eof']is True
       and row['offset']==0 and row['next_offset']==len(packed)
       and support.sha(packed)==row['chunk_sha256']==meta['compressed_sha256'],'whole actual gzip member')
  data=gzip.decompress(packed)
  need(len(data)==meta['bytes']and support.sha(data)==meta['sha256']==fixture['boundary'][name]['sha256'],
       'whole actual original Owner bytes')
  raws[name]=data;states[name]=owner.decode_owner(data,fixture['boundary'][name]['pointer'])
  owner.verify_snapshot(states[name])
 source=fixture['boundary']['commands'][0][1]
 new_nodes=set(states['after']['nodes'])-set(states['before']['nodes'])
 need(len(new_nodes)==1,'one actual detached descriptor')
 new_index=int(new_nodes.pop());result=states['after']['nodes'][str(new_index)][24]
 positive=checks.detached(owner,states['before'],raws['before'],states['after'],raws['after'],source,result,5)
 state=states['after'];node=checks.dense(owner,state,result,5);page=checks.pages(state)[new_index//256]
 data_base=checks.BASE+144+552*state['header']['slots']
 node_at=data_base+page['storage_row'][2]+(new_index&255)*672
 tslot,_=checks.cap_parts(result,1);sslot,_=checks.cap_parts(node['storage'],2);vslot,_=checks.cap_parts(node['version'],3)
 def table(kind,slot,word):return checks.BASE+128+((kind-1)*state['header']['slots']+slot)*64+8*word
 changes=[('output-rank',node_at,2),('output-numel',node_at+8,1),
  ('output-shape',node_at+96,1),('output-stride',node_at+128,2),('output-dtype',node_at+576,6),
  ('output-requires-grad',node_at+24,1),('output-view',node_at+408,1),
  ('output-public-base',node_at+664,source),('output-Storage',node_at+216,0),('output-Version',node_at+224,0),
  ('Storage-retain',table(2,sslot,5),node['storage_row'][5]-1),
  ('Version-retain',table(3,vslot,3),node['version_row'][3]-1),
  ('Tensor-row-storage',table(1,tslot,2),0),('Tensor-row-extent',table(1,tslot,5),2),
  ('input-data-word',data_base+node['storage_row'][2],1),
  ('output-incarnation',node_at+320,node['node'][40]+1)]
 negatives=[]
 for label,offset,value in changes:
  changed=bytearray(raws['after']);fmt='<I'if label=='input-data-word'else'<Q'
  old=struct.unpack_from(fmt,changed,offset)[0]
  need(old!=value,'real physical mutation '+label);struct.pack_into(fmt,changed,offset,value)
  try:
   modified=owner.decode_owner(bytes(changed),fixture['boundary']['after']['pointer'])
   checks.detached(owner,states['before'],raws['before'],modified,bytes(changed),source,result,5)
  except (ValueError,AssertionError)as error:
   negatives.append(dict(label=label,offset=offset,before_word=old,after_word=value,
    complete_mutant_Owner_sha256=support.sha(changed),refusal_type=type(error).__name__,message=str(error)))
  else:raise ValueError('physical observer mutation survived: '+label)
 need(len(negatives)==len({row['label']for row in negatives})==16,'all sixteen independent complete-Owner refusals')
 return dict(status='PASS_SOURCE_RECORDED_OWNER_CHECKS_ONLY',actual_old_boundary=fixture['boundary']['index'],
  original_suite_terminal='FAIL',whole_original_Owner_inverse=True,positive=positive,negative_controls=negatives,
  native_executed=False,Torch_executed=False,new_lifecycle_execution_claimed=False)
