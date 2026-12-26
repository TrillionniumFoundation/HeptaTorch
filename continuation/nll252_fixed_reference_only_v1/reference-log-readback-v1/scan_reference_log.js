function createReferenceLogDocumentScanner(H, codec) {
"use strict";
function need(x,m){if(!x)throw Error("reference-log-scan: "+m);}
function scan(raw){
 need(typeof raw==="string","complete UTF8 terminal");
 const lines=[],documents=[],errors=[];let cursor=0,offset=0,groups=0,unmatched=0,excluded=0,pending=null;
 function finish(complete,reason){
  const p=pending;pending=null;
  const body=p.payloads.join(""),log=p.originals.join("");
  const row={ordinal:documents.length,start_line:p.start_line,end_line:p.end_line,
   original_log_start_utf16:p.start_utf16,original_log_end_utf16:p.end_utf16,
   original_log_byte_offset:p.byte_offset,original_log_identity:H.identity(log),
   raw:body,raw_identity:H.identity(body),log_raw:log,complete,parsed:false,
   provenance:"Exact concatenation of timestamp-stripped log payloads with their observed line endings. Physical RETENTION file bytes remain unobserved until artifact comparison."};
  if(complete){try{const q=codec.parseBody(body);row.value=q.value;row.unsafe_integer_lexemes=q.unsafe_integer_lexemes;row.parsed=true;}catch(e){row.error=String(e.message||e);errors.push({document:row.ordinal,kind:"INVALID_JSON",message:row.error});}}
  else {row.error=reason;errors.push({document:row.ordinal,kind:"INCOMPLETE_DOCUMENT",message:reason});}
  documents.push(row);
 }
 for(const original of raw.match(/[^\n]*\n|[^\n]+$/g)||[]){
  const ordinal=lines.length,start=cursor,startByte=offset;
  cursor+=original.length;offset+=H.utf8(original).length;
  const eol=original.endsWith("\r\n")?"\r\n":original.endsWith("\n")?"\n":"";
  const core=eol?original.slice(0,-eol.length):original;
  const timestamp=/^(?:\ufeff)?\d{4}-\d\d-\d\dT\S+Z /.exec(core);
  const payload=core.slice(timestamp?timestamp[0].length:0);
  const semantic=payload.replace(/\x1b\[[0-9;]*m/g,"");
  lines.push({ordinal,start_utf16:start,end_utf16:cursor,byte_offset:startByte,bytes:offset-startByte,
   timestamp:timestamp?timestamp[0]:null,eol});
  if(/^##\[group\]/.test(semantic)){
   if(pending)finish(false,"log group interrupted an incomplete JSON document");
   groups++;excluded++;continue;
  }
  if(/^##\[endgroup\]/.test(semantic)){
   if(pending)finish(false,"log group boundary interrupted an incomplete JSON document");
   if(groups)groups--;else unmatched++;excluded++;continue;
  }
  if(groups){excluded++;continue;}
  // The fixed producer starts each top-level document in column zero and
  // indents every nested value. Preserve an interrupted earlier document.
  if(pending&&payload.startsWith("{"))finish(false,"new top-level producer document after incomplete output");
  if(!pending){
   if(!payload.startsWith("{"))continue;
   pending={start_line:ordinal,end_line:ordinal,start_utf16:start,end_utf16:cursor,
    byte_offset:startByte,payloads:[],originals:[],stack:[],string:false,escape:false};
  }
  pending.end_line=ordinal;pending.end_utf16=cursor;
  pending.payloads.push(payload+eol);pending.originals.push(original);
  let invalid=false;
  for(const c of payload){
   if(pending.string){
    if(pending.escape)pending.escape=false;
    else if(c==="\\")pending.escape=true;
    else if(c==='"')pending.string=false;
   } else if(c==='"')pending.string=true;
   else if(c==="{"||c==="[")pending.stack.push(c);
   else if(c==="}"||c==="]"){
    if(pending.stack.pop()!==(c==="}"?"{":"[")){invalid=true;break;}
   }
  }
  if(invalid)finish(false,"mismatched JSON closing delimiter");
  else if(pending.stack.length===0&&!pending.string)finish(true,null);
 }
 if(pending)finish(false,"terminal EOF before complete JSON document");
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return {schema:"heptatorch.fixed-reference-log.document-scan.v1",
  terminal_identity:H.identity(raw),lines,documents,errors,open_groups:groups,
  unmatched_group_ends:unmatched,excluded_echo_lines:excluded,
  terminal_reencoded:false,physical_original_file_identity_claimed:false};
}
return Object.freeze({scan});
}
