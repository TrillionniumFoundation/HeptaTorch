import ast,hashlib,json,math,os,resource,signal,stat,struct,sys,textwrap,time,types,warnings
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
signal.alarm(60)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
D=Path("/home/qian-qi/HeptaTorch-work/r47-fp8-lowrank-source-cast-desktop-v1/protocol-model-v4")
D.mkdir(parents=True,exist_ok=False)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,q):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)=={k:q[k]for k in("bytes","sha256")}
 return b
def put(name,b):
 p=D/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
started=time.time_ns();q=json.loads(sys.argv[1])
control=put("MODEL.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());inp=put("INPUTS.json",enc(q))
try:
 source_pins={};results=[];protocol=[];native_modules={};parser_pins={}
 statuses=(1,2,3,4,5,6,7,8,9,10,12,100,63272,64114,64213,64214,64215,64216,64217,64218,(1<<64)-1)
 assert set(q["native_modules"])==set(q["roles"])=={"matching","canonical"}
 for role,row in q["native_modules"].items():
  raw=read(row["path"],row);native=types.ModuleType("fp8_frozen_native_"+role)
  sys.modules[native.__name__]=native
  exec(compile(raw,row["path"],"exec"),native.__dict__);native_modules[role]=native
  parser=ast.parse(raw);pf=next(n for n in parser.body if isinstance(n,ast.FunctionDef)and n.name=="_parse_response")
  parser_raw="\n".join(raw.decode().splitlines()[pf.lineno-1:pf.end_lineno])+"\n";parser_pins[role]=pin(parser_raw.encode())
  for status in statuses:
   wire=struct.pack("<8s3Q",b"HTORSP03",3,0,status)
   try:native._parse_response(wire)
   except native.NativeError as e:assert e.status==status;protocol.append(dict(role=role,status=status,wire_hex=wire.hex(),exception=type(e).__name__,message=str(e)))
   else:raise AssertionError("status not NativeError")
  for status in(64214,64215,64216,64217):
   for wire in(struct.pack("<8s3Q",b"HTORSP03",3,1,status),struct.pack("<8s3Q",b"HTORSP03",3,0,status)+b"x"):
    try:native._parse_response(wire)
    except native.ProtocolError:protocol.append(dict(role=role,status=status,wire_hex=wire.hex(),exception="ProtocolError"))
    else:raise AssertionError("malformed refusal accepted")
 class DT:
  def __init__(self,value,name,width):self.value=value;self.name=name;self.itemsize=width
 dtype_names={0:("float32",4),1:("bool",1),2:("int64",8),4:("float64",8),5:("float16",2),6:("bfloat16",2),7:("complex64",8),8:("complex128",16),9:("uint8",1),10:("int8",1),11:("int16",2),12:("int32",4),13:("complex32",4),14:("float8_e4m3fn",1),15:("float8_e4m3fnuz",1),16:("float8_e5m2",1),17:("float8_e5m2fnuz",1)}
 dtypes={k:DT(k,*v)for k,v in dtype_names.items()}
 class Gate:
  def __init__(self,trace):self.trace=trace;self.depth=0
  def __enter__(self):self.depth+=1;self.trace.append(["enter",self.depth]);return self
  def __exit__(self,*args):self.trace.append(["exit",self.depth]);self.depth-=1
 def call_backward(method,role,status,partial,warning,retain):
  trace=[];gate=Gate(trace)
  class Backend:
   def command(self,*args):
    trace.append(["command",*args,gate.depth])
    return native._parse_response(struct.pack("<8s3Q",b"HTORSP03",3,0,status))
  class Session:
   def __init__(self):self._gate=gate;self._requires_partial_backward=partial;self.native=Backend()
   def _handle(self,x):return 11
   def _take_gradient_layout_warning(self):trace.append(["warning-query",gate.depth]);return warning
  class Tensor:
   dtype=dtypes[0];ndim=1;requires_grad=True;is_leaf=False
   def __init__(self):self._session=Session()
   def _copy_saved_failure_message(self):return None
   def _saved_failure_message(self):return None
  def warn(message,category,stacklevel):trace.append(["warning",message,category.__name__,stacklevel,gate.depth])
  ns={("bool_dtype" if obj.name=="bool" else obj.name):obj for obj in dtypes.values()}
  ns.update(NativeError=native.NativeError,ProtocolError=native.ProtocolError,struct=struct,warnings=types.SimpleNamespace(warn=warn),_physical_backward_metadata=lambda *a,**k:None)
  exec(compile(q["roles"][role]["flag"],"<original-flag>","exec"),ns)
  exec(compile(textwrap.dedent(method),"<complete-backward>","exec"),ns)
  try:ns["backward"](Tensor(),retain_graph=retain);out={"returned":True}
  except BaseException as e:out={"exception":type(e).__name__,"message":str(e),"status":getattr(e,"status",None)}
  assert gate.depth==0
  return dict(outcome=out,trace=trace)
 literal_results=[]
 for role,x in q["roles"].items():
  native=native_modules[role]
  fr=read(x["path"],x["file"]);text=fr.decode();source_pins[role]=dict(path=x["path"],**pin(fr))
  for name in("flag","backward_before","literal_before"):assert text.count(x[name])==1,(role,name)
  ast.parse(textwrap.dedent(x["backward_after"]))
  for status in statuses:
   for partial in(False,True):
    for warning in(None,"original gradient layout warning"):
     for retain in(False,True):
      a=call_backward(x["backward_before"],role,status,partial,warning,retain);b=call_backward(x["backward_after"],role,status,partial,warning,retain)
      assert a["trace"]==b["trace"],("trace",role,status,a,b)
      if status in(64214,64215,64216,64217):
       names=("Float8_e4m3fn","Float8_e4m3fnuz","Float8_e5m2","Float8_e5m2fnuz")
       assert b["outcome"]==dict(exception="NotImplementedError",message='"add_stub" not implemented for '+repr(names[status-64214]),status=None),(role,status,a,b)
      else:assert a==b,("legacy",role,status,a,b)
      results.append(dict(role=role,status=status,partial=partial,warning=warning,retain=retain,before=a,after=b))
  ns={("bool_dtype" if obj.name=="bool" else obj.name):obj for obj in dtypes.values()};ns.update(math=math,struct=struct,MAX_BODY_BYTES=native.MAX_BODY_BYTES,Payload=native.Payload)
  oldns=dict(ns);newns=dict(ns)
  exec(compile(x["literal_before"],"<literal-before>","exec"),oldns);exec(compile(x["literal_after"],"<literal-after>","exec"),newns)
  for dtype in dtypes.values():
   for rank in range(6):
    shape=(1,)*rank;data=bytes(dtype.itemsize)
    for requires in(False,True):
     def apply(namespace):
      try:
       value=namespace["_literal"](data,shape,dtype,requires)
       return dict(value=[value[0],value[1],value[2].data.hex()])
      except BaseException as e:return dict(exception=type(e).__name__,message=str(e))
     old,new=apply(oldns),apply(newns);added=requires and dtype.value in(14,15,16,17)and rank<=4
     if added:
      assert old["exception"]=="TypeError"and new["value"][:2]==[97,dtype.value]
      raw=bytes.fromhex(new["value"][2]);assert raw[:64]==struct.pack("<8Q",rank,1,*(shape+(0,)*(4-rank)),160,len(data))and raw[64:]==data
     else:assert old==new,(role,dtype.value,rank,requires,old,new)
     literal_results.append(dict(role=role,dtype=dtype.value,rank=rank,requires=requires,before=old,after=new,added=added))
 proof=put("COMPLETE_PROOF.json",enc(dict(parser=protocol,backward=results,literal=literal_results)))
 report=dict(schema="r47.fp8-source.client-protocol-model-report.v1",status="PASS_ORIGINAL_NATIVE_DECODER_AND_COMPLETE_CLIENT_METHODS_ONLY",started_ns=started,finished_ns=time.time_ns(),controller=control,inputs=inp,native_modules=q["native_modules"],parse_response=parser_pins,client_sources=source_pins,proof=proof,parser_controls=len(protocol),backward_controls=len(results),literal_controls=len(literal_results),source_gate_executed=False,compiler_executed=False,native_executed=False,owner_validated=False)
 rp=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,proof=proof),sort_keys=True),flush=True)
except BaseException as e:
 put("FAILURE.json",enc(dict(exception=type(e).__name__,message=str(e),started_ns=started,finished_ns=time.time_ns(),controller=control,inputs=inp,source_gate_executed=False,native_executed=False)));raise
