async function receiveDtypeChildActual(packet,readBlob,persistPart){
 if(!packet||packet.schema!=="heptatorch.public.dtype-child-host.receive-inputs.v1"||!packet.actual||typeof readBlob!=="function"||typeof persistPart!=="function")throw Error("PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS");
 const a=packet.actual;for(const key of ["run","jobs","artifacts","whole_log"])if(!a[key]||!/^[a-f0-9]{40}$/.test(a[key].blob_sha))throw Error("PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS");
 const identityRaw=await readBlob(packet.sources.identity.blob_sha),U=new Function(identityRaw)();
 function same(raw,pin,label){const x=U.identity(raw);if(x.bytes!==pin.bytes||x.sha256!==pin.sha256)throw Error("complete dtype host source/input identity "+label);}
 same(identityRaw,packet.sources.identity,"identity");
 const raw={};for(const[key,pin]of Object.entries(packet.sources)){raw[key]=key==="identity"?identityRaw:await readBlob(pin.blob_sha);same(raw[key],pin,key);}
 const actual={};for(const[key,pin]of Object.entries(a)){actual[key]=await readBlob(pin.blob_sha);same(actual[key],pin,"actual "+key);}
 const parseJSON=new Function(raw.strictJSON)(),codec=new Function(raw.codec)(),UTF8=new Function("return ("+raw.strictUTF8+");")()(),streamSHA=new Function("return ("+raw.streamSHA+");")()(),old=new Function("return ("+raw.old_transport+");")();
 const transportHost=new Function("return ("+raw.transport+");")()(U,codec,parseJSON,UTF8,old,streamSHA),evidence=new Function("return ("+raw.evidence+");")()(U,parseJSON,UTF8,transportHost);
 const r=parseJSON(actual.run).value,j=parseJSON(actual.jobs).value,p=JSON.parse(raw.actual_profile);
 if(p.run_id!==50508787482||p.head!=="fa7fe761d3d97650f60f9d0c93e56336972533a4"||p.workflow_id!==460530598||p.attempt!==1||p.enabled!==true)throw Error("fixed source-owned receiver profile");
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
 return{schema:"heptatorch.public.dtype-child-host.actual-byte-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_FAILED_DTYPE_CHILD_EVIDENCE_ONLY",profile,actual_inputs:a,complete_transport:transported,complete_semantic_review:semantic,original_run_failure_preserved:true,native_reexecuted:false,Torch_reexecuted:false,public_dtype_qualified:false};
}