function deriveTypedActivationContract(I,U,G){
 const old=JSON.parse(I.before.raw),out=JSON.parse(I.before.raw),checks=[],id=r=>({blob_sha:G(r,U),...U.identity(r)});
 const need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 need(["blob_sha","bytes","sha256"].every(k=>id(I.before.raw)[k]===I.before.pin[k]),"whole original activation contract");
 out.schema="heptatorch.optimizer3924.typed-state.same-run-activation-contract.v1";
 out.workflow=".github/workflows/hia-public-optimizer3924-typed-native.yml";out.source_kind="optimizer3924typedjoint";
 out.source=I.source;out.source_definition_publication=I.source_publication;
 out.local_inputs=I.local_inputs;out.dependencies=I.dependencies;
 out.immutable_limits={...old.immutable_limits,actual_source_external_calls:32639,Owner_probe_external_calls:32646,complete_reference_cases:30,complete_native_comparisons:60};
 need(out.original_source_steps===3&&out.original_source_minutes===15&&out.original_native_steps===42&&out.original_native_minutes===360,"original3/15 and42/360 job limits");
 need(out.native_image===null&&out.native_qualification_granted===false&&out.activation_changes.join(",")==="native_execution_enabled,actual_source_qualification,status","only three ephemeral fields; own new image required");
 for(const[k,v]of Object.entries(old.immutable_limits))if(!["actual_source_external_calls","Owner_probe_external_calls","complete_reference_cases","complete_native_comparisons"].includes(k))need(out.immutable_limits[k]===v,"unchanged limit "+k);
 const paths=new Map();for(const[role,p]of Object.entries({...out.local_inputs,...out.dependencies})){need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256),"whole exact dependency "+role);need(!paths.has(p.path)||paths.get(p.path)===p.blob_sha,"single identity at dependency path "+role);paths.set(p.path,p.blob_sha);}
 const after=JSON.stringify(out,null,2)+"\n";
 return{schema:"heptatorch.optimizer3924.typed-state.activation-contract-derivation.v1",before:{...I.before.pin,complete_utf8:I.before.raw},after:{...id(after),complete_utf8:after},complete_edit:{offset:0,before:I.before.raw,after},complete_checks:checks,checks:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false};
}