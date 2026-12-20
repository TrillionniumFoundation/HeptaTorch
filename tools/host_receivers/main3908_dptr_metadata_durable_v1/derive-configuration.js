function deriveDptrDurableConfiguration(input,S,U,git) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("dptr durable configuration: "+m);};
 const clean=p=>({...(p.path?{path:p.path}:{}),blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function whole(row){need(row&&typeof row.raw==="string","complete original source text");const id=U.identity(row.raw);need(id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&git(row.raw)===row.pin.blob_sha,"whole original source identity");return S.parse(row.raw,"complete fixed configuration input").value;}
 const profile=whole(input.profile),fixed=whole(input.fixed),bare=whole(input.host_input);
 need(input.host_source_publication==="4a909ad458cfe429b901421fb3334befc47bc3d9","published unchanged Dptr host");
 need(profile.complete_runtime_sources.length===14&&fixed.complete_inputs.length===18&&fixed.expected_files.length===22,"complete original source/file populations");
 S.same(profile.fixed_inputs,clean(input.fixed.pin),"fixed input link");
 S.same(bare.profile,clean(input.profile.pin),"host profile link");
 need(bare.execution_start===null&&bare.root_authorization===null,"source preparation has no actual controls");
 const sources=[{role:"host-profile",...clean(input.profile.pin)},
  ...profile.complete_runtime_sources.map(p=>({role:"runtime/"+p.alias,...clean(p)})),
  {role:"fixed-inputs",...clean(profile.fixed_inputs)},
  {role:"prior-source-header-observation",...clean(profile.frozen_header_observation)},
  ...fixed.complete_inputs.map(p=>({role:"original-source/"+p.alias,...clean(p)}))];
 need(sources.length===35&&new Set(sources.map(p=>p.blob_sha)).size===35,"all35 unique original source reads");
 const inventory=fixed.expected_header_streams[0];
 need(inventory.member==="tensor-baseline/complete-inventory.json"&&inventory.raw.bytes===16299,"fixed complete inventory stream");
 const plan=[{path:"complete-inventory.json",kind:"complete-original-inventory",bytes:inventory.raw.bytes,identity:inventory.raw}];
 let count=0,total=0,max=0;
 for(const file of fixed.expected_files){
  need(file.ordinal===count++&&file.parts.length>0,"complete original file order");
  let at=0;const parts=[];
  for(const [i,p] of file.parts.entries()){
   need(p.index===i&&p.start===at&&p.end===p.start+p.raw_identity.bytes&&p.raw_identity.bytes<=675000,"all exact contiguous raw original parts");
   const path="parts/"+String(file.ordinal).padStart(5,"0")+"/"+String(i).padStart(4,"0")+".bin";
   const part={index:p.index,start:p.start,end:p.end,member:p.member,role:p.role,raw_identity:p.raw_identity,encoded_characters:p.encoded_characters,chunk_count:p.chunk_count};
   plan.push({path,kind:"complete-original-raw-part",bytes:p.raw_identity.bytes,identity:p.raw_identity,file_ordinal:file.ordinal,file_path:file.path,part});
   parts.push({index:i,start:p.start,end:p.end,identity:p.raw_identity,storage_path:path});at=p.end;
  }
  need(at===file.bytes,"complete original wholefile EOF");
  plan.push({path:file.path,kind:"complete-original-file",bytes:file.bytes,identity:file.parts.length===1?file.parts[0].raw_identity:null,file_ordinal:file.ordinal,parts});
  total+=file.bytes;max=Math.max(max,file.bytes);
 }
 need(plan.length===48&&plan.filter(p=>p.kind==="complete-original-raw-part").length===25&&total===3156234&&max===2687657,"all exact original metadata bounds");
 const configuration={schema:"heptatorch.main3908.dptr-inline.durable-io-configuration.v1",host_source_publication:input.host_source_publication,
  host_ready:clean(input.host_ready),namespace:"main3908-dptr-metadata:actual50577550262-root-v1",
  profile:clean(input.profile.pin),fixed_inputs:clean(profile.fixed_inputs),host_loader:clean(input.host_loader),
  bare_input_identity:U.identity(S.canonical({schema:bare.schema,profile:bare.profile})+"\n"),host_input_schema:bare.schema,
  metadata_run:{run_id:fixed.metadata_run.run_id,job_id:fixed.metadata_run.job_id,head:fixed.metadata_run.head,attempt:fixed.metadata_run.attempt},
  metadata_workflow_id:fixed.metadata_run.workflow_id,frozen_log:fixed.whole_log,source_read_roster:sources,publication_plan:plan,
  maximum_raw_part_bytes:675000,maximum_encoded_blob_bytes:1048576,maximum_whole_file_bytes:max,
  maximum_total_captured_binary_bytes:2*(inventory.raw.bytes+2*total),original_raw_file_bytes:total,
  expected_empty_binary_paths:fixed.expected_files.filter(f=>f.bytes===0).map(f=>f.path),source_execution_scope:"SOURCE_ONLY_UNTIL_SEPARATE_ROOT_GO",
  actual_START:null,actual_Root_authorization:null,actual_runner_START:null,original_log_read_by_source_preparation:false,
  archive_decoded:false,native_executed:false,Torch_executed:false,refs_changed:false};
 const source_roster={schema:"heptatorch.main3908.dptr-inline.fixed35-source-read-roster.v1",sources,count:sources.length,total_bytes:sources.reduce((n,p)=>n+p.bytes,0),original_log_excluded:true,host_source_publication:input.host_source_publication};
 return {configuration,source_roster,configuration_raw:JSON.stringify(configuration,null,2)+"\n",source_roster_raw:JSON.stringify(source_roster,null,2)+"\n"};
}