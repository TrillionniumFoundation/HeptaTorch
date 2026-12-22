function generatePermuteImportOrderDeclaration(I,B,H){
"use strict";const F={"schema":"heptatorch.permute.fixed27.import-order-identity-input.v1","canonical_before_commit":"6db683cf0d09b29b0ae16fd56ebdf4c7956c7868","source_snapshot":{"commit":"a24b1caec67232f57cc04624359bfe0aac4e1707","tree":"618f60316b603ca3a982a7fcc5e3924381f91860"},"inputs":{"before":{"path":"tools/public_tensor_permute_native_v1/execution.json","blob_sha":"99c707260a94cca992e11ad5efbd57f342817027","bytes":10598,"sha256":"a4c62e061ba135c949fd73dd0972dc1ea00d186539e1fd295d7466b964bf1088"},"public":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6","bytes":123710,"sha256":"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83"},"source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"},"native":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","bytes":242068,"sha256":"5e0e2cbe56ef25b3b8df551092625f1a8e9505f2a1053759f9f6a7ebe5d92e51"},"scalar":{"path":"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json","blob_sha":"6056d77fda487de189b650d99fb776ba35b78f34","bytes":11083,"sha256":"37e45bfba4ec7db9abcd265584e70fc775fe6e8c79bc7175bc8fca734c5812cd"},"runtime":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"spec":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"01feed809f78099c72bc3e1a2440ce8825f97936","bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"},"unit41":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_41.hepta","blob_sha":"b7937f6141cd9161f09cacaf516f771d9f4e3883","bytes":376222,"sha256":"dec5752b8f572a76b9e6e7776dacb181dcf71b71175c1e885a97a26af722592e"},"unit54":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_54.hepta","blob_sha":"5abb5545dd947de128e4b83dba30dcbd95ed1a55","bytes":278266,"sha256":"326fbda429031d4f64eabb14b50243d32447150ac07d2d4508bed523f2c5b134"},"unit55":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_55.hepta","blob_sha":"60a6e8846a983beb7138bc4cc197baf4264c57f2","bytes":299020,"sha256":"420b5c6651edee4424df0e7818d2c75b8a45e2b0c8aef0acfce284ae4b52df43"},"component":{"blob_sha":"7ae3ccb310372dc6c1bd2b383052c59956ff43d9","bytes":81427,"path":"continuation/f64_permute_v1/r8-source-rebase-v1/rebased-function-component.json","sha256":"7d7d1a0a81ab81a6702605c930163cc8603189759e4462f4e504b51196613d07"}}};
const checks=[],need=(v,s)=>{if(!v)throw Error(s);checks.push(s);},copy=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n";
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
need(eq(I,F),"complete fixed actual before and R11 input protocol");
need(Object.keys(B).length===Object.keys(F.inputs).length,"all11 whole physical inputs");
for(const [k,p]of Object.entries(F.inputs))need(typeof B[k]==="string"&&same(H.identity(B[k]),p),"whole input "+k);
const D=JSON.parse(B.before),P=JSON.parse(B.public),S=JSON.parse(B.source),N=JSON.parse(B.native),E=JSON.parse(B.scalar),spec=JSON.parse(B.spec),component=JSON.parse(B.component),out=copy(D),edits=[];
need(encode(D)===B.before,"complete exact original fixed27 JSON writer");
need(eq(P.source_contract,I.inputs.source)&&eq(P.native_contract,I.inputs.native)&&eq(N.source_contract,I.inputs.source),"current P/S/N source identities");
need(eq(P.runtime_source,I.inputs.runtime)&&eq(P.production_files[I.inputs.spec.path],I.inputs.spec),"whole new public runtime and specification");
need(eq(P.candidate_source,D.candidate_source)&&eq(S.source,D.candidate_source)&&eq(N.candidate_source,D.candidate_source),"entire logical HIA SOURCE pair unchanged");
need(eq(E.public_installation_contract,I.inputs.public)&&eq(E.native_contract,I.inputs.native)&&E.source_publication_commit===I.source_snapshot.commit,"matching scalar parent and actual source snapshot");
need(eq(S.permute_component,I.inputs.component)&&eq(S.permute_profile,D.permute_profile),"authored six-body component and profile unchanged");
need(spec.source_only===true&&eq(spec.source,D.candidate_source),"source-only public Spec unchanged numerical scope");
function set(path,value){let p=out;for(const k of path.slice(0,-1))p=p[k];const key=path.at(-1);edits.push({path,before:copy(p[key]),after:copy(value)});p[key]=copy(value);}
set(["public_installation_contract"],I.inputs.public);
set(["parent_scalar_execution"],I.inputs.scalar);
set(["source_publication_commit"],I.source_snapshot.commit);
set(["native_contract"],I.inputs.native);
set(["basis_files","permute_source_contract"],I.inputs.source);
set(["basis_files","permute_unit54"],I.inputs.unit54);
set(["basis_files","native_template"],P.native_template);
set(["basis_files","public_runtime"],I.inputs.runtime);
set(["basis_files","public_spec"],I.inputs.spec);
need(out.basis_files.native_template.path!==I.inputs.native.path&&same(out.basis_files.native_template,I.inputs.native),"immutable installed template equal full native bytes");
for(const u of [41,54,55]){
 const pin=I.inputs["unit"+u],role="permute_unit"+u;
 need(eq(out.basis_files[role],pin),"whole current unit role "+u);
 need(S.complete_units.filter(x=>x.path===pin.path&&same(x,pin)).length===1,"one current complete64 unit "+u);
 need(B["unit"+u].length===pin.bytes,"byte-exact ASCII HIA unit "+u);
}
need(D.actual_permute_bodies.length===component.complete_replacements.length&&D.actual_permute_bodies.length===6,"six original complete bodies");
for(const [i,span]of D.actual_permute_bodies.entries()){
 const repl=component.complete_replacements[i],unit=B[span.unit_role.replace("permute_","")],body=repl.complete_after;
 need(span.name===repl.name&&eq(span.whole_body,repl.after),"same entire authored function identity "+span.name);
 need(unit.slice(span.start,span.end)===body&&unit.split(body).length===2&&same(H.identity(body),span.whole_body),"same exact actual body and byte range "+span.name);
}
need(eq(out.counts,{reference_cases:27,native_per_cold:27,comparisons:54,processes:3,permute_calls_per_cold:30,as_strided_calls_per_cold:4,clone_calls_per_cold:1,backward_calls_per_cold:19,retain_calls_per_cold:24,mutations_per_cold:1,expected_refusals_per_cold:5}),"all original27 numerical populations and five refusals");
need(out.process_seconds===600&&out.actual_CPython===false&&out.actual_native===false&&out.actual_Torch===false,"original process budget and no actual execution claim");
const inverse=copy(out);for(const e of edits.slice().reverse()){let p=inverse;for(const k of e.path.slice(0,-1))p=p[k];need(eq(p[e.path.at(-1)],e.after),"exact inverse "+e.path.join("/"));p[e.path.at(-1)]=copy(e.before);}
need(encode(inverse)===B.before,"whole actual R10 declaration restored by only nine identities");
const content=encode(out);
return {schema:"heptatorch.permute.fixed27.import-order-identity-result.v1",status:"COMPLETE_IDENTITY_SUCCESSOR_ACTUAL_EXECUTION_PENDING",inputs:I,output:{path:I.inputs.before.path,...H.identity(content),content},complete_json_edits:edits,complete_inverse:encode(inverse),check_count:checks.length,checks,actual_CPython:false,actual_Torch:false,actual_native:false,numeric_qualification:false,refs_written:false};
}
