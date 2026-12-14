#!/usr/bin/env python3
"""Two new whole-HIA F32/F64 Version0→1 cases with complete input/Owner equality.

The frozen1555 probe is retained as a complete source inverse. No old candidate
is executed. Every mutation, VJP and release uses the real HIA wire commands.
"""
from pathlib import Path
import copy,hashlib,json,math,struct,sys,time
import model_harness as h
from hia_owner_model import Program,need,pin
from recipes import rows,mapping,c_strides

HERE=Path(__file__).resolve().parent

def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(out,name,b):
 if not isinstance(b,bytes):b=js(b)
 p=out/name
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole saved '+name)
 return dict(path=name,**pin(b))
def diff(a,b):
 need(len(a)==len(b),'equal complete Owner sizes');offsets=[i for i,(x,y)in enumerate(zip(a,b))if x!=y]
 return dict(bytes_changed=len(offsets),byte_offsets=offsets,changes=[dict(offset=i,before=a[i],after=b[i])for i in offsets])
def deny(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','socket.connect'):raise RuntimeError('local model only: '+event)
 if event=='import'and args and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('no Torch')
def run(label,aggregate,owners,row,out):
 started=time.monotonic();p=Program([('whole'+label,aggregate),('originalOwners',owners)],max_steps=200_000_000)
 owner,nodes,handles,creation=h.fixture(p,row)
 with h.mutable(p,owner)as s:
  initial={k:h.witness(p,s,n)for k,n in nodes.items()}
  need(p.call('tversion',s,nodes['base'])==p.call('tversion',s,nodes['view'])==0,'initial liveVersion0')
  need(h.word(p,s,nodes['view'],656)==0,'initial cached viewVersion0')
  cache_address=p.call('dptr',s,nodes['view'])+656
  cache_offset=p.call('object_address',s,cache_address)
 original_owner=bytes(owner.data);owner_rows=[put(out,label+'-owner-original.bin',original_owner)]
 width={0:4,4:8}[row['base']['dtype']];fill_word={0:0x40000000,4:0x4000000000000000}[row['base']['dtype']]
 fill=[163,1,1,handles['base'],fill_word,1,0,0]
 owner,fill_reply=h.step(p,owner,[fill]);need(fill_reply['status']==0,'real wire163 no_grad base fill succeeded')
 with h.mutable(p,owner)as s:
  post_fill_audit=h.audit(p,s);filled={k:h.witness(p,s,n)for k,n in nodes.items()}
  need(p.call('tversion',s,nodes['base'])==p.call('tversion',s,nodes['view'])==1,'shared liveVersion exactly0to1')
  need(h.word(p,s,nodes['view'],656)==0,'real no_grad mutation leaves view cache0')
  need(filled['seed']==initial['seed'],'complete independent seed unchanged by fill')
  visible_start=row['base']['storage_offset_elements']*width;visible_end=visible_start+math.prod(row['base']['shape'])*width
  expected_storage=bytearray.fromhex(initial['base']['storage_bytes']);expected_storage[visible_start:visible_end]=fill_word.to_bytes(width,'little')*math.prod(row['base']['shape'])
  need(filled['base']['storage_bytes']==filled['view']['storage_bytes']==expected_storage.hex(),'real fill changes only intended complete physical base range')
 before=bytes(owner.data);owner_rows.append(put(out,label+'-owner-before-vjp.bin',before))
 direct=None
 if label.startswith('1556'):
  with h.mutable(p,owner)as s:
   direct={role:p.call('rankn_typed_view_vjp_lookup',s,handles[role])for role in ('view','base')}
   need(direct=={role:nodes[role]for role in ('view','base')},'readonly helper exact returned nodes')
  need(bytes(owner.data)==before,'both readonly lookups leave the entire original Owner byte-for-byte unchanged')
  direct=dict(returned_nodes=direct,whole_owner_before=pin(before),whole_owner_after=pin(bytes(owner.data)),all_bytes_equal=True)
 request=[166,1,1,handles['view'],handles['base'],handles['seed'],0,0]
 owner,result=h.step(p,owner,[request]);need(result['status']==0,'real wire166 success')
 after=bytes(owner.data);owner_rows.append(put(out,label+'-owner-after-vjp.bin',after))
 with h.mutable(p,owner)as s:
  witnesses={k:h.witness(p,s,n)for k,n in nodes.items()}
  expected=copy.deepcopy(filled)
  need(witnesses==expected,'complete input witnesses match exact cache-only predecessor change or unchanged successor')
  need(p.call('tversion',s,nodes['base'])==p.call('tversion',s,nodes['view'])==1,'VJP does not bump inputVersion')
  rh=h.handle(result);rn=p.call('rankn_lookup',s,rh);need(rn>0,'result live')
  output=h.snapshot(p,s,rn);w=h.witness(p,s,rn);wanted=mapping(row)['numerical_expected']
  need(output['logical_hex']==output['physical_hex']==wanted,'exact seed rawword scatter; full visible base zero initialization')
  need(output['shape']==row['base']['shape']and output['strides']==c_strides(row['base']['shape'])and output['storage_offset']==0,'full C output geometry')
  need(output['numel']==math.prod(row['base']['shape'])and output['storage_bytes']==width*output['numel'],'complete independent capacity')
  need(output['requires_grad']==0 and output['is_leaf']and not output['is_view']and output['base_is_none']and output['grad_fn']is None and output['version']==0,'all output metadata convention')
  need(w['descriptor'][27]not in {x['descriptor'][27]for x in filled.values()}and w['descriptor'][28]not in {x['descriptor'][28]for x in filled.values()},'new independent Storage/Version')
  audit=h.audit(p,s);nodes['result']=rn;handles['result']=rh
  ids={k:(n,handles[k],h.word(p,s,n,216),h.word(p,s,n,224))for k,n in nodes.items()}
 need(bytes(owner.data)==after,'all post-execution witnesses and output observations read-only')
 releases=[]
 for role in ('result','view','base','seed'):
  opcode=165 if role in ('base','view')else 147;action=4 if opcode==165 else 5
  owner,reply=h.step(p,owner,[[opcode,1,action,handles[role],0,0,0,0]])
  need(reply['status']==0,'unchanged public release '+role)
  with h.mutable(p,owner)as s:reply['audit']=h.audit(p,s)
  releases.append(dict(role=role,**reply))
 with h.mutable(p,owner)as s:h.retired(p,s,ids)
 final=bytes(owner.data);owner_rows.append(put(out,label+'-owner-after-release.bin',final));p.call('close',owner);p.audit_model_ownership([])
 record=dict(schema='heptatorch.vjp166.version-change-whole-owner-model.v1',candidate=pin(aggregate),original_Owner_source=pin(owners),spec=row,creation=creation,initial_witnesses=initial,real_no_grad_fill=dict(command=fill,execution=fill_reply,input_witnesses_after=filled,audit=post_fill_audit),input_witnesses_before_vjp=filled,input_witnesses_after_vjp=witnesses,readonly_lookup=direct,execution=result,output17=output,output_witness=w,post_audit=audit,all_inputs_unchanged_by_vjp=(filled==witnesses),cached_version_owner_byte_offset=cache_offset,complete_owner_originals=owner_rows,releases=releases,all_Tensor_Storage_Version_retired=True,model_summary=p.summary(),seconds=time.monotonic()-started,no_HIA_helper_substitution=True,Torch_or_native_or_H_executed=False)
 rowpin=put(out,label+'-record.json',record)
 print(json.dumps(dict(candidate=label,status='PASS_LOCAL_WIDE_READONLY_VERSION_INCREMENT',seconds=record['seconds'],record=rowpin),sort_keys=True),flush=True)
 return record,dict(original=original_owner,before=before,after=after,final=final)
def main():
 need(len(sys.argv)==2,'fresh local result directory');out=Path(sys.argv[1]);out.mkdir(mode=0o700,exist_ok=False);sys.addaudithook(deny)
 source=(HERE/'source-v4/aggregate.hepta').read_bytes();owners=(HERE/'owners.hepta').read_bytes()
 need(pin(source)['sha256']=='447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7','exact1556')
 need(pin(owners)['sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e','unchanged Owners')
 records=[]
 for index,label in ((24,'1556-F32'),(36,'1556-F64')):
  record,whole=run(label,source,owners,rows()[index],out)
  need(record['all_inputs_unchanged_by_vjp']and record['readonly_lookup']['all_bytes_equal'],'whole readonly lookup and all input witnesses')
  records.append(dict(label=label,record=pin((out/(label+'-record.json')).read_bytes()),whole_Owners=record['complete_owner_originals']))
 result=dict(status='PASS_LOCAL_F32_F64_REAL_VERSION_INCREMENT_ONLY',candidate=pin(source),cases=records,real_wire163=True,real_wire166=True,all_input_witnesses_unchanged=True,whole_Owner_direct_lookup_unchanged=True,all_output17_and_release_checks=True,HIA_helper_substitution=False,Torch_native_H_executed=False,full_derivative_qualification=False)
 report=put(out,'report.json',result);print(json.dumps(dict(report=report,status=result['status']),sort_keys=True),flush=True)
if __name__=='__main__':main()
