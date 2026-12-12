#!/usr/bin/env python3
"""Actual-HIA whole-entry equivalence on selected unchanged original135318 Torch records."""
from pathlib import Path
import ast,collections,hashlib,json,lzma,re,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";C=B/"continuation-inputs"
P=B/"rankn-i64-dims-reduce-draft-v1/native-build-v1/runtime.hepta";PS="5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642"
S=B/"rankn152-singleton-copy-draft-v1/source-v2/aggregate.hepta";SS="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"
O=B/"rankn152-singleton-copy-fixed-reference-entry-controls-v4";REF=B/"rankn-i64-dims-reference-recovery-v1/observations.jsonl"
RS="519576b0560600e3a3cb604a536720b44586a1190113f579e9620c56c828f48f";TAG=1<<63;WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(x):return(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete input");b=path.read_bytes();z=path.lstat()
 need(meta(a)==meta(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole stable source "+str(path));row=dict(bytes=len(b),sha256=sha(b))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"one immutable input");WATCH[str(path)]=row;return b
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def select_rows():
 a=REF.lstat();h=hashlib.sha256();size=count=0;buckets={"fast":{},"general":{}}
 with REF.open("rb")as f:
  for line in f:
   need(line.endswith(b"\n"),"whole original JSONL");h.update(line);size+=len(line);row=json.loads(line);spec=row["spec"]
   need(spec["index"]==count,"original sequential135318");count+=1
   if row["status"]!="SUCCESS":continue
   g=spec["geometry"];bc=row["before"]["numel"];oc=row["output"]["numel"]
   if g["rank"]not in {0,1,2,4,5,7,8,16,63,64}or bc>24 or oc>24 or row["before"]["storage_bytes"]>8192:continue
   mode="fast"if bc>0 and bc==oc else"general";layout="constant"if all(x==0 for x in g["strides"])else("C"if row["before"]["contiguous"]else g["layout"])
   key=(g["rank"],layout,spec["operation"],int(spec["keepdim"]),int(bc>1));buckets[mode].setdefault(key,(row,line))
 z=REF.lstat();need(meta(a)==meta(z)and count==135318 and size==355121195 and h.hexdigest()==RS,"entire frozen reference stream")
 WATCH[str(REF)]=dict(bytes=size,sha256=RS);chosen=[]
 for mode,limit in(("fast",72),("general",24)):
  ranks=collections.defaultdict(list)
  for key,pair in sorted(buckets[mode].items()):ranks[key[0]].append((key,*pair))
  group=[];seen=set();ordered=sorted(buckets[mode].items(),key=lambda x:(-x[0][4],x[0]))
  attributes=[(0,v)for v in sorted({k[0]for k,_ in ordered})]+[(1,v)for v in sorted({k[1]for k,_ in ordered})]+[(2,v)for v in ("sum","amin","amax")]+[(3,v)for v in (0,1)]+[(4,v)for v in (0,1)]
  def take(key,pair):
   if pair[0]["spec"]["index"]not in seen and len(group)<limit:
    seen.add(pair[0]["spec"]["index"]);group.append((mode,key,*pair))
  for axis,value in attributes:
   found=next(((k,pair)for k,pair in ordered if k[axis]==value),None)
   if found:take(*found)
  round_no=0
  for rank in ranks:ranks[rank].sort(key=lambda x:(-x[0][4],x[0]))
  while len(group)<limit:
   moved=False
   for rank in sorted(ranks):
    if round_no<len(ranks[rank]):
     key,row,line=ranks[rank][round_no];take(key,(row,line));moved=True
   if not moved:break
   round_no+=1
  chosen+=group
 need(any(k[0]==64 for _,k,_,_ in chosen)and any(k[1]=="constant"for _,k,_,_ in chosen),"rank64 and zero-stride fixed examples")
 return chosen,dict(original_cases=count,original_bytes=size,original_sha256=RS,eligible_buckets={k:len(v)for k,v in buckets.items()},selected=dict(collections.Counter(x[0]for x in chosen)))
def capture(e,handle,m,w,obs):
 before=bytes(e["buffers"][1]);reply=m.run_entry(e,w.packet([(147,1,2,handle)]));status,records=w.parse(reply)
 need(status==0 and len(records)==1 and records[0]["value"]==handle and bytes(e["buffers"][1])==before,"whole successful query preserves Owner")
 raw=records[0]["payload"];q=struct.unpack("<%dQ"%(len(raw)//8),raw);rank=q[2]
 need(q[0]==1 and q[1]==2 and len(q)==14+2*rank,"entire I64 query")
 shape=list(q[14:14+rank]);strides=list(q[14+rank:]);node=e["run"]("rankn_lookup",[1,handle],None);ptr=e["run"]("dptr",[1,node],None);at=e["run"]("object_address",[1,ptr],None)
 words=list(struct.unpack_from("<84Q",before,at));sr=e["run"]("so_storage_live",[1,q[6]],None);data=e["run"]("so_uget",[1,sr+16],None);length=e["run"]("so_uget",[1,sr+24],None)
 start=e["run"]("object_address",[1,TAG+data],None);need(0<=start<=start+length<=len(before)and length==q[5]*8,"full actual Storage")
 status,rr=w.parse(m.run_entry(e,w.packet([(147,1,3,handle)])));need(status==0 and len(rr)==1 and rr[0]["value"]==handle and bytes(e["buffers"][1])==before,"all logical bytes and readonly Owner")
 need(words[0]==rank and words[1]==q[3]and words[27:30]==[q[6],q[7],q[4]*8],"query binds complete descriptor")
 result=dict(shape=shape,strides=strides,numel=q[3],storage_offset=q[4]*8,storage_bytes=length,version=q[8],dtype="torch.int64",element_width=8,requires_grad=words[4],is_leaf=words[5]==0,is_view=bool(words[51]),base_is_none=words[83]==0,grad_fn=None if words[5]==0 else"NONZERO",contiguous=obs["contiguous"](shape,strides),channels_last=obs["channels_last"](shape,strides),physical_hex=before[start:start+length].hex(),logical_hex=rr[0]["payload"].hex())
 return result,dict(handle=handle,storage=q[6],version=q[7])
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure model interpreter")
 O.mkdir();stage="inputs";completed=[];started=time.monotonic()
 try:
  parent=read(P,PS);candidate=read(S,SS);ep=C/"model-rrelu-saved-order-entry-v4.py";eraw=read(ep,"9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894")
  old=b'need(len(bodies)==1177,"complete runtime functions")';new=b'need(len(bodies) in (1409,1411),"complete bound1409/1411 runtime functions")'
  need(eraw.count(old)==1,"one original engine identity anchor");derived=eraw.replace(old,new);need(derived.replace(new,old)==eraw,"complete engine inverse")
  write(O/"engine1409_1411.py",derived);write(O/"engine-whole-inverse.json",js(dict(original_path=str(ep),original_text=eraw.decode(),original_sha256=sha(eraw),old=old.decode(),new=new.decode(),derived_sha256=sha(derived),whole_inverse=True)))
  m=type(sys)("rankn152_singleton_entry");m.__file__=str(O/"engine1409_1411.py");sys.modules[m.__name__]=m;exec(compile(derived,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
  proto=read(T/"rankn_i64_dims_resources_v2/protocol.py","06d395f53a43ed1b66ba985e18fbf52e102d961664140776facb935f5c0ec237")
  nodes=[n for n in ast.parse(proto).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in("Payload","packet","parse")]
  need(len(nodes)==3,"three whole original wire definitions");w=type(sys)("rankn152_frozen_wire");w.struct=struct;w.MIB=1<<20
  exec(compile(ast.Module(body=nodes,type_ignores=[]),"<original-wire-AST>","exec"),w.__dict__)
  refpath=T/"rankn_i64_dims_reference_v1/reference.py";gatepath=T/"rankn_i64_dims_reduce_qualification_v3/gate.py"
  refraw=read(refpath,"312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e")
  gateraw=read(gatepath,"63911ae068ddfae1272c15b14cafdee9582ca982dd693cae8bac5cab3e8e4df0")
  refcontract=json.loads(read(T/"rankn_i64_dims_reference_v1/reference-contract.json","7a3cd3e93e1665088f359692b92a8aa5665558afd1113d0349468f48bd7c0543"))
  need(refcontract["local_inputs"]["reference.py"]==sha(refraw),"original fixed observer binding")
  ownraw=read(Path(__file__))
  def snapshot_expression(raw,name):
   fn=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
   ds=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="dict"and any(k.arg=="storage_offset"for k in n.keywords)]
   need(len(ds)==1,"unique complete snapshot dict");return ds[0]
  original_snapshot=snapshot_expression(refraw,"snapshot");native_snapshot=snapshot_expression(gateraw,"capture");model_snapshot=snapshot_expression(ownraw,"capture")
  expected_fields={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
  units={}
  for label,node,expression in(("fixed_Torch",original_snapshot,"offset*w"),("original_native",native_snapshot,'seen["offset"]*8'),("model",model_snapshot,"q[4]*8")):
   need({k.arg for k in node.keywords}==expected_fields,"all original17 snapshot fields")
   value=next(k.value for k in node.keywords if k.arg=="storage_offset")
   need(ast.dump(value,include_attributes=False)==ast.dump(ast.parse(expression,mode="eval").body,include_attributes=False),"actual byte-offset AST "+label)
   units[label]=ast.dump(value,include_attributes=False)
  write(O/"snapshot-byte-offset-unit-proof.json",js(dict(status="PASS_EXPLICIT_ORIGINAL_BYTE_OFFSET_MAPPING",fields=sorted(expected_fields),original_reference_sha256=sha(refraw),original_native_gate_sha256=sha(gateraw),model_sha256=sha(ownraw),complete_actual_AST=units,reference_expectations_changed=False)))
  obs={}
  for path,pin,name in((T/"rankn_i64_dims_resources_v2/original_gate.py","48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40","contiguous"),(T/"rankn_i64_dims_resources_v2/gate.py","ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2","channels_last")):
   raw=read(path,pin);fn=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
   exec(compile(ast.Module(body=[fn],type_ignores=[]),"<original-observer-AST>","exec"),obs)
  bp=B/"rankn152-resource12-native-v2/owners/a42544b0893e9eb0af82f4bb69d7d6fecf0f30f785fda642f831176d1fbf21ce.owner.xz"
  baseline=lzma.decompress(read(bp,"4330a1d601167296538a197a0d9d549a6bc42af72b18c314164c650368aca898"));need(len(baseline)==699024 and sha(baseline)=="a42544b0893e9eb0af82f4bb69d7d6fecf0f30f785fda642f831176d1fbf21ce","whole actual baseline")
  write(O/"actual-baseline-owner.bin",baseline);rows,census=select_rows();write(O/"selected-original-reference.jsonl",b"".join(x[3]for x in rows))
  write(O/"selection.json",js(dict(census=census,indices=[x[2]["spec"]["index"]for x in rows],rule="first original success per rank/layout/action/keep bucket; round-robin ranks0,1,2,4,5,7,8,16,63,64; max72 positive-single-contribution and24 general; numel<=24/storage<=8192")))
  engines=[]
  for label,raw in(("original1409",parent),("candidate1411",candidate)):
   folder=O/label;folder.mkdir();engines.append(m.make_engine(raw,baseline,b"",folder))
  def execute(e,row):
   e["buffers"][1]=bytearray(baseline);need(not any(e["read_loans"].values()),"no outstanding borrow")
   spec=row["spec"];g=spec["geometry"];data=bytes.fromhex(g["physical_hex"]);rank=len(g["shape"])
   geometry=struct.pack("<%dQ"%(4+2*rank),2,rank,g["offset"],len(data)//8,*g["shape"],*g["strides"])
   beforecalls=dict(e["calls"]);request=w.packet([(147,1,1,w.Payload(geometry),len(geometry),w.Payload(data),len(data),0)])
   status,recs=w.parse(m.run_entry(e,request));need(status==0 and len(recs)==1,"actual147 construction")
   handle=recs[0]["value"];initial,ii=capture(e,handle,m,w,obs);need(initial==row["before"],"every frozen input field and byte")
   before=bytes(e["buffers"][1]);axes=spec["dim"]["axes"];axisdata=struct.pack("<%dq"%len(axes),*axes)
   request=w.packet([(152,1,{"sum":1,"amin":3,"amax":4}[spec["operation"]],handle,w.Payload(axisdata)if axisdata else 0,len(axes),int(spec["keepdim"]),0)])
   response=m.run_entry(e,request);status,recs=w.parse(response);need(status==0 and len(recs)==1,"actual152 success on original successful reference")
   output_handle=recs[0]["value"];output,oi=capture(e,output_handle,m,w,obs);input_after,_=capture(e,handle,m,w,obs)
   need(output==row["output"]and input_after==row["input_after"],"all frozen I64 output/input-after exact words and metadata")
   need(row["same_tensor"]is False and row["same_storage"]is False and all(oi[k]!=ii[k]for k in("handle","storage","version")),"fresh Tensor/Storage/Version")
   status,ar=w.parse(m.run_entry(e,w.packet([(53,)])));need(status==0 and ar[0]["value"]==1 and e["run"]("so_audit",[1],None)==0,"complete public/internal audit")
   after=bytes(e["buffers"][1]);status,recs=w.parse(m.run_entry(e,w.packet([(147,1,5,output_handle),(147,1,5,handle)])))
   need(status==0 and len(recs)==2 and e["run"]("so_audit",[1],None)==0,"complete actual releases and audit")
   return dict(request=request,response=response,before=before,after=after,released=bytes(e["buffers"][1]),calls={k:v-beforecalls.get(k,0)for k,v in e["calls"].items()if v-beforecalls.get(k,0)})
  prior=B/"rankn152-singleton-copy-fixed-reference-entry-model-v2"
  prior_authority=read(prior/"actual-authority-raw-v1.json","128d16703ed9e24a9f658e64a1329ed721b1198f53a383908da6e6827f09edba")
  authority=json.loads(prior_authority)
  def actual_tool(value):
   need(value.get("isError")is False,"successful actual H read")
   blocks=[x["text"]for x in value["content"]if x["type"]=="text"];need(len(blocks)==1,"one complete raw H object");return json.loads(blocks[0])
  terminal=actual_tool(authority["status_response"]);logs=actual_tool(authority["output_response"]);launch=actual_tool(authority["launch_response"])
  need(terminal["job_id"]==logs["job_id"]==launch["job"]["id"]=="1a269ac4dfc-10ced-df2e","exact original failed model identity")
  need(terminal["state"]=="failed"and terminal["exit_code"]==1 and terminal["terminal_publication_confirmed"]is True and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"retained authoritative model FAIL")
  for name in("stdout","stderr"):
   stream=logs[name];raw=bytes.fromhex(stream["bytes_hex"]);need(raw.decode()==stream["text"]and stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)and stream["eof"]is True,"whole original failed stream")
   need(terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(raw)and terminal["log_synced"][name]is True and terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None,"complete durable actual stream")
  failed=json.loads(read(prior/"failure.json","f1c6d73ed5f6e1e8ae21896e9e69f6e6ee83bf96788e2455f8cdfe6069e4a889"))
  need(failed["completed"]==96 and failed["stage"]=="repeat-zero"and "complete mutant inverse"in failed["traceback"]and "complete mutant inverse"in logs["stderr"]["text"],"failure before first semantic execution, after all96")
  req=authority["launch_request"];need(req["args"]==["-I","-S","-B",str(C/"model-rankn152-singleton-copy-fixed-reference-entry-v2.py")]and req["timeout_seconds"]==900 and req["cpu_quota_percent"]==100 and req["memory_max_bytes"]==1073741824,"same actual model budget")
  read(C/"model-rankn152-singleton-copy-fixed-reference-entry-v2.py","cf7d4dc076df0b0dd9c6e27685e3018778e56de4c7fd111ebfe0c44b0945573c")
  prior_seconds=(terminal["at_unix_ms"]-launch["job"]["created_unix_ms"])/1000
  need(prior_seconds==121.786,"actual original df2e elapsed")
  failed_controls=B/"rankn152-singleton-copy-fixed-reference-entry-controls-v3"
  controls_authority_raw=read(failed_controls/"actual-authority-raw-v1.json","ff9e0fa9a3d7c5a858d03af0550232cdf603ca55a7bf56c22d6945ae5df5aa9a")
  controls_authority=json.loads(controls_authority_raw);ct=actual_tool(controls_authority["status_response"]);cl=actual_tool(controls_authority["launch_response"]);co=actual_tool(controls_authority["output_response"])
  need(ct["job_id"]==cl["job"]["id"]==co["job_id"]=="1a269b3ce20-10ced-e004","exact retained real surviving-control job")
  need(ct["state"]=="failed"and ct["exit_code"]==1 and ct["terminal_publication_confirmed"]is True and ct["output_complete"]is True and ct["output_durable"]is True and ct["timed_out"]is False and ct["cancelled"]is False,"e004 remains genuine authoritative FAIL")
  for name in("stdout","stderr"):
   stream=co[name];raw=bytes.fromhex(stream["bytes_hex"]);need(raw.decode()==stream["text"]and stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)and stream["eof"]is True,"whole e004 stream")
   need(ct["log_bytes"][name]["seen"]==ct["log_bytes"][name]["stored"]==len(raw)and ct["log_synced"][name]is True and ct["log_truncated"][name]is False and ct["log_errors"][name]is None,"durable e004 full stream")
  cf=json.loads(read(failed_controls/"failure.json","3ddf21a7520b32a6a60db83801f3c4f51613d1240bb376ec4de8bf402aef7614"))
  need(cf["stage"]=="skip-repeat-word"and cf["completed"]==96 and "original fixed predicate detects real HIA mutant skip-repeat-word"in cf["traceback"],"retained fifth semantic survivor; not a source construction failure")
  cr=controls_authority["launch_request"];need(cr["args"]==["-I","-S","-B",str(C/"model-rankn152-singleton-copy-fixed-reference-controls-v3.py")]and cr["timeout_seconds"]==778 and cr["cpu_quota_percent"]==100 and cr["memory_max_bytes"]==1073741824,"original failed continuation actual limits")
  read(C/"model-rankn152-singleton-copy-fixed-reference-controls-v3.py","fdb7f6b8e98b53669f7adff746c9cb7c575e30d785582e1f4f16bd99e308a680")
  controls_seconds=(ct["at_unix_ms"]-cl["job"]["created_unix_ms"])/1000
  need(controls_seconds==102.356 and prior_seconds+controls_seconds+675<=900,"both actual failed jobs charged to original900")
  need(not(failed_controls/"semantic-controls.json").exists(),"no fabricated previous per-control result catalog")
  write(O/"retained-survivor-and-budget.json",js(dict(df2e_job=terminal["job_id"],df2e_seconds=prior_seconds,e004_job=ct["job_id"],e004_seconds=controls_seconds,e004_survivor="skip-repeat-word",both_jobs_remain_failed=True,previous_first4_counterexample_details_not_persisted=True,reason_for_repeating_first4="v3 retained only in-memory counterexamples; no detailed actual per-control records survive",all8_run_independently=True,remaining_seconds=675,original900_seconds=900)))

  prior_cases=json.loads(read(prior/"all-cases.json","eac9c5aa854cefc3581decb47baa769566d84e7345f86fce0c0990f2ff5798eb"))
  prior_selected=read(prior/"selected-original-reference.jsonl","010806e5b84c31a445242e7482c8afe9159852b0cc5047f80bc731469a9b9a66")
  need(prior_selected==b"".join(x[3]for x in rows)and len(prior_cases)==len(rows)==96,"same96 original selected rows and order")
  observer_path=T/"rankn_i64_dims_reduce_qualification_v3/observer.py"
  observer_raw=read(observer_path,"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
  observer=type(sys)("original_independent_physical_observer");exec(compile(observer_raw,str(observer_path),"exec"),observer.__dict__)
  native_raw=read(T/"rankn_i64_dims_reduce_qualification_v3/native.py","4e47e48d5704f643752073189650294e2f8e7253b2422e3c6123f4c4faece44b")
  plain={"need":need,"math":__import__("math"),"SNAPSHOT_FIELDS":expected_fields}
  names={"capture","compare_capture","contiguous","channels_last"}
  original_nodes=[n for n in ast.parse(gateraw).body if isinstance(n,ast.FunctionDef)and n.name in names]
  need({n.name for n in original_nodes}==names,"four entire original physical comparison functions")
  original_nodes.append(next(n for n in ast.parse(native_raw).body if isinstance(n,ast.FunctionDef)and n.name=="input_witness"))
  exec(compile(ast.Module(body=original_nodes,type_ignores=[]),"<unaltered-original-physical-reader-AST>","exec"),plain)
  files=[];decoded=[];expected_directories={"%06d"%x[2]["spec"]["index"]for x in rows}
  need({x.name for x in(prior/"cases").iterdir()}==expected_directories,"all and only original96 case directories")
  for (mode,key,row,line),record in zip(rows,prior_cases):
   stage="independent-reread-"+str(row["spec"]["index"]);idx=row["spec"]["index"];folder=prior/"cases"/("%06d"%idx)
   need(record["original_index"]==idx and record["mode"]==mode and record["bucket"]==list(key)and record["all_frozen_reference_predicates"]is True,"complete original case record")
   names=("request","response","before","after","released");need({x.name for x in folder.iterdir()}=={n+".bin"for n in names}|{"report.json"},"whole case file census")
   case_report=json.loads(read(folder/"report.json"));need(case_report==record,"whole actual case report equals original aggregate")
   payload={}
   for name in names:
    path=folder/(name+".bin");pin=record["whole_equal"][name];payload[name]=read(path,pin["sha256"]);need(len(payload[name])==pin["bytes"],"every physical extent matches")
    files.append(dict(path=str(path),bytes=len(payload[name]),sha256=pin["sha256"],mode=stat.S_IMODE(path.stat().st_mode)))
   path=folder/"report.json";files.append(dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path.read_bytes()),mode=stat.S_IMODE(path.stat().st_mode)))
   request=payload["request"];command=struct.unpack_from("<8Q",request,32);source_handle=command[3];axes=row["spec"]["dim"]["axes"];axisdata=struct.pack("<%dq"%len(axes),*axes)
   need(request==w.packet([(152,1,{"sum":1,"amin":3,"amax":4}[row["spec"]["operation"]],source_handle,w.Payload(axisdata)if axisdata else 0,len(axes),int(row["spec"]["keepdim"]),0)]),"all recorded requests bind exact frozen operation axes keep")
   status,response=w.parse(payload["response"]);need(status==0 and len(response)==1 and response[0]["opcode"]==152 and response[0]["payload"]==b"","complete original152 response")
   out=response[0]["value"];before_memory=observer.Memory(payload["before"]);after_memory=observer.Memory(payload["after"]);released_memory=observer.Memory(payload["released"])
   source_before,sb=plain["capture"](before_memory,source_handle);source_after,sa=plain["capture"](after_memory,source_handle);result,ob=plain["capture"](after_memory,out)
   plain["compare_capture"](source_before,row["before"],"all17 source-before");plain["compare_capture"](source_after,row["input_after"],"all17 source-after");plain["compare_capture"](result,row["output"],"all17 output")
   need(plain["input_witness"](before_memory,source_handle)==plain["input_witness"](after_memory,source_handle),"whole input descriptor/public/Storage/Version/geometry regions unchanged")
   need(row["same_tensor"]is False and row["same_storage"]is False and all(sb[k]!=ob[k]for k in("token","storage","version_handle","node")),"actual distinct output ownership")
   need(released_memory.live_tensor_count()==0 and released_memory.geometry_holds()=={},"all Tensor and geometry references released")
   need(bool(record["candidate_calls"].get("rankn_i64_dims_singleton_copy",0))==(mode=="fast")and not record["original_calls"].get("rankn_i64_dims_singleton_copy",0),"actual original path coverage retained")
   decoded.append(dict(original_index=idx,all17_frozen_fields_and_all_words=True,whole_original_input_witness=True,full_released_owner_read=True,bytes_read=sum(len(v)for v in payload.values())))
   completed.append(record)
  positive_reread=dict(status="PASS_INDEPENDENT_COMPLETE96_PHYSICAL_REREAD_OF_RETAINED_FAILED_JOB",original_job="1a269ac4dfc-10ced-df2e",original_job_remains_failed=True,original_authority_sha256=sha(prior_authority),cases=len(decoded),complete_case_files=len(files),total_case_bytes=sum(x["bytes"]for x in files),files=files,cases_decoded=decoded,original_complete_comparator_AST=True,positive_operations_reexecuted=False,native_executed=False,Torch_executed=False)
  write(O/"independent96-reread.json",js(positive_reread))
  write(O/"all-cases.json",js(completed))
  supplement_root=B/"rankn152-singleton-three-fixed-reference-v1";supplement_source=T/"rankn_i64_dims_singleton_reference_v1"
  supplement_authority_raw=read(supplement_root/"actual-authority-raw-v1.json","e8ae87ae69b91f85f3031f448669f34865064e03e98f7a721a6a3b8cf90dbfeb")
  supplement_authority=json.loads(supplement_authority_raw);st=actual_tool(supplement_authority["status_response"]);sl=actual_tool(supplement_authority["launch_response"]);so=actual_tool(supplement_authority["output_response"])
  need(st["job_id"]==sl["job"]["id"]==so["job_id"]=="1a269bd2c0e-10ced-e133"and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual independent3 fixed-Torch authority")
  for name in("stdout","stderr"):
   stream=so[name];raw=bytes.fromhex(stream["bytes_hex"]);need(raw.decode()==stream["text"]and stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)and stream["eof"]is True,"complete new3 actual stream")
   need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"durable new3 stream")
  sr=supplement_authority["launch_request"];need(sr["timeout_seconds"]==1800 and sr["cpu_quota_percent"]==200 and sr["memory_max_bytes"]==4294967296 and sr["executable"]==str(B/"native-activation-oracle-v1/oracle/bin/python")and sr["args"]==["-I","-B",str(supplement_source/"reference.py"),"--output",str(supplement_root),"--oracle-lock",str(B/"native-activation-oracle-v1/strict-oracle.lock"),"--expected-contract-sha256","063067277692541056e42c8f127fcd4a6843ff1c91b2dab619ae77a77f5c5596"],"unchanged actual original oracle/lock/limits")
  supplement_report=json.loads(read(supplement_root/"report.json","17397a1900ddf282adb995da77640a529a014978825c7c01042f378bfce4f807"))
  need(json.loads(so["stdout"]["text"].splitlines()[-1])==supplement_report and so["stderr"]["size"]==0,"actual emitted complete3 report")
  need(supplement_report["status"]=="PASS_FIXED_REFERENCE_ONLY"and supplement_report["cases"]==3 and supplement_report["counts"]["success"]==3 and supplement_report["counts"]["rejected"]==0 and supplement_report["candidate_executed"]is False and supplement_report["native_executed"]is False,"independent new3 reference only")
  custody=supplement_report["custody"];need(custody["installed_before_members"]==custody["installed_after_members"]==12567 and len(custody["original_eleven_checks"])==11 and all(x is True for x in custody["original_eleven_checks"].values()),"original11 and12567 complete custody")
  supplement_contract=json.loads(read(supplement_source/"reference-contract.json","063067277692541056e42c8f127fcd4a6843ff1c91b2dab619ae77a77f5c5596"))
  need(supplement_report["source_contract_sha256"]==sha((supplement_source/"reference-contract.json").read_bytes()),"actual new3 contract pin")
  for name,pin in supplement_contract["local_inputs"].items():read(supplement_source/name,pin)
  need(read(supplement_source/"reference.py","312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e")==refraw,"whole original reference observer unchanged")
  read(supplement_source/"observer-derivation.json","92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b")
  manifest=supplement_contract["finite_matrix_manifest"];need(len(read(manifest["path"],manifest["sha256"]))==manifest["bytes"],"whole premeasurement cases")
  supplement_raw=read(supplement_root/"observations.jsonl","5423c4f58078177c9e29083945add45df4ed57b4fe637768938ce33289ab3abd");need(len(supplement_raw)==5678 and supplement_report["observations"]==dict(bytes=len(supplement_raw),sha256=sha(supplement_raw)),"complete actual frozen3 observations")
  supplement_rows=[json.loads(line)for line in supplement_raw.splitlines()];need(len(supplement_rows)==3,"new denominator exactly3")
  case_scope={};case_raw=read(supplement_source/"cases.py","95e88d89bf62435996a90d2472eaaf7c31f4fc839afb94c25e41050c4ee756b7");exec(compile(case_raw,str(supplement_source/"cases.py"),"exec"),case_scope)
  need([row["spec"]for row in supplement_rows]==case_scope["rows"]()and case_scope["digest"](case_scope["rows"]())==supplement_contract["cases_sha256"]==supplement_report["cases_sha256"],"actual original premeasurement cases unchanged")
  supplemental_cases=[]
  for row in supplement_rows:
   idx=row["spec"]["index"];stage="new-independent3-"+str(idx);need(row["status"]=="SUCCESS","actual fixed independent success")
   results=[execute(e,row)for e in engines];folder=O/"independent3"/("%06d"%idx);folder.mkdir(parents=True)
   equal={}
   for name in("request","response","before","after","released"):
    need(results[0][name]==results[1][name],"new3 whole original/candidate bytes equal "+name)
    raw=results[1][name];write(folder/(name+".bin"),raw);equal[name]=dict(bytes=len(raw),sha256=sha(raw))
   record=dict(independent_index=idx,operation=row["spec"]["operation"],whole_equal=equal,all17_actual_frozen_fields_and_all_words=True,original_calls=results[0]["calls"],candidate_calls=results[1]["calls"])
   write(folder/"report.json",js(record));supplemental_cases.append(record)
  write(O/"independent3-cases.json",js(supplemental_cases))
  changes=[
   ("repeat-zero",b'value:u64 = call(rw_s,rw_source) {"function":"getw"}',b'value:u64 = const() {"value":0}'),
   ("force-constant",b'constant:bool = compare.eq(re_stride_union,re_zero)',b'constant:bool = compare.eq(re_zero,re_zero)'),
   ("wrong-input-offset",b'int.sub.wrap(cs_encoded,cs_one)',b'int.add.wrap(cs_encoded,cs_one)'),
   ("wrong-output-offset",b'output_delta:u64 = int.mul.wrap(cs_index,cs_width)',b'output_delta:u64 = int.mul.wrap(relative_offset,cs_width)'),
   ("skip-repeat-word",b'rs_one:u64 = const() {"value":1}',b'rs_one:u64 = const() {"value":2}'),
   ("general-wrong-mask",b'original:u64 = call(ge_s,ge_source,ge_output,ge_mask,ge_action)',b'original:u64 = call(ge_s,ge_source,ge_output,ge_action,ge_action)'),
   ("general-wrong-action",b'original:u64 = call(ge_s,ge_source,ge_output,ge_mask,ge_action)',b'original:u64 = call(ge_s,ge_source,ge_output,ge_mask,ge_mask)'),
   ("copy-source-from-output",b'source_physical:u64 = call(re_s,source_data) {"function":"object_address"}',b'source_physical:u64 = call(re_s,output_data) {"function":"object_address"}')]
  controls=[]
  for label,before,after in changes:
   stage=label;need(candidate.count(before)==1,"one real semantic mutation")
   matches=[x for x in re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",candidate,re.M)if before in x[0]]
   need(len(matches)==1,"one complete named function owns original mutation")
   match=matches[0];body=match[0];offset=body.index(before);changed_body=body[:offset]+after+body[offset+len(before):]
   restored_body=changed_body[:offset]+before+changed_body[offset+len(after):]
   need(restored_body==body,"complete original function inverse at recorded byte boundary")
   mutant=candidate[:match.start()]+changed_body+candidate[match.end():]
   need(mutant[:match.start()]+restored_body+mutant[match.start()+len(changed_body):]==candidate,"complete whole-source inverse")
   boundary=dict(function=match[1].decode(),function_start=match.start(),function_end=match.end(),instruction_offset=offset,before=before.decode(),after=after.decode(),original_body_sha256=sha(body),mutant_body_sha256=sha(changed_body))
   folder=O/"controls"/label;folder.mkdir(parents=True);engine=m.make_engine(mutant,baseline,b"",folder);counter=None;execution_error=None;attempts=[]
   write(folder/"complete-original-body.hepta",body);write(folder/"complete-mutated-body.hepta",changed_body);write(folder/"complete-boundary-inverse.json",js(boundary))
   ordered=sorted(rows,key=lambda x:(x[0]!="general"if label.startswith("general-")else x[0]!="fast",-x[1][4],x[1][1]!="constant"if label in("repeat-zero","skip-repeat-word")else x[1][1]=="constant"))
   original_order=[("original135318",row)for _,_,row,_ in ordered];new_order=[("independent3",row)for row in supplement_rows]
   order=new_order+original_order if label in("repeat-zero","skip-repeat-word","copy-source-from-output")else original_order+new_order
   for attempt_index,(namespace,row)in enumerate(order):
    item=dict(attempt=attempt_index,reference_namespace=namespace,reference_index=row["spec"]["index"],reference_sha256=sha(js(row)),outcome="NO_DIFFERENCE")
    try:
     observed=execute(engine,row)
     item["observed_complete_extents"]={name:dict(bytes=len(observed[name]),sha256=sha(observed[name]))for name in("request","response","before","after","released")}
    except(AssertionError,ValueError,KeyError,ZeroDivisionError,IndexError)as error:
     counter=dict(reference_namespace=namespace,reference_index=row["spec"]["index"],type=type(error).__name__,message=str(error))
     item.update(outcome="DETECTED",counterexample=counter)
    except Exception as error:
     execution_error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc());item.update(outcome="EXECUTION_ERROR_NOT_A_SEMANTIC_KILL",error=execution_error)
    write(folder/("attempt-%03d.json"%attempt_index),js(item));attempts.append(item)
    if counter is not None or execution_error is not None:
     evidence=folder/"counterexample";evidence.mkdir();evidence_files={}
     for name,raw in(("owner.bin",bytes(engine["buffers"][1])),("response-buffer.bin",bytes(engine["buffers"][2])),("last-request.bin",bytes(engine["buffers"][3])),("actual-reference.json",js(row))):
      write(evidence/name,raw);evidence_files[name]=dict(bytes=len(raw),sha256=sha(raw))
     response_buffer=bytes(engine["buffers"][2]);response_extent=None;response_parse_error=None
     try:
      magic,version,record_count,status=struct.unpack_from("<8s3Q",response_buffer);need(magic==b"HTORSP03"and version==3,"last actual response header")
      at=32
      if status:need(record_count==0,"last actual error response count")
      else:
       for _ in range(record_count):
        need(at+32<=len(response_buffer),"last response record bound");size=struct.unpack_from("<Q",response_buffer,at+24)[0];at+=32;need(size<=len(response_buffer)-at,"last response payload bound");at+=size
      last=response_buffer[:at];w.parse(last);write(evidence/"last-response.bin",last);response_extent=at;evidence_files["last-response.bin"]=dict(bytes=len(last),sha256=sha(last))
     except Exception as error:response_parse_error=dict(type=type(error).__name__,message=str(error))
     write(evidence/"actual-engine-record.json",js(m.engine_record(engine)))
     item["counterexample_evidence"]=dict(files=evidence_files,actual_last_response_extent=response_extent,response_parse_error=response_parse_error,full_buffer_bytes_preserved=True)
     break
   outcome="DETECTED"if counter is not None else("EXECUTION_ERROR"if execution_error is not None else"SURVIVED")
   result=dict(label=label,outcome=outcome,mutant_source_sha256=sha(mutant),whole_inverse=True,full_named_function_boundary=boundary,counterexample=counter,execution_error=execution_error,attempts=attempts,original96_and_new3_reference_values_unchanged=True,previous_e004_survivor_retained=True)
   write(folder/"result.json",js(result));controls.append(result)
   print(json.dumps(dict(stage="independent-control-complete",label=label,outcome=outcome,attempts=len(attempts),result_sha256=sha((folder/"result.json").read_bytes()))),flush=True)
  write(O/"semantic-controls.json",js(controls))
  detected=sum(row["outcome"]=="DETECTED"for row in controls)
  need(len(controls)==8,"all eight controls independently completed")
  for path,row in m.watched.items():read(path,row["sha256"])
  for path,row in list(WATCH.items()):
   if path!=str(REF):read(path,row["sha256"])
  write(O/"input-inventory.json",js(WATCH));write(O/"executed-hia.json",js({label:m.engine_record(e)for label,e in zip(("original1409","candidate1411"),engines)}))
  report=dict(status="PASS_SINGLETON_COPY_ORIGINAL96_REREAD_NEW3_AND8_CONTROLS"if detected==8 else"FAIL_SINGLETON_COPY_CONTROLS_SURVIVED_OR_ERRORED",parent_source_sha256=PS,source_sha256=SS,selected_cases=len(rows),selection=census,
   whole_Owner_and_response_and_released_Owner_equal=True,all_selected_frozen_Torch_predicates_unchanged=True,semantic_mutants=len(controls),semantic_mutants_detected=detected,semantic_control_results_sha256=sha((O/"semantic-controls.json").read_bytes()),independent_fixed_reference_cases=3,new3_positive_operations_executed=3,independent3_reference_sha256=sha(supplement_raw),independent3_authority_sha256=sha(supplement_authority_raw),independent3_results_sha256=sha((O/"independent3-cases.json").read_bytes()),
   actual_HIA_allocator_in_existing_Owner=True,original_integer_interpreter_inverse=True,original_read_write_boundaries_pinned=True,
   native_executed=False,Torch_executed=False,OS_allocator_growth_executed=False,compiler_executed=False,
   maximum128MiB_request_executed=False,original120second_performance_pending=True,
   snapshot_byte_offset_unit_proof_sha256=sha((O/"snapshot-byte-offset-unit-proof.json").read_bytes()),
   preserved_model_failure_job="1a269a51d71-10ced-de5a",input_only_diagnosis_job="1a269a96426-10ced-ded6",
   all_cases_sha256=sha((O/"all-cases.json").read_bytes()),independent96_reread_sha256=sha((O/"independent96-reread.json").read_bytes()),positive_operations_reexecuted=False,previous_positive_job_id="1a269ac4dfc-10ced-df2e",previous_positive_job_remains_failed=True,previous_positive_authority_sha256=sha(prior_authority),original_model_elapsed_seconds=prior_seconds,retained_survivor_model_elapsed_seconds=controls_seconds,previous_survivor_job="1a269b3ce20-10ced-e004",previous_survivor_authority_sha256=sha(controls_authority_raw),continuation_budget_seconds=675,original_cumulative_budget_seconds=900,seconds=time.monotonic()-started)
  need(prior_seconds+controls_seconds+report["seconds"]<=900,"original model cumulative900seconds retained")
  write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
  need(detected==8,"composite fails after all8 if any real control survives or execution errors")
 except BaseException:
  write(O/"failure.json",js(dict(status="FAIL_MODEL",stage=stage,completed=len(completed),traceback=traceback.format_exc(),native_executed=False,Torch_executed=False)));raise
if __name__=="__main__":main()
