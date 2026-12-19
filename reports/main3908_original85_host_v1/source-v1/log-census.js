function scanNative3908WindowLog(raw, expected, U, parseJSON) {
"use strict";
const checks=[];function need(v,m,d){if(!v){const e=Error("native3908 complete fixed log: "+m);e.detail=d;throw e;}checks.push(m);}
function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));}
function fact(v,cap){need(v&&Object.keys(v).sort().join(",")==="bytes,sha256"&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&v.bytes<=cap&&typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"complete bounded identity");}
const id=U.identity(raw);need(id.bytes===expected.bytes&&id.sha256===expected.sha256,"whole original immutable log pin");
const rows=[],terminal=[],otherJSON=[],BOM=[],prefixFailures=[];
let cursor=0,line=0,chunkCount=0,encodedTotal=0;
while(cursor<raw.length){
 let end=raw.indexOf("\n",cursor);if(end<0)end=raw.length;const text=raw.slice(cursor,end);line++;
 if(text.charCodeAt(0)===0xfeff)BOM.push({line,character_offset:cursor,line_characters:text.length,prefix:text.slice(0,64)});
 const match=/^\uFEFF?(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z) ([\s\S]*)$/.exec(text);
 const binaryMarker=text.includes('"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"')&&text.includes('"original_member"');
 if(!match){need(!binaryMarker,"no binary record discarded because of an invalid logging prefix",{line});if(text.trim())prefixFailures.push({line,identity:U.identity(text)});}
 else{
  const body=match[2],at=body.search(/\S/);
  if(at>=0&&body[at]==="{"){
   let parsed;try{parsed=parseJSON(body);}catch(e){need(!binaryMarker,"entire binary JSON must parse",{line,message:e.message});otherJSON.push({line,parsed:false,identity:U.identity(body)});}
   if(parsed){
    const v=parsed.value;
    if(v&&v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"){
     const exact=["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","encoded","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"].sort().join(",");
     need(Object.keys(v).sort().join(",")===exact,"exact original twelve fields");
     fact(v.complete_identity,1048576);fact(v.compressed_identity,4194304);
     need(typeof v.original_member==="string"&&v.original_member.length>0&&typeof v.role==="string"&&v.role.length>0&&v.encoding==="base64-zlib"&&v.complete_zlib_EOF_and_byte_roundtrip===true,"whole original stream identity/role/encoding and producer predicate");
     need(typeof v.encoded==="string"&&v.encoded.length>0&&v.encoded.length<=16384&&U.identity(v.encoded).sha256===v.chunk_text_sha256,"entire original encoded chunk identity and16KiB bound");
     for(const k of ["chunk_index","chunk_count","text_offset"])need(Number.isSafeInteger(v[k])&&v[k]>=0,"whole integer chunk field "+k);
     rows.push({line,character_offset:cursor,body_character_offset:cursor+text.length-body.length,value:v});chunkCount++;encodedTotal+=v.encoded.length;
    }else{
     need(!(v&&typeof v==="object"&&(Object.hasOwn(v,"original_member")||Object.hasOwn(v,"encoded"))),"no undeclared malformed binary record filtered away");
     if(v&&v.schema==="heptatorch.main3908.original-native-report-window.export-complete.v1")terminal.push({line,raw:body,identity:U.identity(body),value:v});
     else otherJSON.push({line,parsed:true,identity:U.identity(body),status:v&&typeof v==="object"?v.status??null:null});
    }
   }
  }else need(!binaryMarker,"binary marker is inside one complete JSON record",{line});
 }
 cursor=end<raw.length?end+1:end;
}
need(terminal.length===1,"one whole original terminal record");const term=terminal[0].value;
need(term.status==="COMPLETE_ORIGINAL_NATIVE_REPORT_WINDOW_BYTES_EXPORTED"&&term.window===expected.window&&term.selected_window_complete===true&&term.original_failure_reclassified===false&&term.native_reexecuted===false&&term.archived_code_executed===false&&term.full_native_qualification===false,"unchanged complete receiving classification and original failure boundary");
need(chunkCount===expected.expected_chunks&&term.complete_chunk_count===chunkCount,"all original chunk records including inventory");
need(term.complete_file_count===expected.expected_current_files&&term.complete_raw_bytes_including_inventory===expected.expected_raw_including_inventory,"entire actual window raw/count census");
need(encodedTotal===expected.expected_encoded_including_inventory&&term.complete_encoded_characters_including_inventory===encodedTotal&&encodedTotal<=4194304,"all original chunks including inventory obey entire-window4MiB");
need(term.complete_original_report_encoded_characters<=3145728&&term.complete_receiver_encoded_characters_including_inventory<=1048576&&term.complete_original_report_encoded_characters+term.complete_receiver_encoded_characters_including_inventory===encodedTotal,"original3MiB and all-new-metadata1MiB allocations inside4MiB");
const byMember=new Map();
for(const row of rows){const member=row.value.original_member;if(!byMember.has(member))byMember.set(member,[]);byMember.get(member).push(row);}
const streams=[];
for(const[member,group]of byMember){
 const first=group[0].value,characters=4*Math.ceil(first.compressed_identity.bytes/3);
 need(first.compressed_identity.bytes>=6&&characters<=4194304&&group.length===first.chunk_count&&group.length===Math.ceil(characters/16384),"complete encoded member census");
 let at=0;
 for(let i=0;i<group.length;i++){const x=group[i].value;need(x.chunk_index===i&&x.chunk_count===group.length&&x.text_offset===at&&x.encoded.length===Math.min(16384,characters-at)&&x.role===first.role&&equal(x.complete_identity,first.complete_identity)&&equal(x.compressed_identity,first.compressed_identity),"all member chunks in complete original order");at+=x.encoded.length;}
 need(at===characters,"entire member encoded EOF");
 streams.push({member,role:first.role,complete_identity:first.complete_identity,compressed_identity:first.compressed_identity,encoded_characters:characters,chunks:group.length,first_line:group[0].line,last_line:group[group.length-1].line});
}
const invName="native3908-window/"+expected.window+"/complete-inventory.json",inventories=streams.filter(x=>x.member===invName);
need(inventories.length===1&&inventories[0].role==="complete-original-native3908-window-inventory"&&equal(inventories[0].complete_identity,term.inventory),"fixed complete original inventory stream");
need(streams.length===term.complete_part_count+1,"every file part plus one whole inventory is present");
return{rows,byMember,summary:{schema:"heptatorch.main3908.original-native-reports-host.log-census.v1",window:expected.window,job_id:expected.job_id,complete_original_log:{blob_sha:expected.blob_sha,...id},complete_lines:line,complete_chunk_records:chunkCount,complete_streams:streams,complete_stream_count:streams.length,complete_encoded_characters:encodedTotal,complete_terminal:terminal[0],complete_BOM_prefix_rows:BOM,non_binary_prefix_rows:prefixFailures,other_complete_JSON_records:otherJSON,checks:checks.length,complete_checks:checks,compressed_streams_decoded:false,original_file_bodies_received:false}};
}
