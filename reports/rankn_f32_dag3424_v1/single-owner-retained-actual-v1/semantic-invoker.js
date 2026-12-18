function reviewFrozenSingleOwnerExplicitRetain(input){
 "use strict";
 const U=new Function(input.complete_identity_utility)(),id=U.identity,need=(v,m)=>{if(!v)throw Error("single-Owner frozen retained semantic: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const packetPin={bytes:2426731,sha256:"2073cd17666aded5ab9a981db0c2b46a5004d7734a07868bd455338d174a3b67"},reportPin={bytes:12643741,sha256:"5d2cbf62d3725013b8e5270f2bb6bea31d989762af6ef43c2f3b5e7915719d56"};
 need(same(id(input.complete_packet_raw),packetPin),"entire new retained input");
 need(same(id(input.complete_report_raw),reportPin),"entire actual newly executed report");
 const packet=JSON.parse(input.complete_packet_raw);
 need(packet.complete_identity_utility===input.complete_identity_utility,"complete original identity implementation");
 need(same(packet.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}),"exact new single-Owner HIA source");
 need(same(id(packet.complete_semantic_reader),{bytes:20790,sha256:"ba762cb5be26321bfdbd489ff740be6e08db50df1f92f4d978449fe454803c54"}),"entire unchanged original retained semantic reader");
 const expected={...reportPin,id:0,commands:349,attempts:351,states:111,tensors:157};
 return new Function("return ("+packet.complete_semantic_reader+"\n);")()(input.complete_report_raw,expected,packet,0);
}