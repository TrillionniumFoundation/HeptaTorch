async function freezeSubIntegrationText(label,raw,tools,store,load,U,T,G,freeze){
if(typeof raw!=="string")throw Error("complete text required");
const bytes=T.encode(raw),whole={blob_sha:G.gitBlob(bytes),...U.identity(bytes)},key="SUBINT:bounded:"+label;
let state=load(key);
if(state&&JSON.stringify(state.whole)!==JSON.stringify(whole))throw Error("immutable bounded text label changed");
if(!state){state={whole,parts:[],byte_offset:0,character_offset:0};store(key,state);}
let at=state.byte_offset;
while(at<bytes.length){
 let end=Math.min(at+900000,bytes.length);
 while(end<bytes.length&&(bytes[end]&192)===128)end--;
 if(end<=at)throw Error("UTF8 fragment boundary");
 const piece=T.decode(bytes.slice(at,end)),ordinal=state.parts.length;
 const pin=await freeze(label+"-part-"+String(ordinal).padStart(3,"0"),piece,tools,store,load,U,T,G);
 const row={ordinal,byte_offset:at,character_offset:state.character_offset,character_end:state.character_offset+piece.length,characters:piece.length,...pin};
 if(pin.bytes!==end-at)throw Error("whole fragment extent");
 state.parts.push(row);state.byte_offset=end;state.character_offset=row.character_end;store(key,state);at=end;
}
if(state.byte_offset!==whole.bytes||state.character_offset!==raw.length)throw Error("complete contiguous source extent");
const manifest={schema:"heptatorch.sub.whole-source-bounded-storage.v1",label,whole,whole_characters:raw.length,max_piece_bytes:900000,parts:state.parts,all_parts_complete_create_and_readback:true,whole_object_create_required_for_production:false,source_bytes_modified:false,CPython_executed:false,native_executed:false};
const manifestRaw=JSON.stringify(manifest,null,2)+"\n";
const pin=state.manifest_pin??await freeze(label+"-manifest",manifestRaw,tools,store,load,U,T,G);
state.manifest_pin=pin;store(key,state);
return {whole,manifest:pin,parts:state.parts};
}