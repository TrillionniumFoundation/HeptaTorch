import argparse,hashlib,json,pathlib,struct,sys,types,traceback
ap=argparse.ArgumentParser()
for key in ("backend","output","image","client","expected"):ap.add_argument("--"+key,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin)
if a.backend=="native":
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(plan["owner_path"]);raw=op.read_bytes();assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("owner");OWNER.__file__=str(op);exec(compile(raw,str(op),"exec"),OWNER.__dict__)
else:import torch as ht
def number(word):return struct.unpack("<d",bytes.fromhex(word)[::-1])[0]
def value(v):return complex(number(v[0]),number(v[1])) if isinstance(v,list)else number(v)
def shaped(values,shape):
 if not shape:assert len(values)==1;return values[0]
 if len(shape)==1:return values
 width=1
 for extent in shape[1:]:width*=extent
 return [shaped(values[i*width:(i+1)*width],shape[1:])for i in range(shape[0])]
def observe(t):
 raw=t._values()[1]if a.backend=="native"else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 return {"raw":raw.hex(),"shape":list(t.shape),"stride":list(t.stride()),"dtype":str(t.dtype),"version":t._version,"requires_grad":bool(t.requires_grad)}
def replay(case):
 src=case/"native";dst=case/"replay";frames=(src/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=dst)as session:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:session.exchange(body)
   except ht.NativeError:pass
   count+=1
 assert at==len(frames)
 for name in ("requests.frames.bin","responses.frames.bin"):assert (src/name).read_bytes()==(dst/name).read_bytes()
 owner=json.loads((dst/"full-owner-replay.json").read_bytes());assert owner["status"]=="PASS"
 return {"frames":count,"all_wire_bytes_equal":True,"owner":owner}
rows=[]
for c in plan["cases"]:
 case=O/c["id"];case.mkdir();r={"id":c["id"],"kind":c["kind"],"status":"PASS_OBSERVATION"};session=t=collector=None;owned=[]
 try:
  dt=getattr(ht,c["dtype"])
  if a.backend=="native":session=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native")
  if c["kind"]=="raw":
   raw=bytes.fromhex(c["raw"])
   t=session.from_bytes(raw,c["shape"],dtype=dt)if session is not None else ht.frombuffer(bytearray(raw),dtype=dt).clone().reshape(c["shape"])
  else:
   data=shaped([value(v)for v in c["values"]],c["shape"])
   t=session.tensor(data,dtype=dt,requires_grad=c["requires_grad"])if session is not None else ht.tensor(data,dtype=dt,requires_grad=c["requires_grad"])
  owned.append(t)
  if session is not None:
   collector=OWNER.Collector(session.native,case/"native"/"owners");collector.bind_root(t._handle);r["physical"]=collector.capture("after-constructor")["record"]
  root=t
  if "view" in c:
   v=c["view"];t=root.as_strided(v["shape"],v["strides"],v["offset"]);owned.append(t)
  before=observe(root);input_observation=observe(t)
  output=t.sum();owned.append(output)
  r["observation"]={"root_before":before,"root_after":observe(root),"input":input_observation,"output":observe(output)}
  assert before==r["observation"]["root_after"],"sum must leave source values/metadata/versions unchanged"
 except Exception as error:r["status"]="FAIL_OBSERVATION";r["error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
 finally:
  if session is not None:
   try:
    for item in reversed(owned):
     if not item._released:item.release()
    r["audit"]=session.audit();r["ownership"]=collector.finish_after_release()if collector else None
   except Exception as error:r["status"]="FAIL_OBSERVATION";r["cleanup_error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
   finally:session.close()
 if session is not None:
  try:r["replay"]=replay(case)
  except Exception as error:r["status"]="FAIL_OBSERVATION";r["replay_error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
 rows.append(r)
report={"backend":a.backend,"python":sys.version,"torch_version":getattr(ht,"__version__",None),"cases":rows,"observed":sum(r["status"]=="PASS_OBSERVATION"for r in rows)}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(raw)
print(json.dumps({"cases":len(rows),"observed":report["observed"],"report":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}},sort_keys=True));sys.exit(0 if report["observed"]==len(rows)else 1)
