#!/usr/bin/env python3
"""Record calls from exact client methods; no Session, HIA or numerical execution."""
import ast,base64,dataclasses,hashlib,json,operator,struct,sys,textwrap,types,zlib
PHASES=("before","after_backward","after_output_reference_deleted")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def checked(raw,want):
 need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"full bytes")
 return raw
def reference(plan_raw,observations_raw,report_raw,consumer_raw,spec,archive):
 refs=spec["reference"]
 plan=json.loads(checked(plan_raw,refs["plan"]));rows=json.loads(checked(observations_raw,refs["observations"]))
 report=json.loads(checked(report_raw,refs["report"]));consumer=json.loads(consumer_raw)
 need(len(rows)==58 and len(plan["cases"])==58,"original58 intact")
 need(report["torch"]=={"version":"2.15.0+cpu","git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"},"exact fixed Torch")
 need(report["cpu"]=={"capability":"AVX2","num_threads":1,"interop_threads":1},"original AVX2 and threads")
 need(len(report["eleven_checks"])==11 and all(v is True for v in report["eleven_checks"].values()),"eleven reference checks")
 a=consumer["reference_authority"];six={}
 for name,want in a["six"].items():six[name]=checked(a["whole_six_utf8"][name].encode(),want)
 need(set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete original actual six")
 ex=json.loads(six["exit.json"]);wit=json.loads(six["exit.witness.json"]);req=json.loads(six["request.json"])
 need(ex["exit_code"]==0 and not ex["timed_out"]and not ex["cancelled"]and ex["output_complete"]and ex["output_durable"],"original complete reference")
 need(ex["job_id"]==wit["job_id"]==a["job_id"] and ex["launch_nonce"]==wit["launch_nonce"]==a["nonce"],"original identity")
 need(wit["exit_sha256"]==pin(six["exit.json"])["sha256"],"original exit witness")
 need(req["timeout_seconds"]==300 and req["memory_max_bytes"]==4294967296,"original reference budget")
 for n,key in (("stdout.log","stdout"),("stderr.log","stderr")):
  need(ex["log_bytes"][key]=={"seen":len(six[n]),"stored":len(six[n])}and ex["log_synced"][key]and not ex["log_truncated"][key]and ex["log_errors"][key]is None,"original streams complete")
 stdout=json.loads(six["stdout.log"])
 need(stdout["calls"]==58 and {k:stdout["observations"][k]for k in("bytes","sha256")}==refs["observations"],"original stdout observation identity")
 need({k:stdout["report"][k]for k in("bytes","sha256")}==refs["report"],"original stdout report identity")
 compressed=base64.b64decode(archive,validate=True)
 need(pin(archive)=={"bytes":3796,"sha256":"5ecd81b461442cf2ff709caa5935b98f29b42d15fead89a20fdc1840ae717dff"},"published archive member")
 need(pin(compressed)=={"bytes":2845,"sha256":"647f84c127bd638c1be0d03a17e4be900bdb01ec59e851946eae0876f5c538ef"},"complete compressed reference")
 decoder=zlib.decompressobj();restored=decoder.decompress(compressed,len(observations_raw)+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==observations_raw,"byte-exact original observation restoration")
 facts=[]
 for i,row in enumerate(rows):
  need(row["case_id"]==i and row["case"]==plan["cases"][i],"all original case identities")
  c=row["case"]
  if c["kind"]!="permute":continue
  need(row["kind"]=="value" and row["backward"]=={"kind":"value"},"original successful permute observation")
  expected=[x%(1<<64)for x in c["axes"]];phases=[]
  for phase in PHASES:
   m=row[phase]
   need(m["type"]==m["name"]=="PermuteBackward0"and m["saved_names"]==["_saved_dims"],"exact original node type")
   v=m["saved"]["_saved_dims"];need(v["kind"]=="value"and v["value"]==expected,"original saved raw u64 semantics")
   phases.append({"phase":phase,"raw_u64_decimal":[str(x)for x in v["value"]]})
  facts.append({"original_case_id":i,"rank":c["rank"],"variant":c["variant"],"axes":c["axes"],"normalized_axes":[x+c["rank"]if x<0 else x for x in c["axes"]],"phases":phases})
 need(len(facts)==18,"all18 reference permutations")
 return rows,{"reference_original_actual":a["job_id"],"reference_original_nonce":a["nonce"],"reference_rerun":False,"full58_bytes_preserved":True,"original_permutes":facts,"metadata_phases":54}
def exact_helper(e,raw):
 text=e["text"];checked(text.encode(),e)
 need(raw.count(text.encode())==1,"entire helper appears once in actual client")
 return text
def make_method(method_text,helpers,role,whole_tensor,whole_native,suffix):
 ns=types.ModuleType("canonical_perm_dispatch_"+suffix);ns.__file__="<exact-frozen-client-method>"
 ns.__dict__.update(operator=operator,struct=struct,dataclass=dataclasses.dataclass,float32=object())
 sys.modules[ns.__name__]=ns;sources=[]
 for filename,name,raw in (("_tensor.py","_integer",whole_tensor),("_tensor.py","_axis",whole_tensor),("_native.py","Payload",whole_native)):
  sources.append(exact_helper(helpers[role+"/heptatorch/"+filename+"/"+name],raw))
 for text in sources:exec(compile(text,ns.__file__,"exec"),ns.__dict__)
 exec(compile(textwrap.dedent(method_text),ns.__file__,"exec"),ns.__dict__)
 return ns
class IndexInt:
 def __init__(self,value):self.value=value
 def __index__(self):return self.value
class BadIndex:
 def __index__(self):return 0.5
def execute(mod,shape,dtype,rankn,args):
 trace=[];calls=[]
 class Gate:
  def __enter__(self):trace.append("gate.enter")
  def __exit__(self,*a):trace.append("gate.exit");return False
 class Native:
  def command(self,*cmd):
   calls.append(cmd);trace.append("native.command");return 4567
 class Session:
  _gate=Gate();native=Native()
  def _handle(self,t):trace.append("handle");return 1234
  def _wrap(self,result,*,rankn):
   need(result==4567,"mock result unchanged");trace.append("wrap");return{"result":result,"rankn":rankn}
 class Tensor:
  _session=Session();_rankn=rankn
  def metadata(self):
   trace.append("metadata")
   return types.SimpleNamespace(shape=tuple(shape),dtype=mod.float32 if dtype=="float32"else dtype)
 try:
  result=mod.permute(Tensor(),*args);out={"kind":"value","result":result}
 except Exception as e:out={"kind":"error","error":{"type":type(e).__name__,"message":str(e)}}
 normalized=[]
 for cmd in calls:normalized.append([{"payload_hex":x.data.hex(),"alignment":x.alignment}if isinstance(x,mod.Payload)else x for x in cmd])
 out["trace"]=trace;out["commands"]=normalized
 return out
def arguments(axes,style):
 if style=="splat":return tuple(axes)
 if style=="tuple":return(tuple(axes),)
 if style=="list":return(list(axes),)
 if style=="index_objects":return(tuple(IndexInt(x)for x in axes),)
 raise ValueError("form")
def payload(out,rank,route):
 need(out["kind"]=="value"and len(out["commands"])==1,"one dispatch")
 cmd=out["commands"][0]
 if route==116:
  need(cmd[:3]==[116,1234,rank]and len(cmd)==4,"legacy route")
  raw=b""if rank==0 else bytes.fromhex(cmd[3]["payload_hex"])
  if rank==0:need(cmd[3]==0,"original empty legacy payload sentinel")
 else:
  need(cmd[:4]==[159,1,2,1234]and cmd[5]==rank and len(cmd)==6,"generic route")
  raw=bytes.fromhex(cmd[4]["payload_hex"])
 need(len(raw)==8*rank,"full signed64 raw wire")
 return raw
def verify(before,after,matching,natives,helpers,reference_inputs,spec):
 rows,refproof=reference(**reference_inputs,spec=spec)
 bm=spec["method_before"]["text"];am=spec["method_after"]["text"]
 mods=[make_method(bm,helpers,"canonical",before,natives["canonical"],"before"),make_method(am,helpers,"canonical",after,natives["canonical"],"after"),make_method(am,helpers,"matching",matching,natives["matching"],"matching")]
 valid=[];invalid=[]
 try:
  for row in rows:
   c=row["case"]
   if c["kind"]!="permute":continue
   rank=c["rank"];axes=c["axes"];normalized=[d+rank if d<0 else d for d in axes]
   dtypes=["float32","float64"]+(["float16","bfloat16"]if rank<=4 else [])
   for dtype in dtypes:
    rankn=rank>4;route=116 if dtype=="float32"and not rankn else 159
    for style in("splat","tuple","list","index_objects"):
     outs=[execute(m,c["shape"],dtype,rankn,arguments(axes,style))for m in mods];old,new,match=outs
     need(new==match,"canonical after equals matching complete dispatch")
     br=payload(old,rank,route);ar=payload(new,rank,route)
     need(br==struct.pack("<"+str(rank)+"q",*normalized),"original canonical normalized payload")
     need(ar==struct.pack("<"+str(rank)+"q",*axes),"correct original signed axis payload")
     need(old["trace"]==new["trace"]and old["result"]==new["result"],"validation/route/wrap unchanged")
     need(tuple(struct.unpack("<"+str(rank)+"q",ar))==tuple(axes),"raw signed64 transport")
     if dtype=="float32":need(list(struct.unpack("<"+str(rank)+"Q",ar))==row["before"]["saved"]["_saved_dims"]["value"],"fixed Torch saved raw u64")
     if not any(a<0 for a in axes):need(old==new,"all nonnegative requests byte-identical")
     valid.append({"reference_case_id":row["case_id"],"dtype":dtype,"rank":rank,"form":style,"route":route,"negative_axes":any(a<0 for a in axes),"before":old,"after":new,"matching_equal":True,"normalized_output_shape":[c["shape"][a]for a in normalized],"shape_is_arithmetic_check_only":True})
  plans=[]
  for rank in(0,1,2,5,6,64):
   base=list(range(rank));shape=[1]*rank
   def add(name,axes,error):plans.append((rank,shape,name,axes,error))
   add("too_many_dimensions",base+[0],"ValueError")
   if rank:add("too_few_dimensions",base[:-1],"ValueError")
   for name,value in(("bool",True),("float",0.5),("string","0"),("none",None),("bad_index",BadIndex()),("nested_list",[0])):
    add(name,([value]+base[1:])if rank else[value],"TypeError")
   if rank:
    for name,value in(("positive_out_of_range",rank),("negative_out_of_range",-rank-1),("huge_positive",1<<80),("huge_negative",-(1<<80))):
     add(name,[value]+base[1:],"IndexError")
   if rank>=2:
    add("duplicate_positive",[0,0]+base[2:],"ValueError")
    add("duplicate_mixed",[0,-rank]+base[2:],"ValueError")
  plans.append((65,[1]*65,"over_native_rank_limit",list(range(65)),"ValueError"))
  for rank,shape,name,axes,error in plans:
   for dtype in("float32","float64"):
    outs=[execute(m,shape,dtype,rank>4,(tuple(axes),))for m in mods]
    need(outs[0]==outs[1]==outs[2],"same original invalid error/control trace")
    out=outs[0];need(out["kind"]=="error"and out["error"]["type"]==error and not out["commands"],"invalid input rejected without dispatch")
    invalid.append({"rank":rank,"dtype":dtype,"case":name,"outcome":out})
 finally:
  for m in mods:sys.modules.pop(m.__name__,None)
 return {"schema":"r47.canonical-permute.dispatch-controls.v1","status":"PASS_EXACT_CLIENT_DISPATCH_AND_FROZEN_REFERENCE_ONLY","reference":refproof,"valid_controls":valid,"invalid_controls":invalid,"counts":{"valid":len(valid),"invalid":len(invalid),"all":len(valid)+len(invalid),"positive_or_empty_unchanged":sum(not r["negative_axes"]for r in valid),"negative_wire_corrected":sum(r["negative_axes"]for r in valid),"original_reference_permutes":18,"original_reference_metadata_phases":54},"raw_u64_numbers_serialized_as_decimal_strings_in_reference_summary":True,"native_executed":False,"reference_rerun":False,"native_owner_or_gradient_qualification":False,"part_of_original318":False,"part_of_original3043":False}
