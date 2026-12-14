"""Pure complete-Owner checks for exact noAD dtype4/5/6 dense[2] Tensor.data.

Expected words are supplied only by separately frozen actual Torch observations.
All eight record tables, every84-word descriptor and each live Storage payload
are inspected. Original Owner validation also remains active. Allocator addresses
and unused free-pool bytes are not predicted.
"""
import hashlib
import struct

BASE=139264
DESCRIPTOR=672
WIDTH={4:8,5:2,6:2}
ZERO=(24,32,40,48,56,72,80,88,176,184,208,232,248,256,264,272,280,288,296,
      312,360,384,392,400,408,416,424,432,440,448,456,464,472,480,488,496,
      504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664)
def need(ok,message):
 if not ok:raise ValueError('dense typed data alias Owner: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def w(node,offset):return node[offset//8]
def cap_parts(cap,kind):
 need(type(cap)is int and cap>0 and (cap>>24)&255==kind,'exact capability kind')
 return (cap&0xffffff)-1,cap>>32
def live_row(s,kind,cap):
 slot,generation=cap_parts(cap,kind);need(0<=slot<len(s['tables'][str(kind)]),'capability slot')
 row=s['tables'][str(kind)][slot]
 need(len(row)==8 and row[0]==generation and row[1]==1,'live exact generation row')
 return row
def storage_bytes(s,raw,cap):
 row=live_row(s,2,cap);start=BASE+144+552*s['header']['slots']
 need(0<=row[2]<=s['header']['pool'] and 0<=row[3]<=s['header']['pool']-row[2],'full Storage range')
 value=raw[start+row[2]:start+row[2]+row[3]]
 need(len(value)==row[3],'whole physical Storage bytes')
 return value
def dense(owner,s,cap,dtype):
 index=owner.public_node(s,cap);node=s['nodes'][str(index)]
 need(dtype in WIDTH and len(node)==84 and w(node,0)==1 and w(node,8)==2
      and node[12:16]==[2,0,0,0] and node[16:20]==[1,0,0,0] and w(node,576)==dtype,
      'exact dense2 dtype and all inline geometry')
 need(all(w(node,n)==0 for n in ZERO) and w(node,200)==w(node,240)==w(node,304)==1,
      'exact noAD public root without Saved, grad or ViewInfo')
 sr=live_row(s,2,w(node,216));vr=live_row(s,3,w(node,224));tr=live_row(s,1,cap)
 need(sr[3]==2*WIDTH[dtype] and sr[7]==0
      and tr[2:]==[w(node,216),w(node,224),0,2*WIDTH[dtype],index,0],
      'whole dense Tensor row and complete Storage extent')
 return dict(index=index,node=node,storage=w(node,216),version=w(node,224),
             storage_row=sr,version_row=vr,tensor_row=tr)
def padded_tables(before,after):
 slots=after['header']['slots'];need(slots>=before['header']['slots'],'table capacity does not shrink')
 need(set(before['tables'])==set(after['tables'])=={str(i)for i in range(1,9)},'all eight real tables')
 return {kind:[list(row)for row in rows]+[[0]*8 for _ in range(slots-len(rows))]
         for kind,rows in before['tables'].items()}
def new_row(expected,kind,cap,value):
 slot,generation=cap_parts(cap,kind)
 need(0<=slot<len(expected[str(kind)]),'new capability within actual capacity')
 old=expected[str(kind)][slot]
 need(old[1]==0 and old[0]<0xffffffff and generation==old[0]+1 and value[:2]==[generation,1],
      'fresh exact next-generation allocation')
 need(all(row[1]or row[0]==0xffffffff for row in expected[str(kind)][:slot]),
      'original first available slot allocation')
 expected[str(kind)][slot]=list(value)
def pages(s):
 result={}
 for page in s['pages']:
  hold=live_row(s,6,page['hold']);storage=live_row(s,2,hold[2])
  need(page['page']not in result and hold[3:]==[1,0,0,0,0] and storage[3]==DESCRIPTOR*256
       and page['address']==(1<<63)+storage[2],'ordinary exact descriptor page ownership')
  result[page['page']]=dict(page=page,storage=hold[2],hold_row=hold,storage_row=storage)
 return result
def old_storage_payloads(before,raw_before,after,raw_after,changes=None,removed=()):
 changes={}if changes is None else changes;seen=0
 for slot,row in enumerate(before['tables']['2']):
  if not row[1]:continue
  cap=(row[0]<<32)|(2<<24)|(slot+1)
  if cap in removed:continue
  wanted=changes.get(cap,storage_bytes(before,raw_before,cap))
  need(storage_bytes(after,raw_after,cap)==wanted,
       'all complete old Storage bytes preserved except declared writes')
  seen+=1
 return seen
def data_aliased(owner,before,raw_before,after,raw_after,source,result,dtype):
 owner.verify_snapshot(before);owner.verify_snapshot(after)
 a=dense(owner,before,source,dtype);b=dense(owner,after,result,dtype)
 need(result!=source and b['index']==before['header']['next']
      and after['header']['next']==before['header']['next']+1
      and after['header']['incarnation']==before['header']['incarnation']+1,
      'one newly appended descriptor and incarnation')
 need(b['storage']==a['storage']and b['version']!=a['version'],'shared Storage with independently allocated Version capability')
 wanted=[0]*84
 for offset,value in ((0,1),(8,2),(16,w(a['node'],16)),(64,w(a['node'],64)),(96,2),(128,1),
                      (192,result),(200,1),(216,a['storage']),(224,b['version']),(240,1),(304,1),
                      (320,before['header']['incarnation']+1),(576,dtype)):
  wanted[offset//8]=value
 need(b['node']==wanted,'all84 data alias descriptor words, original data anchor and no parent link')
 need(set(after['nodes'])==set(before['nodes'])|{str(b['index'])}
      and all(after['nodes'][k]==v for k,v in before['nodes'].items()),
      'every old live and retired84-word descriptor unchanged')
 expected=padded_tables(before,after)
 slot,_=cap_parts(a['storage'],2);expected['2'][slot][5]+=1
 need(b['version_row']==[b['version']>>32,1,0,1,0,0,0,0],'fresh independent Version value zero and one strong reference')
 new_row(expected,3,b['version'],b['version_row'])
 new_row(expected,1,result,[result>>32,1,a['storage'],b['version'],0,2*WIDTH[dtype],b['index'],0])
 old_pages,new_pages=pages(before),pages(after)
 need(set(old_pages)<=set(new_pages),'old descriptor pages retained')
 additions=set(new_pages)-set(old_pages);page_index=b['index']//256
 need(additions in(set(),{page_index}),'at most the actual required descriptor page is new')
 changes={};descriptor=struct.pack('<84Q',*wanted);at=(b['index']&255)*DESCRIPTOR
 for n,value in old_pages.items():
  need(new_pages[n]['page']==value['page'],'complete original descriptor-page address/hold')
  data=storage_bytes(before,raw_before,value['storage'])
  if n==page_index:
   data=data[:at]+descriptor+data[at+DESCRIPTOR:];changes[value['storage']]=data
 if additions:
  p=new_pages[page_index];sr=p['storage_row'];hr=p['hold_row'];hold=p['page']['hold']
  need(sr[3:]==[DESCRIPTOR*256,DESCRIPTOR*256,1,1,0] and hr[2:]==[p['storage'],1,0,0,0,0],
       'one exclusive ordinary descriptor-page Storage and internal hold')
  new_row(expected,2,p['storage'],sr);new_row(expected,6,hold,hr)
  need(storage_bytes(after,raw_after,p['storage'])==bytes(at)+descriptor+bytes(DESCRIPTOR*256-at-DESCRIPTOR),
       'actual alloc zeroes the new page except the exact new descriptor')
 need(after['tables']==expected,'all eight tables: one T and one Version allocation, one Storage retain, old Version rows unchanged')
 count=old_storage_payloads(before,raw_before,after,raw_after,changes)
 return dict(source=source,result=result,source_node=a['index'],result_node=b['index'],
             storage=a['storage'],source_version=a['version'],result_version=b['version'],
             source_version_row_unchanged=True,new_version_value=0,all84_output_words=True,all_old84_nodes=True,
             all8_complete_tables=True,old_Storage_payloads=count,new_descriptor_pages=len(additions),
             no_numerical_oracle=True)
def filled(owner,before,raw_before,after,raw_after,target,dtype,expected_storage):
 """Require dense2 fill to change only actual-reference words and Version.value."""
 owner.verify_snapshot(before);owner.verify_snapshot(after)
 a=dense(owner,before,target,dtype);b=dense(owner,after,target,dtype)
 need(type(expected_storage)is bytes and len(expected_storage)==2*WIDTH[dtype],
      'whole separately referenced dense2 Storage result')
 need(before['length']==after['length'] and before['header']==after['header']
      and before['nodes']==after['nodes'] and before['pages']==after['pages'],
      'fill allocates no object and preserves every84-word descriptor')
 need(a['storage']==b['storage'] and a['version']==b['version']
      and 0<=a['version_row'][2]<0xffffffffffffffff,'same exact Storage and nonwrapping Version')
 expected=padded_tables(before,after)
 vslot,_=cap_parts(a['version'],3);expected['3'][vslot][2]+=1
 need(after['tables']==expected,'all eight complete tables differ only in Version.value+1')
 raw=bytearray(raw_before)
 storage_at=BASE+144+552*before['header']['slots']+a['storage_row'][2]
 raw[storage_at:storage_at+len(expected_storage)]=expected_storage
 version_at=BASE+128+((3-1)*before['header']['slots']+vslot)*64+16
 struct.pack_into('<Q',raw,version_at,a['version_row'][2]+1)
 need(bytes(raw)==raw_after,'entire physical Owner differs only in exact reference bytes and Version.value')
 return dict(target=target,storage=a['storage'],version=a['version'],
             before_version=a['version_row'][2],after_version=b['version_row'][2],
             full_Owner_bytes=True,all8_complete_tables=True,all84_nodes_unchanged=True,
             expected_Storage_sha256=sha(expected_storage),no_numerical_oracle=True)
def released(owner,before,raw_before,after,raw_after,token,dtype):
 """Exact last-public-reference release; original reader also validates free extents."""
 owner.verify_snapshot(before);owner.verify_snapshot(after)
 a=dense(owner,before,token,dtype)
 need(before['length']==after['length'] and before['header']==after['header']
      and before['pages']==after['pages'],'no descriptor/table growth or page release')
 expected=padded_tables(before,after);slot,generation=cap_parts(token,1)
 expected['1'][slot]=[generation]+[0]*7;removed=[]
 for kind,cap,strong in ((2,a['storage'],5),(3,a['version'],3)):
  slot,generation=cap_parts(cap,kind);row=expected[str(kind)][slot]
  need(row[strong]>0,'owned Storage/Version has positive strong references')
  if row[strong]==1:
   if kind==2:
    need(row[6]==1 and row[7]==0,'only the implicit weak reference, no external weak owner')
    removed.append(cap)
   expected[str(kind)][slot]=[generation]+[0]*7
  else:row[strong]-=1
 need(after['tables']==expected,'all eight tables: exact Tensor removal and Storage/Version release')
 retired=list(a['node'])
 for offset in (200,240,304):retired[offset//8]=0
 nodes={key:list(value)for key,value in before['nodes'].items()};nodes[str(a['index'])]=retired
 need(after['nodes']==nodes,'all84 retired words and every other live/dead descriptor preserved')
 page=pages(before)[a['index']//256];old=storage_bytes(before,raw_before,page['storage'])
 at=(a['index']&255)*DESCRIPTOR;changed=old[:at]+struct.pack('<84Q',*retired)+old[at+DESCRIPTOR:]
 count=old_storage_payloads(before,raw_before,after,raw_after,{page['storage']:changed},removed)
 return dict(released=token,node=a['index'],storage=a['storage'],version=a['version'],
             removed_Storage=removed,all8_complete_tables=True,all84_retired_words=True,
             all_other_nodes_unchanged=True,remaining_Storage_payloads=count,
             free_pool_bytes_predicted=False,no_numerical_oracle=True)
