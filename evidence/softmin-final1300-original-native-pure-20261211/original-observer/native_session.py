#!/usr/bin/env python3
"""Actual wire Session and complete physical Owner observations for fixed Softmin cases."""
import hashlib,json,math,struct
MASK=(1<<64)-1
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def packet(words,payload=b""):
 need(1<=len(words)<=8 and all(type(w)is int and 0<=w<=MASK for w in words),"one explicit complete u64 command")
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words,*([0]*(8-len(words))))+payload
def factory(shape,words,requires=0):
 need(len(shape)<=4,"rank-four factory")
 return packet((1,len(shape),requires,*shape,*([0]*(4-len(shape))),96),struct.pack("<"+"I"*len(words),*words))
def view(handle,shape,strides,offset):
 cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(strides))),offset)
 return packet((111,handle,96,80),cfg)
def public_count(raw):
 if raw==1:return 1
 if raw>>32==1 and 2<=(raw&0xffffffff)<=0xffffffff:return raw&0xffffffff
 return 0
class Physical:
 """Only complete actual Owner bytes; no process writes or HIA interpretation."""
 def __init__(self,owner,Memory):
  need(set(owner)=={"pointer","length","live","bytes"} and type(owner["bytes"])is bytes and
   owner["length"]==len(owner["bytes"]) and owner["live"]==1 and type(owner["pointer"])is int and owner["pointer"]>0,
   "complete live physical Owner")
  self.owner=owner;self.raw=owner["bytes"];self.mem=Memory(self.raw)
 def descriptor(self,index):
  m=self.mem
  need(type(index)is int and 0<index<m.q(8),"actual descriptor index")
  address=m.q(4096+(index>>8)*8)
  need(address>>63==1,"relative descriptor page")
  at=m.start+(address&((1<<63)-1))+(index&255)*672
  need(0<=at<=len(self.raw)-672,"entire84-word descriptor")
  return struct.unpack_from("<84Q",self.raw,at)
 def public(self,handle):
  tr=self.mem.row(1,handle);index=tr[6];n=self.descriptor(index)
  need(n[24]==handle and public_count(n[25])>0 and n[30]==1 and n[38]==1,
   "one actual live public Tensor, including explicitly encoded owned references")
  need(list(tr[2:5])==list(n[27:30]),"Tensor/Storage/Version/offset full identity")
  return index,n
 def origin(self,index):
  seen=set()
  while True:
   need(index not in seen,"strict acyclic Saved alias origin");seen.add(index)
   n=self.descriptor(index)
   need(n[38]==1 and n[72]==0 and n[4]==1,"actual live differentiable F32 history")
   if n[5]!=84:
    need(n[5]==20 and n[30]==0,"actual private SoftmaxBackward canonical node")
    return index
   need(n[7]==0 and n[9]==1 and n[10]==0,"alias exactly one enabled parent")
   parent=n[6];p=self.descriptor(parent)
   need(p[38]==1 and p[30]==0 and (p[79]or p[40])<(n[79]or n[40]),"strictly older private origin")
   need(all(n[i]==p[i] for i in (0,1,27,28,29,72)) and
    n[12:12+n[0]]==p[12:12+p[0]] and n[16:16+n[0]]==p[16:16+p[0]],
    "entire alias capture geometry and Storage/Version identity")
   index=parent
 def capture(self,handle):
  index,n=self.public(handle);m=self.mem
  need(n[72]==0 and n[0]<=4 and n[4]in(0,1) and n[29]%4==0,"F32 physical tensor fields")
  st=m.row(2,n[27]);ver=m.row(3,n[28])
  start=m.start+st[2];size=st[3]
  need(0<=start<=len(self.raw) and size<=len(self.raw)-start,"complete Storage extent")
  storage=self.raw[start:start+size];shape=list(n[12:12+n[0]]);strides=list(n[16:16+n[0]])
  need(n[1]==math.prod(shape),"complete logical extent")
  words=[]
  for flat in range(n[1]):
   rest=flat;off=n[29]
   for axis in range(n[0]-1,-1,-1):off+=(rest%shape[axis])*strides[axis]*4;rest//=shape[axis]
   need(0<=off<=len(storage)-4,"logical address inside actual Storage")
   words.append(struct.unpack_from("<I",storage,off)[0])
  value=dict(metadata=dict(shape=shape,strides=strides,offset=n[29]//4,version=ver[2],
   dtype="torch.float32",requires_grad=bool(n[4])),words=words)
  return value,dict(index=index,descriptor=list(n),storage_id=n[27],version_id=n[28],physical_bytes=len(storage),
   physical_sha256=sha(storage),tensor_row=list(m.row(1,handle)),storage_row=list(st),version_row=list(ver))
class Session:
 def __init__(self,state,native,row,counters,label):
  self.state=state;self.ctx=state["ctx"];self.native=native;self.row=row;self.counters=counters
  self.label=label;self.frames=[];self.handles=set();self.numeric=0;self.refusals=0;self.last_records=[]
  self.before_counts=self.ctx["life"].counts(native.owner(),self.ctx["Memory"]);self.observations=[]
 def physical(self):return Physical(self.native.owner(),self.ctx["Memory"])
 def w(self,index,off):
  need(off%8==0 and 0<=off<672,"exact descriptor offset");return self.physical().descriptor(index)[off//8]
 def node(self,h):return self.physical().public(h)[0]
 def origin(self,n):return self.physical().origin(n)
 def frame(self,label,words,expected="success",payload=b"",expected_status=None):
  self.native.phase=self.label+"/"+label;before=self.native.owner();request=packet(words,payload)
  response=self.native.exchange(request);status,records=self.ctx["wire"].parse(response);after=self.native.owner()
  need((status==0)==(expected=="success"),"fixed success/refusal phase "+self.native.phase+" status "+str(status))
  if expected!="success" and expected_status is None:
   refusal_codes={"backward-detached-alias":5,"disable-nonleaf-alias":5,"no-grad-backward-refusal":5,
    "first-alias-after-shared-consumption":10,"saved-getter-after-consumption":10,
    "held-alias-after-consumption":10,"freed-SavedTensor-refusal":10,
    "original-version-refusal":6,"other-version-refusal":6,"saved-output-version-refusal":6}
   need(label in refusal_codes,"explicit fixed reference error class to native status")
   expected_status=refusal_codes[label]
  if expected_status is not None:need(status==expected_status,"exact declared status")
  if status:
   need(records==[] and before==after,"failed native transaction returns no records and restores entire Owner dictionary")
   self.refusals+=1;self.counters["refusals"]+=1
  else:need(len(records)==1 and records[0]["opcode"]==words[0],"one complete matching response record")
  if status==0 and words[0]==141:self.counters["identity_returns"]+=words[5]
  self.last_records=records
  self.frames.append(dict(label=label,status=status,request_sha256=sha(request),response_sha256=sha(response),
   before_owner_sha256=sha(before["bytes"]),after_owner_sha256=sha(after["bytes"]),whole_owner_rollback=status!=0))
  self.counters["frames"]+=1
  return response
 def tensor(self,label,req,payload=b""):
  self.frame(label,req,payload=payload);h=self.last_records[0]["value"]
  need(h>0,"owned public Tensor result");self.handles.add(h);return h
 def factory(self,label,shape,words,requires=0):
  request=factory(shape,words,requires);return self.tensor(label,struct.unpack("<8Q",request[32:96]),request[96:])
 def shaped(self,label,shape,strides,offset,words,requires=False):
  count=math.prod(shape);span=max(1,offset+1+(sum((d-1)*s for d,s in zip(shape,strides))if count else 0))
  root=self.factory(label+"-base",[span],[words[i%len(words)]for i in range(span)])
  request=view(root,shape,strides,offset);v=self.tensor(label+"-view",struct.unpack("<8Q",request[32:96]),request[96:])
  x=self.tensor(label+"-detach",(19,v))
  if requires:self.frame(label+"-requires",(90,x,1))
  self.drop(label+"-drop-view",v);self.drop(label+"-drop-root",root);return x
 def drop(self,label,h):
  self.frame(label,(41,h));need(self.last_records[0]["value"]==1,"successful owned Tensor release")
  self.handles.discard(h)
 def cap(self,h):
  if h is None:return None
  self.frame("metadata-"+str(len(self.frames)),(13,h,0));meta=self.ctx["wire"].meta(self.last_records[0])
  self.frame("logical-"+str(len(self.frames)),(98,h,0,meta["numel"]));logical=self.last_records[0]
  value,physical=self.physical().capture(h);n=physical["descriptor"];rank=n[0]
  need(meta["rank"]==rank and meta["numel"]==n[1] and meta["shape"]==n[12:16] and meta["strides"]==n[16:20] and
   meta["storage_id"]==n[27] and meta["version_id"]==n[28] and meta["storage_offset"]==n[29] and
   meta["storage_bytes"]==physical["physical_bytes"] and meta["version"]==value["metadata"]["version"] and
   meta["requires_grad"]==n[4],"complete public metadata matches actual Owner")
  need(logical["value"]==n[1] and logical["payload"]==struct.pack("<"+"I"*len(value["words"]),*value["words"]),
   "all public logical bytes match full owned Storage")
  self.observations.append(dict(handle=h,value=value,physical=physical));self.counters["physical_reads"]+=1
  return value
 def equal(self,h,expected,label):
  actual=self.cap(h);need(actual==expected,"complete exact metadata and raw F32 words "+self.label+"/"+label)
  self.numeric+=1;self.counters["captures"]+=1
  if actual is not None:self.counters["words"]+=len(actual["words"])
  return actual
 def grad(self,h,label):
  self.frame("read-grad-"+label,(91,h));g=self.last_records[0]["value"]
  if g:self.handles.add(g);return g
  return None
 def gradients(self,x,y,a,b,expected,label):
  for name,h in(("root",x),("y",y),("alias",a),("other",b)):
   self.equal(self.grad(h,label+"-"+name)if h is not None else None,expected[name],label+"-"+name)
 def retain(self,h):
  self.frame("retain-"+str(h),(93,h));need(self.last_records[0]["value"]==1,"actual public retain hook")
 def backward(self,label,y,seed,retain,expected="success"):
  result=self.frame(label,(57,y,seed,int(retain)),expected)
  if expected=="success":need(self.last_records[0]["value"]==1,"ordinary backward completion");self.counters["backwards"]+=1
  return result
 def audit(self,label):
  self.frame(label,(53,));need(self.last_records[0]["value"]==1,"complete native Owner audit");self.counters["audits"]+=1
 def end(self):
  self.audit("audit-before-cleanup")
  for i,h in enumerate(sorted(self.handles)):self.drop("cleanup-"+str(i),h)
  self.audit("audit-final")
  terminal=self.ctx["life"].counts(self.native.owner(),self.ctx["Memory"])
  self.ctx["life"].assert_results(self.before_counts,terminal,0)
  return dict(case=self.label,frames=self.frames,observations=self.observations,captures=self.numeric,
   refusals=self.refusals,terminal_counts=terminal,complete_owner_rollback_executed=True)
def counter():return dict(frames=0,captures=0,words=0,physical_reads=0,refusals=0,backwards=0,audits=0,identity_returns=0)
