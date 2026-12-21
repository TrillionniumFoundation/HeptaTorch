async function replaySingleMutbuf(fixed,U,G,readSource){
const bodies={},seen=[];for(const row of fixed.inputs){const raw=await readSource(row);if(typeof raw!=="string")throw Error("whole source string "+row.role);const id=U.identity(raw);if(id.bytes!==row.bytes||id.sha256!==row.sha256||G(raw,U)!==row.blob_sha)throw Error("whole source identity "+row.role);bodies[row.role]=raw;seen.push(row.role);}
const F=new Function(bodies.generator+";return generateSingleMutbuf;")(),R=F({unit:fixed.parent_unit,complete_unit:bodies.unit},U,G),C=JSON.parse(bodies.component);
if(C.replacements.length!==R.replacements.length)throw Error("complete replacement population");
for(let i=0;i<R.replacements.length;i++){const r=R.replacements[i],c=C.replacements[i];for(const key of Object.keys(r))if(JSON.stringify(c[key])!==JSON.stringify(r[key]))throw Error("component/generator complete field "+r.name+":"+key);}
if(R.replacements[0].complete_after!==bodies.run_after||R.replacements[1].complete_after!==bodies.backward_after)throw Error("physical complete afterimages");
const SR=new Function(bodies.structure_review+";return reviewStructure;")()({component:R,complete_unit:bodies.unit,census:bodies.census},U,G);
const LR=new Function(bodies.loan_review+";return reviewLoanCall;")()({compiler_source:bodies.compiler_source,capacity_source:bodies.capacity,owned_source:bodies.owned,stack_source:bodies.stack,ssa_source:bodies.ssa},U,G);
const result={schema:"heptatorch.mse3997.single-mutbuf-complete-finite-review.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",SOURCE_structure:SR,original_loan_call_model:LR,source_checks:SR.check_count+LR.check_count,source_only:true,native_pending:true,old95da_failure_preserved:true};
return {complete_result:result,complete_result_raw:JSON.stringify(result,null,2)+"\n",complete_source_roles:seen,actual_native:false};
}