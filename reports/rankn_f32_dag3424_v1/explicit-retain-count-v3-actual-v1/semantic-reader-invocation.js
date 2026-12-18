function reviewFrozenExplicitRetainCountV3(input) {
 const U=new Function(input.packet.complete_identity_utility)(),id=U.identity;
 const need=(ok,m)=>{if(!ok)throw Error("frozen explicit-retain count reader: "+m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(eq(id(input.complete_packet_raw),{bytes:2335977,sha256:"fa275893552a226c61515b5583553ce00d05bb0653b65ef7c5bfff0a4d86bd3e"}),"whole immutable f6f715 raw");
 need(JSON.stringify(JSON.parse(input.complete_packet_raw))===JSON.stringify(input.packet),"entire raw and parsed packet equal");
 need(eq(id(input.raw),{bytes:12643741,sha256:"050617e640c87d3637a333404fcf0bd38ccf2fbbe73897171ab241676c67e866"}),"entire already-frozen unmodified report");
 need(input.receipt.whole_blob_creation_confirmed===true&&input.receipt.whole_git_blob_sha1_verified===true&&input.receipt.complete_remote_readback_via_ordered_parts===true,"complete original report persisted first");
 need(input.receipt.blob==="dea8afbffd4950f2fc8eb50b7118b14f2d47d57b"&&input.receipt.bytes===12643741&&input.receipt.sha256==="050617e640c87d3637a333404fcf0bd38ccf2fbbe73897171ab241676c67e866","original report receipt exact");
 const expected={bytes:12643741,sha256:"050617e640c87d3637a333404fcf0bd38ccf2fbbe73897171ab241676c67e866",id:0,commands:349,attempts:351,states:111,tensors:157};
 return eval("("+input.packet.complete_semantic_reader+")")(input.raw,expected,input.packet,0);
}