"""Execute two complete Tensor.to methods against an explicit synthetic transport boundary.

No Tensor numerical value, Owner graph, constructor, or native process is modeled.
The original full Tensor modules and NativeSession command/request/codec methods
execute unchanged. Metadata, wrapping, and exchange are the declared cutpoints.
"""
import ast,copy,hashlib,importlib,json,math,os,resource,signal,struct,sys,threading,time,traceback,types,warnings,zlib
from pathlib import Path

LIMITS=dict(cpu_seconds=60,as_bytes=2147483648,alarm_seconds=90)
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2,7:8,8:16,9:1,10:1,11:2,12:4,13:4,14:1,15:1,16:1,17:1}
FLOATS={0,4,5,6,7,8,13,14,15,16,17}
INLINE_COMPLEX_TARGETS={0,4,5,6,7,8,14,15,16,17}
INLINE_HALF_TARGETS=INLINE_COMPLEX_TARGETS|{13}
FORMATS={"none":None,"contiguous":0,"preserve":1,"channels_last":2,"channels_last_3d":3}
STATUS={1:"invalid or revoked handle",2:"shape, axis or range mismatch",5:"gradient or optimizer-state mismatch",7:"invalid argument or incompatible native state"}
WARN_HALF="ComplexHalf support is experimental and many operators don't support it yet. (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/EmptyTensor.cpp:54.)"
WARN_REAL="Casting complex values to real discards the imaginary part (Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/native/Copy.cpp:308.)"
HANDLE0=(1<<32)|(1<<24)|1
HANDLE_OTHER=(1<<32)|(1<<24)|99

def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def pretty(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want=None):
 b=Path(p).read_bytes()
 if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"exact input "+str(p))
 return b
def put(p,v):
 p=Path(p);b=v if isinstance(v,bytes)else pretty(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback "+str(p));return dict(path=str(p),**pin(b))
def module(name,raw,path):
 q=types.ModuleType(name);q.__file__=str(path);q.__package__=name.rpartition(".")[0]
 sys.modules[name]=q;exec(compile(raw,str(path),"exec"),q.__dict__);return q
def exact_method(raw,class_name,name):
 tree=ast.parse(raw);cs=[x for x in tree.body if isinstance(x,ast.ClassDef)and x.name==class_name]
 need(len(cs)==1,"one full class "+class_name)
 fs=[x for x in cs[0].body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name==name]
 need(len(fs)==1,"one full method "+class_name+"."+name)
 f=fs[0];lines=raw.decode().splitlines(keepends=True);start=f.lineno-1;end=f.end_lineno
 while end<len(lines)and not lines[end].strip():end+=1
 return "".join(lines[start:end]).encode()

def shape_layout(rank,layout):
 shape=[2]*rank;strides=[0]*rank;stride=1
 order=list(range(rank-1,-1,-1))
 if layout=="channels_last":need(rank==4,"synthetic channels_last rank");order=[1,3,2,0]
 if layout=="channels_last_3d":need(rank==5,"synthetic channels_last_3d rank");order=[1,4,3,2,0]
 for axis in order:strides[axis]=stride;stride*=shape[axis]
 return shape,strides
def metadata(code,rank,layout,requires,identity):
 shape,strides=shape_layout(rank,layout)
 return dict(shape=shape,strides=strides,numel=2**rank,dtype=code,requires_grad=requires,is_leaf=True,
  incarnation=identity,storage_id=identity,version_id=identity,version=0,
  storage_offset_bytes=0,storage_bytes=(2**rank)*WIDTH[code])
def error(kind,message,status=None):
 r=dict(type=kind,message=message)
 if status is not None:r["status"]=status
 return r
def native_error(status):return error("NativeError","HIA request rejected with status "+str(status)+": "+STATUS.get(status,"native error"),status)
def encode_words(words):return b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",*(list(words)+[0]*(8-len(words))))
def encode_response(op,value=0,status=0):
 if status:return b"HTORSP03"+struct.pack("<3Q",3,0,status)
 return b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",op,0,value,0)

class ContractRefusal(Exception):
 def __init__(self,status):self.status=status

class Machine:
 """Synthetic allocation/metadata/rank/refusal contract, not HIA or Owner semantics."""
 def __init__(self,c):
  self.case=copy.deepcopy(c);self.frames=[];self.native_grad=True;self.fault_used=False;self.counter=1
  self.rows={HANDLE0:dict(meta=metadata(c["source"],c["rank"],c["layout"],c["requires_grad"],1),live=True)}
  if c["style"]=="tensor_pos":self.rows[HANDLE_OTHER]=dict(meta=metadata(c["target"],c["rank"],"dense",False,99),live=True)
 def state(self):
  return dict(native_grad=self.native_grad,fault_used=self.fault_used,counter=self.counter,
   rows={str(k):copy.deepcopy(v)for k,v in sorted(self.rows.items())})
 def response(self,body,expected):
  need(type(body)is bytes and len(body)==96 and body[:8]==b"HTORCH03","complete ordinary native boundary body")
  need(struct.unpack_from("<3Q",body,8)==(1,96,0),"original ordinary HTORCH03 count/extent/versioned flag")
  words=list(struct.unpack_from("<8Q",body,32));op=words[0]
  need(tuple(expected)==(op,),"original expected opcode tuple")
  before=self.state();status=0;value=0
  try:value=self.apply(words)
  except ContractRefusal as e:status=e.status
  raw=encode_response(op,value,status)
  self.frames.append(dict(request_hex=body.hex(),response_hex=raw.hex(),words=words,status=status,
                          native_grad_before=before["native_grad"],native_grad_after=self.native_grad))
  if status:
   after=self.state();before["fault_used"]=after["fault_used"]
   need(after==before,"atomic synthetic refusal preserves all handle/metadata/mode state")
  return raw
 def apply(self,w):
  op=w[0]
  if op==60130:
   need(w[1]in(0,1)and w[2:]==[0]*6,"mode request exact")
   self.native_grad=bool(w[1]);return w[1]
  if op==108:
   need(w[3]==1 and w[5:]==[0]*3,"108 copy and unused fields");h,target,fmt=w[1],w[2],w[4];point="cast"
  elif op==60018:
   need(w[1:3]==[1,1]and w[6:]==[0]*2,"60018 public action and unused fields");h,target,fmt=w[3:6];point="cast"
  elif op==143:
   need(w[3:]==[0]*5,"143 unused fields");h,fmt=w[1:3];target=self.rows[h]["meta"]["dtype"];point="format"
  elif op in(41,147):
   if op==41:need(w[2:]==[0]*6,"41 unused fields");h=w[1]
   else:need(w[1:3]==[1,5]and w[4:]==[0]*4,"147 release action and unused fields");h=w[3]
   target=fmt=None;point="release"
  else:raise AssertionError("undeclared transport cutpoint opcode "+str(op))
  need(h in self.rows and self.rows[h]["live"],"existing live synthetic public handle")
  f=self.case["fault"]
  applies=f is not None and not self.fault_used and (
   f["point"]==point or(f["point"]=="format"and point=="cast"and fmt in(2,3)))
  if applies:self.fault_used=True;raise ContractRefusal(f["status"])
  if point=="release":self.rows[h]["live"]=False;return 1
  need(target in WIDTH and fmt in(0,1,2,3),"supported synthetic dtype and format")
  source=self.rows[h]["meta"];rank=len(source["shape"])
  if (fmt==2 and rank!=4)or(fmt==3 and rank!=5):raise ContractRefusal(1)
  layout="channels_last"if fmt==2 else"channels_last_3d"if fmt==3 else"dense"
  if fmt==0:
   layout=self.case["layout"]if h==HANDLE0 else self.rows[h].get("layout","dense")
  self.counter+=1;new=HANDLE0+self.counter-1
  requires=source["requires_grad"]and self.native_grad and target in FLOATS
  self.rows[new]=dict(meta=metadata(target,rank,layout,requires,self.counter),live=True,layout=layout)
  return new

def load_role(role,stage,all_raw,inverse,parent_dir,tag):
 name="_r47_to_route_"+tag+"_"+role+"_"+stage
 need(name not in sys.modules,"fresh isolated full-module namespace")
 p=types.ModuleType(name);p.__path__=[str(parent_dir)];p.__package__=name;sys.modules[name]=p
 for leaf in("_grad_mode","_native","_rankn"):
  module(name+"."+leaf,all_raw["heptatorch/"+leaf+".py"],parent_dir/(leaf+".py"))
 raw=inverse["whole_"+stage+"_utf8"].encode()
 M=module(name+"._tensor",raw,parent_dir/"_tensor.py")
 N=sys.modules[name+"._native"];G=sys.modules[name+"._grad_mode"]
 refs=dict(to=M.Tensor.to,format=M.Tensor._memory_format_copy,release=M.Tensor.release,
           handle=M.TensorSession._handle,command=N.NativeSession.command,request=N.NativeSession.request,
           encode=N._encode,parse=N._parse_response)
 return dict(name=name,M=M,N=N,G=G,raw=raw,refs=refs)

def fixture(B,c,method=None):
 M,N,G=B["M"],B["N"],B["G"];machine=Machine(c);meta_reads=[];wraps=[];objects={}
 class Boundary(N.NativeSession):
  def __init__(self):self._lock=threading.RLock();self._closed=False
  def exchange(self,body,*,expected_opcodes=None):
   raw=machine.response(bytes(body),tuple(expected_opcodes))
   rows=N._parse_response(raw)
   need(tuple(r.opcode for r in rows)==tuple(expected_opcodes),"original response opcode boundary")
   return rows
  def _abort(self):self._closed=True
 class FixtureTensor(M.Tensor):
  __slots__=()
  def metadata(self):
   h=self._session._handle(self);meta_reads.append(h);d=machine.rows[h]["meta"]
   return M.TensorMetadata(tuple(d["shape"]),tuple(d["strides"]),d["numel"],M.DType(d["dtype"]),
    d["requires_grad"],d["is_leaf"],d["incarnation"],d["storage_id"],d["version_id"],d["version"],
    d["storage_offset_bytes"],d["storage_bytes"])
 class Session(M.TensorSession):
  def __init__(self):self._gate=threading.RLock();self.native=Boundary()
  def _wrap(self,row,*,rankn=False):
   need(row.payload==b""and row.value in machine.rows and machine.rows[row.value]["live"],"synthetic wrap exact public handle")
   x=FixtureTensor(self,row.value,_key=M._TOKEN);x._rankn=rankn;objects[row.value]=x
   wraps.append(dict(handle=row.value,rankn=rankn));return x
 session=Session();x=FixtureTensor(session,HANDLE0,_key=M._TOKEN);x._rankn=c["rank"]>4;objects[HANDLE0]=x
 other=None
 if c["style"]=="tensor_pos":other=FixtureTensor(session,HANDLE_OTHER,_key=M._TOKEN);objects[HANDLE_OTHER]=other
 args,kwargs=arguments(M,c,other)
 warned=set(M._TRANSPOSE_WARNED);always=M._WARN_ALWAYS;grad=G.is_grad_enabled()
 result=None;exc=None
 try:
  M._TRANSPOSE_WARNED.clear();M._WARN_ALWAYS=False
  with warnings.catch_warnings(record=True)as captured:
   warnings.simplefilter("always")
   with G.set_grad_enabled(c["grad_enabled"]):
    try:result=(method or M.Tensor.to)(x,*args,**kwargs)
    except Exception as e:exc=error(type(e).__name__,str(e),getattr(e,"status",None))
  warn=[dict(category=w.category.__name__,message=str(w.message))for w in captured]
  returned=None if result is None else dict(handle=result._handle,is_self=result is x,rankn=result._rankn,
                                             metadata=copy.deepcopy(machine.rows[result._handle]["meta"]))
  observation=dict(error=exc,result=returned,frames=machine.frames,metadata_reads=meta_reads,wraps=wraps,
    warnings=warn,state=machine.state(),objects={str(h):dict(rankn=t._rankn,released=t._released)for h,t in sorted(objects.items())},
    original_grad_restored=G.is_grad_enabled()==grad,native_mode_restored=machine.native_grad is True)
  need(observation["original_grad_restored"]and observation["native_mode_restored"],"gradient modes restored after every actual method")
  return observation
 finally:
  M._TRANSPOSE_WARNED.clear();M._TRANSPOSE_WARNED.update(warned);M._WARN_ALWAYS=always
  need(G.is_grad_enabled()==grad,"original thread-local mode restored by actual context manager")

def arguments(M,c,other):
 names={"none":None,"contiguous":M.contiguous_format,"preserve":M.preserve_format,
        "channels_last":M.channels_last,"channels_last_3d":M.channels_last_3d,
        "raw4":4,"rawminus1":-1,"text":"channels_last","foreign":object.__new__(M.memory_format)}
 fmt=names[c["format"]];dtype=M.DType(c["target"]);kw=dict(dtype=dtype,copy=c["copy"],memory_format=fmt);args=()
 style=c["style"]
 if style=="dtype_pos":args=(dtype,);kw.pop("dtype")
 elif style=="device_dtype_pos":args=("cpu",dtype);kw.pop("dtype")
 elif style=="none_device_dtype_pos":args=(None,dtype);kw.pop("dtype")
 elif style=="tensor_pos":args=(other,);kw.pop("dtype")
 elif style=="dtype_none":kw["dtype"]=None
 elif style=="unexpected":kw["unexpected"]=True
 elif style=="invalid_first":args=(object(),)
 elif style=="duplicate_dtype":args=(dtype,)
 elif style=="duplicate_device":args=("cpu",);kw["device"]="cpu"
 elif style=="duplicate_non_blocking":
  args=(dtype,False);kw.pop("dtype");kw["non_blocking"]=False
 elif style=="duplicate_copy":
  args=(dtype,False,True);kw.pop("dtype")
 elif style=="too_many_positional":
  args=(dtype,False,True,0);kw.pop("dtype");kw.pop("copy")
 elif style=="bad_non_blocking":kw["non_blocking"]=1
 elif style=="bad_copy":kw["copy"]=1
 elif style=="bad_device":kw["device"]="cuda"
 else:need(style=="kwargs","declared argument style")
 return args,kw

ARGUMENT_ERRORS={
 "unexpected":("TypeError","to() got an unexpected keyword argument 'unexpected'"),
 "invalid_first":("TypeError","to() expects a dtype, CPU device, or Tensor"),
 "duplicate_dtype":("TypeError","to() received duplicate dtype arguments"),
 "duplicate_device":("TypeError","to() received duplicate device arguments"),
 "duplicate_non_blocking":("TypeError","to() received duplicate non_blocking arguments"),
 "duplicate_copy":("TypeError","to() received duplicate copy arguments"),
 "too_many_positional":("TypeError","to() received too many positional arguments"),
 "bad_non_blocking":("TypeError","non_blocking must be bool"),
 "bad_copy":("TypeError","copy must be bool"),
 "bad_device":("ValueError","this native session exposes CPU tensors"),
}
INVALID_SUFFIX=(
 "), but expected one of:\n"
 " * (torch.device device = None, torch.dtype dtype = None, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n"
 " * (torch.dtype dtype, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n"
 " * (Tensor tensor, bool non_blocking = False, bool copy = False, *, torch.memory_format memory_format = None)\n")
class OracleError(Exception):
 def __init__(self,value):self.value=value
def reject(e):raise OracleError(e)
def format_refusal(c,status,legacy=False):
 if status==1:
  if c["format"]=="channels_last"and c["rank"]!=4:
   return error("RuntimeError","required rank 4 tensor to use channels_last format")
  if c["format"]=="channels_last_3d"and(legacy or c["rank"]!=5):
   return error("RuntimeError","required rank 5 tensor to use channels_last_3d format")
 return native_error(status)

def oracle(c,stage):
 """Independent command-plan oracle. It never executes a Tensor method or native codec."""
 machine=Machine(c);reads=[];wraps=[];warn=[];result=None;exc=None
 objects={str(HANDLE0):dict(rankn=c["rank"]>4,released=False)}
 if c["style"]=="tensor_pos":objects[str(HANDLE_OTHER)]=dict(rankn=False,released=False)
 def response(words):
  raw=machine.response(encode_words(words),(words[0],))
  status=struct.unpack_from("<Q",raw,24)[0]
  if status:raise ContractRefusal(status)
  need(len(raw)==64,"complete synthetic success record")
  return struct.unpack_from("<Q",raw,48)[0]
 def issue(words):
  if c["grad_enabled"]:return response(words)
  response([60130,0])
  try:return response(words)
  finally:response([60130,1])
 def wrap(h,rankn=False):
  wraps.append(dict(handle=h,rankn=rankn));objects[str(h)]=dict(rankn=rankn,released=False)
 def output(h):
  return dict(handle=h,is_self=h==HANDLE0,rankn=objects[str(h)]["rankn"],metadata=copy.deepcopy(machine.rows[h]["meta"]))
 try:
  if c["style"]in ARGUMENT_ERRORS:reject(error(*ARGUMENT_ERRORS[c["style"]]))
  if c["style"]=="tensor_pos":reads.append(HANDLE_OTHER)
  if c["format"]not in FORMATS:
   typ={"raw4":"int","rawminus1":"int","text":"str","foreign":"torch.memory_format"}[c["format"]]
   reject(error("TypeError","to() received an invalid combination of arguments - got (memory_format="+typ+", copy=bool, dtype=torch.dtype"+INVALID_SUFFIX))
  reads.append(HANDLE0)
  suggested=c["layout"]if c["rank"]in(4,5)and c["layout"]!="dense"else"contiguous"
  identity=c["target"]==c["source"]and not c["copy"]and(c["format"]in("none","preserve")or c["format"]==suggested)
  if identity:result=output(HANDLE0)
  else:
   if c["target"]==13:warn.append(dict(category="UserWarning",message=WARN_HALF))
   high=c["rank"]>4 or(c["requires_grad"]and c["source"]in(0,4))
   layout=c["format"]in("channels_last","channels_last_3d")
   half=c["source"]in(5,6)and c["rank"]<=4 and c["target"]in INLINE_HALF_TARGETS and layout
   new_complex=(stage=="after"and c["source"]in(7,8)and c["rank"]<=4 and c["requires_grad"]
                and c["grad_enabled"]and c["target"]in INLINE_COMPLEX_TARGETS and layout)
   route="rankn"if high else"inline"if half or new_complex else"legacy"
   base_mode=1 if c["format"]=="contiguous"else 0
   fmt=FORMATS[c["format"]]if layout and route in("rankn","inline")else base_mode
   first=[60018,1,1,HANDLE0,c["target"],fmt]if route=="rankn"else[108,HANDLE0,c["target"],1,fmt]
   try:h=issue(first)
   except ContractRefusal as e:reject(format_refusal(c,e.status)if route in("rankn","inline")else native_error(e.status))
   wrap(h,c["rank"]>4)
   if c["source"]in(7,8,13)and c["target"]not in(1,7,8,13):warn.append(dict(category="UserWarning",message=WARN_REAL))
   if route=="legacy"and layout:
    converted=None;pending=None;reads.append(h)
    try:
     try:new=issue([143,h,FORMATS[c["format"]]])
     except ContractRefusal as e:reject(format_refusal(c,e.status,True))
     wrap(new);converted=new
    except OracleError as e:pending=e.value
    finally:
     try:
      try:released=issue([41,h])
      except ContractRefusal as e:
       if e.status!=7:raise
       released=issue([147,1,5,h])
      need(released==1,"synthetic release return");objects[str(h)]["released"]=True
     except ContractRefusal as e:pending=native_error(e.status)
    if pending is not None:reject(pending)
    result=output(converted)
   else:result=output(h)
 except OracleError as e:exc=e.value
 return dict(error=exc,result=result,frames=machine.frames,metadata_reads=reads,wraps=wraps,
  warnings=warn,state=machine.state(),objects=objects,original_grad_restored=True,native_mode_restored=True)

def compare(actual,expected,label):
 need(actual==expected,"complete route/codec/error/metadata/warning/release equality: "+label)
def changed_domain(c):
 return(c["source"]in(7,8)and c["rank"]<=4 and c["requires_grad"]and c["grad_enabled"]
  and c["target"]in INLINE_COMPLEX_TARGETS and c["format"]in("channels_last","channels_last_3d"))

def mutation_rows(after_method,cases):
 choose=lambda name:next(c for c in cases if c["id"]==name)
 definitions=[
 ("ignore_no_grad","native_complex_format = is_grad_enabled()","native_complex_format = True",
  "matrix/7/0/r4/tracked_no_grad/channels_last"),
 ("ignore_requires","not native_rankn_copy and metadata.requires_grad\n                and metadata.dtype in (complex64, complex128)",
  "not native_rankn_copy\n                and metadata.dtype in (complex64, complex128)",
  "matrix/7/0/r4/untracked_enabled/channels_last"),
 ("include_complex32_target","and target in (float32, float64, float16, bfloat16, complex64, complex128) + _FLOAT8_DTYPES",
  "and target in (float32, float64, float16, bfloat16, complex32, complex64, complex128) + _FLOAT8_DTYPES",
  "matrix/7/13/r4/tracked_enabled/channels_last"),
 ("omit_complex128","and metadata.dtype in (complex64, complex128)","and metadata.dtype in (complex64,)",
  "matrix/8/0/r4/tracked_enabled/channels_last"),
 ("wrong_inline_mode","native_format = {\"channels_last\": 2, \"channels_last_3d\": 3}[format_name]",
  "native_format = 0","matrix/7/0/r4/tracked_enabled/channels_last"),
 ("swap_inline_formats","native_format = {\"channels_last\": 2, \"channels_last_3d\": 3}[format_name]",
  "native_format = {\"channels_last\": 3, \"channels_last_3d\": 2}[format_name]",
  "matrix/7/0/r4/tracked_enabled/channels_last"),
 ("duplicate_legacy_after_inline","if (not native_rankn_copy and not native_inline_format\n",
  "if (not native_rankn_copy and not native_half_format\n","matrix/7/0/r4/tracked_enabled/channels_last"),
 ("omit_intermediate_release","                    result.release()\n","                    pass\n",
  "matrix/7/13/r4/tracked_enabled/channels_last"),
 ("drop_old_half_format","native_inline_format = native_half_format or native_complex_format",
  "native_inline_format = native_complex_format","matrix/5/0/r4/tracked_no_grad/channels_last"),
 ("ignore_rankn_source","native_rankn_copy = self._rankn or cast_ad","native_rankn_copy = cast_ad",
  "matrix/7/0/r5/tracked_enabled/channels_last_3d"),
 ("remove_identity","if target is metadata.dtype and not copy and (","if False and target is metadata.dtype and not copy and (",
  "identity/7/r4/tracked_enabled/channels_last/channels_last"),
 ("bypass_original_error_translation","if error.status == 1:\n                        if format is channels_last and len(metadata.shape) != 4:",
  "if error.status == 2:\n                        if format is channels_last and len(metadata.shape) != 4:",
  "native_error/7/0/r0/1/channels_last/cast/1"),
 ]
 rows=[]
 for name,b,a,case_id in definitions:
  count=after_method.count(b)
  if name=="bypass_original_error_translation":
   need(count==2,"two original status translation bodies")
   at=after_method.index("            elif native_inline_format:")
   left,right=after_method[:at],after_method[at:];need(right.count(b)==1,"one inline translation")
   mutant=left+right.replace(b,a,1);offset=at+right.index(b)
  else:
   need(count==1,"one exact mutation span "+name);offset=after_method.index(b);mutant=after_method.replace(b,a,1)
  need(mutant[:offset]+b+mutant[offset+len(a):]==after_method,"whole mutation inverse "+name)
  rows.append(dict(name=name,before_utf8=b,after_utf8=a,offset=offset,whole_before=pin(after_method.encode()),
   whole_after=pin(mutant.encode()),whole_mutant_utf8=mutant,case=choose(case_id)))
 return rows

class Proof:
 def __init__(self,path):
  self.path=Path(path);self.f=self.path.open("xb");self.z=zlib.compressobj(6);self.h=hashlib.sha256();self.n=0;self.rows=0;self.closed=False
 def add(self,value):
  raw=enc(value);self.f.write(self.z.compress(raw));self.h.update(raw);self.n+=len(raw);self.rows+=1
 def finish(self):
  if not self.closed:self.f.write(self.z.flush());self.f.flush();os.fsync(self.f.fileno());self.f.close();self.closed=True
  return dict(path=str(self.path),compressed=pin(self.path.read_bytes()),decoded=dict(bytes=self.n,sha256=self.h.hexdigest()),jsonl_records=self.rows,encoding="zlib JSONL UTF-8")

def check_modules(B):
 M,N=B["M"],B["N"]
 actual=dict(to=M.Tensor.to,format=M.Tensor._memory_format_copy,release=M.Tensor.release,
  handle=M.TensorSession._handle,command=N.NativeSession.command,request=N.NativeSession.request,encode=N._encode,parse=N._parse_response)
 need(actual==B["refs"],"all complete original methods/codec objects still installed")
 need(M.Tensor.to.__globals__ is M.__dict__,"actual complete method retains the full original module namespace")
 return dict(full_module=pin(B["raw"]),all_original_function_objects_unchanged=True)

def verify(Q,out):
 root=Path(Q["controls_root"]);watched={}
 def get(name):
  p=Q["files"][name];raw=read(root/name,p);watched[str(root/name)]=raw;return raw
 for name in Q["files"]:get(name)
 spec_raw=get("PATCH_SPEC.json");S=json.loads(spec_raw)
 need(S["budget"]==LIMITS,"frozen one component resource budget")
 pop_raw=get("POPULATION.py");P=module("_r47_to_frozen_population",pop_raw,root/"POPULATION.py")
 cases=P.generate();ident=P.identity(cases);need(ident==S["population"]==json.loads(get("POPULATION_EXPECTED.json")),"all original routing population rows and order")
 transform_raw=get("TRANSFORM.py");T=module("_r47_to_exact_transform",transform_raw,root/"TRANSFORM.py")
 inverses={r:json.loads(get(S["clients"][r]["inverse_filename"]))for r in S["clients"]}
 relation=T.verify(S,inverses);relation_pin=put(out/"COMPLETE_TRANSFORM_RELATION.json",relation)
 index_raw=read(Q["parent_index"]["path"],Q["parent_index"]);watched[Q["parent_index"]["path"]]=index_raw
 need(pin(index_raw)=={k:S["parent_source_index"][k]for k in("bytes","sha256")},"full original c6d8 index")
 index=json.loads(index_raw);role_raw={};physical={};locator_rows=[]
 for role,item in S["clients"].items():
  group=index[item["group"]];need(group==item["full_parent14"],"all original14 locator and byte identities")
  locations=Q["physical_client_paths"][role]
  need(set(locations)==set(group)and all(Path(p).is_absolute()for p in locations.values()),"explicit complete actual14 locator map")
  files={n:read(locations[n],p)for n,p in group.items()};need(len(files)==14,"entire role support closure")
  tensor_parent=Path(locations["heptatorch/_tensor.py"]).parent
  for n,b in files.items():
   need(Path(locations[n]).parent==tensor_parent and Path(locations[n]).name==Path(n).name,"one exact physical package directory")
   watched[locations[n]]=b;locator_rows.append(dict(role=role,name=n,original_path=group[n]["path"],physical_path=locations[n],bytes=group[n]["bytes"],sha256=group[n]["sha256"]))
  need(files["heptatorch/_tensor.py"]==inverses[role]["whole_before_utf8"].encode(),"root whole before equals actual c6d8")
  need(pin(files["heptatorch/_native.py"])==item["native_exact"]and pin(files["heptatorch/_grad_mode.py"])==item["grad_mode_exact"],"exact real native and gradient-mode implementations")
  role_raw[role]=files;physical[role]=dict(files={n:pin(b)for n,b in files.items()},all14_exact=True)
 bindings={};proof=Proof(out/"COMPLETE_ROUTING_RECORDS.jsonl.zlib");counts=dict(cases=0,complete_method_invocations=0,changed_pairs=0,unchanged_pairs=0,mutations=0)
 last=None;mutant_rows=[];identity_rows={};partial=False
 try:
  for role in("canonical","matching"):
   parent=Path(Q["physical_client_paths"][role]["heptatorch/_tensor.py"]).parent
   for stage in("before","after"):
    bindings[(role,stage)]=load_role(role,stage,role_raw[role],inverses[role],parent,"v1")
  for c in cases:
   counts["cases"]+=1;byrole={}
   for role in("canonical","matching"):
    results={};expected={}
    for stage in("before","after"):
     last=dict(case=c,role=role,stage=stage)
     actual=fixture(bindings[(role,stage)],c);want=oracle(c,stage)
     last.update(actual=actual,expected=want)
     compare(actual,want,c["id"]+"/"+role+"/"+stage)
     results[stage]=actual;expected[stage]=want;counts["complete_method_invocations"]+=1
    changed=results["before"]!=results["after"]
    if changed:need(changed_domain(c),"changes only explicit tracked enabled low complex formats");counts["changed_pairs"]+=1
    else:counts["unchanged_pairs"]+=1
    if not changed_domain(c):compare(results["before"],results["after"],"all old behavior exact outside new scope")
    byrole[role]=results
    proof.add(dict(kind="original_case_pair",case=c,role=role,complete_actual=results,independent_expected=expected,changed=changed))
   compare(byrole["canonical"],byrole["matching"],"complete two-role method and native protocol parity "+c["id"])
   if counts["cases"]%1024==0:print(json.dumps(dict(complete_cases=counts["cases"],complete_method_invocations=counts["complete_method_invocations"])),flush=True)
  method=S["method"]["whole_after_utf8"];mutations=mutation_rows(method,cases)
  need(len(mutations)==12,"all twelve nontrivial product-method mutants")
  for role in("canonical","matching"):
   B=bindings[(role,"after")]
   for row in mutations:
    g=dict(B["M"].__dict__);local={}
    src="".join(line[4:]if line.startswith("    ")else line for line in row["whole_mutant_utf8"].splitlines(keepends=True))
    exec(compile(src,"<isolated-complete-to-mutant-"+row["name"]+">","exec"),g,local)
    need(set(local)=={"to"},"one isolated full method mutant")
    observation=fixture(B,row["case"],local["to"]);expected=oracle(row["case"],"after")
    need(observation!=expected,"mutant rejected by unchanged full oracle "+row["name"])
    record=dict(kind="exact_method_mutant",role=role,mutation=row,actual=observation,expected=expected,rejected=True)
    mutant_rows.append(record);proof.add(record);counts["mutations"]+=1
    check_modules(B)
  need(counts["cases"]==ident["cases"]and counts["complete_method_invocations"]==ident["complete_method_invocations"],"no case or full method execution removed")
  need(counts["changed_pairs"]>0 and counts["mutations"]==24,"nonvacuous route delta and both-role mutation rejections")
  for key,B in bindings.items():identity_rows["/".join(key)]=check_modules(B)
  for p,b in watched.items():need(Path(p).read_bytes()==b,"entire original input unchanged "+p)
  proof_pin=proof.finish()
  return dict(schema="r47.complex-to-route.complete-method-model.v1",status="PASS_COMPLETE_TO_METHOD_ROUTING_AND_NATIVE_CODEC_COMPONENT",
   actual_SOURCE=None,actual_native=None,HIA_executed=False,Owner_model_executed=False,numerical_model_executed=False,
   budget=LIMITS,population=ident,counts=counts,all_original_cases_and_order_retained=True,
   all_original160_480_models_untouched=True,physical_roles=physical,complete_transform=relation_pin,
   complete_records=proof_pin,all_original_function_objects_unchanged=identity_rows,
   inputs={p:pin(b)for p,b in watched.items()},complete_locator_projection=locator_rows,original_parent_index=pin(index_raw),scope=S["scope"],synthetic_cutpoints=S["synthetic_cutpoints"],
   unmodeled=S["unmodeled"],production_files_modified=False)
 except BaseException:
  partial=True
  put(out/"FAILED_CASE.json",last)
  put(out/"PARTIAL_RECORDS.json",proof.finish())
  raise
 finally:
  proof.finish()
  for B in bindings.values():
   check_modules(B)
   for name in list(sys.modules):
    if name==B["name"]or name.startswith(B["name"]+"."):del sys.modules[name]

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(LIMITS["cpu_seconds"],LIMITS["cpu_seconds"]))
 resource.setrlimit(resource.RLIMIT_AS,(LIMITS["as_bytes"],LIMITS["as_bytes"]))
 def timed(_signum,_frame):raise TimeoutError("original component alarm exceeded")
 signal.signal(signal.SIGALRM,timed);signal.alarm(LIMITS["alarm_seconds"])
 if len(sys.argv)!=2:raise SystemExit("MODEL.py INPUTS.json")
 qpath=Path(sys.argv[1]).absolute();qraw=read(qpath);Q=json.loads(qraw);out=Path(Q["output_root"])
 out.mkdir(parents=True,exist_ok=False);started=time.time_ns();clock=time.monotonic();cpu=time.process_time();code=1
 R=dict(schema="r47.complex-to-route.actual-component.v1",status="FAIL_COMPLETE_TO_METHOD_ROUTING_COMPONENT",
        input=dict(path=str(qpath),**pin(qraw)),budget=LIMITS,pid=os.getpid(),started_ns=started)
 try:
  need(read(Path(__file__).absolute(),Q["model"])==read(Path(Q["controls_root"])/"MODEL.py",Q["model"]),"entire executing model exact")
  result=verify(Q,out);need(qpath.read_bytes()==qraw,"complete original request unchanged");R.update(result);code=0
 except BaseException as e:
  R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  R.update(finished_ns=time.time_ns(),exit_code=code,wall_seconds=time.monotonic()-clock,
   cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",R)
  ap=put(out/"ACTUAL.json",dict(schema="r47.complex-to-route.actual.v1",status=R["status"],exit_code=code,
       report=rp,pid=os.getpid(),budget=LIMITS,wall_seconds=R["wall_seconds"],cpu_seconds=R["cpu_seconds"],maxrss_kib=R["maxrss_kib"]))
  print(json.dumps(dict(status=R["status"],report=rp,actual=ap),sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
