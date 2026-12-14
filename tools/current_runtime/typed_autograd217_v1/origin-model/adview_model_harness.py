#!/usr/bin/env python3
"""Finite fixtures/observations around complete HIA interpretation; no helper mocks."""
from contextlib import contextmanager
from pathlib import Path
import hashlib,itertools,json,struct
from hia_owner_model import need,current_program,pin

ROOT=Path(__file__).resolve().parent
MAGIC=3688527548797375560
SHAPE=[2,1,2,1,2]
STRIDES=[4,4,2,2,1]
PAYLOAD={5:'00000080003c00bc0100ff03000400000080003c',6:'00000080803f80bf01007f00800000000080803f'}

@contextmanager
def mutable(p,owner):
 s=p.borrow(owner,True)
 try:yield s
 finally:p.end(s)

def geometry(dtype,storage=10):
 return struct.pack('<14Q',dtype,5,0,storage,*SHAPE,*STRIDES)

def frame(commands,tail=b''):
 total=32+64*len(commands)+len(tail)
 return struct.pack('<4Q',MAGIC,len(commands),total,0)+b''.join(struct.pack('<8Q',*x)for x in commands)+tail

def call_step(p,owner,commands,tail=b''):
 request=frame(commands,tail);output=bytearray(4096);old=owner
 result,n=p.call('step',request,output,owner,b'')
 status=struct.unpack_from('<Q',output,24)[0]
 need(0<=n<=len(output),'actual output size')
 p.audit_model_ownership([result.serial])
 return result,dict(request_hex=request.hex(),reply_hex=bytes(output[:n]).hex(),returned_bytes=n,status=status,owner_before=old.serial,owner_after=result.serial,owner_before_alive=old.alive)

def node_fields(p,s,node):
 d=p.call('dptr',s,node)
 return {str(off):p.call('getw',s,d+off)for off in [0,8,16,32,40,48,64,72,88,192,200,208,216,224,232,304,320,384,392,400,408,416,424,432,600,616,640,648,656,664]}

def base(p,dtype):
 size=p.call('object_size',32,1<<20);owner=p.owned(bytearray(size))
 with mutable(p,owner)as s:
  need(p.call('init_state',s,32,1<<20)==1,'init')
  g=geometry(dtype);data=bytes.fromhex(PAYLOAD[dtype])
  n=p.call('rankn_create_from_wire',g+data,s,0,len(g),len(g),len(data),0)
  need(n>0 and p.call('getw',s,0)==0,'create fixed base')
  d=p.call('dptr',s,n);h=p.call('getw',s,d+192)
  need(p.call('rankn_leaf_enable',s,h)==h,'actual164 enable')
  need(p.call('rankn_leaf_descriptor_valid',s,n)==1,'strict original leaf')
  need(p.call('state_header',s)==0,'original Owner state admission')
 p.audit_model_ownership([owner.serial])
 return owner,n,h,g

def create_view(p,owner,base_node,base_handle,g):
 result,row=call_step(p,owner,[[165,1,1,base_handle,96,len(g),0,0]],g)
 need(row['status']==0 and result is not owner and not owner.alive,'actual Owner successful commit')
 handle=struct.unpack_from('<Q',bytes.fromhex(row['reply_hex']),48)[0]
 with mutable(p,result)as s:
  node=p.call('rankn_adview_lookup',s,handle)
  need(node>0 and node!=base_node,'new distinct view')
  row['base_fields']=node_fields(p,s,base_node);row['view_fields']=node_fields(p,s,node)
  need(row['base_fields']['208']==2 and row['base_fields']['600']==row['base_fields']['88']==1,'both original base retains')
 return result,node,handle,row

def audit(p,s,label):
 values={n:p.call(n,s)for n in ['dtype_audit','graph_audit','gradient_audit','so_audit']}
 need(values==dict.fromkeys(values,0),label+' complete original audits '+str(values))
 need(p.call('getw',s,0)==0,label+' no Owner error')
 return dict(label=label,results=values)

def snapshot(p,s,node):
 q=bytearray(2048);n=p.call('rankn_write_query',s,q,node,0)
 v=list(struct.unpack('<'+str(n//8)+'Q',q[:n]));rank=v[2];shape=v[14:14+rank];strides=v[14+rank:14+2*rank]
 width=p.call('dtype_width',v[1]);logical=bytearray(v[3]*width)
 need(p.call('rankn_read_values',s,logical,node,0)==len(logical),'logical read')
 d=p.call('dptr',s,node);data=p.call('getw',s,d+16);off=p.call('getw',s,d+232)
 physical=p.call('object_address',s,data-off);storage=v[5]*width
 raw=bytes(p.memory(s)[physical:physical+storage]);need(len(raw)==storage,'physical observation')
 op=p.call('getw',s,d+40);isview=v[11]==1
 need(op in(0,44),'fixed domain history')
 contiguous=True;step=1
 for count,stride in reversed(list(zip(shape,strides))):
  if count!=1 and stride!=step:contiguous=False
  step*=count
 obs=dict(base_is_none=not isview,channels_last=False,contiguous=contiguous,dtype={5:'torch.float16',6:'torch.bfloat16'}[v[1]],element_width=width,grad_fn='AsStridedBackward0'if op==44 else None,is_leaf=op==0,is_view=isview,logical_hex=logical.hex(),numel=v[3],physical_hex=raw.hex(),requires_grad=v[9],shape=shape,storage_bytes=storage,storage_offset=v[4],strides=strides,version=v[8])
 need(len(obs)==17,'original17 snapshot fields')
 return obs

def snapshots(p,s,nodes):
 return {k:snapshot(p,s,n)for k,n in nodes.items()}

def relations(p,s,nodes):
 out={}
 for a,b in itertools.combinations(nodes,2):
  fa=node_fields(p,s,nodes[a]);fb=node_fields(p,s,nodes[b])
  out[a+'--'+b]=dict(left_version=p.call('tversion',s,nodes[a]),right_version=p.call('tversion',s,nodes[b]),same_storage=fa['216']==fb['216'],same_tensor=nodes[a]==nodes[b])
 return out

def identities(p,s,nodes):
 rows=[node_fields(p,s,n)for n in nodes]
 return dict(tensors=sorted({r['192']for r in rows}),storages=sorted({r['216']for r in rows}),versions=sorted({r['224']for r in rows}),nodes=list(nodes))

def retired(p,s,ids):
 active={str(n):node_fields(p,s,n)['304']for n in ids['nodes']}
 need(not any(active.values()),'all exact descriptors retired')
 for h in ids['storages']:need(p.call('so_storage_live',s,h)==0,'all exact Storage rows released')
 for h in ids['versions']:need(p.call('so_version_live',s,h)==0,'all exact Version rows released')
 for h in ids['tensors']:need(p.call('so_slot_lookup',s,1,h)==0,'all exact Tensor rows released')
 return dict(descriptors=active,Tensor_handles=ids['tensors'],Storage_handles=ids['storages'],Version_handles=ids['versions'],all_retired=True)

def original_cases():
 raw=(ROOT/'observations-original48.jsonl').read_bytes()
 need(pin(raw)['sha256']=='2e318b8d6eaeb97315f0ff73f664b7d85480966cf01cd939190d426a3499299a','original48 source')
 lines=raw.splitlines(keepends=True);need(len(lines)==48,'all original48')
 rows=[]
 for i in [36,37,38,39]:
  row=json.loads(lines[i]);need(row['spec']['index']==i,'case identity')
  rows.append((row,pin(lines[i])))
 return rows

def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with Path(path).open('xb')as f:f.write(raw)
 return pin(raw)

