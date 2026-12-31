"use strict";
function reviewPrefixReader(reader,priorReport,hashes,decodeBase64){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const R=eval("("+reader+")")();
 const eq=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 function independentCRC(a){let c=0xffffffff;for(const x of a){c^=x;for(let k=0;k<8;k++)c=(c&1)?(c>>>1)^0xedb88320:c>>>1;}return(c^0xffffffff)>>>0;}
 const word=n=>[n&255,(n>>>8)&255,(n>>>16)&255,(n>>>24)&255];
 const rows=[];let gzipCuts=0,tarCuts=0;
 for(const fixture of priorReport.fixtures){
  const plain=Uint8Array.from(decodeBase64(fixture.plain_base64)),raw=Uint8Array.from(decodeBase64(fixture.raw_deflate_base64));
  const gzip=Uint8Array.from([31,139,8,0,0,0,0,0,0,3,...raw,...word(independentCRC(plain)),...word(plain.length)]);
  const complete=R.gzipPrefix(gzip,plain.length);
  need(eq(complete.output,plain)&&complete.gzip_stream_complete&&complete.gzip_CRC32_ISIZE_single_stream_EOF_verified,"full explicit original payload "+fixture.name);
  const cuts=[];
  for(let n=0;n<gzip.length;n++){
   const a=R.gzipPrefix(gzip.subarray(0,n),plain.length);
   need(a.decoded_bytes<=plain.length&&eq(a.output,plain.subarray(0,a.decoded_bytes)),"every emitted decoded byte is a valid payload prefix");
   need(a.stop?.kind==="incomplete-input"&&!a.gzip_stream_complete&&!a.gzip_CRC32_ISIZE_single_stream_EOF_verified&&!a.complete_decoded_length_verified,"truncation never grants gzip integrity");
   if(fixture.name==="stored")need(a.decoded_bytes===Math.max(0,Math.min(plain.length,n-15)),"stored-byte count advances only after complete RHS read");
   cuts.push({input_bytes:n,decoded_bytes:a.decoded_bytes,deflate_eof:a.deflate_eof,stop:a.stop});gzipCuts++;
  }
  rows.push({kind:"independent_original_fixture_prefixes",name:fixture.name,gzip_bytes:Array.from(gzip),full_plain_bytes:Array.from(plain),all_cuts:cuts});
 }
 const stored=priorReport.fixtures.find(x=>x.name==="stored"),plain=Uint8Array.from(decodeBase64(stored.plain_base64)),raw=Uint8Array.from(decodeBase64(stored.raw_deflate_base64));
 const gz=Uint8Array.from([31,139,8,0,0,0,0,0,0,3,...raw,...word(independentCRC(plain)),...word(plain.length)]);
 const before="const v=read(8);out[o++]=v;",after="out[o++]=read(8);";
 need(reader.split(before).length===2,"one exact stored RHS mutation");
 const mutant=reader.replace(before,after),bad=eval("("+mutant+")")(),cut=15;
 const positive=R.gzipPrefix(gz.subarray(0,cut),plain.length),negative=bad.gzipPrefix(gz.subarray(0,cut),plain.length);
 need(positive.decoded_bytes===0&&negative.decoded_bytes===1&&negative.output[0]===0,"actual changed source exposes fabricated unread stored byte");
 rows.push({kind:"actual_stored_RHS_mutant_rejected",before_source:hashes(reader),after_source:hashes(mutant),exact_edit:{before,after},full_inverse_equal:mutant.replace(after,before)===reader,input_prefix_bytes:Array.from(gz.subarray(0,cut)),baseline_decoded_bytes:positive.decoded_bytes,mutant_decoded_bytes:negative.decoded_bytes,mutant_output:Array.from(negative.output)});
 function header(name,n){
  const h=new Uint8Array(512);
  function field(offset,text){for(let i=0;i<text.length;i++)h[offset+i]=text.charCodeAt(i);}
  field(0,name);field(100,"0000644\0");field(108,"0000000\0");field(116,"0000000\0");field(124,n.toString(8).padStart(11,"0")+"\0");field(136,"00000000000\0");
  h.fill(32,148,156);h[156]=48;field(257,"ustar\0");field(263,"00");
  const sum=h.reduce((a,x)=>a+x,0);field(148,sum.toString(8).padStart(6,"0")+"\0 ");return h;
 }
 const first=Uint8Array.from([65,66,67]),second=Uint8Array.from({length:513},(_,i)=>(i*17+11)&255);
 const tar=new Uint8Array(3584);tar.set(header("first.bin",first.length),0);tar.set(first,512);tar.set(header("nested/second.bin",second.length),1024);tar.set(second,1536);
 const members=[{name:"first.bin",header_offset:0,body_offset:512,bytes:3,padded_end:1024},{name:"nested/second.bin",header_offset:1024,body_offset:1536,bytes:513,padded_end:2560}];
 const cuts=[];
 for(let n=0;n<=tar.length;n++){
  const parsed=R.tarPrefix(tar.subarray(0,n));
  const expected=members.filter(m=>m.padded_end<=n);
  need(JSON.stringify(parsed.members)===JSON.stringify(expected),"publish only full tar header/body/padding records");
  need(parsed.tar_end_observed===(n===tar.length),"both complete end blocks required");
  need(parsed.complete_record_prefix_bytes===(n===tar.length?3584:expected.length?expected.at(-1).padded_end:0),"exact committed tar prefix");
  cuts.push({input_bytes:n,complete_members:parsed.complete_members,committed_bytes:parsed.complete_record_prefix_bytes,tar_end_observed:parsed.tar_end_observed,stop:parsed.stop});tarCuts++;
 }
 rows.push({kind:"independent_complete_tar_prefixes",tar_bytes:Array.from(tar),expected_members:members,all_cuts:cuts});
 const corrupt=tar.slice();corrupt[515]=1;let error=null;try{R.tarPrefix(corrupt);}catch(e){error=String(e);}
 need(error?.includes("nonzero tar member padding"),"full corrupt tar padding refused");
 rows.push({kind:"actual_nonzero_padding_refusal",offset:515,old_byte:0,new_byte:1,error});
 const signedAlign=(((2**31)+7)&~7),correctAlign=Math.ceil((2**31)/8)*8,wrappedByteIndex=(2**32)>>>3,correctByteIndex=Math.floor((2**32)/8);
 need(signedAlign<0&&correctAlign===2**31&&wrappedByteIndex===0&&correctByteIndex===536870912,"actual arithmetic index counterexample");
 return {schema:"heptatorch.precision.independent-prefix-reader-review.v1",status:"PASS_SMALL_PREFIX_SEMANTICS_WITH_COMPRESSED_INPUT_BOUND_GAP",
  reviewed_source:hashes(reader),original_peer_report:hashes(JSON.stringify(priorReport,null,2)+"\n"),
  independent_gzip_prefixes:gzipCuts,independent_tar_prefixes:tarCuts,actual_stored_RHS_mutant_rejected:true,
  complete_rows:rows,static_boundary_finding:{input_bound_required:true,existing_decoded_cap:134217728,
   stored_alignment_bit_position:2**31,actual_signed_alignment:signedAlign,correct_alignment:correctAlign,
   read_index_bit_position:2**32,actual_wrapped_byte_index:wrappedByteIndex,correct_byte_index:correctByteIndex,
   no_giant_input_allocated:true,actual_original_archive_bytes_reported_by_peer:16695296,actual_prefix_bytes_reported_by_peer:10616832,actual_original_archive_not_affected:true},
  interpretation:"Partial output is only a fully decoded byte prefix. Gzip integrity and complete length are false until the entire trailer is verified. Complete tar records also need independent fixed member identity before reuse. This review does not decode or admit the original large capsule.",
  H_process_started:false,local_process_started:false,native_executed:false,whole_capsule_CRC_qualified:false};
}
