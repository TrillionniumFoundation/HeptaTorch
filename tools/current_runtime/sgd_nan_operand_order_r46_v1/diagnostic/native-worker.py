import argparse,hashlib,json,pathlib,struct,sys,traceback,types
ap=argparse.ArgumentParser()
for n in("output","image","client","expected"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin);assert len(plan["rows"])==1920
sys.path.insert(0,a.client);import heptatorch as ht
owner_path=pathlib.Path(plan["owner_path"]);raw=owner_path.read_bytes();assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318";OWNER=types.ModuleType("original_owner");OWNER.__file__=str(owner_path);exec(compile(raw,str(owner_path),"exec"),OWNER.__dict__)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def f64(w):return struct.unpack("<d",int(w).to_bytes(8,"little"))[0]
def replay(case):
 before=case/"native";after=case/"replay";frames=(before/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=after)as s:
  while at<len(frames):
   magic,n=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+n<=len(frames);body=frames[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except ht.NativeError:pass
   count+=1
 assert at==len(frames)
 for n in("requests.frames.bin","responses.frames.bin"):assert(before/n).read_bytes()==(after/n).read_bytes()
 result=json.loads((after/"full-owner-replay.json").read_bytes());assert result["status"]=="PASS";return dict(frames=count,every_request_response_byte_equal=True,complete_owner=result)
rows=[]
for idx,c in enumerate(plan["rows"]):
 label=str(idx).zfill(4)+"-"+c["dtype"].replace("torch.","")+"-"+c["pattern"]+"-"+str(c["length"])+"-"+c["op"].replace("_","inplace");case=O/label;case.mkdir();s=None;collector=None;owned=[];param=grad=buf=opt=None
 row={k:c[k]for k in("dtype","pattern","length","op","base_bits","grad_bits","alpha64","alpha_bits")};row.update(id=label,physical=[])
 try:
  s=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native");dtype=getattr(ht,c["dtype"].split(".")[1]);size=dtype.itemsize;n=c["length"]
  def keep(t):
   if all(x is not t for x in owned):owned.append(t)
   return t
  def make(w,requires=False):
   b=int(w).to_bytes(size,"little")*n;t=keep(s.from_bytes(b,[n],dtype=dtype,requires_grad=requires));assert t._values()[1]==b;return t
  base=int(c["base_bits"],16);gradient=int(c["grad_bits"],16);alpha64=int(c["alpha64"],16);alpha=f64(alpha64)
  if c["op"]=="add":
   param=make(gradient,True);grad=make(base);param.grad=grad;opt=ht.optim.SGD([param],lr=0.0,momentum=1.0,weight_decay=alpha,foreach=False)
  else:
   assert c["op"]=="add_";one=0x3fc00000 if size==4 else 0x3ff8000000000000;param=make(one,True);grad=make(gradient);buf=make(base);param.grad=grad
   dampening=alpha if(alpha64&0x7fffffffffffffff)>0x7ff0000000000000 else(1.0-alpha)
   opt=ht.optim.SGD([param],lr=0.0,momentum=1.0,dampening=dampening,foreach=False);opt.state[param]={"momentum_buffer":buf}
  collector=OWNER.Collector(s.native,case/"native/owners");collector.bind_root(param._handle);row["physical"].append(collector.capture("before-sgd")[ "record"])
  before_gradient=grad._values()[1];opt.step();buf=keep(opt.state[param]["momentum_buffer"]);out=buf._values()[1]
  assert grad._values()[1]==before_gradient and list(buf.shape)==[n]and list(buf.stride())==[1]and not buf.requires_grad
  assert buf._version==(0 if c["op"]=="add"else 2)
  row["output_hex"]=out.hex();row["expected_hex"]=c["output_hex"];row["passed"]=row["output_hex"]==row["expected_hex"];row["physical"].append(collector.capture("after-sgd")["record"]);row["status"]="PASS_OBSERVATION"
 except BaseException as e:row.update(status="FAIL_PROBE",passed=False,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  if s is not None:
   try:
    if param is not None:param.grad=None
    for t in reversed(owned):
     if not t._released:t.release()
    row["audit"]=s.audit();row["ownership"]=collector.finish_after_release()if collector is not None else None
   except BaseException as e:row.update(status="FAIL_PROBE",passed=False,cleanup_error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
   finally:s.close()
 if s is not None and row["status"]=="PASS_OBSERVATION":
  try:row["replay"]=replay(case)
  except BaseException as e:row.update(status="FAIL_PROBE",passed=False,replay_error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 rows.append(row);(case/"RESULT.json").write_bytes(enc(row))
 if(idx+1)%80==0:print(json.dumps(dict(completed=idx+1,passed=sum(x["passed"]for x in rows))),flush=True)
ownership=all(r.get("ownership",{}).get("only_descriptor_pages_remain")and r.get("replay",{}).get("every_request_response_byte_equal")for r in rows)
report=dict(status="PASS_NATIVE_KERNEL1920_EXACT_TORCH_AND_OWNER"if all(r["passed"]for r in rows)and ownership else"NATIVE_KERNEL1920_GAPS_PRESERVED",cases=rows,total=len(rows),passed=sum(r["passed"]for r in rows),full_owner_qualification=ownership,observed=sum(r["status"]=="PASS_OBSERVATION"for r in rows),scope="Original add/add_ result observed through SGD effective-gradient fill or existing momentum-buffer add. Other SGD numerical outputs are separately covered by the unchanged 64/96 suites.")
b=enc(report);(O/"REPORT.json").write_bytes(b);print(json.dumps(dict(status=report["status"],total=len(rows),passed=report["passed"],observed=report["observed"],full_owner=ownership,report=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))),flush=True);sys.exit(0 if report["status"].startswith("PASS")else 1)
