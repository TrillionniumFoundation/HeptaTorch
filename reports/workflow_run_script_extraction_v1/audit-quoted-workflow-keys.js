async function auditQuotedWorkflowKeys(pins,fetchBlob,scanner,U,G){
 const need=(x,m)=>{if(!x)throw Error(m);},id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const out=await Promise.allSettled(pins.map(async pin=>{
  const response=await fetchBlob(pin);need(!response.isError&&typeof response.structuredContent?.content==="string","whole quoted-key source");
  const raw=response.structuredContent.content,actual=id(raw);for(const key of ["blob_sha","bytes","sha256"])if(pin[key]!==undefined)need(actual[key]===pin[key],"whole quoted source "+key);
  const edits=[];let delta=0;
  const normalized=raw.replace(/^( {0,8})"([A-Za-z0-9_-]+)":/gm,(before,indent,key,offset)=>{const after=indent+key+":";edits.push({before_offset:offset,after_offset:offset+delta,before,after});delta+=after.length-before.length;return after;});
  let inverse=normalized;for(const edit of edits.slice().reverse()){need(inverse.slice(edit.after_offset,edit.after_offset+edit.after.length)===edit.after,"quoted key inverse segment");inverse=inverse.slice(0,edit.after_offset)+edit.before+inverse.slice(edit.after_offset+edit.after.length);}need(inverse===raw,"quoted key full inverse");
  const parsed=scanner.scan(normalized),scalarRows=parsed.runs.map(row=>{need(row.kind==="literal","all quoted-key runs are literal");return{job:row.job,name:row.name,id:row.id,line:row.line,header:row.header,characters:row.characters,identity:row.identity};});
  need(scalarRows.length>0&&scalarRows.length===[...raw.matchAll(/^[ ]+"run":[ \t]*\S[^\n]*/gm)].length,"all original quoted run keys covered");
  return{pin:{...pin,...actual},status:"WHOLE_SOURCE_SCANNED_ALL_RUN_SCALARS",format:"quoted YAML mapping keys; SOURCE-only unquoting of simple string keys at indent<=8",normalization_edits:edits,normalized_identity:id(normalized),whole_inverse_exact:true,original_production_modified:false,run_scalars:scalarRows.length,maximum_characters:Math.max(...scalarRows.map(r=>r.characters)),oversized:scalarRows.filter(r=>r.characters>21000),complete_scalar_source_identities:scalarRows,scope:"SOURCE_ONLY_NO_EXECUTION"};
 }));
 return out.map((result,i)=>result.status==="fulfilled"?result.value:{pin:pins[i],status:"QUOTED_SOURCE_AUDIT_THROW",complete_error:{type:typeof result.reason,name:result.reason?.name,message:result.reason?.message,stack:result.reason?.stack}});
}