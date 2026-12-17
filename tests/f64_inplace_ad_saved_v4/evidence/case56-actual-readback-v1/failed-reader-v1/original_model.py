"""Independent F64 graph model: every descriptor word, Saved row and all eight tables."""
import hashlib,itertools,math
import binding
ORIGINAL=binding.ROOT/"tests/common2699_f64_factory_successor_v1/model.py"
binding.read(ORIGINAL,"d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f")
old=binding.load(ORIGINAL,"f64_saved_full_original_table_primitives")
live_rows,indexed,page_rows=old.live_rows,old.indexed,old.page_rows
def geometry(memory,node):
 rank,count=node[:2];binding.need(0<=rank<=4 and node[72]==4,"complete bounded F64 rank")
 shape,strides=list(node[12:12+rank]),list(node[16:16+rank])
 binding.need(count==math.prod(shape) and count<=256 and all(s>=0 for s in strides) and node[29]%8==0,"literal nonnegative complete geometry")
 binding.need(list(node[12+rank:16])==[0]*(4-rank) and list(node[16+rank:20])==[0]*(4-rank),"all unused inline words")
 storage,version=memory.row(2,node[27]),memory.row(3,node[28])
 binding.need(storage[4]==(storage[3]+15)&~15 and storage[3]%8==0 and node[29]<=storage[3],"complete logical bytes, aligned capacity and offset")
 at=memory.start+storage[2];binding.need(0<=at<=len(memory.raw)-storage[4],"whole owned allocator extent")
 physical=memory.raw[at:at+storage[3]];logical=[]
 for coordinates in itertools.product(*(range(n) for n in shape)):
  address=node[29]+8*sum(i*s for i,s in zip(coordinates,strides))
  binding.need(0<=address<=len(physical)-8,"whole logical address")
  logical.append(physical[address:address+8])
 return dict(dtype="torch.float64",width=8,shape=shape,strides=strides,offset=node[29]//8,numel=count,
  storage_bytes=len(physical),physical_hex=physical.hex(),logical_hex=b"".join(logical).hex(),version=version[2],is_view=False)
def reference_value(value):
 binding.need(value is not None and set(value)=={"snapshot","identity"},"entire real actual observation")
 s,i=value["snapshot"],value["identity"];rank=len(s["shape"]);physical=bytes.fromhex(s["physical_hex"])
 binding.need(s["dtype"]=="torch.float64" and s["width"]==8 and rank<=4 and len(s["strides"])==rank and s["numel"]==math.prod(s["shape"])<=256 and s["storage_bytes"]==len(physical) and not s["is_view"],"entire bounded actual F64 value")
 binding.need(s["offset"]>=0 and s["offset"]*8<=len(physical) and all(x>=0 for x in s["strides"]),"all literal physical geometry")
 logical=[]
 for coord in itertools.product(*(range(n) for n in s["shape"])):
  offset=8*(s["offset"]+sum(c*t for c,t in zip(coord,s["strides"])))
  binding.need(0<=offset<=len(physical)-8,"actual logical byte address")
  logical.append(physical[offset:offset+8])
 binding.need(b"".join(logical).hex()==s["logical_hex"] and len(bytes.fromhex(s["logical_hex"]))==8*s["numel"],"every actual logical and physical bit")
 binding.need(i["device"]=="cpu" and i["layout"]=="torch.strided" and not i["is_view"] and not i["is_conj"] and not i["is_neg"] and i["version"]==s["version"],"whole public metadata")
 if i["grad_fn"] is None:binding.need(i["is_leaf"] and not i["retains_grad"],"independent actual leaf/gradient")
 else:binding.need(i["grad_fn"] in ("NegBackward0","PowBackward0","MulBackward0") and i["requires_grad"] and not i["is_leaf"],"actual declared differentiable operation")
class Model:
 def __init__(self,raw,Memory):
  self.Memory=Memory;m=Memory(raw);self.support={k:live_rows(m,k) for k in range(1,9)}
  binding.need(all(not self.support[k] for k in (1,3,4,5,8)) and len(self.support[7])==1,"only original descriptor support and one generator")
  self.known={};self.bindings={};self.edges={};self.saved={};self.freed=set();self.observations=[]
 def register(self,raw,name,expected,*,token=None,index=None,operation=0,parents=(),save_parent=None):
  reference_value(expected);binding.need(name not in self.known and all(p in self.known for p in parents),"new explicit graph object")
  m=self.Memory(raw);index=m.row(1,token)[6] if token is not None else index;binding.need(index is not None,"actual Tensor descriptor identity")
  node=indexed(m,index);binding.need(node[38]==node[30]==1 and node[40]>0,"complete live owned descriptor")
  binding.need(all(index!=x["index"] and node[40]!=x["incarnation"] and node[27]!=x["storage"] and node[28]!=x["version"] for x in self.known.values()),"independent Tensor, Storage, Version and incarnation")
  binding.need(node[25]==int(token is not None) and node[24]>0 and (token is None or token==node[24]) and m.row(1,node[24])[6]==index,"complete public/private retained row")
  binding.need(geometry(m,node)==expected["snapshot"],"every real gradient bit before any metadata refresh")
  binding.need((operation,expected["identity"]["grad_fn"]) in ((0,None),(6,"NegBackward0"),(51,"PowBackward0"),(3,"MulBackward0")),"explicit graph-kind model")
  self.known[name]=dict(index=index,incarnation=node[40],storage=node[27],version=node[28],storage_offset=m.row(2,node[27])[2],token=node[24],public=token is not None,expected=expected,operation=operation)
  if parents:self.edges[name]=tuple(parents)
  if save_parent is not None:
   binding.need((operation==51 and parents==(save_parent,)) or (operation==3 and parents[1]==save_parent),"exact single Saved operand")
   field=35 if operation==51 else 36;saved_token=node[field];parent=self.known[save_parent];snapshot=parent["expected"]["snapshot"]
   binding.need(saved_token>0 and saved_token>>24&255==5 and all(saved_token!=r["token"] for r in self.saved.values()),"actual new Saved capability")
   self.saved[name]=dict(token=saved_token,field=field,parent=save_parent,captured_version=snapshot["version"],offset=snapshot["offset"]*8,available=snapshot["storage_bytes"]-snapshot["offset"]*8)
 def bind(self,name,gradient):
  binding.need(name in self.known and (gradient is None or gradient in self.known),"whole private gradient relation");self.bindings[name]=gradient
 def update(self,name,expected):
  reference_value(expected);prior=self.known[name]["expected"]
  for field in ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"):
   binding.need(prior["identity"][field]==expected["identity"][field],"same actual object "+field)
  self.known[name]["expected"]=expected
 def publish(self,name,token):
  x=self.known[name];binding.need(not x["public"] and token!=0 and token!=x["token"],"fresh capability for actual private object")
  x["token"],x["public"]=token,True
 def drop(self,name):
  binding.need(self.known[name]["public"],"one actual public release");self.known[name]["public"]=False
 def release_saved(self,name):
  if name in self.saved:self.freed.add(name)
 def observe(self,n,label):
  raw=n.s.owner()["bytes"];m=self.Memory(raw);active={name for name,x in self.known.items() if x["public"]}
  while True:
   more=active|{p for child,parents in self.edges.items() if child in active for p in parents}
   more|={g for owner,g in self.bindings.items() if owner in active and g is not None}
   if more==active:break
   active=more
  graph={name:0 for name in self.known};gradients=dict(graph);saved_refs=dict(graph)
  for child,parents in self.edges.items():
   if child in active:
    for p in parents:graph[p]+=1
  for owner,g in self.bindings.items():
   if owner in active and g is not None:gradients[g]+=1
  expected={k:dict(rows) for k,rows in self.support.items()};pages,_=page_rows(m,expected)
  for child,record in self.saved.items():
   if child not in active or child in self.freed:continue
   parent=self.known[record["parent"]];token=record["token"];saved_refs[record["parent"]]+=1
   expected[5][token]=(token>>32,1,parent["storage"],parent["version"],record["captured_version"],record["offset"],record["available"],0)
  descriptors={}
  for name,item in self.known.items():
   node=indexed(m,item["index"])
   if name not in active:
    n.check("whole inactive descriptor "+label+"/"+name,node[38],0)
    binding.need(item["storage"] not in live_rows(m,2) and item["version"] not in live_rows(m,3),"fully reclaimed independent data identities")
    continue
   value=item["expected"];s,i=value["snapshot"],value["identity"];rank=len(s["shape"]);offset=s["offset"]*8
   n.check("entire actual bits/Version/layout "+label+"/"+name,geometry(m,node),s)
   binding.need(item["storage"] not in pages,"tensor data not a descriptor page")
   words=[0]*84;words[0:3]=[rank,s["numel"],(1<<63)+item["storage_offset"]+offset]
   words[4]=int(i["requires_grad"]);words[5]=item["operation"];words[8]=item["index"]
   if name in self.edges:
    parents=self.edges[name];words[6]=self.known[parents[0]]["index"];words[9]=int(self.known[parents[0]]["expected"]["identity"]["requires_grad"])
    if len(parents)==2:words[7]=self.known[parents[1]]["index"];words[10]=int(self.known[parents[1]]["expected"]["identity"]["requires_grad"])
   words[11]=graph[name] if item["operation"]==0 and i["requires_grad"] else 0
   words[12:16]=s["shape"]+[0]*(4-rank);words[16:20]=s["strides"]+[0]*(4-rank)
   words[24:31]=[item["token"],int(item["public"]),graph[name]+gradients[name],item["storage"],item["version"],offset,1]
   words[38]=1;words[40]=item["incarnation"];words[41]=int(name in self.freed);words[50]=gradients[name];words[72]=4
   if name in self.saved and name not in self.freed:record=self.saved[name];words[record["field"]]=record["token"]
   gradient=self.bindings.get(name)
   if gradient is not None:
    target=self.known[gradient];words[45],words[48],words[49]=1,target["index"],target["incarnation"]
   n.check("all84 independent graph/Saved/gradient words "+label+"/"+name,list(node),words)
   size=s["storage_bytes"];token=item["token"]
   expected[2][item["storage"]]=(item["storage"]>>32,1,item["storage_offset"],size,(size+15)&~15,1+saved_refs[name],1,0)
   expected[3][item["version"]]=(item["version"]>>32,1,s["version"],1+saved_refs[name],0,0,0,0)
   expected[1][token]=(token>>32,1,item["storage"],item["version"],offset,max(size-offset,0),item["index"],int(i["retains_grad"]))
   descriptors[name]=words
  for kind in range(1,9):n.check("whole table%d inventory: "%kind+label,live_rows(m,kind),expected[kind])
  n.check("complete native audit after every independent raw field: "+label,n.one(53)["value"],1)
  value=dict(label=label,owner_sha256=binding.sha(raw),descriptors=descriptors,live_rows={str(k):{str(t):list(v) for t,v in rows.items()} for k,rows in expected.items()})
  self.observations.append(value);return value
 def finish(self,n):
  m=self.Memory(n.s.owner()["bytes"]);expected={k:{} for k in range(1,9)};page_rows(m,expected)
  for k in range(1,9):n.check("only exact descriptor support remains in table%d"%k,live_rows(m,k),expected[k])
  for name,item in self.known.items():n.check("all declared complete descriptors released "+name,indexed(m,item["index"])[38],0)
  return dict(all84_descriptor_words_and_all8_tables_checked=True,all_Saved_Storage_Version_references_checked=True,complete_objects_reclaimed=True,observations=self.observations)

