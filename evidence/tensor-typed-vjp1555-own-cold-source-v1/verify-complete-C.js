return function verify(input){
 const h=new Function(input.helper_source)(),need=(x,m)=>{if(!x)throw Error(m)},canon=h.canonical;
 const plan=JSON.parse(input.plan_raw),rows=input.rows.map(x=>JSON.parse(x.raw));
 need(h.pin(input.plan_raw).git_blob_sha1==="cad7858c2e14daf75e0c81b4ef114cb32b4bc30d","exact original plan");
 need(rows.length===28&&rows.every((r,i)=>r.ordinal===i),"28 original calls in original order");
 const parsed=r=>{need(!r.original_thrown_error,"no missing original SDK "+r.ordinal);const texts=r.original_SDK.content.filter(x=>x.type==="text").map(x=>x.text);need(texts.length===1,"one full original text");return JSON.parse(texts[0]);};
 const positive=phase=>{const rr=rows.filter(x=>x.phase===phase&&!x.original_thrown_error&&!x.original_SDK?.isError);need(rr.length===1,"one positive "+phase);return rr[0];};
 const absent=(phase,path)=>{const r=rows.filter(x=>x.phase===phase&&x.request.path===path&&x.original_SDK?.isError&&x.original_SDK.content.some(y=>y.type==="text"&&/FileNotFoundError: \[Errno 2\]/.test(y.text)));need(r.length===1,"exact absence "+phase);return r[0].ordinal;};
 let verifiedBytes=0,pages=0,chunks=0,commits=0;
 const files=[];
 for(const f of plan.new_C_files){
  absent("fresh-C-absent-"+f.role,f.path);
  let next=0;
  for(const c of f.chunks){
   const r=positive("chunk-"+f.role+"-"+c.request.offset),out=parsed(r),bytes=h.unb64(c.request.data_base64);
   need(r.tool==="mcp__codex_apps__h_binary_upload"&&canon(r.request)===canon(c.request),"whole exact chunk request");
   need(c.bytes===bytes.length&&h.sha256(bytes)===c.sha256&&c.request.offset===next,"all original chunk bytes");next+=bytes.length;
   need(out.next_offset===next&&out.upload_id===f.upload_id&&out.visible===false,"positive protected staging");chunks++;
  }
  need(next===f.bytes,"staged exact file length");
  const cr=positive("commit-"+f.role),c=parsed(cr);
  need(cr.tool==="mcp__codex_apps__h_binary_upload"&&canon(cr.request)===canon(f.commit_request),"whole exact commit");
  need(c.committed===true&&c.reused===false&&c.size===f.bytes&&c.sha256===f.sha256&&c.mode===384&&typeof c.version==="string","positive unique commit");commits++;
  const ir=positive("independent-info-"+f.role),info=parsed(ir);
  need(ir.tool==="mcp__codex_apps__h_file_info"&&canon(ir.request)===canon(f.independent_file_info_request),"independent original info request");
  need(info.path===f.path&&info.size===f.bytes&&info.sha256===f.sha256&&info.mode===384&&info.metadata.link_count===1&&info.version===c.version,"independent whole identity/mode/singlelink");
  const output=new Uint8Array(f.bytes);let offset=0,filePages=0;
  while(offset<f.bytes){
   const rr=positive("whole-read-"+f.role+"-"+offset),request={host:"ai395",path:f.path,offset,limit:65536,expected_version:info.version},page=parsed(rr),bytes=h.unb64(page.data_base64);
   need(rr.tool==="mcp__codex_apps__h_binary_read"&&canon(rr.request)===canon(request),"exact version-bound full page request");
   need(page.path===f.path&&page.offset===offset&&page.version===info.version&&page.size===f.bytes&&bytes.length===Math.min(65536,f.bytes-offset)&&page.chunk_sha256===h.sha256(bytes),"each full page identity");
   output.set(bytes,offset);offset+=bytes.length;need(page.next_offset===offset&&page.eof===(offset===f.bytes),"exact contiguous final EOF");filePages++;pages++;
  }
  const raw=h.utf8decode(output),pin=h.pin(raw);need(pin.bytes===f.bytes&&pin.sha256===f.sha256&&pin.git_blob_sha1===f.git_blob_sha1,"whole reread bytes/SHA/Git");
  files.push({role:f.role,path:f.path,...pin,mode:384,link_count:1,version:info.version,pages:filePages,commit_ordinal:cr.ordinal,independent_info_ordinal:ir.ordinal});
  verifiedBytes+=f.bytes;
 }
 const tools={};
 for(const role of ["Python","compiler","linker"]){
  const expected=plan.fresh_preflight[role],r=positive("fresh-"+role),v=parsed(r);
  need(r.tool==="mcp__codex_apps__h_file_info"&&r.request.host==="ai395"&&r.request.path===expected.path,"fresh fixed tool request");
  need(v.path===expected.path&&v.size===expected.bytes&&v.sha256===expected.sha256&&v.mode===expected.mode&&v.metadata.link_count===1,"fresh fixed tool whole identity");
  tools[role]={path:v.path,bytes:v.size,sha256:v.sha256,mode:v.mode,version:v.version,original_ordinal:r.ordinal};
 }
 const outputAbsences=plan.fresh_preflight.expected_absent.map((path,i)=>({path,original_ordinal:absent("fresh-output-absent-"+i,path)}));
 const reused=positive("fresh-reused-original-SOURCE-intent"),v=parsed(reused),expected=plan.existing_C_source_intent;
 need(reused.tool==="mcp__codex_apps__h_file_info"&&reused.request.path===expected.path&&v.path===expected.path&&v.size===expected.bytes&&v.sha256===expected.sha256&&v.mode===expected.mode&&v.metadata.link_count===1&&v.version===expected.version,"exact unchanged existing SOURCE intent");
 need(rows.every(x=>!x.tool.includes("process_")),"no remote H process submitted");
 need(rows.filter(x=>x.tool==="mcp__codex_apps__h_binary_upload").length===7&&rows.every(x=>x.tool!=="mcp__codex_apps__h_binary_upload"||x.request.path!==expected.path),"exact seven upload operations; original SOURCE intent never rewritten");
 const errors=rows.filter(x=>x.original_SDK?.isError&&!x.original_SDK.content.some(y=>y.type==="text"&&/FileNotFoundError: \[Errno 2\]/.test(y.text)));
 need(errors.length===1&&errors[0].phase==="fresh-C-absent-configuration"&&errors[0].original_SDK.content.some(x=>x.type==="text"&&x.text.includes("failed with 255")),"retain one distinct SSH255, not an absence");
 need(verifiedBytes===372733&&pages===8&&chunks===4&&commits===3,"complete three-file fixed denominators");
 return {schema:"heptatorch.own1555.three-C-positive-validation.v1",status:"PASS_THREE_C_FULL_BYTES_AND_FRESH_PREFLIGHT",original_calls:28,files,verified_bytes:verifiedBytes,complete_pages:pages,upload_chunks:chunks,unique_commits:commits,fresh_tools:tools,output_absences:outputAbsences,reused_source_intent:{path:expected.path,bytes:v.size,sha256:v.sha256,mode:v.mode,version:v.version,original_ordinal:reused.ordinal},preserved_read_error_ordinals:errors.map(x=>x.ordinal),source_intent_overwritten:false,new_H_launched:false,cold_executed:false};
};