function createTensor3908PublishedZIPJoin(deps,load,store){
"use strict";
const {B,token,U,parseJSON,IO,codec,streamingSHA256,hostSourcePins}=deps,p=B.data(token).profile,c=B.data(token).contract,eq=B.equal;let used=false;
function need(v,s){if(!v)throw Error("Tensor3908 saved ZIP join: "+s);}
function pin(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function parsed(raw){const r=parseJSON(raw);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"complete strict lossless receipt");return r.value;}
async function read(p){const r=await IO.read(p);need(eq(U.identity(r),B.identity(p))&&IO.gitBlobSha(r)===p.blob_sha,"whole pinned saved raw text");return r;}
function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="",block="";for(let n=0;n<bytes.length;n+=3){const x=bytes[n],y=n+1<bytes.length?bytes[n+1]:0,z=n+2<bytes.length?bytes[n+2]:0;block+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(n+1<bytes.length?a[((y&15)<<2)|(z>>>6)]:"=")+(n+2<bytes.length?a[z&63]:"=");if(block.length>=32768){out+=block;block="";}}return out+block;}
function pending(){return{schema:"heptatorch.public.tensor3908.saved-ZIP-join-pending.v1",status:"HOLD_TWO_COMPLETE_TERMINALS_AND_ROOT_START_REQUIRED",fixed_profile:B.fixedProfile,complete_host_source_pins:hostSourcePins,terminal_pins:[null,null],whole_ZIP:c.zip,expected_parts:8,ZIP_members_decoded:false,public_tensor_qualified:false};}
async function execute(request){
 if(!request||request.mode==="pending")return pending();
 need(request.mode==="join-eight-published-parts-once"&&!used,"explicit one-time saved-parts-only join");used=true;
 need(Array.isArray(request.terminals)&&request.terminals.length===2&&request.start&&request.root_go&&/^[0-9a-f]{40}$/.test(request.root_go_publication),"two whole terminals and durable authorization");
 const key="T3908TW:ZIP_JOIN:"+p.producer_run;need(load(key)===undefined,"the complete ZIP join has not started");
 const go=parsed(await read(request.root_go)),start=parsed(await read(request.start));
 need(go.schema==="heptatorch.public.tensor3908.saved-ZIP-root-go.v1"&&go.status==="ROOT_GO_SAVED_EIGHT_PARTS_ONLY"&&eq(go.terminals,request.terminals.map(pin))&&eq(go.complete_host_source_pins,hostSourcePins)&&eq(go.fixed_profile,B.fixedProfile),"Root GO binds two actual complete terminals and source");
 need(start.schema==="heptatorch.public.tensor3908.saved-ZIP-durable-start.v1"&&start.status==="START"&&eq(start.root_go,pin(request.root_go))&&start.root_go_publication===request.root_go_publication&&eq(start.terminals,request.terminals.map(pin))&&start.single_call_only===true,"durable one-time ZIP join START");
 const base={schema:"heptatorch.public.tensor3908.saved-ZIP-join.v1",producer_run:p.producer_run,producer_head:p.source_head,fixed_profile:B.fixedProfile,complete_host_source_pins:hostSourcePins,terminals:request.terminals.map(pin),START:pin(request.start),Root_GO:pin(request.root_go),Root_GO_publication:request.root_go_publication};
 store(key,{...base,status:"STARTED"});
 try{
  const receipts=[],terminalValues=[];
  for(let w=0;w<2;w++){
   const t=parsed(await read(request.terminals[w]));
   need(t.schema==="heptatorch.public.tensor3908.two-window-host-execution.v1"&&t.status==="PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY"&&t.window===w&&t.producer_run===p.producer_run&&t.producer_head===p.source_head&&eq(t.complete_host_source_pins,hostSourcePins)&&t.host_ZIP_members_decoded===false&&t.public_tensor_qualified===false,"whole successful fixed window terminal "+w);
   const r=parsed(await read(t.complete_window_receipt));
   need(r.schema==="heptatorch.public.tensor3908.two-window-byte-receipt.v1"&&r.status==="PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY"&&r.window===w&&r.producer_run===p.producer_run&&r.producer_head===p.source_head&&r.producer_job===p.jobs[w].id&&eq(r.fixed_profile,B.fixedProfile),"complete actual saved window receipt "+w);
   need(r.all_nineteen_original_files_received===true&&r.complete_file_count===19&&r.complete_whole_files.length===19&&r.original_175_inventory_retained===true&&r.original_158_bodies_inside_ZIP_only===true&&r.host_ZIP_members_decoded===false&&r.public_tensor_qualified===false&&r.original_failure_reclassified===false&&r.original_global_export_passed===false,"all original complete byte boundaries preserved "+w);
   need(r.complete_encoded_characters_including_inventory<=4194304&&r.complete_raw_bytes_including_inventory<=67108864&&r.complete_ZIP_binary_parts.length===4,"both independent original4MiB windows and host64MiB budgets");
   const b=parsed(await read(r.complete_original_bindings));
   need(b.selected_original_files===158&&b.selected_original_bytes===33880354&&b.producer_ZIP_member_receipts===188&&b.host_ZIP_members_decoded===false&&eq(b.complete_window.whole_ZIP,c.zip)&&eq(b.all_ZIP_part_identities,r.complete_all_ZIP_interval_identities),"entire original bindings and all ZIP intervals "+w);
   receipts.push({receipt:r,receipt_pin:t.complete_window_receipt,binding:b});terminalValues.push(t);
  }
  need(eq(receipts[0].receipt.complete_all_ZIP_interval_identities,receipts[1].receipt.complete_all_ZIP_interval_identities)&&eq(receipts[0].binding.complete_original_bindings.original_inventory,receipts[1].binding.complete_original_bindings.original_inventory),"both windows bind one full ZIP interval roster and same whole old inventory");
  const all=receipts.flatMap(x=>x.receipt.complete_ZIP_binary_parts),hash=streamingSHA256.create(),parts=[];let offset=0;
  need(all.length===8,"all eight saved binary original ZIP parts");
  for(let i=0;i<8;i++){
   const q=all[i],expected=receipts[0].receipt.complete_all_ZIP_interval_identities[i];
   need(q.index===i&&q.start===offset&&q.end===Math.min(offset+675000,c.zip.bytes)&&eq(q.raw_identity,expected.raw_identity)&&q.start===expected.start&&q.end===expected.end&&q.canonical_base64.bytes<=900000,"exact ordered whole ZIP interval and bounded saved base64");
   const text=await read(q.canonical_base64);need(text.length<=900000&&text.length===4*Math.ceil(q.raw_identity.bytes/3),"canonical base64 complete extent");
   const bytes=codec.decodeBase64(text);need(eq(U.identity(bytes),q.raw_identity)&&b64(bytes)===text&&bytes.length===q.end-q.start,"complete saved original binary bytes and canonical base64");
   hash.update(bytes);offset=q.end;parts.push({index:i,start:q.start,end:q.end,raw_identity:q.raw_identity,canonical_base64:pin(q.canonical_base64),whole_receipt:q.whole_receipt});
   store(key,{...base,status:"STARTED",complete_parts:parts.slice(),bytes_verified:offset});
  }
  const whole=hash.finish();need(offset===4757234&&eq(whole,c.zip),"one complete fixed4757234-byte ZIP incremental SHA256 and EOF");
  const result={...base,status:"PASS_COMPLETE_ORIGINAL_ZIP_BYTES_FROM_TWO_WINDOWS_ONLY",complete_parts:parts,whole_ZIP:whole,complete_window_receipts:receipts.map(x=>x.receipt_pin),each_window_preserved_original4MiB_limit:true,original175_inventory_retained:true,original158_bodies_inside_ZIP_only:true,original_global_export_passed:false,original_failure_reclassified:false,whole_ZIP_buffer_allocated:false,original_streams_reinflated:false,ZIP_members_decoded:false,actual_native_or_Torch_executed:false,public_tensor_qualified:false,complete_IO_before_publication:IO.snapshot()};
  const raw=JSON.stringify(result,null,2)+"\n",saved=await IO.publish(raw,"tensor3908/two-window-complete-ZIP-join.json");
  need(eq(U.identity(raw),B.identity(saved))&&IO.gitBlobSha(raw)===saved.blob_sha,"whole join publication readback");
  const done={...result,complete_result:saved,complete_final_IO:IO.snapshot()};store(key,{...done,status:"PASS"});return done;
 }catch(e){const failure={...base,status:"FAIL_OR_UNKNOWN_STOP_NO_RETRY",complete_error:{name:e?.name||"Error",message:String(e?.message??e),stack:e?.stack??null},complete_IO:IO.snapshot(),ZIP_members_decoded:false,public_tensor_qualified:false};const raw=JSON.stringify(failure,null,2)+"\n";store(key,{...failure,complete_failure_raw:raw});try{const saved=await IO.publish(raw,"tensor3908/two-window-ZIP-join-failure.json");store(key,{...failure,complete_failure:saved,complete_failure_raw:null,complete_final_IO:IO.snapshot()});}catch(x){store(key,{...failure,complete_failure_raw:raw,complete_failure_publication_error:{message:String(x),stack:x?.stack??null},complete_final_IO:IO.snapshot()});}throw e;}
}
return{pending,execute};
}
