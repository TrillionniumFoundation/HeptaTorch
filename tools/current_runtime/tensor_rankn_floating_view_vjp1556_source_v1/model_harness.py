#!/usr/bin/env python3
"""Finite local whole-HIA model for wire166. Not native or a Torch oracle."""
from pathlib import Path
from contextlib import contextmanager
import hashlib,json,math,struct,sys,time
from hia_owner_model import Program,need,pin
from recipes import rows,mapping,c_strides
HERE=Path(__file__).resolve().parent
P='rankn_typed_view_vjp_'
@contextmanager
def mutable(p,owner):
 s=p.borrow(owner,True)
 try:yield s
 finally:p.end(s)
def word(p,s,node,off):return p.call('getw',s,p.call('dptr',s,node)+off)
def geometry(dtype,g,storage):
 values=[dtype,len(g['shape']),g['storage_offset_elements'],storage,*g['shape'],*g['strides']]
 return struct.pack('<'+str(len(values))+'Q',*values)
def frame(commands,tail=b''):
 n=32+64*len(commands)+len(tail)
 return struct.pack('<4Q',3688527548797375560,len(commands),n,0)+b''.join(struct.pack('<8Q',*x)for x in commands)+tail
def step(p,owner,commands,tail=b''):
 req=frame(commands,tail);out=bytearray(16384)
 result,n=p.call('step',req,out,owner,b'');reply=bytes(out[:n])
 status=struct.unpack_from('<Q',reply,24)[0]
 p.audit_model_ownership([result.serial])
 return result,dict(request_hex=req.hex(),response_hex=reply.hex(),status=status,owner_before=owner.serial,owner_after=result.serial,old_owner_alive=owner.alive)
def handle(reply):
 raw=bytes.fromhex(reply['response_hex']);need(len(raw)>=64,'complete success response')
 return struct.unpack_from('<Q',raw,48)[0]
def create(p,s,g):
 geo=geometry(g['dtype'],g,g['storage_elements']);data=bytes.fromhex(g['physical_hex'])
 n=p.call('rankn_create_from_wire',geo+data,s,0,len(geo),len(geo),len(data),0)
 need(n>0 and p.call('getw',s,0)==0,'complete original rank-N construction')
 return n,word(p,s,n,192)
def audit(p,s):
 result={n:p.call(n,s)for n in ('dtype_audit','graph_audit','gradient_audit','so_audit')}
 need(result==dict.fromkeys(result,0)and p.call('getw',s,0)==0,'all original audits '+str(result))
 return result
def raw_at(p,s,at,length):
 pos=p.call('object_address',s,at);data=bytes(p.memory(s)[pos:pos+length]);need(len(data)==length,'whole physical span');return data
def witness(p,s,node):
 desc=[word(p,s,node,i*8)for i in range(84)]
 public=p.call('so_slot_lookup',s,1,desc[24]);storage=p.call('so_storage_live',s,desc[27]);version=p.call('so_version_live',s,desc[28])
 need(public and storage and version,'all original live identities')
 slot=lambda at:[p.call('so_uget',s,at+8*i)for i in range(8)]
 sr=slot(storage);geometry=None
 if desc[0]>4:
  ptr=p.call('private_hold',s,desc[13],desc[14]);need(ptr>0,'complete geometry hold')
  geometry=raw_at(p,s,ptr,desc[14]).hex()
 return dict(node=node,descriptor=desc,public=slot(public),storage=sr,storage_bytes=raw_at(p,s,(1<<63)+sr[2],sr[3]).hex(),version=slot(version),geometry_hex=geometry)
def snapshot(p,s,node):
 q=bytearray(4096);n=p.call('rankn_write_query',s,q,node,0);v=list(struct.unpack('<'+str(n//8)+'Q',q[:n]));rank=v[2];shape=v[14:14+rank];strides=v[14+rank:14+2*rank];width=p.call('dtype_width',v[1]);logical=bytearray(v[3]*width);written=p.call('rankn_read_values',s,logical,node,0);need(written==len(logical),'full logical output')
 data=word(p,s,node,16);offset=word(p,s,node,232);physical=raw_at(p,s,data-offset,v[5]*width);op=word(p,s,node,40)
 expected=c_strides(shape);contiguous=all(n==1 or a==b for n,a,b in zip(shape,strides,expected))
 result=dict(shape=shape,strides=strides,numel=v[3],storage_offset=v[4],storage_bytes=len(physical),version=v[8],requires_grad=v[9],is_leaf=op==0,grad_fn='AsStridedBackward0'if op==44 else None,physical_hex=physical.hex(),logical_hex=logical.hex(),contiguous=contiguous,channels_last=False,dtype={0:'torch.float32',4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}[v[1]],element_width=width,is_view=bool(v[11]),base_is_none=not bool(v[11]))
 need(len(result)==17,'all17 output fields');return result
def fixture(p,row):
 owner=p.owned(bytearray(p.call('object_size',64,1<<20)))
 with mutable(p,owner)as s:
  need(p.call('init_state',s,64,1<<20)==1,'original initialization');base,bh=create(p,s,row['base']);seed=sh=None
  if not row['seed_alias']:seed,sh=create(p,s,row['seed'])
  need(p.call('rankn_leaf_enable',s,bh)==bh,'original164 strict leaf enabled')
 g=geometry(row['base']['dtype'],row['view'],row['base']['storage_elements'])
 owner,created=step(p,owner,[[165,1,1,bh,96,len(g),0,0]],g);need(created['status']==0,'original165 view creation');vh=handle(created)
 with mutable(p,owner)as s:view=p.call('rankn_adview_lookup',s,vh);need(view>0,'view')
 alias=None
 if row['seed_alias']:
  g=geometry(row['base']['dtype'],row['seed'],row['base']['storage_elements'])
  owner,alias=step(p,owner,[[165,1,5,bh,96,len(g),0,0]],g);need(alias['status']==0,'original165 detached seed alias')
  sh=handle(alias)
  with mutable(p,owner)as s:seed=p.call('rankn_lookup',s,sh);need(seed>0,'seed alias')
 with mutable(p,owner)as s:
  a=audit(p,s);initial={name:witness(p,s,n)for name,n in [('base',base),('view',view),('seed',seed)]}
 return owner,dict(base=base,view=view,seed=seed),dict(base=bh,view=vh,seed=sh),dict(view_create=created,seed_alias_create=alias,initial_witnesses=initial,initial_audit=a)
def retired(p,s,ids):
 for desc in ids.values():
  need(word(p,s,desc[0],304)==0,'exact descriptor retired')
 for h in {d[1]for d in ids.values()}:need(p.call('so_slot_lookup',s,1,h)==0,'Tensor retired')
 for h in {d[2]for d in ids.values()}:need(p.call('so_storage_live',s,h)==0,'Storage retired')
 for h in {d[3]for d in ids.values()}:need(p.call('so_version_live',s,h)==0,'Version retired')
 return True
def run_case(row,aggregate,owners):
 p=Program([('whole1556',aggregate),('originalOwners',owners)],max_steps=200_000_000)
 owner,nodes,handles,creation=fixture(p,row)
 before=bytes(owner.data)
 with mutable(p,owner)as s:wi={k:witness(p,s,n)for k,n in nodes.items()}
 commands=[[166,1,1,handles['view'],handles['base'],handles['seed'],0,0]]
 old=owner;owner,result=step(p,owner,commands)
 expected=0 if row['implementation_domain']=='supported'else 2
 need(result['status']==expected,'expected implementation-domain status '+str(row['index']))
 evidence=dict(index=row['index'],spec=row,creation=creation,execution=result,mapping=mapping(row),implementation_status=expected,reference_not_executed=True)
 with mutable(p,owner)as s:
  a=audit(p,s);after={k:witness(p,s,n)for k,n in nodes.items()};need(after==wi,'all input Tensor/Storage/Version/geometry witnesses unchanged')
  evidence['input_witnesses_before']=wi;evidence['input_witnesses_after']=after;evidence['post_audit']=a
  if expected==0:
   rh=handle(result);rn=p.call('rankn_lookup',s,rh);need(rn>0,'new noAD result admitted')
   output=snapshot(p,s,rn);wanted=mapping(row)['numerical_expected']
   need(output['logical_hex']==output['physical_hex']==wanted,'full base gradient selected seed words and all unselected zeros')
   need(output['shape']==row['base']['shape']and output['strides']==c_strides(output['shape'])and output['storage_offset']==0,'fresh C geometry')
   need(output['numel']==math.prod(row['base']['shape'])and output['storage_bytes']==p.call('dtype_width',row['base']['dtype'])*output['numel'],'full independent capacity')
   need(output['requires_grad']==0 and output['is_leaf']and not output['is_view']and output['base_is_none']and output['grad_fn']is None and output['version']==0,'local construction metadata; fixed Torch observation pending')
   new=witness(p,s,rn)
   need(new['descriptor'][27]not in {x['descriptor'][27]for x in wi.values()}and new['descriptor'][28]not in {x['descriptor'][28]for x in wi.values()},'fresh Storage and Version')
   nodes['result']=rn;handles['result']=rh;evidence['output17']=output;evidence['output_witness']=new
  else:
   need(owner is old and bytes(owner.data)==before,'complete real Owner error rollback')
   evidence['whole_owner_rollback']=True;evidence['owner_before_sha256']=hashlib.sha256(before).hexdigest();evidence['owner_after_sha256']=hashlib.sha256(owner.data).hexdigest()
  ids={k:(n,handles[k],word(p,s,n,216),word(p,s,n,224))for k,n in nodes.items()}
 order=['view','base']if row['release_order']=='view_then_base'else['base','view']
 order=(['result']if row['index']%2==0 and 'result'in nodes else[])+order+['seed']+(['result']if row['index']%2==1 and 'result'in nodes else[])
 releases=[]
 for role in order:
  opcode=165 if role in ('base','view')else 147;action=4 if opcode==165 else 5
  owner,reply=step(p,owner,[[opcode,1,action,handles[role],0,0,0,0]])
  need(reply['status']==0,'original release '+role)
  with mutable(p,owner)as s:reply['audit']=audit(p,s)
  releases.append(dict(role=role,**reply))
 with mutable(p,owner)as s:retired(p,s,ids)
 p.call('close',owner);p.audit_model_ownership([])
 evidence['releases']=releases;evidence['all_Tensor_Storage_Version_retired']=True;evidence['model_summary']=p.summary()
 return evidence
def late_refusal(row,aggregate,owners):
 p=Program([('whole1556',aggregate),('originalOwners',owners)],max_steps=200_000_000);owner,nodes,handles,creation=fixture(p,row);before=bytes(owner.data);seen=[]
 def hook(vm,parent,callee,args,result):
  if parent==P+'tensor'and callee==P+'fill':
   need(result==1,'whole real scatter finished');seen.append(dict(node=args[-1],snapshot=snapshot(vm,args[0],args[-1])))
  return result
 p.after_call=hook
 commands=[[166,1,1,handles['view'],handles['base'],handles['seed'],0,0],[166,2,1,handles['view'],handles['base'],handles['seed'],0,0]]
 returned,result=step(p,owner,commands);p.after_call=None
 need(len(seen)==1 and result['status']==7 and returned is owner and bytes(owner.data)==before,'late genuine malformed command rolls back all real output/geometry allocations')
 with mutable(p,owner)as s:a=audit(p,s)
 p.call('close',owner);p.audit_model_ownership([])
 return dict(execution=result,whole_successful_scatter_before_failure=seen,original_owner_identity_and_all_bytes_unchanged=True,owner_sha256=hashlib.sha256(before).hexdigest(),post_audit=a,model_summary=p.summary(),no_HIA_helper_substitution=True)
def main():
 aggregate=(HERE/'source-v2/aggregate.hepta').read_bytes();owners=(HERE/'owners.hepta').read_bytes();need(pin(aggregate)['sha256']=='996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d','whole exact candidate');need(pin(owners)['sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e','whole original Owner')
 out=Path(sys.argv[1]);out.mkdir(exist_ok=False);selected=rows()
 if len(sys.argv)>2:selected=[selected[int(sys.argv[2])]]
 done=[]
 for row in selected:
  started=time.monotonic();e=run_case(row,aggregate,owners);b=(json.dumps(e,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();path=out/('case-%02d.json'%row['index']);path.write_bytes(b);done.append(dict(index=row['index'],**pin(b)));print(json.dumps({'index':row['index'],'status':'PASS_LOCAL_WHOLE_HIA_MODEL_ONLY','seconds':time.monotonic()-started,**pin(b)}),flush=True)
 late=late_refusal(rows()[0],aggregate,owners);b=(json.dumps(late,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(out/'late-refusal.json').write_bytes(b)
 result=dict(status='PASS_LOCAL_FINITE_HIA_MODEL_ONLY',cases=done,late_refusal=pin(b),candidate=pin(aggregate),original_Owner=pin(owners),new_Torch_reference_executed=False,native_compiler_executed=False,H_executed=False,complete_autograd_qualification=False)
 b=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(out/'report.json').write_bytes(b);print(json.dumps({'report':str(out/'report.json'),**pin(b)}),flush=True)
if __name__=='__main__':main()
