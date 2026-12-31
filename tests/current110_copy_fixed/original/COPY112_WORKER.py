import argparse,hashlib,json,math,pathlib,struct,sys,traceback,types,warnings
ap=argparse.ArgumentParser()
for key in("backend","output","image","client","expected","repository","installation","wheel","pip_install","entry-policy"):
 ap.add_argument("--"+key,required=True)
a=ap.parse_args();O=pathlib.Path(a.output);O.mkdir(parents=True,exist_ok=False);plan=json.load(sys.stdin);native=a.backend=="native"
assert a.backend in("native","torch")and a.entry_policy in("current","legacy","reference")
assert len(plan["cases"])==plan["count"]==112 and len({x["id"]for x in plan["cases"]})==112
if native:
 assert a.entry_policy in("current","legacy")
 sys.path.insert(0,a.client);import heptatorch as ht
 op=pathlib.Path(plan["owner_path"]);raw=op.read_bytes()
 assert len(raw)==14175 and hashlib.sha256(raw).hexdigest()=="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"
 OWNER=types.ModuleType("copy112_fixed_owner");OWNER.__file__=str(op);exec(compile(raw,str(op),"exec"),OWNER.__dict__)
else:
 assert a.entry_policy=="reference"
 import torch as ht
 ht.set_num_threads(1)
 assert ht.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"and ht.__version__=="2.15.0+cpu"
 installation_raw=pathlib.Path(a.installation).read_bytes()
 assert len(installation_raw)==9408 and hashlib.sha256(installation_raw).hexdigest()=="cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865"
 INSTALLATION=types.ModuleType("copy_phase64_original_installation");INSTALLATION.__file__=a.installation
 exec(compile(installation_raw,a.installation,"exec"),INSTALLATION.__dict__)
 installation_state=INSTALLATION.begin(a.repository,O,ht,a.wheel,a.pip_install)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}

def error(e):return {"type":type(e).__name__,"message":str(e)}

def observe(t):
 if t is None:return None
 raw=t._values()[1]if native else bytes(t.detach().contiguous().reshape(-1).view(ht.uint8).tolist())
 width=4 if t.dtype is ht.float32 else 8;fmt="I"if width==4 else"Q"
 out={"words":list(struct.unpack("<%d%s"%(len(raw)//width,fmt),raw)),"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),"dtype":"float32"if width==4 else"float64","version":t._version,"requires_grad":bool(t.requires_grad),"is_leaf":bool(t.is_leaf)}
 node=t.grad_fn;out["grad_fn"]=None if node is None else node.name();out["grad_fn_identity_stable"]=node is t.grad_fn
 return out

def tensor(raw,shape,requires,session,dtype):
 d=getattr(ht,dtype)
 if native:return session.from_bytes(raw,shape,dtype=d,requires_grad=requires)
 t=(ht.frombuffer(bytearray(raw),dtype=d).clone().reshape(shape).clone()if raw else ht.empty(shape,dtype=d))
 return t.requires_grad_(requires)

def grad(t,owned):
 g=t.grad
 if g is not None:owned.append(g)
 return observe(g)

def replay(case):
 src=case/"native";dst=case/"replay";frames=(src/"requests.frames.bin").read_bytes();at=count=0
 with OWNER.replay_type(ht.NativeSession)(a.image,expected_sha256=a.expected,trace_directory=dst,timeout=10)as session:
  while at<len(frames):
   magic,size=struct.unpack_from("<8sQ",frames,at);assert magic==b"HTOWNR01"and at+16+size<=len(frames)
   body=frames[at+16:at+16+size];at+=16+size
   try:session.exchange(body)
   except ht.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 report=json.loads((dst/"full-owner-replay.json").read_bytes());assert report["status"]=="PASS"
 return {"frames":count,"all_wire_bytes_equal":True,"owner_reads":report["reads"]}

def raw_refusals(session, collector, inp, c):
 rows=[]
 with session._gate:
  for version in c["rejected_versions"]:
   body=ht.encode_packet([(60018,version,1,inp._handle,getattr(ht,c["target"]).value,0)])
   before=collector.capture("before-version-%d"%version)
   try:
    ht.NativeSession.exchange(session.native,body,expected_opcodes=(60018,))
   except ht.NativeError as e:
    status=e.status
   else:
    raise AssertionError("invalid raw version was accepted: %d"%version)
   after=collector.capture("after-version-%d"%version)
   assert status==7,(c["id"],version,"exact original refusal status",status,7)
   assert before["raw"]==after["raw"]and before["record"]["pointer"]==after["record"]["pointer"],"raw version refusal preserves full Owner bytes and pointer"
   rows.append(dict(version=version,status=status,request=pin(body),owner_before=before["record"],owner_after=after["record"],all_owner_bytes_and_pointer_unchanged=True))
 return rows

def public_wire(case,start,end,c):
 raw=(case/"native/requests.frames.bin").read_bytes();at=0;frames=[]
 while at<len(raw):
  magic,size=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01"and at+16+size<=len(raw)
  body=raw[at+16:at+16+size];at+=16+size
  assert len(body)>=32
  count,extent,versioned=struct.unpack_from("<3Q",body,8)
  assert extent==len(body)and 32+64*count<=len(body)
  frames.append((body[:8],[list(struct.unpack_from("<8Q",body,32+64*i))for i in range(count)]))
 assert 0<=start<end<=len(frames)
 selected=[record for magic,records in frames[start:end]for record in records if record[0]in(60018,108)]
 assert len(selected)==1,(c["id"],selected)
 command=selected[0]
 expected_opcode=60018 if c["rank"]>4 or c["requires_grad"]else 108
 assert command[0]==expected_opcode,(c["id"],command,expected_opcode)
 if command[0]==60018:
  expected_version=c["expected_public_version"]if a.entry_policy=="current"else 1
  assert command[1]==expected_version and command[2]==1 and command[4]==getattr(ht,c["target"]).value
 return dict(first_frame=start+1,last_frame=end,command=command,actual_copy_call_verified=True)

rows=[]
for c in plan["cases"]:
 case=O/c["id"];case.mkdir();r=dict(id=c["id"],status="PASS_OBSERVATION");owned=[];session=collector=None;obs={};stage="input";wire_range=None
 try:
  with warnings.catch_warnings(record=True)as captured:
   warnings.simplefilter("always")
   if native:session=ht.TensorSession(a.image,expected_sha256=a.expected,trace_directory=case/"native",timeout=10)
   root=tensor(bytes.fromhex(c["raw"]),c["root_shape"],c["requires_grad"],session,c["dtype"]);owned.append(root)
   if native:
    collector=OWNER.Collector(session.native,case/"native/owners");collector.bind_root(root._handle)
   inp=root
   if c["view"]:
    v=c["view"];inp=root.as_strided(v["shape"],v["stride"],v["offset"]);owned.append(inp)
   if c["requires_grad"]:inp.retain_grad()
   obs["root_before"]=observe(root);obs["input_before"]=observe(inp)
   if native and a.entry_policy=="current":r["raw_version_refusals"]=raw_refusals(session,collector,inp,c)
   else:r["raw_version_refusals"]=[]
   stage="identity-copy-false"
   with ht.no_grad()if c["no_grad"]else ht.enable_grad():same=inp.to(getattr(ht,c["dtype"]),copy=False)
   obs["same_dtype_copy_false_identity"]=same is inp;assert same is inp
   stage="public-copy-true"
   if native:
    collector.capture("before-public-copy");wire_start=session.native._completed
   with ht.no_grad()if c["no_grad"]else ht.enable_grad():out=inp.to(getattr(ht,c["target"]),copy=True)
   owned.append(out)
   if native:
    wire_range=(wire_start,session.native._completed);collector.capture("after-public-copy")
   obs["copy_true_new_object"]=out is not inp;assert out is not inp
   obs["output_before"]=observe(out);obs["root_after_copy"]=observe(root);obs["input_after_copy"]=observe(inp)
   assert obs["root_before"]==obs["root_after_copy"]and obs["input_before"]==obs["input_after_copy"],"public copy preserves source values and complete public metadata"
   active=c["requires_grad"]and not c["no_grad"]
   assert bool(out.requires_grad)==active
   if active:out.retain_grad()
   n=math.prod(out.shape);seed_raw=struct.pack("<%d%s"%(n,"f"if c["target"]=="float32"else"d"),*([2.0]*n))
   seed=tensor(seed_raw,list(out.shape),False,session,c["target"]);owned.append(seed)
   obs["backward"]=[]
   for index,retain in enumerate(c["backward_retain"]):
    stage="backward-%d"%index
    try:
     out.backward(seed,retain_graph=retain);event=dict(kind="return",retain_graph=retain)
    except Exception as e:event=dict(kind="raise",retain_graph=retain,error=error(e))
    if native:collector.capture(stage)
    event.update(root_grad=grad(root,owned),input_grad=grad(inp,owned),output_grad=grad(out,owned),root=observe(root),input=observe(inp),output=observe(out))
    obs["backward"].append(event)
   if active:assert [x["kind"]for x in obs["backward"][:2]]==["return","return"],"the retained and following actual backward both return; the third result is compared to the real reference"
   else:assert [x["kind"]for x in obs["backward"]]==["raise"],"non-differentiable copy refuses backward"
   r["outcome"]=dict(kind="observed",observation=obs)
   r["warnings"]=[dict(category=type(w.message).__name__,message=str(w.message))for w in captured]
 except Exception as e:
  r["outcome"]=dict(kind="raise",stage=stage,error=error(e),partial_observation=obs);r["exception_traceback"]=traceback.format_exc()
  if "captured"in locals():r["warnings"]=[dict(category=type(w.message).__name__,message=str(w.message))for w in captured]
 finally:
  if session is not None:
   try:
    for item in reversed(owned):
     if not item._released:item.release()
    r["audit"]=session.audit();r["ownership"]=collector.finish_after_release()if collector else None
   except Exception as e:r["status"]="FAIL_OBSERVATION";r["cleanup_error"]=dict(error=error(e),traceback=traceback.format_exc())
   finally:
    try:session.close()
    except Exception as e:r["status"]="FAIL_OBSERVATION";r["close_error"]=error(e)
 if session is not None:
  try:
   r["replay"]=replay(case)
   if wire_range:r["public_copy_wire"]=public_wire(case,*wire_range,c)
  except Exception as e:r["status"]="FAIL_OBSERVATION";r["replay_error"]=dict(error=error(e),traceback=traceback.format_exc())
 rows.append(r);(case/"RESULT.json").write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
report=dict(schema="r54.copy-entry.public112.actual.v1",backend=a.backend,entry_policy=a.entry_policy,
 python=sys.version,torch_version=getattr(ht,"__version__",None),torch_git=getattr(getattr(ht,"version",None),"git_version",None),
 torch_build=ht.__config__.show()if not native else None,torch_cpu=ht.backends.cpu.get_cpu_capability()if not native else None,
 threads=ht.get_num_threads()if not native else None,cases=rows,observed=sum(r["status"]=="PASS_OBSERVATION"and r["outcome"]["kind"]=="observed"for r in rows),
 native_sessions=sum("replay"in r for r in rows),raw_refusals=sum(len(r.get("raw_version_refusals",[]))for r in rows),
 native_imported_oracle_modules=[name for name in sys.modules if native and(name=="torch"or name.startswith("torch.")or name=="numpy"or name.startswith("numpy."))])
assert not report["native_imported_oracle_modules"]
report["immutable_installation"]=INSTALLATION.finish(installation_state,ht)if not native else None
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(O/"REPORT.json").write_bytes(raw)
print(json.dumps(dict(cases=len(rows),observed=report["observed"],native_sessions=report["native_sessions"],raw_refusals=report["raw_refusals"],report=pin(raw)),sort_keys=True))
sys.exit(0 if report["observed"]==112 and(not native or(report["native_sessions"]==112 and(report["raw_refusals"]==448 if a.entry_policy=="current"else report["raw_refusals"]==0)))else 1)
