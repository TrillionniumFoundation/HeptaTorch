function verifyScalarBindingCustody(A) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);};
 const bundle=JSON.parse(A.helpers),H=bundle.sources;
 const load=k=>k==="decodeUTF8"?H.decodeStrictUTF8:H[k];
 const B=eval("("+H.byteTools+")")(),E=eval("("+H.pythonStyleJSON+")"),N=eval("("+H.hnorm+")"),D=eval("("+H.decodeBase64+")"),U=eval("("+H.decodeStrictUTF8+")"),J=eval("("+H.validateJSONBytes+")");
 const M=JSON.parse(A.manifest),ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/bind-contract-v1";
 const fixed=[
 ["report","REPORT.json",481148,"f2b80e06ae1db604902b260de2e054ff51ecde983fc916ab3a50fad8240d1035"],
 ["proof","CURRENT_PHASE_BINDING_PROOF.json",292300,"ac87a679a3dfb67cfc7c892a4a8557b10051cf0ddfd57758be7edf2099d67b3e"],
 ["launch_inverse","FULL_CONTRACT_LAUNCH_READY_INVERSE.json",1507495,"40bb669a803d0aee832524a0b22152e7629186c004a8bcb7d49b296bfecd73d5"],
 ["complete_result","COMPLETE_PHASE_RESULT.json",4036449,"4f5da2f672ceb13665128692ab7f870ce49bf190d947817032afe9d0a86680a1"]
 ];
 need(M.schema==="r54.c8fd.puretype.binding-actual.custody-inputs.v1"&&M.files.length===4,"fixed manifest");
 need(bundle.schema==="r54.c8fd.puretype.binding-actual.custody-helpers.v1"&&bundle.validator_decodeUTF8_alias==="decodeStrictUTF8","helper interface");
 function pin(v,p,m){const q=B.pin(v);need(q.bytes===p.bytes&&q.sha256===p.sha256,m);}
 function get(row){const raw=A.blobs[row.sha];need(typeof raw==="string","available whole Git blob "+row.sha);pin(raw,row,"Git full pin "+row.sha);need(B.gitsha(raw)===row.sha,"Git SHA1 "+row.sha);return raw;}
 const sameBytes=(a,b)=>{if(a.length!==b.length)return false;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true;};
 const summaries=[],parsed={};let pages=0,receiptCount=0,logical=0;const receiptSHAs=new Set();
 for(let ix=0;ix<fixed.length;ix++){
  const f=M.files[ix],v=fixed[ix];need(f.role===v[0]&&f.name===v[1]&&f.path===ROOT+"/"+v[1]&&f.bytes===v[2]&&f.sha256===v[3],"fixed file "+ix);
  need(f.bytes<=4194304&&f.receipts.length===Math.ceil(f.bytes/65536)+2,"bounded complete receipts "+ix);
  const all=new Uint8Array(f.bytes);let offset=0,first=null,last=null;
  for(let z=0;z<f.receipts.length;z++){
   const row=f.receipts[z],envelope=JSON.parse(get(row)),reply=N(envelope.original_response),args=envelope.arguments;
   receiptCount++;receiptSHAs.add(row.sha);
   need(!envelope.original_response.isError&&!reply.error_code,"successful original MCP");
   need(args.host==="ai395"&&args.path===f.path,"exact H source arguments");
   if(z===0||z===f.receipts.length-1){
    need(row.stage===(z===0?"before":"after")&&["mcp__codex_apps__h_file_info","h.file_info"].includes(envelope.tool),"file_info boundary");
    need(reply.path===f.path&&reply.size===f.bytes&&reply.sha256===f.sha256&&reply.version===f.version,"file_info full fixed identity");
    if(z===0)first=reply;else last=reply;
   }else{
    need(row.stage==="page_"+(z-1)&&envelope.tool==="mcp__codex_apps__h_binary_read","original binary page order");
    need(args.offset===offset&&args.limit===65536&&args.expected_version===f.version,"version-pinned page arguments");
    need(reply.path===f.path&&reply.version===f.version&&reply.size===f.bytes&&reply.offset===offset,"page original identity");
    const bytes=D(reply.data_base64);
    need(bytes.length===Math.min(65536,f.bytes-offset)&&reply.next_offset===offset+bytes.length,"complete page size and offset");
    need(B.sha256(bytes)===reply.chunk_sha256&&reply.eof===(reply.next_offset===f.bytes),"page full SHA and EOF");
    all.set(bytes,offset);offset+=bytes.length;pages++;
   }
  }
  need(offset===f.bytes&&E(first)===E(last),"whole EOF and unchanged endpoint metadata");
  pin(all,f,"whole original H file");
  const raw=U(all),syntax=J(all);need(syntax.complete_UTF8&&syntax.complete_JSON&&!syntax.duplicate_object_keys,"complete byte JSON");
  if(ix<3){need(raw===get(f),"full archived original text");parsed[f.role]=JSON.parse(raw);}
  else{
   const T=JSON.parse(get(f.transport));
   need(T.path===f.path&&E(T.whole)===E({bytes:f.bytes,sha256:f.sha256})&&T.version===f.version&&T.part_count===8,"complete result transport identity");
   need(T.single_blob_readback_confirmed===false&&M.complete_result_single_blob_readback_confirmed===false,"no unverified single blob claim");
   need(T.whole_JSON_tree_parsed===false&&T.original_JSON_numbers_not_reserialized===true,"original number lexemes preserved");
   need(E(T.parts)===E(f.parts),"complete fixed part rows");
   let off=0;
   for(let j=0;j<f.parts.length;j++){
    const row=f.parts[j],part=JSON.parse(get(row));
    need(row.index===j&&row.offset===off&&part.index===j&&part.offset===off&&part.encoding==="base64","part order");
    need(part.schema==="r54.c8fd.puretype.binding-complete-result.exact-raw-part.v1"&&E(part.whole)===E(T.whole),"whole identity in each part");
    const b=D(part.data_base64);pin(b,row.decoded,"decoded part pin");pin(b,part.chunk,"envelope chunk pin");
    need(b.length===Math.min(524288,f.bytes-off)&&sameBytes(b,all.subarray(off,off+b.length)),"every part byte equals original H");
    off+=b.length;
   }
   need(off===f.bytes,"all 8 parts exact final EOF");
  }
  summaries.push({name:f.name,path:f.path,bytes:f.bytes,sha256:f.sha256,version:f.version,pages:Math.ceil(f.bytes/65536),whole_original_H_bytes_equal:true,terminal_metadata_identical:true,JSON:syntax});
  logical+=f.bytes;
 }
 const r=parsed.report,p=parsed.proof,i=parsed.launch_inverse;
 need(r.status==="PASS_BOUND_CURRENT_PHASE_NOT_EXECUTED"&&p.status==="PREPARED_CURRENT_PHASE_NOT_EXECUTED"&&r.phase==="contract"&&p.phase==="contract","actual binding-only status");
 need(r.native_executed===false&&r.registry_changed===false&&r.full_contract_qualified===null,"report qualifications unchanged");
 need(p.new_native_execution===false&&p.new_contract_admission===false&&p.global_registry_modified===false&&p.old_R53_qualification_transferred===false&&p.full_contract_qualified===null,"proof qualifications unchanged");
 need(r.every_read_reread===true&&p.every_input_reread===true&&r.complete_input_rows.length===979&&p.complete_input_rows.length===969,"original complete input census");
 need(E(r.resource)===E({cpu_seconds:30,memory_max_bytes:536870912,outer_timeout_seconds:65,wall_alarm_seconds:60}),"binding resource exact");
 const rowkey=q=>E({path:q.path,bytes:q.bytes,sha256:q.sha256}),reportRows=new Set(r.complete_input_rows.map(x=>rowkey(x.row)));
 for(const q of p.complete_input_rows)need(reportRows.has(rowkey(q)),"all proof inputs covered in actual report");
 const currentSource={bytes:15712633,sha256:"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"};
 const currentNative={bytes:16773120,sha256:"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"};
 need(E(p.current_source)===E(currentSource)&&E(p.current_native)===E(currentNative),"current target identities");
 need(p.output_rows.length===6&&Object.keys(r.files).length===7,"complete prepared outputs");
 for(const o of p.output_rows){const q=r.files[o.name];need(q&&q.path===ROOT+"/"+o.name&&q.bytes===o.bytes&&q.sha256===o.sha256,"all six prepared output identities");}
 need(rowkey(r.result)===rowkey(M.files[3])&&reportRows.has(rowkey(r.result)),"actual complete result row");
 for(const f of [M.files[1],M.files[2]])need(rowkey(r.files[f.name])===rowkey(f),"actual named archive row");
 for(const side of ["before","after"])pin(i[side].whole_utf8,i[side],"complete launch inverse "+side);
 need(E(i.fields)===E(["stdin"])&&i.whole_forward_equal===true&&i.whole_reverse_equal===true,"single explicit launch field");
 const lb=JSON.parse(i.before.whole_utf8),la=JSON.parse(i.after.whole_utf8),qb=JSON.parse(lb.stdin),qa=JSON.parse(la.stdin);
 need(qb.ready===false&&qa.ready===true,"real ready binding");
 need(lb.timeout_seconds===2100&&lb.memory_max_bytes===2147483648&&lb.nice===19&&lb.args[3].includes("timeout=1800"),"original full contract runtime limits");
 const oldLiteral=JSON.stringify(lb.stdin),newLiteral=JSON.stringify(la.stdin),at=i.before.whole_utf8.indexOf(oldLiteral);
 need(at>=0&&i.before.whole_utf8.lastIndexOf(oldLiteral)===at,"unique original stdin literal");
 need(i.before.whole_utf8.slice(0,at)+newLiteral+i.before.whole_utf8.slice(at+oldLiteral.length)===i.after.whole_utf8,"full launch exact forward");
 const back=i.after.whole_utf8.indexOf(newLiteral);
 need(back>=0&&i.after.whole_utf8.lastIndexOf(newLiteral)===back&&i.after.whole_utf8.slice(0,back)+oldLiteral+i.after.whole_utf8.slice(back+newLiteral.length)===i.before.whole_utf8,"full launch exact reverse");
 const rb=JSON.parse(get(M.reader_inverse));pin(rb.before.whole_utf8,rb.before,"reader old full pin");pin(rb.after.whole_utf8,rb.after,"reader new full pin");
 let s=rb.before.whole_utf8;need(rb.edits.length===1,"one reader checkpoint edit");
 for(const x of rb.edits){need(s.slice(x.offset,x.offset+x.old.length)===x.old,"reader exact old region");s=s.slice(0,x.offset)+x.replacement+s.slice(x.offset+x.old.length);}
 need(s===rb.after.whole_utf8&&s===H.reader,"executed reader exact full source");
 for(const x of [...rb.edits].reverse()){need(s.slice(x.offset,x.offset+x.replacement.length)===x.replacement,"reader reverse region");s=s.slice(0,x.offset)+x.old+s.slice(x.offset+x.replacement.length);}
 need(s===rb.before.whole_utf8,"reader whole reverse");
 pin(H.reader,M.reader_exact,"executed function pin");need(get(M.reader_file_with_one_trailing_LF)===H.reader+"\n","only exact one-LF file wrapper");
 return {schema:"r54.c8fd.puretype.binding-actual.custody-verification.v1",status:"PASS_COMPLETE_ORIGINAL_BYTES_AND_BINDING_RELATION_ONLY",files:summaries,original_logical_bytes:logical,original_binary_pages:pages,logical_MCP_receipts:receiptCount,unique_MCP_receipt_blobs:receiptSHAs.size,complete_result_parts:8,complete_result_tree_parsed:false,original_number_lexemes_preserved:true,launch_full_forward:true,launch_full_reverse:true,reader_full_forward:true,reader_full_reverse:true,reader_only_one_trailing_LF_wrapper:true,report_input_rows:979,proof_input_rows:969,all_six_prepared_output_rows_equal:true,current_source:currentSource,current_native:currentNative,original_status:r.status,original_proof_status:p.status,new_H_process_executed:false,new_native_execution:false,full_contract_qualified:null,global_registry_modified:false};
}