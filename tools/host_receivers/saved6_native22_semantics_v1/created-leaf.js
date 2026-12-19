function createSaved6CreatedLeafDataReview(D,UTF8){
"use strict";
const{need,eq,identity,safe,bigint,Memory,words}=D;
const SOURCE={bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},CASE={bytes:1480,sha256:"f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"};
const LITERALS={a:{bytes:205,sha256:"a9dee4ac20e5a8f20a22bb544b268f172cee232f3cc22acabb9b65cace99eab9"},b:{bytes:205,sha256:"8c770e49446d4c6505a2f07f32ab8d417599c97564c4841415442d256f460621"},c:{bytes:175,sha256:"bec59150f5a684e9b1edcf115fd996172e55a2c0dfd3d2964545603bb5773d7c"}};
const REQUESTS={a:{bytes:184,sha256:"ab09cfafcd4f55affd1309dd35d07d704bf9d05625efff2030d78f78d24645e7"},b:{bytes:184,sha256:"534ef0c42cd2ea691722cf47c6bbc40462526abbf5a104f748bfbe7f47e1e40e"},c:{bytes:176,sha256:"41ddbe80598307020385f5cde6b8a3ae0a5fc6552ba4b8626e154c5f28d1ce53"}};
function insertionIdentity(v){const s=JSON.stringify(v);need(typeof s==="string"&&/^[\x00-\x7f]*$/.test(s),"original ASCII created-leaf JSON");return identity(UTF8.encode(s));}
function address(raw,capture){const m=new Memory(raw),n=safe(bigint(capture.node),"node"),page=m.q(4096+8*(n>>8));need((page&D.TAG)!==0n,"original dptr tag");const at=m.start+safe(page&(D.TAG-1n),"page offset")+672*(n&255);eq(m.words(at,84).map(String),capture.complete_descriptor_words,"whole descriptor at original address");if(Object.hasOwn(capture,"descriptor_offset"))need(capture.descriptor_offset===at,"fixed descriptor offset");return{...capture,descriptor_offset:at};}
function history(phase,request,response,answer){
 need(request.length>=96&&response.length===64&&answer.payload.length===0&&[147,202].includes(answer.opcode)&&answer.value>0n,"original successful create/enable bytes");
 eq(identity(request),phase.request,"whole actual history request");need(phase.expected_status===0&&phase.opcode===answer.opcode,"successful actual history phase");
 eq(phase.replies,[{opcode:answer.opcode,value:String(answer.value),payload_hex:""}],"actual strict-parser reply");
 eq(words(response,8,7),[3n,1n,0n,BigInt(answer.opcode),0n,answer.value,0n],"canonical whole successful response");
 return{label:phase.label,request_words:[words(request,32,8).map(String)],request:identity(request),request_hex:D.hex(request),before:phase.before,after:phase.after,status:"0",response:identity(response),response_hex:D.hex(response),value:String(answer.value),response_custody:"unique canonical encoding of actual original strict-parser result; full raw transport retained"};
}
function birth(raw,item,name,token,createHistory,enableHistory){
 need(item.plan.index===20&&Object.hasOwn(LITERALS,name),"only actual case20 a/b/c birth");eq(insertionIdentity(item.recipe),CASE,"entire original fixed case");const literal=item.recipe.inputs[name];eq(insertionIdentity(literal),LITERALS[name],"entire exact original literal");
 eq(createHistory.request,REQUESTS[name],"entire exact original147 request");need(createHistory.label==="create:"+name&&enableHistory.label==="enable-required:"+name&&createHistory.value===String(token)&&enableHistory.value===String(token),"actual original create and enable roles");eq(createHistory.after,enableHistory.before,"unbroken actual create-enable Owner chain");
 eq(createHistory.request_words[0].slice(0,3),["147","1","1"],"original factory");eq(enableHistory.request_words,[["202","1","1",String(token),"0","0","0","0"]],"complete original202 enable request");
 const capture=address(raw,new Memory(raw).capture(token).complete);
 const b={schema:"heptatorch.current3424.original147-created-inline-leaf.v1",source:SOURCE,case_identity:CASE,name,handle:String(token),node:capture.node,literal,create_history:createHistory,enable_history:enableHistory,complete_creation_capture:capture,creation_capture_identity:insertionIdentity(capture),evidence_kind:"actual-native-original-public-factory-and-complete-Owner"};
 recognize(raw,capture,b);return b;
}
function recognize(raw,capture,b){
 if(b===null||b===undefined)return null;
 need(b.schema==="heptatorch.current3424.original147-created-inline-leaf.v1"&&Object.hasOwn(LITERALS,b.name),"original birth schema and role");eq(b.source,SOURCE,"current source");eq(b.case_identity,CASE,"case20 identity");eq(insertionIdentity(b.literal),LITERALS[b.name],"literal unchanged");
 need(capture.handle===b.handle&&capture.node===b.node,"same complete-generation created handle");const c=address(raw,capture),d=c.complete_descriptor_words.map(BigInt),old=b.complete_creation_capture.complete_descriptor_words.map(BigInt),m=new Memory(raw);
 eq(insertionIdentity(b.complete_creation_capture),b.creation_capture_identity,"complete creation capture insertion-order identity");
 need(d.length===84&&old.length===84&&c.dtype===0&&c.width===4&&c.rank===2&&c.requires_grad==="1"&&b.literal.requires===1&&b.literal.dtype===0,"exact original required F32 rank2 input");
 need(d[5]===0n&&d[8]===bigint(c.node)&&d[20]===0n&&d[32]===0n&&d[50]===0n&&d[24]===bigint(c.handle)&&d[4]===1n&&d[72]===0n,"owning op0 and no private work/gradient");
 need([11,21,26].every(i=>old[i]===0n),"minted before traversal/incoming references");for(let i=0;i<84;i++)if(![11,21,26].includes(i))need(d[i]===old[i],"all81 original immutable descriptor words "+i);
 for(const key of["handle","node","descriptor_offset","complete_tensor_row","complete_storage_row","complete_Version_row","rank","dtype","width","numel","shape","strides","offset_bytes","requires_grad","physical_hex","logical_hex","geometry","complete_expected_public_query"])eq(c[key],b.complete_creation_capture[key],"complete original created field "+key);
 eq(c.shape,b.literal.shape,"created shape");eq(c.strides,b.literal.strides,"created strides");need(c.offset_bytes===String(b.literal.offset*4)&&c.physical_hex===b.literal.physical_hex,"entire literal storage");
 need(m.q(0)===0n&&(m.q(4088)&255n)===0n,"original error-free family0");
 eq(m.row(1,bigint(c.handle)).map(String),c.complete_tensor_row,"all original Tensor words");eq(m.row(2,d[27]).map(String),c.complete_storage_row,"all original Storage words");eq(m.row(3,d[28]).map(String),c.complete_Version_row,"all original Version words");const s=m.storage(d[27]);need(s.row[2]%4n===0n&&m.row(3,d[28])[3]>0n,"original aligned Storage/live Version");eq(D.hex(s.bytes),c.physical_hex,"all original physical data");need(d[2]===D.TAG+s.row[2]+d[29],"whole original data pointer");
 return{family:"original147-created-F32-inline-required-leaf",name:b.name,handle:b.handle,node:b.node,source:SOURCE,case_identity:CASE,original_literal:LITERALS[b.name],original_creation_request:b.create_history.request,original_enable_request:b.enable_history.request,original_creation_capture:b.creation_capture_identity,actual_descriptor_words_unchanged_except:[88,168,208],descriptor88:String(d[11]),descriptor168:String(d[21]),descriptor208:String(d[26]),query_opcode:147,read_opcode:147,release_opcode:147,release_action:5,does_not_assert_202_interoperability:true};
}
return Object.freeze({insertionIdentity,address,history,birth,recognize});
}return createSaved6CreatedLeafDataReview;
