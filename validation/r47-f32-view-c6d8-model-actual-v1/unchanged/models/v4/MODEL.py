"""Full original-HIA model for ordinary F32 view graph classification.
The observed bytes are only the frame4 root Owner. Later views/leases are modeled
by executing whole current HIA constructors, never described as observed snapshots.
No compiler, native execution, SOURCE qualification or Torch is invoked.
"""
import ast,base64,hashlib,itertools,json,lzma,os,re,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
MASK=(1<<64)-1
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 b=Path(e["path"]).read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input "+e["path"]);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete create-only output");return dict(path=str(p),**pin(b))
def module(raw,path):
 m=types.ModuleType(Path(path).stem.replace(".","_"));m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def words(b):return[int.from_bytes(b[i:i+8],"little")for i in range(0,len(b),8)]
def whole_functions(runtime):
 matches=list(re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S))
 f={m[1]:m[0]for m in matches};need(len(f)==len(matches)==4460,"whole current 4460 function namespace");return f
def block(body,name):
 ms=list(re.finditer(r"^block (\w+)\([^\n]*\)\n",body,re.M));items={m[1]:body[m.start():ms[j+1].start()if j+1<len(ms)else body.rfind("end\n")]for j,m in enumerate(ms)}
 return items[name]
def make_vm(vm_raw,owner_model_raw,contracts,functions):
 need(pin(vm_raw)=={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"},"original complete VM identity")
 need(pin(owner_model_raw)=={"bytes":30908,"sha256":"65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e"},"original complete Owner adapter identity")
 donor=owner_model_raw.decode()
 adaptation=" vm_edit={\"before\":\"    elif op==\\\"buffer.len\\\":need(len(a)==1 and a[0]==1 and typ==\\\"usize\\\",\\\"exact whole modeled state buffer\\\");v=len(self.memory)\\n\",\"after\":\"    elif op==\\\"buffer.len\\\":\\n     need(len(a)==1 and typ==\\\"usize\\\" and types[aa]in(\\\"mutbuf\\\",\\\"readbuf\\\"),\\\"exact whole typed buffer length\\\")\\n     if types[aa]==\\\"mutbuf\\\":\\n      need(a[0]==1,\\\"whole modeled state buffer\\\");v=len(self.memory)\\n     else:\\n      need(a[0]==2 and isinstance(self.request_body,bytes),\\\"whole modeled immutable request buffer\\\");v=len(self.request_body)\\n\\n\"}\n vm_text=vm_raw.decode();need(vm_text.count(vm_edit[\"before\"])==1,\"one typed readbuf model extension\")\n vm_derived=vm_text.replace(vm_edit[\"before\"],vm_edit[\"after\"],1)\n need(vm_derived.count(vm_edit[\"after\"])==1 and vm_derived.replace(vm_edit[\"after\"],vm_edit[\"before\"],1)==vm_text,\"whole model extension inverse\")\n vm_output_edits=json.loads(\"[{\\\"before\\\":\\\"    if line.startswith(\\\\\\\"_ = buffer.\\\\\\\"):\\\\n     em=re.fullmatch(r\\\\\\\"_ = buffer\\\\\\\\.(store|fill_range)\\\\\\\\(([^)]*)\\\\\\\\)\\\\\\\",line);need(em is not None,\\\\\\\"modeled exact byte write\\\\\\\")\\\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]==1 and types[names[0]]==\\\\\\\"mutbuf\\\\\\\",\\\\\\\"whole state write buffer\\\\\\\")\\\\n     if em[1]==\\\\\\\"store\\\\\\\":\\\\n      need(len(a)==3 and types[names[1]]==\\\\\\\"usize\\\\\\\" and types[names[2]]==\\\\\\\"u8\\\\\\\",\\\\\\\"byte store signature\\\\\\\")\\\\n      need(0<=a[1]<len(self.memory) and 0<=a[2]<=255,\\\\\\\"byte store bounds\\\\\\\");self.memory[a[1]]=a[2]\\\\n     else:\\\\n      need(len(a)==4 and types[names[1]]==\\\\\\\"usize\\\\\\\" and types[names[2]]==\\\\\\\"usize\\\\\\\" and types[names[3]]==\\\\\\\"u8\\\\\\\",\\\\\\\"byte fill signature\\\\\\\")\\\\n      need(0<=a[1]<=len(self.memory) and 0<=a[2]<=len(self.memory)-a[1] and 0<=a[3]<=255,\\\\\\\"byte fill bounds\\\\\\\");self.memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\\\n     continue\\\\n\\\",\\\"after\\\":\\\"    if line.startswith(\\\\\\\"_ = buffer.\\\\\\\"):\\\\n     em=re.fullmatch(r\\\\\\\"_ = buffer\\\\\\\\.(store|fill_range)\\\\\\\\(([^)]*)\\\\\\\\)\\\\\\\",line);need(em is not None,\\\\\\\"modeled exact byte write\\\\\\\")\\\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]in(1,3)and types[names[0]]==\\\\\\\"mutbuf\\\\\\\",\\\\\\\"whole modeled state or output write buffer\\\\\\\");memory=self.memory if a[0]==1 else self.output\\\\n     if em[1]==\\\\\\\"store\\\\\\\":\\\\n      need(len(a)==3 and types[names[1]]==\\\\\\\"usize\\\\\\\" and types[names[2]]==\\\\\\\"u8\\\\\\\",\\\\\\\"byte store signature\\\\\\\")\\\\n      need(0<=a[1]<len(memory) and 0<=a[2]<=255,\\\\\\\"byte store bounds\\\\\\\");memory[a[1]]=a[2]\\\\n     else:\\\\n      need(len(a)==4 and types[names[1]]==\\\\\\\"usize\\\\\\\" and types[names[2]]==\\\\\\\"usize\\\\\\\" and types[names[3]]==\\\\\\\"u8\\\\\\\",\\\\\\\"byte fill signature\\\\\\\")\\\\n      need(0<=a[1]<=len(memory) and 0<=a[2]<=len(memory)-a[1] and 0<=a[3]<=255,\\\\\\\"byte fill bounds\\\\\\\");memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\\\n     continue\\\\n\\\"},{\\\"before\\\":\\\"    elif op==\\\\\\\"buffer.load\\\\\\\":\\\\n     need(typ==\\\\\\\"u8\\\\\\\" and len(a)==2 and types[split(aa)[0]]==\\\\\\\"mutbuf\\\\\\\" and types[split(aa)[1]]==\\\\\\\"usize\\\\\\\",\\\\\\\"exact u8 buffer read signature\\\\\\\")\\\\n     at=a[1];need(type(at)is int and 0<=at<len(self.memory),\\\\\\\"actual buffer byte range\\\\\\\")\\\\n     v=self.memory[at];self.reads+=1\\\\n\\\",\\\"after\\\":\\\"    elif op==\\\\\\\"buffer.load\\\\\\\":\\\\n     need(typ==\\\\\\\"u8\\\\\\\" and len(a)==2 and types[split(aa)[0]]==\\\\\\\"mutbuf\\\\\\\" and types[split(aa)[1]]==\\\\\\\"usize\\\\\\\",\\\\\\\"exact u8 buffer read signature\\\\\\\")\\\\n     need(a[0]in(1,3),\\\\\\\"known modeled mutable read buffer\\\\\\\");memory=self.memory if a[0]==1 else self.output\\\\n     at=a[1];need(type(at)is int and 0<=at<len(memory),\\\\\\\"actual buffer byte range\\\\\\\")\\\\n     v=memory[at];self.reads+=1\\\\n\\\"},{\\\"before\\\":\\\"      need(a[0]==1,\\\\\\\"whole modeled state buffer\\\\\\\");v=len(self.memory)\\\\n\\\",\\\"after\\\":\\\"      need(a[0]in(1,3),\\\\\\\"whole modeled state or output buffer\\\\\\\");v=len(self.memory if a[0]==1 else self.output)\\\\n\\\"}]\")\n for ve in vm_output_edits:\n  need(vm_derived.count(ve[\"before\"])==1,\"one exact output buffer model edit\");vm_derived=vm_derived.replace(ve[\"before\"],ve[\"after\"],1)\n vm_back=vm_derived\n for ve in reversed(vm_output_edits):\n  need(vm_back.count(ve[\"after\"])==1,\"unique output model inverse\");vm_back=vm_back.replace(ve[\"after\"],ve[\"before\"],1)\n need(vm_back==vm_text.replace(vm_edit[\"before\"],vm_edit[\"after\"],1),\"whole output model inverse\")\n"
 need(donor.count(adaptation)==1,"whole existing four buffer edits")
 vm_edit={"before":"    elif op==\"buffer.len\":need(len(a)==1 and a[0]==1 and typ==\"usize\",\"exact whole modeled state buffer\");v=len(self.memory)\n","after":"    elif op==\"buffer.len\":\n     need(len(a)==1 and typ==\"usize\" and types[aa]in(\"mutbuf\",\"readbuf\"),\"exact whole typed buffer length\")\n     if types[aa]==\"mutbuf\":\n      need(a[0]==1,\"whole modeled state buffer\");v=len(self.memory)\n     else:\n      need(a[0]==2 and isinstance(self.request_body,bytes),\"whole modeled immutable request buffer\");v=len(self.request_body)\n\n"}
 vm_text=vm_raw.decode();need(vm_text.count(vm_edit["before"])==1,"one typed readbuf model extension")
 vm_derived=vm_text.replace(vm_edit["before"],vm_edit["after"],1)
 need(vm_derived.count(vm_edit["after"])==1 and vm_derived.replace(vm_edit["after"],vm_edit["before"],1)==vm_text,"whole model extension inverse")
 vm_output_edits=json.loads("[{\"before\":\"    if line.startswith(\\\"_ = buffer.\\\"):\\n     em=re.fullmatch(r\\\"_ = buffer\\\\.(store|fill_range)\\\\(([^)]*)\\\\)\\\",line);need(em is not None,\\\"modeled exact byte write\\\")\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]==1 and types[names[0]]==\\\"mutbuf\\\",\\\"whole state write buffer\\\")\\n     if em[1]==\\\"store\\\":\\n      need(len(a)==3 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"u8\\\",\\\"byte store signature\\\")\\n      need(0<=a[1]<len(self.memory) and 0<=a[2]<=255,\\\"byte store bounds\\\");self.memory[a[1]]=a[2]\\n     else:\\n      need(len(a)==4 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"usize\\\" and types[names[3]]==\\\"u8\\\",\\\"byte fill signature\\\")\\n      need(0<=a[1]<=len(self.memory) and 0<=a[2]<=len(self.memory)-a[1] and 0<=a[3]<=255,\\\"byte fill bounds\\\");self.memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\n     continue\\n\",\"after\":\"    if line.startswith(\\\"_ = buffer.\\\"):\\n     em=re.fullmatch(r\\\"_ = buffer\\\\.(store|fill_range)\\\\(([^)]*)\\\\)\\\",line);need(em is not None,\\\"modeled exact byte write\\\")\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]in(1,3)and types[names[0]]==\\\"mutbuf\\\",\\\"whole modeled state or output write buffer\\\");memory=self.memory if a[0]==1 else self.output\\n     if em[1]==\\\"store\\\":\\n      need(len(a)==3 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"u8\\\",\\\"byte store signature\\\")\\n      need(0<=a[1]<len(memory) and 0<=a[2]<=255,\\\"byte store bounds\\\");memory[a[1]]=a[2]\\n     else:\\n      need(len(a)==4 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"usize\\\" and types[names[3]]==\\\"u8\\\",\\\"byte fill signature\\\")\\n      need(0<=a[1]<=len(memory) and 0<=a[2]<=len(memory)-a[1] and 0<=a[3]<=255,\\\"byte fill bounds\\\");memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\n     continue\\n\"},{\"before\":\"    elif op==\\\"buffer.load\\\":\\n     need(typ==\\\"u8\\\" and len(a)==2 and types[split(aa)[0]]==\\\"mutbuf\\\" and types[split(aa)[1]]==\\\"usize\\\",\\\"exact u8 buffer read signature\\\")\\n     at=a[1];need(type(at)is int and 0<=at<len(self.memory),\\\"actual buffer byte range\\\")\\n     v=self.memory[at];self.reads+=1\\n\",\"after\":\"    elif op==\\\"buffer.load\\\":\\n     need(typ==\\\"u8\\\" and len(a)==2 and types[split(aa)[0]]==\\\"mutbuf\\\" and types[split(aa)[1]]==\\\"usize\\\",\\\"exact u8 buffer read signature\\\")\\n     need(a[0]in(1,3),\\\"known modeled mutable read buffer\\\");memory=self.memory if a[0]==1 else self.output\\n     at=a[1];need(type(at)is int and 0<=at<len(memory),\\\"actual buffer byte range\\\")\\n     v=memory[at];self.reads+=1\\n\"},{\"before\":\"      need(a[0]==1,\\\"whole modeled state buffer\\\");v=len(self.memory)\\n\",\"after\":\"      need(a[0]in(1,3),\\\"whole modeled state or output buffer\\\");v=len(self.memory if a[0]==1 else self.output)\\n\"}]")
 for ve in vm_output_edits:
  need(vm_derived.count(ve["before"])==1,"one exact output buffer model edit");vm_derived=vm_derived.replace(ve["before"],ve["after"],1)
 vm_back=vm_derived
 for ve in reversed(vm_output_edits):
  need(vm_back.count(ve["after"])==1,"unique output model inverse");vm_back=vm_back.replace(ve["after"],ve["before"],1)
 need(vm_back==vm_text.replace(vm_edit["before"],vm_edit["after"],1),"whole output model inverse")

 eligibility_before='  if name=="getw" or name.startswith("r43_local_getw_") or name=="selfmul_getw_capacity_pub4_v1":\n'
 eligibility_after='  if name in self.canonical_getw_names:\n'
 need(vm_derived.count(eligibility_before)==1,"unique fixed primitive eligibility condition")
 vm_derived=vm_derived.replace(eligibility_before,eligibility_after,1)
 byte_before='     v=memory[at];self.reads+=1\n'
 byte_after='     v=memory[at];self.reads+=1;self.read_trace.append(("byte",a[0],at,v))\n'
 need(vm_derived.count(byte_before)==1,"unique complete byte read instrumentation")
 vm_derived=vm_derived.replace(byte_before,byte_after,1)
 so_before='  if name=="so_uget":\n'
 so_after='  if name=="so_uget" and len(args)==2 and args[0]==1 and type(args[1])is int and 0<=args[1] and 139264+args[1]<=len(self.memory)-8:\n'
 need(vm_derived.count(so_before)==1,"single exact owner primitive guard")
 vm_derived=vm_derived.replace(so_before,so_after,1)
 exact_edits=[vm_edit,*vm_output_edits,dict(before=eligibility_before,after=eligibility_after),dict(before=byte_before,after=byte_after),dict(before=so_before,after=so_after)]
 offset_edits=[];t=vm_raw.decode()
 for e in exact_edits:
  need(t.count(e["before"])==1,"single complete VM edit");at=t.index(e["before"])
  offset_edits.append(dict(offset=at,**e));t=t[:at]+e["after"]+t[at+len(e["before"]):]
 need(t==vm_derived,"all VM edits generate exact derived source")
 for e in reversed(offset_edits):
  at=e["offset"];need(t[at:at+len(e["after"])]==e["after"],"exact VM inverse offset")
  t=t[:at]+e["before"]+t[at+len(e["after"]):]
 need(t==vm_raw.decode(),"complete original VM restored")
 C=types.ModuleType("_view_exact_owner_model");exec(compile(vm_derived,"SOURCE_MODEL.view-derived.py","exec"),C.__dict__)
 canonical_names=frozenset(name for name,body in functions.items()if(name=="getw"or name.startswith("r43_local_getw_")or name=="selfmul_getw_capacity_pub4_v1")and pin(re.sub(r"^fn \w+\(","fn getw(",body,count=1).encode())==C.PRIMITIVES["getw"])
 need("getw"in canonical_names,"complete canonical getw remains original")
 getr=contracts["functions"]["getr"]
 class VM(C.VM):
  def __init__(self,functions,owner,request_body):
   super().__init__(functions,owner);self.request_body=request_body;self.request_reads=[];self.output=bytearray(4096);self.depth=0;self.stack=[]
  def node_pointer(self,node):
   need(type(node)is int and 0<=node<65536,"bounded descriptor page address")
   pointer=(self.get(4096+(node>>8)*8)+(node&255)*672)&C.MASK
   physical=self.address(pointer);need(0<=physical<=len(self.memory)-672,"complete descriptor address")
   return pointer
  def call(self,name,args):
   if name in self.canonical_getw_names and args[0]==3:
    canonical=re.sub(r"^fn \w+\(","fn getw(",self.functions[name],count=1)
    need(pin(canonical.encode())==C.PRIMITIVES["getw"]and len(args)==2,"whole fixed output read primitive")
    at=args[1];need(type(at)is int and 0<=at<=len(self.output)-8,"whole output u64 read range")
    self.calls[name]=self.calls.get(name,0)+1
    return int.from_bytes(self.output[at:at+8],"little")
   if name=="getr":
    need(self.functions[name]==getr["whole_utf8"] and len(args)==2 and args[0]==2,"exact readonly request primitive")
    at=args[1];need(type(at)is int and 0<=at<=len(self.request_body)-8,"whole request u64 range")
    self.calls[name]=self.calls.get(name,0)+1;self.request_reads.append(at)
    return int.from_bytes(self.request_body[at:at+8],"little")
   self.depth+=1;self.stack.append(name)
   try:
    need(self.depth<100,"bounded real HIA call depth")
    return super().call(name,args)
   except BaseException as error:
    if not hasattr(error,"hia_stack"):error.hia_stack=list(self.stack)
    raise
   finally:self.stack.pop();self.depth-=1

 class TraceVM(VM):
  def __init__(self,functions,owner,request_body=b""):
   self.canonical_getw_names=canonical_names;self.read_trace=[];self.call_trace=[]
   super().__init__(functions,owner,request_body)
  def physical(self,at):
   value=super().physical(at);self.read_trace.append(("u64",1,at,value));return value
  def call(self,name,args):
   self.call_trace.append(("enter",name,list(args)))
   try:
    value=super().call(name,args)
    self.call_trace.append(("return",name,value));return value
   except BaseException as error:
    self.call_trace.append(("raise",name,type(error).__name__,str(error)));raise
  def reset_observation(self):
   self.calls={};self.steps=0;self.reads=0;self.read_trace=[];self.call_trace=[];self.request_reads=[];self.output=bytearray(4096)
 inverse=dict(schema="r47.view-model.exact-original-VM-projection.v1",before=dict(**pin(vm_raw),whole_utf8=vm_raw.decode()),after=dict(**pin(vm_derived.encode()),whole_utf8=vm_derived),edits=offset_edits,donor_buffer_edit_span=adaptation,donor_subclass=" class VM(C.VM):\n  def __init__(self,functions,owner,request_body):\n   super().__init__(functions,owner);self.request_body=request_body;self.request_reads=[];self.output=bytearray(4096);self.depth=0;self.stack=[]\n  def node_pointer(self,node):\n   need(type(node)is int and 0<=node<65536,\"bounded descriptor page address\")\n   pointer=(self.get(4096+(node>>8)*8)+(node&255)*672)&C.MASK\n   physical=self.address(pointer);need(0<=physical<=len(self.memory)-672,\"complete descriptor address\")\n   return pointer\n  def call(self,name,args):\n   if(name==\"getw\"or name.startswith(\"r43_local_getw_\")or name==\"selfmul_getw_capacity_pub4_v1\")and args[0]==3:\n    canonical=re.sub(r\"^fn \\w+\\(\",\"fn getw(\",self.functions[name],count=1)\n    need(pin(canonical.encode())==C.PRIMITIVES[\"getw\"]and len(args)==2,\"whole fixed output read primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.output)-8,\"whole output u64 read range\")\n    self.calls[name]=self.calls.get(name,0)+1\n    return int.from_bytes(self.output[at:at+8],\"little\")\n   if name==\"getr\":\n    need(self.functions[name]==getr[\"whole_utf8\"] and len(args)==2 and args[0]==2,\"exact readonly request primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.request_body)-8,\"whole request u64 range\")\n    self.calls[name]=self.calls.get(name,0)+1;self.request_reads.append(at)\n    return int.from_bytes(self.request_body[at:at+8],\"little\")\n   self.depth+=1;self.stack.append(name)\n   try:\n    need(self.depth<100,\"bounded real HIA call depth\")\n    return super().call(name,args)\n   except BaseException as error:\n    if not hasattr(error,\"hia_stack\"):error.hia_stack=list(self.stack)\n    raise\n   finally:self.stack.pop();self.depth-=1\n",subclass_projection={"before":{"whole_utf8":" class VM(C.VM):\n  def __init__(self,functions,owner,request_body):\n   super().__init__(functions,owner);self.request_body=request_body;self.request_reads=[];self.output=bytearray(4096);self.depth=0;self.stack=[]\n  def node_pointer(self,node):\n   need(type(node)is int and 0<=node<65536,\"bounded descriptor page address\")\n   pointer=(self.get(4096+(node>>8)*8)+(node&255)*672)&C.MASK\n   physical=self.address(pointer);need(0<=physical<=len(self.memory)-672,\"complete descriptor address\")\n   return pointer\n  def call(self,name,args):\n   if(name==\"getw\"or name.startswith(\"r43_local_getw_\")or name==\"selfmul_getw_capacity_pub4_v1\")and args[0]==3:\n    canonical=re.sub(r\"^fn \\w+\\(\",\"fn getw(\",self.functions[name],count=1)\n    need(pin(canonical.encode())==C.PRIMITIVES[\"getw\"]and len(args)==2,\"whole fixed output read primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.output)-8,\"whole output u64 read range\")\n    self.calls[name]=self.calls.get(name,0)+1\n    return int.from_bytes(self.output[at:at+8],\"little\")\n   if name==\"getr\":\n    need(self.functions[name]==getr[\"whole_utf8\"] and len(args)==2 and args[0]==2,\"exact readonly request primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.request_body)-8,\"whole request u64 range\")\n    self.calls[name]=self.calls.get(name,0)+1;self.request_reads.append(at)\n    return int.from_bytes(self.request_body[at:at+8],\"little\")\n   self.depth+=1;self.stack.append(name)\n   try:\n    need(self.depth<100,\"bounded real HIA call depth\")\n    return super().call(name,args)\n   except BaseException as error:\n    if not hasattr(error,\"hia_stack\"):error.hia_stack=list(self.stack)\n    raise\n   finally:self.stack.pop();self.depth-=1\n","bytes":1699,"sha256":"015de84b60cfb7fb91e0aa47af80ca4a9e69bb04c8bc3a32532fa7c6cb724546"},"after":{"whole_utf8":" class VM(C.VM):\n  def __init__(self,functions,owner,request_body):\n   super().__init__(functions,owner);self.request_body=request_body;self.request_reads=[];self.output=bytearray(4096);self.depth=0;self.stack=[]\n  def node_pointer(self,node):\n   need(type(node)is int and 0<=node<65536,\"bounded descriptor page address\")\n   pointer=(self.get(4096+(node>>8)*8)+(node&255)*672)&C.MASK\n   physical=self.address(pointer);need(0<=physical<=len(self.memory)-672,\"complete descriptor address\")\n   return pointer\n  def call(self,name,args):\n   if name in self.canonical_getw_names and args[0]==3:\n    canonical=re.sub(r\"^fn \\w+\\(\",\"fn getw(\",self.functions[name],count=1)\n    need(pin(canonical.encode())==C.PRIMITIVES[\"getw\"]and len(args)==2,\"whole fixed output read primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.output)-8,\"whole output u64 read range\")\n    self.calls[name]=self.calls.get(name,0)+1\n    return int.from_bytes(self.output[at:at+8],\"little\")\n   if name==\"getr\":\n    need(self.functions[name]==getr[\"whole_utf8\"] and len(args)==2 and args[0]==2,\"exact readonly request primitive\")\n    at=args[1];need(type(at)is int and 0<=at<=len(self.request_body)-8,\"whole request u64 range\")\n    self.calls[name]=self.calls.get(name,0)+1;self.request_reads.append(at)\n    return int.from_bytes(self.request_body[at:at+8],\"little\")\n   self.depth+=1;self.stack.append(name)\n   try:\n    need(self.depth<100,\"bounded real HIA call depth\")\n    return super().call(name,args)\n   except BaseException as error:\n    if not hasattr(error,\"hia_stack\"):error.hia_stack=list(self.stack)\n    raise\n   finally:self.stack.pop();self.depth-=1\n","bytes":1643,"sha256":"a8da1ed7ab97db3248a4904ee027ebb03f8213c75cbfce90bba31ce9de12cdce"},"edits":[{"offset":537,"before":"if(name==\"getw\"or name.startswith(\"r43_local_getw_\")or name==\"selfmul_getw_capacity_pub4_v1\")and args[0]==3:","after":"if name in self.canonical_getw_names and args[0]==3:"}]},canonical_getw_names=sorted(canonical_names),whitelist_original=C.PRIMITIVES,ordinary_forwarders_execute_complete_HIA=True,original_class_module_unmodified=True)
 return TraceVM,inverse

def verify(q,proof,progress):
 runtime=read(q["runtime"]);S=json.loads(read(q["spec"]));F=whole_functions(runtime.decode())
 need(pin(runtime)==S["parent_runtime"],"exact c310 runtime")
 need(read(q["index"])==read(q["prepared_index"]),"original complete c310 index")
 T=module(read(q["transform"]),q["transform"]["path"]);after_runtime=T.apply_runtime(runtime,S)
 G=whole_functions(after_runtime.decode())
 changed={n for n in F if F[n]!=G[n]};need(changed=={r["name"]for r in S["functions"]},"only exact two product functions")
 need(T.apply_runtime(after_runtime,S,reverse=True)==runtime,"whole runtime inverse")
 contracts=json.loads(read(q["contracts"]))
 for n,e in contracts["functions"].items():need(F[n]==e["whole_utf8"]and pin(F[n].encode())=={k:e[k]for k in("bytes","sha256")},"actual whole contract "+n)
 raw=lzma.decompress(read(q["root_owner"]));need(pin(raw)==q["root_owner_decoded"],"original complete root snapshot")
 census=json.loads(read(q["root_census"]));need(census["frame"]==4 and census["next_node"]==2 and census["slots"]==64,"observed root frame4 only")
 VM,inverse=make_vm(read(q["vm"]),read(q["owner_adapter"]),contracts,F)
 proof["model_projection"]=inverse;proof["parent_runtime"]=pin(runtime);proof["candidate_runtime"]=pin(after_runtime);proof["observed_root"]=dict(identity=pin(raw),census=census)
 proof["states"]={};proof["records"]=[];proof["call_helpers"]={};all_calls=set()
 def state(memory):
  bb=bytes(memory);p=pin(bb);k=p["sha256"]
  if k not in proof["states"]:proof["states"][k]=dict(**p,whole_hex=bb.hex())
  return p
 def observation(v):
  return dict(state=state(v.memory),output=bytes(v.output).hex(),calls=dict(v.calls),steps=v.steps,reads=v.reads,read_trace=list(v.read_trace),call_trace=list(v.call_trace),request_reads=list(v.request_reads))
 def invoke(label,v,name,args):
  v.reset_observation();before=state(v.memory);error=None;answer=None
  try:answer=v.call(name,args)
  except BaseException as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",[]))
  rec=dict(label=label,target=name,args=args,before=before,answer=answer,error=error,**observation(v));proof["records"].append(rec);all_calls.update(v.calls)
  if error:raise AssertionError(label+" complete HIA failed: "+str(error))
  return answer,rec
 def same(a,b,label):
  keys=("answer","error","state","output","calls","steps","reads","read_trace","call_trace","request_reads")
  need(all(a[k]==b[k]for k in keys),label+" original/candidate full state and execution equality")
 c=VM(F,raw);tables={};nodes={}
 for kind in range(1,9):
  rows={}
  for ix in range(1,c.slots+1):
   at=128+((kind-1)*c.slots+ix-1)*64;ws=[c.get(at+8*j,True)for j in range(8)]
   if ws[1]==1:rows[str((ws[0]<<32)|(kind<<24)|ix)]=ws
  tables[str(kind)]=rows
 for node in range(1,c.end):
  at=c.node_pointer(node);ws=[c.get(at+8*j)for j in range(84)]
  if ws[38]==1:nodes[str(node)]=ws
 need(tables==census["all_eight_live_tables"]and nodes==census["all_live_descriptors84"],"all observed eight tables and all84 words")
 progress("so-uget-complete-wrap-and-trap-boundaries")
 rawname="_model_raw_owner_read";source=F["so_uget"]
 need(source==contracts["functions"]["so_uget"]["whole_utf8"],"original complete owner reader")
 rawbody=source.replace("fn so_uget(","fn "+rawname+"(",1)
 need(rawbody.replace("fn "+rawname+"(","fn so_uget(",1)==source,"whole read-model name-only inverse")
 primitive_ns=dict(F,**{rawname:rawbody});primitive_rows=[]
 def expanded(trace):
  out=[]
  for kind,buf,at,value in trace:
   if kind=="u64":out.extend(("byte",buf,(at+j)&MASK,(value>>(8*j))&255)for j in range(8))
   else:out.append((kind,buf,at,value))
  return out
 for buffer_id in(1,3):
  extent=len(raw)if buffer_id==1 else 4096
  positions=[0,1,7,8,139263,139264,139280,extent-9,extent-8,*range(extent-7,extent+2),MASK-7,MASK]
  positions=list(dict.fromkeys(positions))
  for target_at in positions:
   offset=(target_at-139264)&MASK;pair=[];changes=[]
   for target in("so_uget",rawname):
    v=VM(primitive_ns,raw);memory=v.memory if buffer_id==1 else v.output
    for j in range(8):
     at=(target_at+j)&MASK
     if at<len(memory):memory[at]=(j*29+7)&255
    snapshot=(bytes(v.memory),bytes(v.output));v.reset_observation()
    if buffer_id==3:
     for j in range(8):
      at=(target_at+j)&MASK
      if at<len(v.output):v.output[at]=(j*29+7)&255
     snapshot=(bytes(v.memory),bytes(v.output))
    value=None;error=None
    try:value=v.call(target,[buffer_id,offset])
    except AssertionError as e:error=dict(type=type(e).__name__,message=str(e))
    need((bytes(v.memory),bytes(v.output))==snapshot,"owner reader never writes")
    pair.append(dict(value=value,error=error,steps=v.steps,reads=v.reads,expanded_reads=expanded(v.read_trace),calls=v.calls))
   need(pair[0]["value"]==pair[1]["value"]and pair[0]["error"]==pair[1]["error"],"whole primitive/fallback return and original trap equality")
   need(pair[0]["expanded_reads"]==pair[1]["expanded_reads"],"every little-endian byte and trap-prefix read equal")
   fast=buffer_id==1 and 139264+offset<=len(raw)-8
   need(pair[0]["steps"]+(19 if fast else 0)==pair[1]["steps"],"exact full original nineteen-block accounting")
   need(pair[0]["reads"]==(1 if fast else pair[1]["reads"]),"exact existing aggregate-read counter or complete byte fallback")
   if target_at<=extent-8:need(pair[0]["value"]==int.from_bytes(bytes((j*29+7)&255 for j in range(8)),"little"),"independent eight-byte oracle")
   else:need(pair[0]["error"]is not None,"actual complete byte range refusal")
   primitive_rows.append(dict(buffer=buffer_id,offset=offset,first_physical=target_at,explicit_byte_pattern=[(j*29+7)&255 for j in range(8)],before_after=pair,fast_abstracted=fast))
 proof["owner_reader_boundary"]=dict(original=contracts["functions"]["so_uget"],name_only_after=dict(whole_utf8=rawbody,**pin(rawbody.encode())),states=primitive_rows,original_whitelist_unchanged=True,partial_or_wrapping_or_output_uses_complete_HIA=True)
 wire=json.loads(read(q["wire"]));frame=next(x for x in wire if x["frame"]==19)
 request=b"".join(int(w).to_bytes(8,"little")for w in frame["request_words"])
 need(pin(request)==dict(bytes=112,sha256="7f2f44014cebf199de3bfd420420f59d8f51741dfa578d241f85d0c52d1ad039"),"exact failed original frame19 request")
 need(request[:8]==b"HTOWNR01"and request[16:24]==b"HTINSP01"and frame["status"]==7,"actual failure endpoint")
 readbuf=request[16:];proof["actual_request19"]=dict(**pin(request),whole_hex=request.hex())
 base_states=[];positive=[]
 def query(label,functions,owner,handle,action=0,index=0,actual=False):
  rq=bytearray(readbuf)
  for at,value in((40,handle),(56,action),(64,index)):rq[at:at+8]=value.to_bytes(8,"little")
  if actual:need(bytes(rq)==readbuf,"unmodified failed request body")
  v=VM(functions,owner,bytes(rq));floor=int.from_bytes(v.memory[8:16],"little")
  answer,rec=invoke(label,v,"native_f32_owned_graph_query_r46_v1",[2,3,1,1,32,0,floor]);ws=words(bytes(v.output[:112]))
  rec["query_words"]=ws;rec["request_body"]=bytes(rq).hex();return v,ws,rec
 progress("construct-and-full-query")
 for shape in((4,),(2,2),(1,2,2),(1,1,2,2)):
  constructed=[]
  for role,functions in(("before",F),("after",G)):
   v=VM(functions,raw)
   for j,dim in enumerate(shape):v.word(128+8*j,dim)
   node,r1=invoke("construct-"+str(shape)+"-"+role,v,"view",[1,1,len(shape),128]);need(node==2,"original view allocated node2")
   handle,r2=invoke("publish-"+str(shape)+"-"+role,v,"publish_tensor",[1,node]);need(handle==4311744514,"original public view handle")
   ptr=v.node_pointer(node)
   need(v.get(ptr)==len(shape)and v.get(ptr+40)==16 and v.get(ptr+576)==0 and v.get(ptr+184)==0,"real ordinary F32 kind16 descriptor")
   need(v.get(ptr+48)==1 and v.get(ptr+32)==1,"real root parent and requires-grad")
   need(v.get(0)==0,"real construction status")
   constructed.append((bytes(v.memory),r1,r2))
  need(constructed[0][0]==constructed[1][0],"whole construction equal")
  same(constructed[0][1],constructed[1][1],"view original construction");same(constructed[0][2],constructed[1][2],"view publish")
  owner=constructed[0][0];base_states.append(owner)
  old,ow,orr=query("original-query-"+str(shape),F,owner,handle,actual=True)
  new,nw,nrr=query("candidate-query-"+str(shape),G,owner,handle,actual=True)
  need(ow[:4]==[96,7,0,0]and int.from_bytes(old.memory[:8],"little")==7,"original ordinary view query rejects7")
  need(nw[:5]==[96,0,43,80,2]and nw[6]==2 and nw[9:12]==[16,16,1],"new ordinary ViewBackward0 one logical edge")
  need(int.from_bytes(new.memory[:8],"little")==0 and nw[5]!=0,"candidate whole lease success")
  parent,pw,pr=query("candidate-parent-"+str(shape),G,bytes(new.memory),nw[5],1,0)
  need(pw[:5]==[96,0,49,80,2]and pw[6]==1 and pw[9:12]==[0,1,0],"complete parent edge is root AccumulateGrad")
  bad,bw,br=query("candidate-out-of-range-parent-"+str(shape),G,bytes(parent.memory),nw[5],1,1)
  need(bw[:4]==[96,7,0,0]and bytes(bad.memory[8:])==bytes(parent.memory[8:]),"out-of-range edge rejects atomically")
  positive.append(dict(shape=list(shape),view_node=2,public_handle=handle,view_class=43,view_arity=1,parent_node=1,parent_class=49))
 proof["positive_views"]=positive
 progress("out-of-domain-full-query")
 owner=base_states[0]
 mutations=[("origin-other",184,1),("rank5",0,5),("rank65",0,65),("dtype1",576,1),("dtype4",576,4),("requires2",32,2),("not-live",304,0),("birth0",320,0)]
 negatives=[]
 for label,offset,value in mutations:
  v=VM(F,owner);at=v.node_pointer(2);v.word(at+offset,value);mutated=bytes(v.memory)
  a,aw,ar=query("old-negative-"+label,F,mutated,4311744514)
  b,bw,br=query("new-negative-"+label,G,mutated,4311744514)
  same(ar,br,"complete negative "+label);need(aw[1]!=0,"negative original refusal "+label)
  need(bytes(a.memory[8:])==mutated[8:]and bytes(b.memory[8:])==mutated[8:],"negative no data/state writes "+label)
  negatives.append(dict(label=label,offset=offset,value=value,status=aw[1]))
 proof["atomic_negatives"]=negatives
 progress("complete-classifier-boundaries")
 cname="capacity_graph_classification_shared_r46_v1";boundary=[];new_cases=0;squeeze_cases=0
 for dtype,rank,origin,rebased in itertools.product((0,1,4,5,6,7,8,13,14,17,18,MASK),(0,1,3,4,5,64,65,MASK),(0,1,65580,65581,MASK),(False,True)):
  args=[1,2,16,dtype,origin,rebased,rank];a=VM(F,owner);b=VM(G,owner)
  a.reset_observation();b.reset_observation();av=a.call(cname,args);bv=b.call(cname,args);all_calls.update(a.calls);all_calls.update(b.calls)
  selected=dtype==0 and rank<=4 and origin==0
  expected=(43,16,0)if selected else av
  need(bv==expected,"complete classifier exact domain result")
  need(bytes(a.memory)==owner==bytes(b.memory),"complete classifier read-only")
  need(a.calls==b.calls and a.steps==b.steps and a.reads==b.reads and a.read_trace==b.read_trace,"complete classifier same primitive reads and calls")
  if selected:need(av==(0,0,0),"exact original missing domain");new_cases+=1
  if dtype==0 and rank==3 and origin==65581:need(av==bv==(40,16,0),"existing SqueezeBackward1 unchanged");squeeze_cases+=1
  boundary.append(dict(args=args,before=av,after=bv,steps=a.steps,reads=a.reads,calls=a.calls,read_trace=a.read_trace))
 proof["classifier_boundaries"]=boundary
 progress("arity-prefix-boundaries")
 qname="native_f32_owned_graph_query_r46_v1";projected=[]
 for role,namespace in(("before",F),("after",G)):
  original=block(namespace[qname],"real_graph_payload_lease")
  cut='  real_graph_payload_lease_x37:u64 = call(rpl_s,rpl_node) {"function":"dptr"}\n'
  need(original.count(cut)==1,"unique actual arity prefix cut")
  prefix=original[:original.index(cut)]
  params=prefix.split("\n",1)[0].split("(",1)[1][:-1]
  body="fn _model_arity_gate("+params+") -> (u64) effects(read,write,trap) entry(real_graph_payload_lease)\n"+prefix+"  ret(real_graph_payload_lease_x36)\nend\n"
  projected.append((dict(namespace,_model_arity_gate=body),body))
 proof["arity_prefix_projection"]=[dict(role=r,whole_utf8=x[1],**pin(x[1].encode()))for r,x in zip(("before","after"),projected)]
 domain=(0,1,2,3,4,5,6,7,8,10,11,12,13,14,15,24,25,26,42,43,44,46,47,48,49,50,MASK)
 kinds=(0,15,16,17,43,63270,MASK);arity_records=[]
 legacy={1,2,3,4,5,6,7,11,13,14,25,47,48,49}
 for cls,kind in itertools.product(domain,kinds):
  args=[3,1,0,96,3,2,2,2,kind,cls,16];ans=[];obs=[]
  for namespace,body in projected:
   v=VM(namespace,owner);v.reset_observation();ans.append(v.call("_model_arity_gate",args));all_calls.update(n for n in v.calls if n!="_model_arity_gate");obs.append((v.calls,v.steps,v.reads,v.read_trace));need(bytes(v.memory)==owner,"prefix no writes")
  expected_old=1 if cls in legacy else MASK
  expected_new=1 if cls in legacy or(cls==43 and kind==16)else MASK
  need(ans==[expected_old,expected_new],"actual prefix exact old union and narrow new domain")
  need(obs[0]==obs[1],"arity prefix same HIA reads/calls/blocks")
  if cls==43 and kind==63270:need(ans==[MASK,MASK],"NLL class43 remains opaque")
  arity_records.append(dict(cls=cls,kind=kind,answers=ans,execution=obs))
 proof["arity_boundaries"]=arity_records
 proof["all_helpers"]={n:dict(**pin(F[n].encode()),whole_utf8=F[n],candidate_whole_utf8=G[n])for n in sorted(all_calls)}
 need(all_calls<=F.keys(),"every real invoked helper bound to complete current namespace")
 return dict(status="PASS_COMPLETE_HIA_CONSTRUCTOR_QUERY_AND_BOUNDARIES",observed_root_frame=4,observed_failure_frame=19,constructed_view_states_are_observed=False,complete_function_namespace=len(F),changed_functions=sorted(changed),positive_views=len(positive),atomic_negative_queries=len(negatives),owner_reader_controls=len(primitive_rows),classifier_controls=len(boundary),classifier_new_domain=new_cases,squeeze_controls=squeeze_cases,arity_controls=len(arity_records),all_helpers=len(all_calls),original_vm=pin(read(q["vm"])),whole_runtime_inverse=True,compiler_executed=False,SOURCE_executed=False,native_executed=False)

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"exact Python -I -S -B")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 qraw=Path(sys.argv[1]).read_bytes();q=json.loads(qraw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 put(out/"REQUEST.raw.json",qraw);need(read(q["controller"])==Path(__file__).read_bytes(),"whole controller")
 t=time.monotonic();cpu=time.process_time();proof={};r=dict(schema="r47.f32-view-owned-graph.full-HIA-model.v1",status="RUNNING",host="desktop",budget=dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),inputs=q)
 def progress(stage):
  with (out/"PROGRESS.jsonl").open("ab")as f:f.write((json.dumps(dict(stage=stage,wall=time.monotonic()-t,cpu=time.process_time()-cpu))+"\n").encode());f.flush()
 exitcode=1
 try:r.update(verify(q,proof,progress));exitcode=0
 except BaseException as e:r.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",[])))
 finally:
  raw=enc(proof);packed=zlib.compress(raw,9);r["proof"]=dict(**put(out/"COMPLETE_PROOF.json.zlib",packed),decoded=pin(raw))
  r.update(wall_seconds=time.monotonic()-t,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",r);put(out/"ACTUAL.json",dict(exit_code=exitcode,report=rp,wall_seconds=r["wall_seconds"],cpu_seconds=r["cpu_seconds"],budget=r["budget"],pid=os.getpid(),native_executed=False))
  print(json.dumps(dict(status=r["status"],report=rp,proof=r["proof"],wall=r["wall_seconds"],cpu=r["cpu_seconds"]),sort_keys=True),flush=True)
 sys.exit(exitcode)
if __name__=="__main__":main()
