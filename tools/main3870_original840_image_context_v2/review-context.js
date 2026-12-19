async function reviewWide840CorrectedImageContext(args,authorization){
"use strict";
function baseNeed(v,m){if(!v)throw Error("wide840 corrected image context: "+m);}
baseNeed(authorization==="ROOT_REVIEWED_WIDE840_IMAGE_CONTEXT_ONLY_V2","explicit independent context-only authorization");
baseNeed(args&&args.E&&typeof args.readBlobRaw==="function"&&typeof args.capture==="function"&&typeof args.loadState==="function"&&typeof args.saveState==="function","complete fixed context-only interfaces");
const {E}=args,{U,UTF8,P,T,Git,fixed,opened,createProjector,createContextCore}=E;
const prefix="wide840-image-context-only-v2:reports/main3870_original840_semantic_v1/image-context-v2/";
baseNeed(args.loadState(prefix+"STATE")==null,"single explicit new context-only call; no restart");
const state={stage:"GUARDED_BEFORE_START_READBACK",original_file_calls:0,original_files_completed:0,original_file_bytes:0,read_receipts:[],IO:[],complete_return:null};args.saveState(prefix+"STATE",state);
const need=(v,m,d)=>T.need(v,m,d),same=(a,b,m)=>need(P.valueEqual(a,b),m,{actual:a,expected:b});
function whole(raw){return{blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
function pinRaw(raw,p,label){const got=whole(raw);need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,"entire exact "+label);return raw;}
function sync(){args.saveState(prefix+"STATE",state);}
function fail(e){return{name:String(e?.name||"Error"),message:String(e?.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null,detail:e?.detail??null};}
async function read(sha,label){
 const row={ordinal:state.IO.length,operation:"READ",blob_sha:sha,label,state:"STARTED"};state.IO.push(row);sync();
 try{const raw=await Promise.race([args.readBlobRaw(sha),new Promise((_,reject)=>setTimeout(()=>reject(Error("45-second unresolved immutable read "+label)),45000))]);need(typeof raw==="string","full immutable raw text");const p=whole(raw);need(p.blob_sha===sha,"whole actual Git content");row.identity={bytes:p.bytes,sha256:p.sha256};row.state="COMPLETE";sync();return raw;}
 catch(e){row.state="FAILED_OR_UNKNOWN_READ";row.complete_error=fail(e);sync();throw e;}
}
let returned;
try{
 pinRaw(args.imageSource,args.imagePin,"corrected image source");
 need(args.imagePin.blob_sha==="20ffd10f4e1742b50cc752f33c806d303e42a164"&&args.imagePin.bytes===26402&&args.imagePin.sha256==="7b1663ac970246323621420a598b56361af57b8dd729cf5b6cf07d173f1d2a99","only reviewed source correction");
 pinRaw(args.priorResultRaw,args.priorResultPin,"prior unmodified complete semantic FAIL");
 need(args.priorResultPin.blob_sha==="fc9198fdb06e13e47facb257104758d3ca5bbc2c"&&args.priorResultPin.bytes===346167&&args.priorResultPin.sha256==="cd572689a35876423a691eefabbf440efc28aeabd91d68ff9dd27788bc05a9dc","fixed completed one-call result");
 const prior=P.parse(args.priorResultRaw,"complete prior original semantic result").value;
 need(prior.status==="FAIL_COMPLETE_RECEIVED112_CASE_SEMANTIC_REVIEW"&&prior.complete_errors.length===1&&prior.complete_errors[0].stage==="IMAGE_CONTEXT_COMPLETE"&&prior.complete_errors[0].message==="wide840 saved-public semantic: full original executable physical fields","only the preserved actual image-context failure");
 need(prior.complete_case_outcomes.length===112&&prior.complete_case_outcomes.every(x=>x.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY")&&prior.complete_recomputed_population.difference_count===0&&prior.complete_recomputed_population.failed_cases===0&&prior.complete_original_report_reads.length===840&&prior.all_selected_original_raw_bytes_individually_verified===true,"all previous case/transport outcomes preserved, not recalculated");
 same(fixed.source,prior.original_source,"same complete original source");same(fixed.Owner_source,prior.Owner_source,"same complete original Owner");same(fixed.original_run,prior.original_run,"same exact original producing run");same(fixed.transport_result,prior.original_receiver_result,"same complete original transport");
 need(opened.completeFileCount===840&&opened.completeOriginalBytes===112578843,"unchanged stored840 reader population");
 const paths=["applications/wide48-8/report.json","applications/wide48-8/outer-context.json","applications/wide48-8/image-admission/report.json"];
 const selected=paths.map(path=>{const x=fixed.files.find(r=>r.path===path);need(x,"fixed complete context path");return{ordinal:x.ordinal,path:x.path,identity:{bytes:x.bytes,sha256:x.sha256}};});
 need(selected[0].identity.bytes===272057&&selected[1].identity.bytes===516&&selected[2].identity.bytes===16731102,"exact fixed three complete context extents");
 for(const x of selected){const old=prior.complete_original_report_reads.find(r=>r.ordinal===x.ordinal);need(old&&old.path===x.path&&old.whole_SHA256_and_EOF_verified===true,"already received whole original context");same(old.identity,x.identity,"same complete original context identity");}
 const startRaw=pinRaw(await read(args.STARTPin.blob_sha,"DURABLE_CONTEXT_ONLY_START"),args.STARTPin,"real remote complete START"),start=P.parse(startRaw,"complete independent context START").value;
 need(start.schema==="heptatorch.main3870.original840.corrected-image-context-START.v2"&&start.authorization===authorization&&start.namespace==="reports/main3870_original840_semantic_v1/image-context-v2"&&start.original_file_reads_before_START===0&&start.whole840_decoder_calls_authorized===0&&start.one_context_only_call_authorized===true,"exact independent durable START scope");
 same(start.corrected_image_reader,args.imagePin,"START exact corrected source");same(start.prior_semantic_FAIL,args.priorResultPin,"START complete original FAIL");same(start.complete_context_files,selected,"START exact complete context population");same(start.original_run,fixed.original_run,"START exact original run");
 state.stage="START_REMOTE_FULL_READ_BACK";state.START=args.STARTPin;sync();
 const K=createContextCore(U,P,T,fixed),I=new Function(args.imageSource+"\nreturn createWide840ImageReview;")()(U,P,T,K,fixed),seen=new Set(),tokenErrors=[];
 function begin(row){need(!seen.has(row.ordinal),"single attempted read of each context");seen.add(row.ordinal);state.original_file_calls++;sync();}
 function record(row,receipt){need(seen.has(row.ordinal),"context read attempt recorded before IO");same(receipt.identity,row.identity,"whole context read identity");need(receipt.ordinal===row.ordinal&&receipt.path===row.path&&receipt.whole_SHA256_and_EOF_verified===true&&receipt.complete_original_bytes_restored===true&&receipt.original_case_semantics_recomputed===false,"unchanged original stored reader receipt");state.original_files_completed++;state.original_file_bytes+=row.identity.bytes;state.read_receipts.push(receipt);sync();}
 async function json(row){begin(row);const b=await opened.readFile(row.ordinal,sha=>read(sha,"UNCHANGED_ORIGINAL_CONTEXT_PART"));same(U.identity(b.bytes),row.identity,"complete unchanged context bytes");record(row,b.receipt);return P.parse(UTF8.decode(b.bytes),row.path).value;}
 state.stage="READ_FIXED_MASTER_AND_OUTER";sync();
 const master=await json(selected[0]),outer=await json(selected[1]);
 need(Array.isArray(master.phases),"entire original phase sequence");const phases=master.phases.filter(x=>x.label==="image-admission");need(phases.length===1,"exact original image command");const argv=phases[0].argv;
 function option(name){const positions=[];argv.forEach((x,i)=>{if(x===name)positions.push(i);});need(positions.length===1&&positions[0]+1<argv.length,"exact original option "+name);return argv[positions[0]+1];}
 K.setRoots({producer_root:option("--producer-root"),gate_root:option("--gate-root"),baseline_root:option("--base"),upstream_root:option("--upstream")});
 need(outer.schema==="heptatorch.wide3870.application-outer-context.v1","whole original outer context schema");K.checkContext(outer.context);
 state.stage="READ_ONLY_COMPLETE_IMAGE_CONTEXT";sync();
 const f=selected[2],projector=createProjector(U,UTF8,{maximum_document_bytes:f.identity.bytes,label:f.path,select:I.select},token=>{try{I.accept(token);}catch(e){tokenErrors.push({path:token.path,complete_token_identity:token.identity,...fail(e)});}});
 begin(f);const receipt=await opened.readFile(f.ordinal,sha=>read(sha,"UNCHANGED_ORIGINAL_CONTEXT_PART"),(bytes,range)=>projector.feed(bytes,range));
 const projection=projector.finish();record(f,receipt);
 let image=null,finishError=null;try{image=I.finish();if(image){same(image.context,outer.context,"same whole actual outer and original registry contexts");same(image.images,master.images,"same complete actual original master image rows");need(image.complete_legacy_native_stat_bindings.length===128,"all two executable plus126 object legacy rows");}}catch(e){finishError=fail(e);}
 const passed=image!==null&&finishError===null&&tokenErrors.length===0;
 need(state.original_file_calls===3&&state.original_files_completed===3&&state.original_file_bytes===17003675,"only the three complete original context files");
 returned={schema:"heptatorch.main3870.original840.corrected-image-context-actual.v2",status:passed?"PASS_COMPLETE_CORRECTED_IMAGE_CONTEXT_ONLY":"FAIL_COMPLETE_CORRECTED_IMAGE_CONTEXT_ONLY",corrected_image_source:args.imagePin,previous_complete_semantic_FAIL:args.priorResultPin,previous_semantic_status_preserved:prior.status,prior112_numeric_outcomes_reexecuted:false,prior112_case_statuses_unchanged:prior.complete_case_outcomes,prior_numeric_population_unchanged:prior.complete_recomputed_population,complete_original_context_file_receipts:state.read_receipts,complete_original_projection:projection,complete_corrected_image_review:image,complete_token_errors:tokenErrors,complete_finish_error:finishError,complete_read_IO:state.IO,complete_durable_START:args.STARTPin,original_file_reads:3,original_files_completed:3,original_file_bytes:17003675,original_case_body_reads:0,whole840_decoder_reexecuted:false,original_native_or_Torch_reexecuted:false,original_ZIP_TAR_redecoded:false,all_original_840_numeric_reports_retained:true,original_archived_native_or_application_results_modified:false,missing_legacy_st_nlink_inferred:false,private_Owner_memory_bytes_received:false,actual_ELF_bytes_received:false,overall_original_FAIL_rewritten:false};
}catch(e){returned={schema:"heptatorch.main3870.original840.corrected-image-context-actual.v2",status:"FAIL_COMPLETE_CORRECTED_IMAGE_CONTEXT_ONLY",complete_error:fail(e),original_file_reads:state.original_file_calls,original_files_completed:state.original_files_completed,original_file_bytes:state.original_file_bytes,complete_original_context_file_receipts:state.read_receipts,complete_read_IO:state.IO,complete_durable_START:state.START??null,whole840_decoder_reexecuted:false,original_native_or_Torch_reexecuted:false,original_ZIP_TAR_redecoded:false,overall_original_FAIL_rewritten:false};}
state.stage="COMPLETE_CONTEXT_RETURN_CAPTURED_BEFORE_OUTPUT_IO";state.complete_return=returned;sync();
const raw=P.canonical(returned)+"\n",identity=whole(raw);
args.saveState(prefix+"COMPLETE_RETURN_RAW",raw);args.saveState(prefix+"COMPLETE_RETURN_PIN",identity);
need(identity.bytes<=2097152,"whole corrected context report limit");
const callback=args.capture({kind:"complete-corrected-image-context-report",raw,identity:{bytes:identity.bytes,sha256:identity.sha256},expected_git_blob_sha:identity.blob_sha});
need(callback===undefined,"complete synchronous result capture only; no output IO in the callback");
return {status:returned.status,whole_result:identity,original_file_reads:state.original_file_calls,original_files_completed:state.original_files_completed,original_file_bytes:state.original_file_bytes,stored_result_state_key:prefix+"COMPLETE_RETURN_RAW",complete_result_captured_before_output_IO:true,whole840_decoder_reexecuted:false,one_new_context_call_only:true};
}
