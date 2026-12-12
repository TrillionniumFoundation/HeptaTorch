"""Seventeen frozen legacy families: valid inline controls, extended-handle refusal, exact Owner rollback."""
from pathlib import Path
import hashlib,importlib.util,struct,sys
P=Path(__file__).with_name("original_gate.py");raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"
sp=importlib.util.spec_from_file_location("rankn_legacy_original_physical_gate",P)
original=importlib.util.module_from_spec(sp);sys.modules[sp.name]=original
exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),original.__dict__)
need=original.need
U64=(1<<64)-1
def legal_response(w,reply,opcode):
 status,records=w.parse(reply)
 need(status==0 and len(records)==1 and set(records[0])=={"opcode","value","payload"} and records[0]["opcode"]==opcode,
      "complete legal inline outer status, record error and exact decoded record fields")
 return records
def observer_controls(w):
 response=lambda opcode,error,value,payload=b"":struct.pack("<4Q",opcode,error,value,len(payload))+payload
 envelope=lambda count,status,body=b"":b"HTORSP03"+struct.pack("<3Q",3,count,status)+body
 good=envelope(1,0,response(13,0,1,bytes(128)))
 need(legal_response(w,good,13)==[dict(opcode=13,value=1,payload=bytes(128))],"frozen wire emits no per-record status key")
 variants=[
 ("outer-error",envelope(0,1)),
 ("record-error",envelope(1,0,response(13,1,1,bytes(128)))),
 ("wrong-opcode",envelope(1,0,response(12,0,1,bytes(128)))),
 ("missing-record",envelope(0,0)),
 ("extra-record",envelope(2,0,response(13,0,1)+response(13,0,1))),
 ("bad-magic",b"BADMAGIC"+good[8:]),
 ("bad-version",good[:8]+struct.pack("<Q",2)+good[16:]),
 ("truncated-header",good[:31]),
 ("truncated-record",good[:63]),
 ("truncated-payload",good[:-1]),
 ("trailing-byte",good+b"\0"),
 ("oversized-payload",envelope(1,0,struct.pack("<4Q",13,0,1,129)+bytes(128)))]
 rejected=[]
 for name,raw in variants:
  try:legal_response(w,raw,13)
  except(AssertionError,KeyError,ValueError,struct.error):rejected.append(name)
  else:raise AssertionError("accepted actual response schema corruption "+name)
 need(len(rejected)==12,"all complete response schema controls")
 return dict(valid_original_record=True,synthetic_response_refusals=rejected,native_executed=False)
def expected_legacy_status(family,label):
 need(type(family)is int and 0<=family<17 and type(label)is str,"explicit old entry family and operation label")
 return 1 if family==16 and label in("geometry-public-read","geometry-public-release")else 7
def legacy_refusal(w,reply,family,label):
 status,records=w.parse(reply)
 need(status==expected_legacy_status(family,label)and records==[],("exact declared incompatible-owned-format or private-hold refusal",family,label,status,records))
 return status,records
def legacy_status_controls(w):
 bad=[];response=lambda status:b"HTORSP03"+struct.pack("<3Q",3,0,status)
 for family,label,wanted in((0,"metadata-mode0",7),(16,"geometry-public-read",1),(16,"geometry-public-release",1)):
  need(legacy_refusal(w,response(wanted),family,label)==(wanted,[]),"independent public error-class declaration")
  for observed in(0,1,7,9):
   if observed==wanted:continue
   try:legacy_refusal(w,response(observed),family,label)
   except(AssertionError,ValueError,struct.error):bad.append([family,label,observed])
   else:raise AssertionError("accepted wrong exact legacy refusal code")
 need(len(bad)==9,"all wrong status classes, including canonical success, refused")
 return dict(status_refusals=bad,public_error_classes=dict(incompatible_owned_format=7,private_handle=1),native_executed=False)
def record_result(record):
 need(set(record)=={"opcode","value","payload"}and type(record["opcode"])is int and type(record["value"])is int and type(record["payload"])is bytes,"complete recorded public result schema")
 return dict(opcode=record["opcode"],value=record["value"],payload_hex=record["payload"].hex())
def fixture_result(ref,positive,failures,before,extra_before):
 need(type(ref["spec"]["index"])is int and 0<=ref["spec"]["index"]<1998,"actual frozen reference index belongs to its spec")
 return dict(reference_index=ref["spec"]["index"],positive_controls=positive,negative_controls=failures,original_input=before,other_extended=extra_before)
def family_result(family,row,results,first,last,terminal_counts):
 return dict(index=family,family=row["family"],fixtures=results,first_frame=first,last_frame=last,terminal_counts=terminal_counts)
def counters():
 return dict(cases=0,extended_fixtures=0,expected_legacy_refusals=0,positive_controls=0,Owner_audits=0,snapshots=0,stale_refusals=0,released_extended=0)
def audit(state,native,count,label):
 original.audit(native);count["Owner_audits"]+=1
def observe(state,native,handle,expected,label,count):
 result=original.observe(state,native,handle,expected,label);count["snapshots"]+=1;return result
def commands(w,f,h,n):
 x,a,b,y,seed,g,other=(h[k]for k in("x","a","b","y","seed","geometry","other"))
 shape=w.Payload(struct.pack("<5Q",1,n,0,0,0))
 sliced=w.Payload(struct.pack("<10Q",1,0,1,0,0,0,1,0,0,0))
 cat=lambda left,right:w.Payload(struct.pack("<3Q",2,left,right))
 if f==0:return [("metadata-mode0",(13,x,0)),("gradfn-mode1",(13,x,1))]
 if f==1:return [("typed-detach",(19,x))]
 if f==2:return [("requires-false",(90,x,0)),("requires-true",(90,x,1))]
 if f==3:return [("retain-grad",(93,x))]
 if f==4:return [("typed-fill-nograd",(100,x,0x3f800000,1))]
 if f in(5,6,7):
  op=(143,144,145)[f-5]
  return [("format-%d"%fmt,(op,x,fmt))for fmt in range(5)]
 if f==8:return [("self",(146,x,x)),("left-extended",(146,x,a)),("right-extended",(146,a,x)),("two-extended-left",(146,x,other)),("two-extended-right",(146,other,x))]
 if f in(9,10):
  op=57 if f==9 else 58
  return [(role+"-retain-%d"%retain,(op,x,seed,retain)if role=="output"else(op,y,x,retain))for retain in(0,1)for role in("output","seed")]
 if f==11:return [("mode-%d"%mode,(140,x,0,mode))for mode in(0,1)]
 if f in(12,13):
  op=141 if f==12 else 142;t=y if op==141 else a
  return [("output",(op,x,seed,t,0,1,1,0)),("seed",(op,y,x,t,0,1,1,0)),("target-first",(op,y,seed,x,0,1,1,0)),("target-second",(op,y,seed,t,x,2,1,0))]
 if f==14:return [("sum",(4,7,x)),("axis-sum",(20,18,x,0,0)),("count-nonzero",(138,x,U64,0,0,2)),("transpose",(6,x,0,0)),
  ("view",(17,x,1,n,0,0,0)),("reshape",(112,x,shape,40)),("strided-slice",(111,x,sliced,80)),
  ("concat-first",(34,0,cat(x,a))),("concat-second",(34,0,cat(a,x)))]
 if f==15:return [("wrapped-scalar",(114,x,0x3ff0000000000000)),("to-copy",(108,x,0,1,0)),("explicit-copy",(109,x,0,0))]
 if f==16:return [("geometry-public-read",(50,g,0,1)),("geometry-public-release",(45,g)),("legacy-release",(41,x)),
  ("weak-source",(42,x)),("public-saved-source",(46,x)),("data-alias",(55,x)),
  ("saved-input",(107,x,0)),("saved-noise",(107,x,1)),("saved-result",(107,x,2))]
 raise AssertionError("unlisted legacy family")
def execute(state,native,row,count):
 ctx=state["ctx"];w=ctx["wire"];family=row["index"];initial=ctx["life"].counts(native.owner(),ctx["Memory"])
 first=native.frames+1;results=[]
 for ordinal,ref in enumerate(row["baselines"]):
  native.phase="legacy-%02d-fixture-%02d-setup"%(family,ordinal)
  x=original.create(w,native,ref["spec"]);a=original.create(w,native,row["inline"]["spec"]);owned=[a];other=0
  def run(record,role="value"):
   rs=legal_response(w,native.exchange(w.packet([record])),record[0])
   r=rs[0]
   if role=="tensor":need(r["value"]>0,"real public Tensor result");owned.append(r["value"])
   if role=="partial":need(len(r["payload"])==32 and struct.unpack("<4Q",r["payload"])[0]==0,"partial success includes its actual payload status")
   count["positive_controls"]+=1
   return record_result(r)
  b=a;seed=a;y=a
  if family in(8,14):
   b=original.create(w,native,row["inline"]["spec"]);owned.append(b)
  if family in(3,9,10,12,13,16):
   native.run([(90,a,1)])
  if family in(9,10,12,13,16):
   seed=original.create(w,native,row["inline"]["spec"]);owned.append(seed)
   y=native.run([(21,20,a,0)])[0]["value"];owned.append(y)
  if family==8:other=original.create(w,native,ref["spec"])
  audit(state,native,count,"setup")
  before=observe(state,native,x,ref["before"],"frozen original extended input",count)
  extra_before=observe(state,native,other,ref["before"],"second extended input",count)if other else None
  h=dict(x=x,a=a,b=b,y=y,seed=seed,geometry=before["geometry_hold"],other=other)
  n=row["inline"]["before"]["numel"];positive=[]
  native.phase="legacy-%02d-fixture-%02d-inline-positive"%(family,ordinal)
  if family==0:positive=[run((13,a,0)),run((13,a,1))]
  elif family==1:positive=[run((19,a),"tensor")]
  elif family==2:positive=[run((90,a,1)),run((90,a,0))]
  elif family==3:positive=[run((93,a))]
  elif family==4:positive=[run((100,a,0x3f800000,1))]
  elif family==5:positive=[run((143,a,0),"tensor")]
  elif family==6:
   positive=[run((144,a,0))];need(positive[0]["value"]==1,"fixed inline C-positive")
  elif family==7:positive=[run((145,a,0),"tensor")]
  elif family==8:
   positive=[run((146,a,a))];need(positive[0]["value"]==1,"real inline self set-to-positive")
  elif family==9:positive=[run((57,y,seed,1))]
  elif family==10:positive=[run((58,y,seed,1),"partial")]
  elif family==11:positive=[run((140,a,0,1),"tensor")]
  elif family==12:
   r=run((141,y,seed,y,0,1,1,0));need(bytes.fromhex(r["payload_hex"])==struct.pack("<Q",seed)and r["value"]==seed,"same-edge returns real extra public seed reference")
   owned.append(seed);positive=[r]
  elif family==13:
   r=run((142,y,seed,a,0,1,1,0));payload=bytes.fromhex(r["payload_hex"])
   need(len(payload)==8 and struct.unpack("<Q",payload)[0]==r["value"]and r["value"]>0,"general-targeted real Tensor response")
   owned.append(r["value"]);positive=[r]
  elif family==14:
   ph=dict(h,x=a,other=b)
   for label,record in commands(w,family,ph,n):positive.append(dict(label=label,**run(record,"tensor")))
  elif family==15:
   ph=dict(h,x=a)
   for label,record in commands(w,family,ph,n):positive.append(dict(label=label,**run(record,"tensor")))
  elif family==16:
   weak=run((42,a))["value"];hold=run((43,weak))["value"]
   positive.extend([run((50,hold,0,1)),run((45,hold)),run((44,weak))])
   saved=run((46,a))["value"];positive.extend([run((47,saved)),run((49,saved,0,1)),run((56,saved),"tensor"),run((48,saved)),run((55,a),"tensor"),run((107,y,2),"tensor")])
  audit(state,native,count,"positive controls")
  need(observe(state,native,x,ref["before"],"extended input unaffected by independent legal operations",count)==before,"positive controls preserve original extended object")
  failures=[]
  for label,record in commands(w,family,h,n):
   native.phase="legacy-%02d-fixture-%02d-%s"%(family,ordinal,label)
   packet=w.packet([record]);prior=native.owner();reply=native.exchange(packet);status,records=w.parse(reply);after=native.owner()
   need((status,records)==legacy_refusal(w,reply,family,label),"exact declared public status class before any legacy geometry/AD body")
   need(prior==after,"exact entire Owner pointer,length,live,bytes rollback")
   count["expected_legacy_refusals"]+=1;audit(state,native,count,"after legacy refusal")
   need(observe(state,native,x,ref["before"],"all original data,geometry,Storage,Version unchanged",count)==before,"extended input identity and value unchanged")
   if other:need(observe(state,native,other,ref["before"],"second extended unchanged",count)==extra_before,"other extended identity unchanged")
   failures.append(dict(label=label,status=status,request_sha256=original.sha(packet),response_sha256=original.sha(reply),Owner_sha256=original.sha(prior["bytes"])))
  native.phase="legacy-%02d-fixture-%02d-release"%(family,ordinal)
  for handle in reversed(owned):native.run([(41,handle)])
  for handle in ([other]if other else [])+[x]:
   native.run([(147,1,5,handle)]);native.error([(147,1,2,handle)],1);count["stale_refusals"]+=1;count["released_extended"]+=1
  audit(state,native,count,"complete releases")
  ctx["life"].assert_results(initial,ctx["life"].counts(native.owner(),ctx["Memory"]),0)
  count["extended_fixtures"]+=1
  results.append(fixture_result(ref,positive,failures,before,extra_before))
 count["cases"]+=1
 return family_result(family,row,results,first,native.frames,ctx["life"].counts(native.owner(),ctx["Memory"]))
def expected_refusals(rows,w):
 h=dict(x=4311744513,a=4311744514,b=4311744515,y=4311744516,seed=4311744517,geometry=4395630593,other=4311744518)
 return sum(len(row["baselines"])*len(commands(w,row["index"],h,row["inline"]["before"]["numel"]))for row in rows)
def final_check(rows,count,w):
 fixtures=sum(len(row["baselines"])for row in rows);extra=sum(len(row["baselines"])for row in rows if row["index"]==8)
 need(len(rows)==count["cases"]==17 and count["extended_fixtures"]==fixtures and count["expected_legacy_refusals"]==expected_refusals(rows,w)
  and count["stale_refusals"]==count["released_extended"]==fixtures+extra and count["positive_controls"]>=fixtures,"every frozen family, fixture, refusal, legitimate control and release")
