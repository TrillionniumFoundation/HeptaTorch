#!/usr/bin/env python3
"""Read complete local records/Owner bytes; no HIA, Tensor, Torch or process."""
from pathlib import Path
import copy,hashlib,itertools,json,math,struct,sys
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(path):
 b=path.read_bytes();return b,json.loads(b)
def u(b,off):
 need(type(off)is int and 0<=off<=len(b)-8,'complete unsigned word bound');return struct.unpack_from('<Q',b,off)[0]
def words(b,off,n):return[u(b,off+8*i)for i in range(n)]
def addresses(b):
 cap=u(b,139264+16);need(cap>0,'positive original arena capacity');return cap,139264+cap*552+144
def object_at(b,address):
 return addresses(b)[1]+(address&((1<<63)-1))if address>=(1<<63)else address
def slot(b,kind,handle,require_live=True):
 cap,_=addresses(b);idx=handle&0xffffff;need(1<=kind<=8 and 0<idx<=cap and((handle>>24)&255)==kind,'typed arena slot')
 at=139264+128+((kind-1)*cap+idx-1)*64;r=words(b,at,8)
 live=(handle>>32)>0 and r[0]==handle>>32 and r[1]==1
 if require_live:need(live,'exact original live generation')
 return at,r,live
def descriptor_at(b,node):
 address=u(b,4096+8*(node>>8))+(node&255)*672;return object_at(b,address)
def bind(b,w):
 need(set(w)=={'node','descriptor','public','storage','storage_bytes','version','geometry_hex'},'complete witness keys')
 node=w['node'];at=descriptor_at(b,node);d=words(b,at,84);need(d==w['descriptor'],'all84 original descriptor words')
 _,p,_=slot(b,1,d[24]);_,s,_=slot(b,2,d[27]);_,v,_=slot(b,3,d[28])
 need(p==w['public']and s==w['storage']and v==w['version'],'all8+8+8 public/Storage/Version words')
 need(p[2:5]==[d[27],d[28],d[29]]and p[6]==node,'public to descriptor identities')
 data=addresses(b)[1]+s[2];need(s[3]<=s[4]and data+s[3]<=len(b),'whole storage range')
 need(b[data:data+s[3]].hex()==w['storage_bytes'],'all physical storage bytes')
 need(object_at(b,d[2])==data+d[29],'complete data pointer and byte offset')
 if d[0]>4:
  _,hold,_=slot(b,6,d[13]);need(hold[3]==1,'original private geometry hold')
  _,gs,_=slot(b,2,hold[2]);gstart=addresses(b)[1]+gs[2];need(gs[3]==d[14]and gstart+gs[3]<=len(b),'complete geometry length')
  need(b[gstart:gstart+gs[3]].hex()==w['geometry_hex'],'all geometry bytes')
 else:need(w['geometry_hex']is None,'inline geometry')
 return dict(node=node,descriptor_byte_offset=at,all_words=108,physical_bytes=s[3],geometry_bytes=d[14]if d[0]>4 else 0)
def packet(e,expected):
 q=bytes.fromhex(e['request_hex']);r=bytes.fromhex(e['response_hex'])
 need(len(q)>=96 and struct.unpack_from('<4Q',q)==(3688527548797375560,1,len(q),0),'complete original single-command header')
 need(list(struct.unpack_from('<8Q',q,32))==expected,'exact eight command words')
 need(e['status']==u(r,24)==0 and e['old_owner_alive']is False,'complete successful response and linear Owner transition')
def expected_words(row):
 base=row['base'];view=row['view'];seed=row['seed'];n=math.prod(base['shape']);out=bytearray(2*n);raw=bytes.fromhex(seed['physical_hex']);seen=set()
 for c in itertools.product(*(range(n)for n in view['shape'])):
  dest=view['storage_offset_elements']-base['storage_offset_elements']+sum(x*y for x,y in zip(c,view['strides']))
  source=seed['storage_offset_elements']+sum(x*y for x,y in zip(c,seed['strides']))
  need(dest not in seen and 0<=dest<n and 0<=source<seed['storage_elements'],'independent injective address map')
  seen.add(dest);out[2*dest:2*dest+2]=raw[2*source:2*source+2]
 return bytes(out),len(seen)
def main():
 need(len(sys.argv)==4,'actual-record-directory original-case0.json fresh-report')
 root=Path(sys.argv[1]);history_raw,history=whole(Path(sys.argv[2]));out=Path(sys.argv[3]);need(not out.exists(),'fresh verification output')
 report_raw,report=whole(root/'report.json');need(pin(report_raw)['sha256']=='914eb5c7d45cd174d380b56c9bced68f808bfff1f228421f8d38deba1cae7fc0','frozen actual model summary')
 labels=('1554','1555');records={};blobs={};bound=[];manifest=[]
 for label,wanted in zip(labels,['28da7023be539bd570085bc224f8f9284f3f961f2d7f113d483f133c701a18e5','4b70fc3b40fc883a9365a9f8b5d11d1901e45d551f3f3897968f2db3454ccd4f']):
  raw,r=whole(root/(label+'-record.json'));need(pin(raw)['sha256']==wanted,'whole actual record identity');records[label]=r
  need(r['spec']==history['spec']and r['no_HIA_helper_substitution']and not r['Torch_or_native_or_H_executed'],'unchanged case0 provenance')
  for row in r['complete_owner_originals']:
   b=(root/row['path']).read_bytes();need(pin(b)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')},'whole original Owner identity')
   blobs[row['path']]=b;manifest.append(row)
  initial=blobs[label+'-owner-original.bin'];before=blobs[label+'-owner-before-vjp.bin'];after=blobs[label+'-owner-after-vjp.bin'];final=blobs[label+'-owner-after-release.bin']
  for phase,b,witnesses in [('original',initial,r['initial_witnesses']),('before',before,r['input_witnesses_before_vjp']),('after',after,r['input_witnesses_after_vjp']),('result',after,{'result':r['output_witness']})]:
   for role,w in witnesses.items():bound.append(dict(candidate=label,phase=phase,role=role,**bind(b,w)))
  need(r['real_no_grad_fill']['input_witnesses_after']==r['input_witnesses_before_vjp'],'same exact filled witnesses')
  bh=r['initial_witnesses']['base']['descriptor'][24];vh=r['initial_witnesses']['view']['descriptor'][24];sh=r['initial_witnesses']['seed']['descriptor'][24]
  packet(r['real_no_grad_fill']['execution'],[163,1,1,bh,0x4000,1,0,0]);packet(r['execution'],[166,1,1,vh,bh,sh,0,0])
  old=r['initial_witnesses'];pre=r['input_witnesses_before_vjp'];post=r['input_witnesses_after_vjp']
  need(old['base']['version'][2]==old['view']['version'][2]==0 and pre['base']['version'][2]==pre['view']['version'][2]==1,'real sharedVersion0to1')
  need(pre['view']['descriptor'][82]==0,'stale valid view cache0')
  need(pre['seed']==old['seed'],'all independent seed input fields unchanged by no_grad fill')
  n=math.prod(r['spec']['base']['shape']);start=r['spec']['base']['storage_offset_elements']*2;wanted_data=bytearray.fromhex(old['base']['storage_bytes']);wanted_data[start:start+2*n]=struct.pack('<H',0x4000)*n
  need(pre['base']['storage_bytes']==pre['view']['storage_bytes']==wanted_data.hex(),'complete real fill physical range')
  expected=copy.deepcopy(pre)
  if label=='1554':expected['view']['descriptor'][82]=1
  need(post==expected,'all input fields; only the predecessor cache word differs')
  need(post['base']['version'][2]==post['view']['version'][2]==1,'no inputVersion bump by VJP')
  calculated,selected=expected_words(r['spec']);o=r['output17'];need(len(o)==17 and o==history['output17'],'all17 original normal output fields unchanged')
  need(o['logical_hex']==o['physical_hex']==calculated.hex(),'complete independently computed raw16 scatter')
  need(o['shape']==r['spec']['base']['shape']and o['numel']==n and o['storage_bytes']==2*n and o['version']==o['storage_offset']==0,'fresh full-base output')
  new=r['output_witness'];need(new['descriptor'][27]not in {w['descriptor'][27]for w in pre.values()}and new['descriptor'][28]not in {w['descriptor'][28]for w in pre.values()},'independent output Storage/Version')
  need(r['post_audit']==dict.fromkeys(('dtype_audit','graph_audit','gradient_audit','so_audit'),0),'all original post audits')
  handles={'base':bh,'view':vh,'seed':sh,'result':new['descriptor'][24]}
  need([x['role']for x in r['releases']]==['result','view','base','seed'],'original complete release order')
  for e in r['releases']:
   role=e['role'];opcode=165 if role in('base','view')else 147;action=4 if opcode==165 else 5
   packet(e,[opcode,1,action,handles[role],0,0,0,0]);need(e['audit']==r['post_audit'],'all release audits')
  allw=dict(post,result=new)
  for w in allw.values():
   need(u(final,descriptor_at(final,w['node'])+304)==0,'all descriptor live flags retired')
   for kind,index in ((1,24),(2,27),(3,28)):need(not slot(final,kind,w['descriptor'][index],False)[2],'all Tensor/Storage/Version identities retired')
  ev=r['model_summary']['owner_events'];created={x['owner']for x in ev if x['event']=='owner-created'};dropped={x['owner']:x for x in ev if x['event']=='owner-dropped'}
  need(len(ev)==2*len(created)and created==set(dropped),'every real model Owner created and dropped exactly once')
  for owner_id,b in [(r['real_no_grad_fill']['execution']['owner_before'],initial),(r['execution']['owner_before'],before),(r['execution']['owner_after'],after),(r['releases'][-1]['owner_after'],final)]:need(dropped[owner_id]['sha256']==pin(b)['sha256'],'complete Owner bytes bound to original lifetime event')
  if label=='1555':
   d=r['readonly_lookup'];need(d['all_bytes_equal']and d['whole_owner_before']==d['whole_owner_after']==pin(before),'both direct readonly lookups retain complete Owner bytes')
 a=records['1554'];b=records['1555'];need(a['execution']==b['execution']and a['output_witness']==b['output_witness']and a['releases']==b['releases'],'complete output, command/reply and release equality')
 for suffix in ('owner-original.bin','owner-before-vjp.bin'):need(blobs['1554-'+suffix]==blobs['1555-'+suffix],'identical original full state')
 ab=blobs['1554-owner-after-vjp.bin'];bb=blobs['1555-owner-after-vjp.bin'];delta=[i for i,(x,y)in enumerate(zip(ab,bb))if x!=y];at=descriptor_at(bb,b['input_witnesses_after_vjp']['view']['node'])+656
 need(delta==[at]==report['complete_post_VJP_Owner_difference']['byte_offsets']and ab[at:at+8]==struct.pack('<Q',1)and bb[at:at+8]==struct.pack('<Q',0),'entire post-state differs only in cache word1to0')
 result=dict(status='PASS_READONLY_COMPLETE_INCREMENT_RECORD_RECHECK',model_report=pin(report_raw),original_case0=pin(history_raw),full_Owner_files=manifest,full_Owner_bytes=sum(x['bytes']for x in manifest),complete_input_and_output_witness_bindings=bound,bound_witnesses=len(bound),bound_words=sum(x['all_words']for x in bound),single_post_VJP_Owner_difference_byte=at,normal_output17_unchanged=True,selected_words=selected,unselected_zero_words=n-selected,exact_original_release_and_owner_retirement=True,old24_not_rerun=True,no_HIA_no_Torch_no_native_no_H=True)
 encoded=js(result)
 with out.open('xb')as f:f.write(encoded)
 need(out.read_bytes()==encoded,'complete verification result');print(json.dumps(dict(status=result['status'],report=str(out),**pin(encoded)),sort_keys=True))
if __name__=='__main__':main()
