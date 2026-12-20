#!/usr/bin/env python3
"""Full14 normal public tensor observations for the frozen scan480 matrix."""
import importlib.util,json,math,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("scan480_original_public_wire",HERE/"original-public-wire.py")
W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
pin=W.pin
def decode_response(raw):
 W.need(len(raw)>=32,'complete diagnostic public header')
 magic,version,count,status=struct.unpack_from('<8s3Q',raw);W.need(magic==b'HTORSP03'and version==3,'original public response version')
 at=32;rows=[]
 for _ in range(count):
  W.need(at+32<=len(raw),'complete diagnostic public record')
  opcode,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
  W.need(at+size<=len(raw),'complete diagnostic public payload');payload=raw[at:at+size];at+=size
  rows.append(dict(opcode=opcode,error=error,value=value,payload_hex=payload.hex()))
 W.need(at==len(raw),'all ordinary response bytes decoded');return dict(status=status,rows=rows)
class Refusal(Exception):
 def __init__(self,record):self.record=record;super().__init__(json.dumps(record,sort_keys=True))
class Session(W.Session):
 def issue(self,body,opcodes):
  before=len(self.rows);rq=self.requests.tell();rp=self.responses.tell()
  try:return super().issue(body,opcodes)
  except ValueError:
   self.requests.flush();self.responses.flush()
   request=(self.out/'requests.frames.bin').read_bytes()[rq:];response=(self.out/'responses.frames.bin').read_bytes()[rp:]
   if len(request)>=16 and len(response)>=16:
    magic,length=struct.unpack_from('<8sQ',response)
    if magic==b'HTOWNS01'and length==len(response)-16:
     decoded=decode_response(response[16:])
     if decoded['status']or any(r['error']for r in decoded['rows']):
      W.need(len(self.rows)==before,'one complete refused diagnostic record')
      record=dict(frame=before+1,pid=self.p.pid,opcodes=opcodes,request=pin(request),response=pin(response),decoded_refusal=decoded)
      self.rows.append(record);raise Refusal(record)
   raise
 def tensor(self,token):
  query=self.one((147,1,2,token))
  W.need(query['value']==token and len(query['payload'])>=112 and len(query['payload'])%8==0,'complete ordinary rank-N query')
  words=struct.unpack('<'+'Q'*(len(query['payload'])//8),query['payload'])
  version,dtype,rank,count,offset,elements,storage_id,version_id,current,requires,is_view,base,geometry_hold,geometry_bytes=words[:14]
  W.need(version==1 and dtype in (0,4) and rank<=64 and len(words)==14+2*rank,'actual rank0..64 F32/F64 query')
  W.need(requires in (0,1) and is_view in (0,1),'actual requires and view flags')
  shape=list(words[14:14+rank]);strides=list(words[14+rank:]);width=4 if dtype==0 else 8
  W.need(math.prod(shape)==count,'actual full shape product')
  inspected=self.one((96,token,2));W.need(inspected['value']==dtype and len(inspected['payload'])==40,'complete direct version1 metadata')
  dtype2,width2,generation,leaf,is_view2=struct.unpack('<5Q',inspected['payload'])
  W.need((dtype2,width2,is_view2)==(dtype,width,is_view) and generation>0 and leaf in (0,1),'independent typed metadata identity and actual leaf/view flags')
  data=self.one((147,1,3,token));W.need(data['value']==token and len(data['payload'])==width*count,'all raw logical bytes including declared nonfinite words')
  retained=self.one((94,token));W.need(retained['value']in(0,1) and not retained['payload'],'actual public retain flag')
  storage=self.one((96,token,3));W.need(storage['value']==elements*width and len(storage['payload'])==elements*width,'complete initialized tensor-owned Storage')
  identity=dict(storage=storage_id,version=version_id,generation=generation)
  if token in self.identities:W.need(self.identities[token]==identity,'stable actual Tensor storage/version/incarnation identity')
  else:self.identities[token]=identity
  self.snapshots+=1
  return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,storage_bytes=elements*width,storage_offset=offset,version=current,requires_grad=bool(requires),is_leaf=bool(leaf),is_view=bool(is_view),retains_grad=bool(retained['value']),logical_hex=data['payload'].hex(),storage_hex=storage['payload'].hex())
def make(session,geometry,dtype,tracked,keep,drop):
 W.need(dtype in (0,4) and type(tracked)is bool,'declared scan factory dtype and requires flag')
 width=4 if dtype==0 else 8;raw=bytes.fromhex(geometry['storage_hex'])
 W.need(len(raw)%width==0,'complete initialized literal words');elements=len(raw)//width
 payload=W.Q([dtype,1,0,elements,elements,1])
 made=session.one((147,1,1,W.Payload(payload),len(payload),W.Payload(raw),len(raw),0))
 W.need(made['value']>0 and not made['payload'],'actual flat raw literal')
 base=keep(made['value'])
 if geometry['is_view']:
  shape=geometry['shape'];strides=geometry['strides']
  W.need(len(shape)==len(strides)<=64,'complete arbitrary-rank view geometry')
  payload=W.Q([dtype,len(shape),geometry['offset'],elements,*shape,*strides])
  row=session.one((60014,1,1,base,W.Payload(payload),len(payload),0,0))
  tensor=keep(row['value']);W.need(tensor!=base and not row['payload'],'genuine public as_strided view')
  ancestors=[base]
 else:
  W.need(geometry['offset']==0 and geometry['shape']==[elements] and geometry['strides']==[1],'same frozen ordinary dense clone factory')
  row=session.one((147,1,4,base));tensor=keep(row['value'])
  W.need(tensor!=base and not row['payload'],'fresh contiguous public copy')
  ancestors=[];drop(base)
 enabled=session.one((90,tensor,int(tracked)))
 W.need(enabled['value']==tensor and not enabled['payload'],'public leaf requires_grad preserves actual handle')
 return tensor,ancestors
def ancestor_observations(session,ancestors):
 result=[]
 for handle in ancestors:
  tensor=session.tensor(handle);gradient=session.one((91,handle))
  W.need(not tensor['requires_grad'] and gradient['value']==0 and not gradient['payload'],'actual untracked ancestor has no gradient')
  result.append(dict(tensor=tensor,gradient_handle=0))
 return result
