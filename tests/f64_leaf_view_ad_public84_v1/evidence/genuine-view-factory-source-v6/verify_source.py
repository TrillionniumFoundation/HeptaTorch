#!/usr/bin/env python3
"""Check exact ordinary view factory encoding and unchanged original84 contract; no HIA/Torch/native execution."""
import argparse,ast,hashlib,importlib.util,json,struct,sys
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def function_ast(text,name):
 return ast.dump(next(x for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)and x.name==name),include_attributes=False)
def inverse(old,new,d):
 need(d['before']==pin(old)and d['after']==pin(new),'complete derivation pins')
 text=old.decode()
 for e in d['edits']:need(text.count(e['before'])==1,'unique full forward edit');text=text.replace(e['before'],e['after'],1)
 need(text.encode()==new,'whole forward derivation')
 for e in reversed(d['edits']):need(text.count(e['after'])==1,'unique full reverse edit');text=text.replace(e['after'],e['before'],1)
 need(text.encode()==old,'whole reverse derivation')
class EncodedFactory:
 def __init__(self,D):self.D=D;self.commands=[];self.frames=[];self.next=73
 def issue(self,body,opcodes):
  need(opcodes==[97]and not self.frames,'exactly one literal ancestor')
  self.frames.append(body);return [dict(value=73,payload=b'')]
 def one(self,command):
  self.commands.append(command);self.frames.append(self.D.W.packet([command]))
  if command[0]==90:return dict(value=command[1],payload=b'')
  self.next+=1;return dict(value=self.next,payload=b'')
def decoded_factory(D,frames,handles,returned):
 import math
 need(len(frames)==4 and handles==[73,74,75]and returned==(75,[73,74]),'two held ancestors and one final public Tensor')
 def words(i):
  f=frames[i];need(len(f)>=96 and f[:8]==b'HTORCH03','ordinary public protocol only')
  count,extent,flags=struct.unpack_from('<3Q',f,8);need(count==1 and extent==len(f)and flags==0,'complete one-command frame')
  return struct.unpack_from('<8Q',f,32)
 w=words(0);need(w[0]==97 and w[1]in(0,4)and w[2]==96 and not any(w[3:]),'literal ancestor fields')
 rank,requires,d0,d1,d2,d3,data_at,data_size=struct.unpack_from('<8Q',frames[0],96)
 need(rank==1 and requires==0 and d0>0 and not(d1 or d2 or d3)and data_at==160,'literal flat untracked ancestor')
 dtype=w[1];width=4 if dtype==0 else 8;raw=frames[0][160:];need(data_size==len(raw)==d0*width,'complete initialized ordinary Storage')
 geom={'dtype':dtype,'element_size':width,'shape':[d0],'strides':[1],'numel':d0,'storage_bytes':len(raw),'storage_offset':0,'logical_hex':raw.hex(),'storage_hex':raw.hex()}
 shape_command=words(1);need(shape_command[1]==73 and shape_command[2]==96 and not any(shape_command[4:]),'shape command exact public handle and reserved zeros')
 if dtype==0:
  need(shape_command[0]==113 and shape_command[3]==40 and len(frames[1])==136,'F32 exact reshape113 payload')
  rank,*padded=struct.unpack_from('<5Q',frames[1],96);need(rank<=4 and not any(padded[rank:]),'complete shape payload')
  shape=padded[:rank];strides=[];stride=1
  for size in reversed(shape):strides.append(stride);stride*=max(1,size)
  strides.reverse()
 else:
  need(shape_command[0]==111 and shape_command[3]==80 and len(frames[1])==176,'F64 exact as_strided111 payload')
  q=struct.unpack_from('<10Q',frames[1],96);rank=q[0];need(rank<=4 and not any(q[1+rank:5])and not any(q[5+rank:9])and q[9]==0,'ordinary zero-offset bounded geometry')
  shape=list(q[1:1+rank]);strides=list(q[5:5+rank]);stride=1
  for size,actual in zip(reversed(shape),reversed(strides)):need(actual==stride,'dense logical order without holes');stride*=max(1,size)
 need(math.prod(shape)==d0 and all(size>0 for size in shape),'same nonempty Storage extent')
 need(words(2)==(159,1,1,74,0,0,0,0),'unchanged same-dimension transpose retains second ancestor')
 final=words(3);need(final[:2]==(90,75)and final[2]in(0,1)and not any(final[3:]),'requires flag applies only to final Tensor')
 reshaped=dict(geom,shape=shape,strides=strides)
 return geom,reshaped,dict(reshaped),bool(final[2])
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'source-only isolated')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','current-bodies','extra-bodies','reference','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();before={q.name:q.read_bytes()for q in a.package.iterdir()if q.is_file()};need(len(before)==17,'whole17 source package')
 for name,b in before.items():
  if name.endswith('.py'):ast.parse(b,filename=name)
 D=module(a.package/'run.py','view_factory_original84_diagnostic');D.source()
 need(pin(before['cases.json'])==dict(bytes=26784,sha256='6480672335a595ba0c5f97bf3666505fb987af74028cb34cdcc25c803feb63ea'),'entire original84 plan unchanged')
 cases=json.loads(before['cases.json'])['cases'];need(len(cases)==84 and sum(c['is_view']for c in cases)==42 and sum(c['dtype']==0 and c.get('saved_mutation',False)for c in cases)==6,'exact original84 population')
 old=before['basis-run-v5.py'];new=before['run.py'];d=json.loads(before['view-factory-inverse.json']);need(len(d['edits'])==5,'five explicit complete factory edits');inverse(old,new,d)
 inverse(before['basis-run-v4.py'],old,json.loads(before['scalar204-inverse.json']))
 inverse(before['basis-initial-run.py'],old,json.loads(before['driver-inverse.json']))
 for name in('decode_response','analytic','ancestor_observations','observe'):
  need(function_ast(old,name)==function_ast(new,name),'unchanged complete numeric/ancestor/cleanup function '+name)
 need(function_ast(old,'genuine_leaf_view')!=function_ast(new,'genuine_leaf_view'),'explicit genuine factory correction')
 raw=a.current_bodies.read_bytes();need(pin(raw)==dict(bytes=2447960,sha256='7858813355c802f6c06164c532468bb0c72de9f79ed98d27552a32ce794255a1'),'complete actual3836 fixed source readback')
 captured=json.loads(raw);need(captured['function_count']==3836 and captured['source']==dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0'),'actual full source identity')
 extra_raw=a.extra_bodies.read_bytes();extra=json.loads(extra_raw);index={x['name']:x for x in captured['all_function_index']};need(len(index)==3836,'all current definitions distinct')
 bodies=dict(captured['bodies']);bodies.update(extra)
 for name,body in bodies.items():need(pin(body.encode())=={k:index[name][k]for k in('bytes','sha256')},'whole current body against actual index '+name)
 selected=json.loads(before['view-factory-source.json']);need(len(selected)==20,'twenty complete route/geometry/retention bodies')
 for name,body in selected.items():need(bodies[name]==body,'selected whole actual function '+name)
 reference_raw=a.reference.read_bytes();need(pin(reference_raw)==dict(bytes=420259,sha256='60cc78e989732e61e7d668e23bdd5005185b7d54cc8f4d5b3a211cc32d1d585a'),'whole unchanged fixed84 reference')
 reference=json.loads(reference_raw);need(reference['cases']==84 and reference['snapshots']==504 and reference['successful_backward']==72 and reference['saved_error_count']==12,'fixed reference population')
 observed=[]
 for case,wanted in zip(cases,reference['rows']):
  need(case==wanted['case'],'original case identity and order')
  if not case['is_view']:continue
  enc=EncodedFactory(D);held=[]
  def keep(h):need(h>0 and h not in held,'distinct actual constructor handles');held.append(h);return h
  description=dict(dtype=case['dtype'],shape=case['shape'],values=case['values'],requires=case['requires_grad'])
  returned=D.genuine_leaf_view(enc,description,keep);base,reshaped,view,requires=decoded_factory(D,enc.frames,held,returned)
  need(len(wanted['initial_ancestors'])==2,'two real fixed Torch ancestors')
  fixed=[x['tensor']for x in wanted['initial_ancestors']]+[wanted['observations'][0]['tensor']]
  for prediction,tensor in zip((base,reshaped,view),fixed):
   need(all(type(v)is type(tensor[k])and v==tensor[k]for k,v in prediction.items()),'encoded ordinary geometry equals fixed Torch initial geometry')
  need(requires==case['requires_grad']and all(x['gradient_handle']==0 and not x['tensor']['requires_grad']for x in wanted['initial_ancestors']),'unchanged final-only requires and real fixed ancestor gradient contract')
  observed.append(dict(index=case['index'],dtype=case['dtype'],shape=case['shape'],shape_opcode=enc.commands[0][0],frames=[pin(b)for b in enc.frames],held_ancestors=2,geometry_fields=9,geometry_snapshots=3,requires_grad=requires))
 need(len(observed)==42 and sum(x['shape_opcode']==111 for x in observed)==21,'all42 ordinary view factory encodings')
 code=struct.unpack('<Q',struct.pack('<d',1.25))[0];command=(204,1,2,73,4,code,1,0)
 need(D.W.packet([command])==b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',*command),'unchanged complete Scalar204 encoding')
 need(D.W.packet([(201,1,1,73,code,1)])==b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',201,1,1,73,code,1,0,0),'unchanged complete F64 fill201 encoding')
 # These negative controls exercise this consumer's domain and the full byte decoder, not HIA execution.
 bad=[]
 for label,description in(
  ('unsupported_dtype',dict(dtype=2,shape=[1],values=[1.],requires=False)),
  ('rank5',dict(dtype=4,shape=[1]*5,values=[1.],requires=False)),
  ('empty',dict(dtype=4,shape=[0],values=[],requires=False)),
  ('numel_mismatch',dict(dtype=4,shape=[2],values=[1.],requires=False))):
  try:D.genuine_leaf_view(EncodedFactory(D),description,lambda x:x)
  except ValueError:bad.append(label)
  else:raise ValueError('domain negative accepted '+label)
 c=next(x for x in cases if x['is_view']and x['dtype']==4 and x['shape']==[2,3]);e=EncodedFactory(D);held=[]
 def keep(h):held.append(h);return h
 ret=D.genuine_leaf_view(e,dict(dtype=4,shape=c['shape'],values=c['values'],requires=False),keep)
 for label,frame,offset,value in(('detached_alias_opcode',1,32,147),('nonzero_offset',1,168,1),('hole_stride',1,136,4),('tracked_ancestor',0,104,1)):
  frames=list(e.frames);b=bytearray(frames[frame]);struct.pack_into('<Q',b,offset,value);frames[frame]=bytes(b)
  try:decoded_factory(D,frames,held,ret)
  except ValueError:bad.append(label)
  else:raise ValueError('encoding negative accepted '+label)
 need(len(bad)==8,'all eight source controls refused')
 need(before=={q.name:q.read_bytes()for q in a.package.iterdir()if q.is_file()},'all17 source bytes unchanged')
 need(a.current_bodies.read_bytes()==raw and a.extra_bodies.read_bytes()==extra_raw and a.reference.read_bytes()==reference_raw,'all physical evidence reread unchanged');D.source()
 report=dict(status='PASS_SOURCE_ONLY_ORIGINAL84_TRUE_VIEW_FACTORY',files=17,cases=84,fixed_reference_snapshots=504,fields_per_snapshot=14,full_fixed_reference_preserved=True,view_factory_encodings=observed,geometry_fields_checked=42*3*9,complete_function_bodies_checked=len(bodies),selected_bodies=20,whole_initial_driver_inverse=True,whole_v4_scalar204_inverse=True,whole_v5_factory_inverse=True,unchanged_observe_and_ancestor_and_cleanup_AST=True,negative_controls=bad,source_body_identity=captured['source'],inputs={n:pin(b)for n,b in before.items()},physical_inputs={str(a.current_bodies):pin(raw),str(a.extra_bodies):pin(extra_raw),str(a.reference):pin(reference_raw)},Torch_executed=False,native_executed=False,HIA_interpreted=False,image_binding_pending=True,fixed_Torch_qualification=False,F64_reshape113_implemented=False,original_Owner_tables_qualified=False,original35_qualified=False)
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','files','cases','geometry_fields_checked','selected_bodies')},sort_keys=True))
if __name__=='__main__':main()
