function explicitRetain3424QueryPlan(capture){
 if(capture.dtype!==0||!Number.isSafeInteger(capture.rank)||capture.rank<0||capture.rank>64||!Array.isArray(capture.complete_descriptor_words)||capture.complete_descriptor_words.length!==84)throw Error("fixed complete F32 tensor query domain");
 const opcode=capture.requires_grad==="1"||BigInt(capture.complete_descriptor_words[50])>1n?202:147;
 return {query_words:handle=>[opcode,1,2,handle],read_words:handle=>[opcode,1,3,handle],query_fields:capture.complete_expected_public_query};
}