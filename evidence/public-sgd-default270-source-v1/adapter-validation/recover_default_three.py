#!/usr/bin/env python3
"""Recover three exact original270 SGD inputs and migrate only the state API."""
import ast,hashlib,json,struct
from pathlib import Path
PARENT_SHA='ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae'
CONSUMER_SHA='ee1c256bda9473996848eb3b0ba09a67742823321d1217e1a534466036132992'
PREFIX='runner-temp/inherited270-saved2090-ci/qualification/base270'
CASES=('071-9c91de3b21b40ac2','072-f5c0a1f596a6d8eb','073-daac9146a8e4ad57')
NAMES=('optim-SGD-0.0-False','optim-SGD-0.20000000298023224-False','optim-SGD-0.0-True')
def need(c,m):
 if not c:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def program_classes(parent,consumer):
 need(pin(parent)['sha256']==PARENT_SHA and pin(consumer)['sha256']==CONSUMER_SHA,'full fixed parent and consumer')
 tree=ast.parse(parent);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('bits','f32','Program')]
 need([n.name for n in nodes]==['bits','f32','Program'],'complete original numerical-free Program definitions')
 space={'struct':struct};exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<original-complete-Program>','exec'),space)
 current=ast.parse(consumer);selected=[n for n in current.body if isinstance(n,ast.FunctionDef)and n.name=='program_type']
 need(len(selected)==1,'one complete current program factory')
 adapted={'need':need};exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),'<complete-public-state-program-factory>','exec'),adapted)
 return space['Program'],adapted['program_type'](space['Program'])
def build(raw,parent,consumer):
 Original,Current=program_classes(parent,consumer)
 magic,count,total,reserved=struct.unpack_from('<8sQQQ',raw)
 need((magic,count,total,reserved)==(b'HTORCH01',45,len(raw),0),'whole original45 records')
 commands=[list(struct.unpack_from('<8Q',raw,32+64*i))for i in range(count)]
 need(set(c[0]for c in commands)=={1,2,4,7,8,10,25},'exact original three SGD subdomain')
 originals=Original();current=Current();mapping={};inputs=[];configs=[];previous=None
 for i,c in enumerate(commands):
  code=c[0]
  if code==1:
   rank,requires=c[1:3];dims=c[3:7];need((rank,dims)==(1,[3,0,0,0])and requires in(0,1),'original three-element Tensor')
   data=raw[c[7]:c[7]+12];need(len(data)==12,'full unchanged input payload')
   old=originals.next_id;originals.command(1,*c[1:7],0);originals.blobs[i]=data;originals.next_id+=1
   at=current.command(1,*c[1:7],0);current.blobs[at]=data;new=current.next_id;current.next_id+=1;new=current.handle(new);mapping[old]=new
   inputs.append({'command':i,'logical':old,'requires_grad':bool(requires),'words':list(struct.unpack('<3I',data)),'hex':data.hex()})
  elif code==2:
   need(c[1]==3 and c[4:]==[0]*4,'original multiply')
   old=originals.binary(c[1],c[2],c[3]);new=current.binary(c[1],mapping[c[2]],mapping[c[3]]);mapping[old]=new
  elif code==4:
   need(c[1]==7 and c[3:]==[0]*5,'original scalar sum')
   old=originals.reduce(c[1],c[2]);new=current.reduce(c[1],mapping[c[2]]);mapping[old]=new
  elif code in (7,8,10):
   need(c[2:]==[0]*6,'original simple public request')
   name={7:'backward',8:'zero',10:'read'}[code];getattr(originals,name)(c[1])
   actual=previous if c[1]==2 and previous is not None else mapping[c[1]]
   getattr(current,name)(actual)
  else:
   need(c[1:4]==[1,2,0] and c[6:]==[0,0],'original explicit momentum record')
   config=raw[c[5]:c[5]+40];words=struct.unpack('<5Q',config);need(all(w<(1<<32)for w in words[:4])and words[4]in(0,1),'original config words')
   values=[struct.unpack('<f',struct.pack('<I',w))[0]for w in words[:4]];lr,momentum,dampening,wd=values
   need(struct.pack('<5Q',*[struct.unpack('<I',struct.pack('<f',v))[0]for v in values],words[4])==config,'no config bits rewritten')
   originals.momentum(1,2,c[4],lr,momentum,dampening,wd,bool(words[4]))
   previous=current.momentum(mapping[1],mapping[2]if previous is None else previous,c[4],lr,momentum,dampening,wd,bool(words[4]))
   configs.append({'command':i,'step':c[4],'config_hex':config.hex(),'binary_words':list(words)})
 need(originals.encode()==raw,'full reconstruction equals every original request byte')
 need(len(current.commands)==45 and len(current.state_steps)==6 and current.last_step==6,'new explicit state-return plan has original six steps')
 need(len(inputs)==8 and len(configs)==6 and [r['step']for r in configs]==list(range(1,7)),'all original parameter/state/gradients/configs')
 need([c[0]for c in current.commands]==[72 if c[0]==25 else c[0]for c in commands],'only public state operation changes')
 return originals,current,{'inputs':inputs,'configs':configs,'new_client_commands':current.commands,'new_output_ledger':current.outputs,'new_state_steps':current.state_steps,'original_whole_request':pin(raw),'old_wire25_executed':False,'products_executed':False}
def main():
 root=Path('/dev/shm/heptatorch_native_original270_2090_compact_v1')
 out=Path('/dev/shm/heptatorch_native_default_sgd_migration_v3');out.mkdir(exist_ok=False)
 selected=root/'selected';manifest=json.loads((root/'manifest.original.json').read_bytes());by={r['path']:r for r in manifest['members']}
 need(pin((root/'manifest.original.json').read_bytes())['sha256']=='48d2e2da89cce7d25d55f0402affe8ff674d18a20721b2633cf5d7848dad6015','original ZIP manifest')
 used={}
 def read(name):
  data=(selected/name).read_bytes();r=by[name];need(r['kind']=='file'and(len(data),pin(data)['sha256'])==(r['size'],r['sha256']),'complete original compact body '+name)
  used[name]=pin(data);return data
 parent=read(PREFIX+'-source-package/frozen/pytorch_oracle.py')
 consumer=Path('/dev/shm/heptatorch_native_public_state_migration_v2/default-v2/public_sgd_default_consumer.py').read_bytes()
 rows=[]
 for index,(case,name)in enumerate(zip(CASES,NAMES),1):
  base=PREFIX+'/native/'+case;transport=json.loads(read(base+'/transport.json'));request=read(base+'/00-request.bin')
  need(transport['case']==name and transport['status']=='PASS_ACTUAL_TRANSPORT' and transport['native_exit']==0 and transport['stdout_EOF']and transport['stderr_EOF'],'original complete process receipt')
  need(len(transport['requests'])==1 and transport['original_commands']==45,'whole original case')
  q=transport['requests'][0];need(pin(request)['sha256']==q['request_sha256'],'original framed request pin')
  magic,n=struct.unpack_from('<8sQ',request);need(magic==b'HTOWNR01'and n==len(request)-16,'full outer request')
  raw=bytearray(request[16:]);need(pin(raw)['sha256']==q['native_frame_sha256']and raw[:8]==b'HTORCH03','actual original native body')
  raw[:8]=b'HTORCH01'
  for at,old,new in reversed(q['identity_patches']):
   need(struct.unpack_from('<Q',raw,at)[0]==new,'original identity inverse exact');struct.pack_into('<Q',raw,at,old)
  raw=bytes(raw);need(pin(raw)['sha256']==q['legacy_range_sha256']==transport['whole_original_request_sha256'],'full original logical request inverse')
  before,current,proof=build(raw,parent,consumer)
  with(out/f'case-{index}-original-request.bin').open('xb')as f:f.write(raw)
  rows.append(dict(index=index,case=name,original_request=pin(raw),original_transport=used[base+'/transport.json'],original_actual_request=used[base+'/00-request.bin'],whole_original_inverse=True,proof=proof))
 for name,raw in [('pytorch_oracle.parent.py',parent),('public_sgd_default_consumer.py',consumer)]:
  with(out/name).open('xb')as f:f.write(raw)
 result={'schema':'heptatorch.default-three-public-state.original-input-derivation.v1','status':'PASS_COMPLETE_OLD_REQUEST_INVERSE_AND_NEW_CONSUMER_PLAN_ONLY','original_run':49510541412,'original_job':152423833042,'artifact':16867770250,'cases':rows,'source_parent':pin(parent),'consumer':pin(consumer),'original_inputs':used,'old_default_raw_gradients_retained':True,'native_executed':False,'Torch_executed':False,'old_qualification_transferred':False}
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with(out/'inputs.json').open('xb')as f:f.write(raw)
 print(json.dumps({'status':result['status'],'inputs':pin(raw),'cases':len(rows),'steps':18,'native_executed':False,'Torch_executed':False},sort_keys=True))
if __name__=='__main__':main()
