"""Source-side exact wire geometry schema; full HIA execution is a separate source-only gate."""
from pathlib import Path
import json,struct
DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-geometry-draft-v1/legacy17-v4-first-positive-diagnosis-v1/abi-bodies")
PINS={"to_strided_view.hepta":"ce989d0b4575f91682bc3c896e9ccc99bb5b943794e53d33fee9198da5b63450","scalar_previous_rng_strided_view.hepta":"58686bd8e77b9435e74ff5d70ebcf7a2cd09511952c638b4a62c345cb0f9f23d","public_f64_empty_strided_view.hepta":"e8d279a8e009e8910fbfd22f781a16a4364416ce92807b246b1662f91cf9bb5f"}
def strided(s,raw):
 s.need(len(raw)==80,"exact80 byte strided geometry")
 rank,*v=struct.unpack("<10Q",raw);shape=v[:4];stride=v[4:8];offset=v[8]
 s.need(rank<=4 and all(x==0 for x in shape[rank:]+stride[rank:]),"only rank active axes and zero unused axes")
 s.need(all(x<=262144 for x in shape[:rank])and all(x<1<<63 for x in stride[:rank])and offset<=1073741824//4,"fixed F32 positive geometry scalar domain")
 return rank,shape,stride,offset
def check(s,c,gate,rows,w):
 for name,pin in PINS.items():s.read(DIRECTORY/name,pin)
 actual=s.read(DIRECTORY/"scalar_previous_rng_strided_view.hepta",PINS["scalar_previous_rng_strided_view.hepta"])
 for anchor in(b'v90:u64 = call(v82,v85) {"function":"getr"}',b'v91:u64 = const() {"value":72}',b'v226:u64 = const() {"value":8}',b'v231:u64 = const() {"value":40}',b'v235:bool = compare.ge(v211,v204)',b'v269:bool = compare.ne(v250,v268)',b'v270:bool = compare.ne(v251,v268)',b'v304:u64 = const() {"value":2}'):
  s.need(actual.count(anchor)==1,"full pinned HIA explicitly fixes rank/shape/stride/offset and tail refusal")
 h=dict(x=4311744513,a=4311744514,b=4311744515,y=4311744516,seed=4311744517,geometry=4395630593,other=4311744518)
 complete=[];fixtures=0
 for row in rows:
  for reference in row["baselines"]:
   fixtures+=1
   for label,record in gate.commands(w,row["index"],h,row["inline"]["before"]["numel"]):
    packet=w.packet([record]);magic,count,total,reserved=struct.unpack_from("<8s3Q",packet)
    s.need(magic==b"HTORCH03"and count==1 and total==len(packet)and reserved==0,"exact complete public packet")
    words=struct.unpack_from("<8Q",packet,32);s.need(words[0]==record[0],"actual record opcode")
    if words[0]==111:
     s.need(words[2]==96 and words[3]==80 and words[4:]==(0,0,0,0),"complete111 payload and reserved word ABI")
     s.need(strided(s,packet[96:])==(1,[1,0,0,0],[1,0,0,0],0),"fixed legal one-element slice")
    elif words[0]==112:
     s.need(words[2]==96 and words[3]==40 and words[4:]==(0,0,0,0)and struct.unpack("<5Q",packet[96:])==(1,row["inline"]["before"]["numel"],0,0,0),"complete112 reshape payload")
    elif words[0]==34:
     s.need(words[1]==0 and words[2]==96 and words[3:]==(0,0,0,0,0)and len(packet)==120 and struct.unpack_from("<Q",packet,96)[0]==2,"complete two-input concatenation wire")
    complete.append(dict(family=row["index"],reference_index=reference["spec"]["index"],label=label,opcode=words[0],request_sha256=s.sha(packet),bytes=len(packet),expected_status=gate.expected_legacy_status(row["index"],label)))
 s.need(fixtures==40 and len(complete)==112,"all40 frozen fixtures and all112 negative requests encoded")
 good=[1,1,0,0,0,1,0,0,0,0];bad=[]
 variants=[("preserved-original-wrong-order",struct.pack("<10Q",1,0,1,0,0,0,1,0,0,0)),("short",bytes(79)),("long",bytes(81))]
 for name,idx,val in(("rank5",0,5),("unused-shape",2,1),("unused-stride",6,1),("dimension-bound",1,262145),("signed-stride",5,1<<63),("offset-bound",9,268435457)):
  v=list(good);v[idx]=val;variants.append((name,struct.pack("<10Q",*v)))
 for label,raw in variants:
  try:strided(s,raw)
  except(AssertionError,ValueError,struct.error):bad.append(label)
  else:raise AssertionError("accepted malformed documented geometry "+label)
 s.need(len(bad)==9,"all explicit payload schema controls reject")
 return dict(status="PASS_COMPLETE_FIXED_REQUEST_ENCODING_SOURCE_ONLY",fixtures=fixtures,negative_requests=len(complete),rows=complete,payload_refusals=bad,HIA_entry_execution_performed_here=False,native_executed=False)
