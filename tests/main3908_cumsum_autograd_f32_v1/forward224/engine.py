"""All 224 fixed cumsum recipes through ordinary public stdin/stdout."""
import math,struct
import common
import wire
PUBLIC_FIELDS=frozenset(("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","logical_hex"))
REFERENCE_FIELDS=PUBLIC_FIELDS|{"is_view","retains_grad","storage_hex"}
SCOPE=dict(operation="cumsum",public_opcode=193,cases=224,float_cases=212,I64_controls=12,expected_errors=12,reference_snapshots=660,public_tensor_fields=sorted(PUBLIC_FIELDS),unobserved_reference_fields=sorted(REFERENCE_FIELDS-PUBLIC_FIELDS),public_stdio_only=True,metadata_opcode=96,direct_is_leaf_query=True,derived_leaf_fields=False,query147_word10="view_flag",raw_memory_access=False,full35_qualification=False,original_Owner_qualification=False,autograd_qualification=False,explicit_dtype_or_out_qualification=False)
class Observer:
 def __init__(self,session):
  self.session=session;self.checks=0
 def check(self,rule,actual,expected):
  self.checks+=1
  if actual!=expected:raise AssertionError(dict(rule=rule,actual=actual,expected=expected))
 def exchange(self,commands):return wire.parse(self.session.exchange(wire.packet(commands)))
 def one(self,*command):
  status,rows=self.exchange([command]);self.check("public acceptance",status,0)
  self.check("one exact public response",[r["opcode"] for r in rows],[command[0]])
  return rows[0]
 def create(self,spec):
  raw=bytes.fromhex(spec["storage_hex"]);rank=len(spec["shape"]);width={0:4,2:8,4:8}[spec["dtype"]]
  common.need(spec["requires_grad"] is False and len(spec["strides"])==rank<=8 and len(raw)==spec["storage_elements"]*width,"entire declared public factory geometry")
  words=[spec["dtype"],rank,spec["storage_offset"],spec["storage_elements"],*spec["shape"],*spec["strides"]]
  geo=struct.pack("<"+"Q"*len(words),*words)
  result=self.one(147,1,1,wire.Payload(geo),len(geo),wire.Payload(raw),len(raw),0)
  common.need(result["value"]>0 and result["payload"]==b"","new public Tensor handle")
  return result["value"]
 def tensor(self,token):
  q=self.one(147,1,2,token)
  self.check("query public handle",q["value"],token)
  common.need(len(q["payload"])>=112 and len(q["payload"])%8==0,"complete public rank-N query")
  w=struct.unpack("<"+"Q"*(len(q["payload"])//8),q["payload"])
  version,dtype,rank,count,offset,storage,store_token,version_token,mutation,requires,view_flag,base,geometry_token,geometry_bytes=w[:14]
  self.check("query schema",version,1)
  self.check("whole rank-N geometry extent",len(w),14+2*rank)
  common.need(dtype in (0,2,4) and 0<=rank<=8 and requires in (0,1) and view_flag in (0,1),"declared dtype/rank/gradient/view flags")
  width={0:4,2:8,4:8}[dtype];shape=list(w[14:14+rank]);strides=list(w[14+rank:])
  self.check("complete shape product",count,math.prod(shape))
  common.need(store_token>0 and version_token>0,"public Storage and Version handles")
  metadata=self.one(96,token,0)
  self.check("typed metadata return dtype",metadata["value"],dtype)
  self.check("complete typed metadata extent",len(metadata["payload"]),32)
  actual_dtype,actual_width,incarnation,leaf=struct.unpack("<4Q",metadata["payload"])
  self.check("typed metadata dtype and width agree with rank-N query",[actual_dtype,actual_width],[dtype,width])
  common.need(incarnation>0 and leaf in (0,1),"direct actual incarnation and is_leaf fields")
  data=self.one(147,1,3,token)
  self.check("read public handle",data["value"],token)
  self.check("entire logical public byte count",len(data["payload"]),count*width)
  value=dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,storage_bytes=storage*width,storage_offset=offset,version=mutation,requires_grad=bool(requires),is_leaf=bool(leaf),logical_hex=data["payload"].hex())
  identity=dict(tensor=token,storage=store_token,version=version_token,base=base,geometry_token=geometry_token,geometry_bytes=geometry_bytes,incarnation=incarnation)
  return value,identity
 def expected(self,value):
  self.check("complete fourteen-field original observation",set(value),REFERENCE_FIELDS)
  return {name:value[name] for name in PUBLIC_FIELDS}
 def release(self,token):
  row=self.one(147,1,5,token)
  self.check("successful ordinary public release",row["value"],1)
  self.check("empty public release payload",row["payload"],b"")
 def case(self,reference,spec):
  self.check("complete exact literal recipe",reference["spec"],spec)
  self.check("fixed actual reference identity",reference["name"],spec["name"])
  self.check("complete original reference result",reference["status"],"PASS_COMPLETE_REFERENCE_OBSERVATION")
  generator=self.one(60,1729)["value"];rng=self.one(63,generator)["payload"]
  self.check("entire ordinary public RNG state",len(rng),5056)
  source=self.create(spec);before,identity=self.tensor(source)
  self.check("all exposed initial metadata and bytes",before,self.expected(reference["input_before"]))
  status,rows=self.exchange([(193,1,1,source,spec["dim"]&((1<<64)-1),0,0,0)])
  expected_status=2 if spec["expected_error"] else 0
  self.check("fixed ordinary axis outcome",status,expected_status)
  self.check("original reference acceptance",reference["accepted"],status==0)
  self.check("complete public input value and identities unchanged",self.tensor(source),(before,identity))
  self.check("fixed complete reference input unchanged",reference["input_before"],reference["input_after"])
  out=dict(index=spec["index"],name=spec["name"],accepted=status==0,status=status,input=before,input_identity=identity)
  if status==0:
   self.check("one public cumsum result",[r["opcode"] for r in rows],[193])
   result=rows[0]["value"];self.check("empty new-handle payload",rows[0]["payload"],b"")
   actual,result_identity=self.tensor(result)
   self.check("all exposed result metadata and exact logical bits",actual,self.expected(reference["result"]))
   self.check("independent Tensor/Storage/Version",[result_identity[n]!=identity[n] for n in ("tensor","storage","version")],[True,True,True])
   self.release(source)
   self.check("complete result survives input release",self.tensor(result),(actual,result_identity))
   self.release(result)
   out.update(result=actual,result_identity=result_identity,fresh_public_identities=True,result_survives_input_release=True)
  else:
   self.check("no result on ordinary dimension rejection",rows,[])
   self.release(source);out.update(result=None,reference_error=reference["error"])
  self.check("complete RNG unchanged",self.one(63,generator)["payload"],rng);self.one(66,generator)
  return out
