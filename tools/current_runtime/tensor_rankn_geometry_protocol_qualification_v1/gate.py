"""Every independent protocol mutation, exact public error class, complete rollback."""
from pathlib import Path
import hashlib,importlib.util,struct,sys
P=Path(__file__).with_name("original_gate.py");raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"
sp=importlib.util.spec_from_file_location("rankn_protocol_original_physical_gate",P)
original=importlib.util.module_from_spec(sp);sys.modules[sp.name]=original
exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),original.__dict__)
need=original.need
U64=(1<<64)-1
def counters():
 return dict(cases=0,expected_protocol_refusals=0,Owner_audits=0,snapshots=0,stale_refusals=0,released_tensors=0,temporary_stale_fixtures=0)
def audit(state,native,count,label):
 original.audit(native);count["Owner_audits"]+=1
def observe(state,native,handle,expected,label,count):
 result=original.observe(state,native,handle,expected,label);count["snapshots"]+=1;return result
def expected_status(template):
 m=template["mutation"];kind=m["kind"]
 if kind=="handle":return 1
 if kind in("command_word","geometry_range","data_range"):return 7
 if kind=="geometry_word":return 7 if m["field"]=="dtype" else 2
 if kind in("multi_geometry_words","geometry"):return 2
 raise AssertionError("unknown independent mutation type")
def geometry_words(spec):
 return [spec["dtype"],len(spec["shape"]),spec["offset"],len(bytes.fromhex(spec["physical_hex"]))//original.WIDTH[spec["dtype"]],*spec["shape"],*spec["strides"]]
def make_packet(w,action,words,data,handle):
 geo=struct.pack("<%dQ"%len(words),*words)
 if action==1:return w.packet([(147,1,1,w.Payload(geo),len(geo),w.Payload(data),len(data),0)])
 if action==6:return w.packet([(147,1,6,handle,w.Payload(geo),len(geo),0,0)])
 return w.packet([(147,1,action,handle,0,0,0,0)])
def changed_request(w,template,spec,handles):
 action=template["template_action"];m=template["mutation"];kind=m["kind"]
 words=geometry_words(spec);data=bytes.fromhex(spec["physical_hex"]);handle=handles["valid"]
 if kind=="geometry":
  words=[spec["dtype"],m["rank"],int(m["offset"]),int(m["storage_elements"]),*m["sizes"],*m["strides"]]
  data=data[:int(m["storage_elements"])*original.WIDTH[spec["dtype"]]]
 if kind=="multi_geometry_words":
  rank=words[1];words[4]=0 if m["fixture"]=="zero-axis" else 1
  at=5 if m["field"]=="size" else 5+rank;words[at]=int(m["raw_u64"])
 if kind=="geometry_word":
  field=m["field"];rank=words[1];index={"dtype":0,"rank":1,"offset":2,"storage_elements":3,"size":4+(m.get("axis")or 0),"stride":4+rank+(m.get("axis")or 0)}[field]
  if m.get("fixture")=="empty":words[4]=0
  if "raw_u64"in m:value=int(m["raw_u64"])
  elif m.get("expression")=="floor(1073741824/dtype_width)+1":value=1073741824//original.WIDTH[spec["dtype"]]+1
  elif m.get("expression")=="different-valid-value-from-actual-source":value=1 if field=="dtype" else words[index]+1
  else:raise AssertionError("unrecognized geometry expression")
  words[index]=value
 if kind=="handle":handle=handles[m["class"]]
 body=bytearray(make_packet(w,action,words,data,handle));valid=bytes(body)
 if kind=="command_word":struct.pack_into("<Q",body,32+8*m["word_index"],int(m["raw_u64"]))
 elif kind in("geometry_range","data_range"):
  fields={"geometry_offset":3 if action==1 else 4,"geometry_bytes":4 if action==1 else 5,"data_offset":5,"data_bytes":6}
  at=32+8*fields[m["field"]];old=struct.unpack_from("<Q",body,at)[0]
  geo_offset=struct.unpack_from("<Q",body,32+8*(3 if action==1 else 4))[0]
  geo_length=struct.unpack_from("<Q",body,32+8*(4 if action==1 else 5))[0]
  values={"valid+1":old+1,"valid-1":old-1,"valid+8":old+8,"valid-8":old-8,
   "table_end-8":88,"frame_length+8":len(body)+8,"geometry_end-8":geo_offset+geo_length-8}
  value=int(m["value"])if"value"in m else values[m["expression"]];struct.pack_into("<Q",body,at,value)
 need(len(body)<=w.MIB and body[:8]==b"HTORCH03"and struct.unpack_from("<Q",body,16)[0]==len(body),"complete unchanged wire envelope")
 if kind in("command_word","geometry_range","data_range"):need(bytes(body)!=valid,"actual raw malformed-wire mutation")
 return bytes(body)
def execute(state,native,row,count):
 ctx=state["ctx"];w=ctx["wire"];i=row["index"];template=row["template"];ref=row["baseline"]
 baseline=ctx["life"].counts(native.owner(),ctx["Memory"]);first=native.frames+1
 native.phase="protocol-%03d-setup"%i;x=original.create(w,native,ref["spec"]);audit(state,native,count,"setup")
 before=observe(state,native,x,ref["before"],"original fixed baseline",count)
 m=ctx["Memory"](native.owner()["bytes"]);n=m.node(x)
 handles={"valid":x,"zero":0,"valid-slot-wrong-generation":x+(1<<32),"raw-internal-node":m.row(1,x)[6],
  "wrong-public-kind":before["storage_handle"],"internal-geometry-hold":before["geometry_hold"]}
 need(handles["internal-geometry-hold"]>0 and n[0]==5,"actual extended fixture and private geometry")
 if template["mutation"].get("class")=="freed-generation":
  old=native.run([(147,1,4,x)])[0]["value"];native.run([(147,1,5,old)])
  handles["freed-generation"]=old;count["temporary_stale_fixtures"]+=1;count["released_tensors"]+=1
 native.phase="protocol-%03d-%s"%(i,template["label"]);request=changed_request(w,template,ref["spec"],handles)
 prior=native.owner();reply=native.exchange(request);status,records=w.parse(reply);after=native.owner();expected=expected_status(template)
 need(status==expected and records==[],("exact frozen protocol error",template["label"],status,expected))
 need(prior==after,"whole Owner pointer/length/live/every byte atomically restored")
 count["expected_protocol_refusals"]+=1;audit(state,native,count,"after refusal")
 current=observe(state,native,x,ref["before"],"original fixed input after refusal",count)
 need(current==before,"all original Tensor/Storage/Version/geometry identities unchanged")
 native.phase="protocol-%03d-release"%i;native.run([(147,1,5,x)]);audit(state,native,count,"release")
 native.error([(147,1,2,x)],1);count["stale_refusals"]+=1;count["released_tensors"]+=1
 terminal=ctx["life"].counts(native.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,terminal,0);count["cases"]+=1
 return dict(index=i,label=template["label"],expected_status=expected,actual_status=status,request_sha256=original.sha(request),
  response_sha256=original.sha(reply),Owner_before_sha256=original.sha(prior["bytes"]),Owner_after_sha256=original.sha(after["bytes"]),
  original_input=before,first_frame=first,last_frame=native.frames,terminal_counts=terminal,complete_Owner_rollback=True)
