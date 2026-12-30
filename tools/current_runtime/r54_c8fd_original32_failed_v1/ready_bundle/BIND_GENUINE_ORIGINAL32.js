function bindGenuineOriginal32(actual,assets,B,E) {
 const need=(x,m)=>{if(!x)throw Error(m);},eq=(a,b)=>E(a)===E(b),pinRow=r=>({bytes:r.bytes,sha256:r.sha256}),clone=x=>JSON.parse(JSON.stringify(x));
 const H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1";
 const collection=H+"/r54-c8fd-source-cold-binding-actual-v1",readyRoot=H+"/original32-r54-c8fd-source-v5-ready-v1";
 const whole=(a,p)=>{need(a.row.path===p&&eq(B.pin(a.raw),pinRow(a.row)),"complete actual artifact "+p);return JSON.parse(a.raw);};
 const request=whole(actual.request,collection+"/BINDING_REQUEST_READY.json"),contract=whole(actual.contract,collection+"/SOURCE_CONTRACT.json");
 need(eq(Object.keys(actual).sort(),["contract","request"]),"exact two genuine input artifacts");
 need(eq(Object.keys(request).sort(),["ready","schema","source_contract"])&&request.schema==="r47.page-cursor.complete-source-original65-binding.v1"&&request.ready===true&&eq(request.source_contract,actual.contract.row),"whole genuine ready request");
 need(contract.ready===true&&contract.schema==="r47.page-cursor.complete-current-source-original65-contract.v1","genuine source contract schema");
 need(contract.ready===true,"only the actual collector-produced contract is accepted; full original32 verification remains pending");
 const templates=JSON.parse(assets.bindingTemplates);
 for(const key of ["current_endpoint","source_counts","limits","native","machine_binding","machine_request","operator_records","original_operator_records"])need(eq(contract[key],templates.source_contract_template[key]),"fixed full contract field "+key);
 need(contract.source_controls===H+"/r54-c8fd-source-controls-v5"&&contract.source_expected.unit==="heptatorch-r47-c188-r54-c8fd-source-v5-followupv2.service","current SOURCE endpoint");
 const ex=JSON.parse(assets.executorUnbound),caller=JSON.parse(assets.callerUnbound),prepared=JSON.parse(assets.preparedLaunch),historical=JSON.parse(assets.historicalBundle);
 need(ex.ready===false&&ex.actual_request===null&&ex.historical_source_receipt===null&&caller.ready===false&&caller.executor_request===null,"exact unbound transition start");
 need(eq(ex.binding,{path:H+"/r54-c8fd-source-cold-binding-controls-v1/SOURCE_COLD_BINDING.py",bytes:56755,sha256:"b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5"}),"exact final binder");
 need(ex.plan.bytes===9232&&ex.plan.sha256==="996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"&&eq(pinRow(ex.plan),B.pin(assets.plan)),"entire original32 plan");
 need(eq(caller.driver,{path:H+"/original32-r54-c8fd-source-v5-controls-v1/RUN_ORIGINAL32.py",bytes:9670,sha256:"f7cade56391b14af30fd71e5a3bba616e83cc06517f98f44850875bfb12908ea"}),"frozen complete caller");
 const budget={cpu_seconds:900,alarm_seconds:1200,timeout_seconds:1210,memory_max_bytes:2147483648};
 need(eq(caller.resource,budget)&&caller.output===H+"/original32-r54-c8fd-source-v5-actual-v1","original resource and fresh fixed output");
 need(historical.claim_for_current_genuine_positive===false&&historical.outer_v4_failure_preserved==="complete page inverse tuple/list representation comparison","historical failure remains negative-only");
 for(const x of historical.files)need(eq(B.pin(x.whole_utf8),pinRow(x.row)),"complete historical source artifact");
 const oldExecutor=JSON.parse(assets.oldExecutor),oldCaller=JSON.parse(assets.oldCaller),oldLaunch=JSON.parse(assets.oldLaunch);
 need(eq(historical.source_receipt,oldExecutor.historical_source_receipt),"unchanged historical receipt binding");
 const bound=clone(ex);bound.ready=true;bound.actual_request=clone(actual.request.row);bound.historical_source_receipt=clone(historical.source_receipt);
 const executorRaw=E(bound),executorRow={path:readyRoot+"/EXECUTOR_REQUEST.json",...B.pin(executorRaw)};
 const boundCaller=clone(caller);boundCaller.ready=true;boundCaller.executor_request=executorRow;
 const callerRaw=E(boundCaller),callerRow={path:readyRoot+"/CALLER_REQUEST.json",...B.pin(callerRaw)};
 need(eq(prepared.request_template,caller)&&prepared.process_start.stdin===assets.callerUnbound,"whole prepared caller and launch template");
 const launch=clone(prepared.process_start);launch.stdin=callerRaw;const launchRaw=E(launch);
 need(eq(launch.args,["-I","-S","-B",caller.driver.path])&&launch.memory_max_bytes===budget.memory_max_bytes&&launch.timeout_seconds===budget.timeout_seconds&&launch.nice===19&&!Object.hasOwn(launch,"cpu_quota_percent"),"exact actual launch and unchanged budget");
 function inverse(beforeRaw,afterRaw,paths,schema){
  const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),f=clone(before),r=clone(after),changes=[];
  for(const path of paths){let a=before,b=after,x=f,y=r;for(const k of path.slice(0,-1)){a=a[k];b=b[k];x=x[k];y=y[k];}const k=path.at(-1);need(Object.hasOwn(a,k)&&Object.hasOwn(b,k),"fixed existing metadata leaf");changes.push({path,before:clone(a[k]),after:clone(b[k])});x[k]=clone(b[k]);y[k]=clone(a[k]);}
  need(eq(f,after)&&eq(r,before),"only exact declared whole metadata changes");
  return {schema,before:{...B.pin(beforeRaw),whole_utf8:beforeRaw},after:{...B.pin(afterRaw),whole_utf8:afterRaw},allowed_changes:paths.map(x=>x.join("/")),changes,all_other_fields_unchanged:true,whole_forward_equal:true,whole_reverse_equal:true};
 }
 const executorInverse=inverse(assets.executorUnbound,executorRaw,[["ready"],["actual_request"],["historical_source_receipt"]],"r54.c8fd.original32.genuine-executor-binding.v1");
 const callerInverse=inverse(assets.callerUnbound,callerRaw,[["ready"],["executor_request"]],"r54.c8fd.original32.genuine-caller-binding.v1");
 const launchInverse=inverse(E(prepared.process_start),launchRaw,[["stdin"]],"r54.c8fd.original32.genuine-launch-binding.v1");
 const originalRelations=[
 inverse(assets.oldExecutor,executorRaw,[["actual_request"],["binding"]],"r54.c8fd.original32.old-ready-to-current-executor.v1"),
 inverse(assets.oldCaller,callerRaw,[["driver"],["executor_request"],["output"]],"r54.c8fd.original32.old-ready-to-current-caller.v1"),
 inverse(assets.oldLaunch,launchRaw,[["args"],["idempotency_key"],["stdin"]],"r54.c8fd.original32.old-ready-to-current-launch.v1")
 ];
 const relation={schema:"r54.c8fd.original32.genuine-prepared-relation.v1",prepared_delivery_git:"4bcdc6ff07a3222484250632ead2f77dd65b2df5",actual_collection_artifacts:Object.fromEntries(Object.entries(actual).map(([k,v])=>[k,v.row])),original_ready_relations:originalRelations,complete_plan_pin:B.pin(assets.plan),complete_historical_bundle:B.pin(assets.historicalBundle),all_metadata_changes_wholly_inverted:true,original32_executed:false,qualification_transfer:false};
 const review={schema:"r54.c8fd.original32.genuine-ready-review.v1",status:"GENUINE_CONTRACT_BOUND_ORIGINAL32_EXECUTION_PENDING",genuine_request:actual.request.row,genuine_source_contract:actual.contract.row,metadata_binding_scope:"exact actual READY and complete SOURCE contract only; original32 independently verifies all authority and source records",source_stage:contract.source_controls,source_unit:contract.source_expected.unit,source_counts:contract.source_counts,original32_plan:ex.plan,binding:ex.binding,executor_request:executorRow,caller_request:callerRow,resource:budget,source_record_resource:{timeout_seconds:180,memory_max_bytes:2147483648},all32_ids_and_STAGES_preserved:true,nine_field_reader_whole_pin:{bytes:1377,sha256:"6bf1f205a5980d9e76492fbc30d077602a41ea9720c2becade836a93be05fd6d"},entire_historical_receipt_and_8_files_preserved:true,current_positive_not_borrowed_from_historical_source:true,complete_readonly_binding_executed:false,original32_executed:false,H_process_started:false,compiler_or_native_started:false,full3043_qualification:null,full_PyTorch_qualification:null};
 const texts={"EXECUTOR_REQUEST.json":executorRaw,"EXECUTOR_REQUEST_WHOLE_INVERSE.json":E(executorInverse),"CALLER_REQUEST.json":callerRaw,"CALLER_REQUEST_WHOLE_INVERSE.json":E(callerInverse),"LAUNCH.json":launchRaw,"LAUNCH_WHOLE_INVERSE.json":E(launchInverse),"PREPARED_RELATION.json":E(relation),"REVIEW.json":E(review),"HISTORICAL_SOURCE_BUNDLE.json":assets.historicalBundle};
 return {schema:"r54.c8fd.original32.genuine-ready-complete-files.v1",root:readyRoot,files:Object.entries(texts).map(([name,whole_utf8])=>({name,path:readyRoot+"/"+name,...B.pin(whole_utf8),git_blob:B.gitsha(whole_utf8),whole_utf8})),file_count:9,total_bytes:Object.values(texts).reduce((s,v)=>s+B.utf8(v).length,0),original32_process_start:launch,original32_executed:false,actual_collection_artifacts:relation.actual_collection_artifacts,review};
}
