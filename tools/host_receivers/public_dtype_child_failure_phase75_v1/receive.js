async function receiveDtypePhase75Actual(packet,readBlob,persistPart){
 if(!packet||packet.schema!=="heptatorch.public.dtype-child-phase75-host.receive-inputs.v1"||!packet.actual||typeof readBlob!=="function"||typeof persistPart!=="function")throw Error("PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS");
 const a=packet.actual;for(const key of ["run","jobs","artifacts","whole_log"])if(!a[key]||!/^[a-f0-9]{40}$/.test(a[key].blob_sha))throw Error("PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS");
 const identityRaw=await readBlob(packet.sources.identity.blob_sha),U=new Function(identityRaw)();
 function same(raw,pin,label){const x=U.identity(raw);if(x.bytes!==pin.bytes||x.sha256!==pin.sha256)throw Error("complete dtype host source/input identity "+label);}
 same(identityRaw,packet.sources.identity,"identity");
 const raw={};for(const[key,pin]of Object.entries(packet.sources)){raw[key]=key==="identity"?identityRaw:await readBlob(pin.blob_sha);same(raw[key],pin,key);}
 const actual={};for(const[key,pin]of Object.entries(a)){actual[key]=await readBlob(pin.blob_sha);same(actual[key],pin,"actual "+key);}
 const parseJSON=new Function(raw.strictJSON)(),codec=new Function(raw.codec)(),UTF8=new Function("return ("+raw.strictUTF8+");")()(),streamSHA=new Function("return ("+raw.streamSHA+");")()(),old=new Function("return ("+raw.old_transport+");")();
 const transportHost=new Function("return ("+raw.transport+");")()(U,codec,parseJSON,UTF8,old,streamSHA),evidence=new Function("return ("+raw.evidence+");")()(U,parseJSON,UTF8,transportHost);
 const r=parseJSON(actual.run).value,j=parseJSON(actual.jobs).value,p=JSON.parse(raw.actual_profile);
 if(p.schema!=="heptatorch.public.dtype-child-phase75-host.actual-profile.v1"||!Number.isSafeInteger(p.run_id)||p.run_id<=0||!Number.isSafeInteger(p.workflow_id)||p.workflow_id<=0||!/^[a-f0-9]{40}$/.test(p.head)||p.workflow_path!==".github/workflows/hia-public-dtype-child-failure-phase75-receive.yml"||p.source_lock_sha256!=="94140ea6f6ba0c9db821d5021f26715ff212308e9274ba4bf04622fcec3f7e04"||p.contract_sha256!=="6d6d94265801213a8d66f0475066863292343bea82bc8dd68eade8be03d8398f"||p.attempt!==1||p.enabled!==true)throw Error("fixed source-owned activated phase75 receiver profile");
 if(r.id!==p.run_id||r.head_sha!==p.head||r.workflow_id!==p.workflow_id||r.run_attempt!==1||r.status!=="completed"||!["success","failure"].includes(r.conclusion)||r.path!==p.workflow_path||r.event!=="push")throw Error("fixed receiver not at supported actual terminal state");
 if(j.total_count!==1||j.jobs.length!==1||j.jobs[0].run_id!==p.run_id||j.jobs[0].head_sha!==p.head||j.jobs[0].run_attempt!==1||j.jobs[0].status!=="completed"||j.jobs[0].conclusion!==r.conclusion)throw Error("whole actual receiving job does not bind fixed run");
 const profile={...p,job_id:j.jobs[0].id},saved=[];
 async function commit(encoded,meta){const receipt=await persistPart(encoded,meta);saved.push({path:meta.path,index:meta.index,receipt});return receipt;}
 let transported;
 try{transported=await transportHost.decodeCompleteExport({contractRaw:raw.contract,logRaw:actual.whole_log,persistPart:commit});}
 catch(error){error.partial_saved_original_parts=saved;throw error;}
 if(r.conclusion==="failure")return{schema:"heptatorch.public.dtype-child-host.actual-byte-receipt.v1",status:"FAILED_RECEIVER_COMPLETE_EXPORTED_BYTES_RETAINED",original_run_failure_preserved:true,profile,actual_inputs:a,complete_transport:transported,semantic_review:null,public_dtype_qualified:false,receiver_failure_reclassified:false,native_reexecuted:false,Torch_reexecuted:false};
 const readStored=async sha=>readBlob(sha);
 const semantic=await evidence.review({contractRaw:raw.contract,sourceLockRaw:raw.source_lock,originalRunRaw:raw.original_run,originalJobsRaw:raw.original_jobs,originalArtifactsRaw:raw.original_artifacts,profile,officialRunRaw:actual.run,officialJobsRaw:actual.jobs,officialArtifactsRaw:actual.artifacts,transport:transported,readStoredPart:readStored});
 return{schema:"heptatorch.public.dtype-child-host.actual-byte-receipt.v1",status:"PASS_COMPLETE_PHASE75_ORIGINAL_FAILED_DTYPE_CHILD_EVIDENCE_ONLY",original77_scope_complete:false,two_complete_success_journals_received:false,profile,actual_inputs:a,complete_transport:transported,complete_semantic_review:semantic,original_run_failure_preserved:true,native_reexecuted:false,Torch_reexecuted:false,public_dtype_qualified:false};
}