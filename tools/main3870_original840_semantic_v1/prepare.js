async function prepareWide840StoredSemanticAdmission(inputRaw,inputPin,readBlobRaw,mode){
"use strict";
if(mode===undefined)mode="source-only";
function need(v,m){if(!v)throw Error("wide840 semantic preparation: "+m);}
need(typeof inputRaw==="string"&&typeof readBlobRaw==="function"&&["source-only","prepare-stored-read"].includes(mode),"explicit bounded preparation mode");
const input=JSON.parse(inputRaw),U=new Function(input.complete_utilities.identity.raw)();
const UTF8=new Function(input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()();
const Git=new Function("return ("+input.complete_utilities.git_identity.raw+");")()(UTF8);
function id(p){return {bytes:p.bytes,sha256:p.sha256};}
function checked(raw,p,label){need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"whole immutable raw identity "+label);return raw;}
checked(inputRaw,inputPin,"complete semantic input");
need(input.schema==="heptatorch.main3870.original840.fixed-semantic-input.v1"&&input.repository==="TrillionniumFoundation/HeptaTorch"&&input.source_commit==="c6da90ef5a264c324a63b80be136e3e5e0e9a58c"&&input.transport_publication==="31b66f5056b336fdff3b226159f858338b274ea2","fixed original application and received840 lineage");
for(const[n,x]of Object.entries(input.complete_utilities))checked(x.raw,x.pin,n);
need(input.complete_utilities.identity.pin.sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"&&input.complete_utilities.utf8.pin.sha256==="8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"&&input.complete_utilities.git_identity.pin.sha256==="2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914","unchanged whole original utility identities");
const reads=[];async function read(pin,label){const raw=checked(await readBlobRaw(pin.blob_sha),pin,label);reads.push({label,...pin});return raw;}
const programRaw={};for(const[name,pin]of Object.entries(input.complete_programs))programRaw[name]=await read(pin,"semantic source/"+name);
const factory=(name,fn)=>new Function(programRaw[name]+"\nreturn "+fn+";")();
const P=factory("json-types.js","createWide840JsonTypes")(U);
const T=factory("public-trace.js","createWide840PublicTrace")(U,P);
let sourceRaw=await read(input.complete_source_input,"complete fixed Python source input"),source=JSON.parse(sourceRaw);
const sourceReview=factory("source-review.js","reviewWide840SemanticSourceInput")(source,U,P,T);sourceReview.checks=T.checks();
const reviewRaw=P.canonical(sourceReview)+"\n",expectedReview=await read(input.complete_source_review,"fixed original source-review result");
need(reviewRaw===expectedReview,"complete source-review output byte-equal with all4694 source checks");
const C=P.parse(source.complete_application_contract,"complete application contract").value,G=P.parse(source.complete_native_contract,"complete native contract").value;
const sourcePins={application_contract:U.identity(source.complete_application_contract),native_contract:U.identity(source.complete_native_contract)};
const plans=Object.fromEntries(["public48","wide8"].map(n=>[n,P.parse(source.complete_application_sources[n+"/cases.json"].raw,"complete original "+n+" fixtures").value]));
need(P.valueEqual(C.source,input.source)&&P.valueEqual(C.Owner_source,input.Owner_source),"full original source and Owner");
const compiled={};
for(const[name,fn]of Object.entries(input.factory_names)){need(Object.prototype.hasOwnProperty.call(programRaw,name),"all declared factory sources");compiled[name]=factory(name,fn);need(typeof compiled[name]==="function","full source compiles into one declared function");}
const preparation={schema:"heptatorch.main3870.original840.semantic-source-preparation.v1",status:"PASS_COMPLETE_SEMANTIC_SOURCE_PREPARATION_ONLY",input:inputPin,complete_programs:input.complete_programs,complete_source_input:input.complete_source_input,complete_source_review:input.complete_source_review,complete_source_review_result:sourceReview,complete_source_reads:reads.slice(),original_source:C.source,Owner_source:C.Owner_source,actual_original_file_reads:0,source_mode:mode,native_executed:false,Torch_executed:false,original_ZIP_or_TAR_read:false};
if(mode==="source-only")return preparation;
async function reassemble(desc,label){
 const indexRaw=await read(desc.index,label+" exact part index"),index=P.parse(indexRaw,label+" index").value;
 need(index.schema==="heptatorch.fixed840.complete-UTF8-parts.v1"&&index.maximum_part_bytes===675000&&index.complete_UTF8_roundtrip===true,"unchanged exact original storage scheme");
 need(P.valueEqual(index.whole,desc.whole)&&P.valueEqual(index.parts,desc.parts),"entire original part roster and whole identity");
 let offset=0;const chunks=[];
 for(let n=0;n<index.parts.length;n++){
  const p=index.parts[n];need(p.index===n&&p.start===offset&&p.bytes>0&&p.bytes<=675000&&p.end_exclusive===offset+p.bytes,"all exact consecutive original UTF8 part ranges");
  const raw=await read(p,label+" part"+n);need(UTF8.decode(U.utf8(raw))===raw,"complete original UTF8 roundtrip");chunks.push(raw);offset=p.end_exclusive;
 }
 const whole=chunks.join("");need(offset===desc.whole.bytes&&P.valueEqual(U.identity(whole),desc.whole),"whole original text after lossless part join");return whole;
}
const originalInputRaw=await read(input.original_execution_inputs,"unchanged original stored reader source input"),originalInput=JSON.parse(originalInputRaw);
const cs=originalInput.complete_sources;
for(const[name,v]of Object.entries(cs))checked(v.raw,v.pin,"unchanged original "+name);
checked(originalInput.complete_source_bundle.raw,originalInput.complete_source_bundle.pin,"unchanged complete original840 source bundle");
need(P.valueEqual(id(cs.stored_reader.pin),id(input.unchanged_stored_reader))&&cs.stored_reader.pin.blob_sha===input.unchanged_stored_reader.blob_sha,"whole original stored reader is unmodified");
const S=new Function(cs.support.raw+"\nreturn createMain3870Original840Support;")()(U,JSON.parse(originalInput.complete_source_bundle.raw));
const R=new Function(cs.stored_reader.raw+"\nreturn createMain3870Original840StoredReader;")()(S);
let resultRaw=await reassemble(input.complete_original_result,"complete original840 receipt");
const payloadIndexRaw=await read(input.complete_original_payload_index,"complete unchanged original encoded stream index");
const opened=R.open(resultRaw,input.complete_original_result.whole,payloadIndexRaw,id(input.complete_original_payload_index));
need(opened.completeFileCount===840&&opened.completeOriginalBytes===112578843,"unchanged complete840 reader population");
const originalResult=opened.originalResult;
const files=originalResult.complete_files.map(r=>({ordinal:r.ordinal,path:r.path,bytes:r.identity.bytes,sha256:r.identity.sha256}));
need(files.length===840&&files.every((r,i)=>r.ordinal===i&&r.path===S.selectedPaths[i])&&files.reduce((n,r)=>n+r.bytes,0)===112578843,"all840 exact original paths and whole identities bound by the full fixed result SHA");
need(originalResult.receiving_run_conclusion==="failure"&&originalResult.original_window2_finalization_failure_preserved===true&&originalResult.qualification==="HOLD_COMPLETE_ORIGINAL_APPLICATION_SEMANTIC_REVIEW","retain original receiving failure and old semantic HOLD");
let archiveRaw=await reassemble(input.complete_original_archive_metadata,"complete4385 original archive physical roster"),archive=P.parse(archiveRaw,"complete4385 original archive metadata").value;
need(Array.isArray(archive.complete_files)&&archive.complete_files.length===4385&&new Set(archive.complete_files.map(r=>r.path)).size===4385,"whole original archive physical population");
const archiveMap=new Map(archive.complete_files.map(r=>[r.path,r]));
for(const f of files){const a=archiveMap.get(f.path);need(a&&P.valueEqual(a.identity,{bytes:f.bytes,sha256:f.sha256}),"every selected whole file bound to original complete physical roster");}
const groups={};for(const f of files.slice(56)){const m=/^applications\/wide48-8\/(a|b)\/(public48|wide8)\/observed\/native\/(\d{2})\/[^/]+$/.exec(f.path);need(m,"all original case paths in fixed namespace");const k=m[1]+"/"+m[2]+"/"+m[3];groups[k]=(groups[k]||0)+f.bytes;}
need(Object.keys(groups).length===112&&Math.max(...Object.values(groups))===651912,"complete original seven-file case extent bound");
const originalRun={run_id:S.fixed.original.run_id,job_id:S.fixed.original.job_id,head:S.fixed.original.head,attempt:S.fixed.original.run_attempt,artifact_id:S.fixed.original.artifact_id};
need(P.valueEqual(originalRun,input.original_run),"complete exact original producing run");
const fixed={repository:input.repository,original_run:originalRun,app_contract:C,native_contract:G,app_contract_identity:sourcePins.application_contract,native_contract_identity:sourcePins.native_contract,source:C.source,Owner_source:C.Owner_source,native_image:input.native_image,profiles:C.profiles,plans,files,original_archive:archive,source_derivation:sourceReview,source_derivation_identity:id(input.complete_source_review),transport_publication:input.transport_publication,transport_result:input.complete_original_result.whole};
preparation.status="PASS_PREPARED_UNCHANGED_STORED840_READER_NO_ORIGINAL_FILES_READ";
preparation.complete_source_reads=reads.slice();preparation.original_stored_reader=input.unchanged_stored_reader;preparation.original_result=input.complete_original_result.whole;preparation.original_payload_index=input.complete_original_payload_index;preparation.original_archive_metadata=input.complete_original_archive_metadata.whole;preparation.complete_fixed840_files_identity=U.identity(P.canonical(files));preparation.complete_original_files=840;preparation.complete_original_bytes=112578843;preparation.complete_source_and_original_metadata_only=true;
resultRaw=null;archiveRaw=null;sourceRaw=null;source=null;
return {U,UTF8,P,T,S,Git,fixed,opened,preparation,
 createProjector:compiled["document-projector.js"],
 createContextCore:compiled["context-core.js"],
 createImageReview:compiled["image-review.js"],
 createApplicationReview:compiled["application-review.js"],
 createCaseReview:compiled["case-review.js"],
 reviewStored:compiled["review-stored.js"]};
}
