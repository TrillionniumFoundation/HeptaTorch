async function reviewAffineTailUnit(IO,H,inputPin,derivationPin) {
"use strict";
let checks=0;const reads=[],unique=new Map();
function need(v,s){checks++;if(!v)throw Error(s);}
function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function same(a,b,s){need(JSON.stringify(a)===JSON.stringify(b),s);}
async function read(p,role){
const raw=await IO.read(p);same(H.identity(raw),id(p),"whole "+role);
reads.push({role,pin:p});unique.set(p.blob_sha,{pin:p,raw});
return raw;
}
async function readMap(map,prefix){
const out={};const rows=Object.entries(map);
for(let i=0;i<rows.length;i+=8){
const batch=rows.slice(i,i+8),r=await Promise.allSettled(batch.map(async([k,p])=>[k,await IO.read(p)]));
for(let j=0;j<r.length;j++){need(r[j].status==="fulfilled",prefix+" read "+batch[j][0]);const[k,raw]=r[j].value,p=batch[j][1];same(H.identity(raw),id(p),"whole "+prefix+k);reads.push({role:prefix+k,pin:p});unique.set(p.blob_sha,{pin:p,raw});out[k]=raw;}
}
return out;
}
const Iraw=await read(inputPin,"input"),I=JSON.parse(Iraw);
need(I.schema==="finite-normalization-affine-tail-composition-input-v1" && I.status==="SOURCE_COMPONENT_ONLY","input contract");
const program=await read(I.composer,"composer"),x=await readMap(I.inputs,"input/"),c=await readMap(I.context,"context/");
const originals={};
for(const a of I.selected_original_affine_members){same(id(a.original),id(a.published),"full original alias");originals[a.relative_path]=await read(a.published,"original/"+a.relative_path);}
const expected=await readMap(I.expected_outputs,"output/");
const Draw=await read(derivationPin,"derivation"),D=JSON.parse(Draw);
same(D.composer,I.composer,"D composer");same(D.input,inputPin,"D input");
need(D.status==="FINITE_EXACT_TWO_ORDER_UNIT_COMPONENT_ONLY","D status");
const r=Function(program+";return createAffineTailComposition")()(H).compose(x);checks+=r.checks;
need(r.after_unit===expected.unit,"complete output unit");
need(r.after_batchnorm===expected.batchnorm_eval,"complete output BN");
need(x.affine_ln_after===expected.layernorm && x.helper===expected.helper,"complete original LN/helper");
same(r.before_counts,I.expected_counts.before,"before local counts");same(r.after_counts,I.expected_counts.after,"after local counts");
need(r.unchanged_function_names.length===I.expected_counts.unchanged_other_functions,"all other definitions");
need(r.unchanged_imports.length===I.expected_counts.unchanged_imports,"all imports");
same(D.complete_unit_literal_edits,r.edits,"full unit forward literals");need(D.complete_helper_append===r.helper_append,"whole helper append");
same(D.original_full_tail_records,r.original_tail_records,"full original tail records");same(D.composition,r.composition,"two orders and separate inverses");
same(D.local_structural_audit,r.audit,"local typed edges/calls");same(D.local_counts.before,r.before_counts,"D local before");same(D.local_counts.after,r.after_counts,"D local after");
same(D.retained.all_imports,r.unchanged_imports,"D imports");
need(D.retained.export_before===r.export_before && D.retained.export_after===r.export_after,"D exports");
same(D.retained.other_functions.map(z=>z.name),r.unchanged_function_names,"other function roster");
const functions=t=>Object.fromEntries([...t.matchAll(/^fn (\w+)\([^\n]* entry\(\w+\)\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
const before=functions(x.base_unit),after=functions(r.after_unit);
for(const z of D.retained.other_functions){same(H.identity(before[z.name]),z.identity,"other before identity");need(before[z.name]===after[z.name],"whole retained body "+z.name);}
need(after.batchnorm_eval===expected.batchnorm_eval && after.layernorm===expected.layernorm,"saved complete functions");
const lock=JSON.parse(originals["LOCK.json"]);
for(const a of I.selected_original_affine_members){
if(a.relative_path==="LOCK.json")continue;
const e=lock.files[a.relative_path];need(!!e,"selected LOCK member");
same({bytes:a.original.bytes,sha256:a.original.sha256},{bytes:e.bytes,sha256:e.sha256},"selected complete original identity");
}
need(originals["code/TRANSFORM.py"]!=="" && originals["replay_local_static.py"].includes('dict(bytes=43175,sha256="444539700c4db83c76c1a5395878394b1c8aa2e7a1552877c7d4c9777ac76501")'),"preserved original strict caller gate");
const bnLock=JSON.parse(c.bn_lock);
const contextBefore=bnLock.files["functions/current_static_5309/before/batchnorm_eval.hepta"],contextAfter=bnLock.files["functions/current_static_5309/after/batchnorm_eval.hepta"];
same(H.identity(x.affine_bn_after),{blob_sha:contextBefore.git_blob,bytes:contextBefore.bytes,sha256:contextBefore.sha256},"original static context before");
same(H.identity(r.after_batchnorm),{blob_sha:contextAfter.git_blob,bytes:contextAfter.bytes,sha256:contextAfter.sha256},"original static context after");
same(id(I.BN_original_static_context.original),id(I.expected_outputs.batchnorm_eval),"original static body exact");
const editMatches=[...c.bn_transform.matchAll(/^\("((?:\\.|[^"])*)","((?:\\.|[^"])*)"\),$/gm)].map(m=>[JSON.parse('"'+m[1]+'"'),JSON.parse('"'+m[2]+'"')]);
same(editMatches,D.complete_BN_literals.map(e=>[e.before,e.after]),"seven original Python literals");
const cm=c.current_caller_unit.match(/^fn softmin_protocol_previous_command\([^\n]*\n[\s\S]*?^end\n/m);
need(!!cm && cm[0]===x.current_caller,"current caller extracted from exact whole unit");
need(x.current_caller!==x.original_caller,"old full caller scope not current");
same(D.caller_boundary.complete_target_blocks,r.callers,"two complete target blocks");
need(D.caller_boundary.whole_scope_acceptance_transferred===false && D.caller_boundary.current_original_scope_replayed===false,"caller scope boundary");
const headers=Object.fromEntries([...x.base_unit.matchAll(/^fn (\w+)\([^\n]*(?:entry\(\w+\)|external\(\))$/gm)].map(m=>[m[1],m[0]]));
const sig=line=>{const m=/^fn \w+\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) /.exec(line);need(!!m,"ABI declaration");return[m[1]?m[1].split(",").map(z=>z.split(":")[1]):[],m[2]?m[2].split(","):[],m[3]?m[3].split(",").sort():[]];};
const ABI=JSON.parse(x.called_abi),callees=[...new Set(Object.values(r.audit).flatMap(z=>z.call_rows.map(q=>q.callee)))].filter(n=>n!=="capacity_f32_normalization_affine_tail_r46_v1").sort();
same(D.actual_called_ABI.map(z=>z.name),callees,"actual callee roster");
for(const row of D.actual_called_ABI){need(row.current_complete_declaration===headers[row.name] && row.original_complete_declaration===ABI.calls[row.name].whole_declaration,"complete ABI declarations");same(sig(headers[row.name]),ABI.calls[row.name].signature,"current/original ABI");same(row.signature,ABI.calls[row.name].signature,"D ABI");}
const gd=JSON.parse(c.gather_derivation),gr=JSON.parse(c.gather_ready);
need(JSON.stringify(gr).includes(I.inputs.base_unit.blob_sha),"explicit base READY names exact unit");
need(JSON.stringify(gd).includes(I.inputs.base_unit.blob_sha),"explicit base derivation names exact unit");
for(const z of gd.retained_BN_and_NLL_in_this_unit){
same(H.identity(before[z.name]),z.identity,"whole base BN/NLL function");
if(z.name!=="batchnorm_eval")need(after[z.name]===before[z.name],"retained NLL body");
}
for(const n of ["gather","index_select","capacity_f32_indexed_copy_body_r46_v1"])need(before[n]===after[n],"retained Gather body");
same(gd.retained_other_parent_unit_descriptor,D.parent.retained_other_parent_unit_descriptor,"unchanged alpha unit descriptor");
same(r.original14_limits,JSON.parse(x.source_input).original14_limits,"unchanged parent limits");
same(D.original14_limits,r.original14_limits,"D limits");same(I.original14_limits,r.original14_limits,"input limits");
for(const [name,body]of Object.entries({layernorm:expected.layernorm,batchnorm_eval:expected.batchnorm_eval,helper:expected.helper})){
const p=[...body.matchAll(/^block \w+\(([^()]*)\)$/gm)].map(m=>m[1]?m[1].split(",").length:0);
need(p.length<=r.original14_limits.blocks_per_function,"block count limit "+name);
need(p.every(n=>n<=r.original14_limits.parameters),"block parameter limit "+name);
}
same(D.name_collision.basis,r.fixed_graph_name_check,"fixed graph complete name search");
need(D.necessary_future_binding.whole_SOURCE_runtime===null && D.necessary_future_binding.whole_SOURCE_manifest===null && D.necessary_future_binding.native_image===null,"unbound whole SOURCE");
need(D.boundaries.full_static_callgraph_SCC_or_stack_recomputed===false && D.boundaries.old_affine_python_replay_executed===false && D.boundaries.typed_opaque_verifiers_executed===false && D.boundaries.qualification_transferred===false,"finite scope");
const stats={whole_roles:reads.length,whole_logical_bytes:reads.reduce((n,z)=>n+z.pin.bytes,0),unique_whole_bodies:unique.size,unique_whole_bytes:[...unique.values()].reduce((n,z)=>n+z.pin.bytes,0)};
return {schema:"finite-normalization-affine-tail-composition-review-v1",status:"PASS_FINITE_COMPLETE_UNIT_COMPOSITION",checks,stats,input:inputPin,derivation:derivationPin,composer:I.composer,read_inputs:reads,complete_output:I.expected_outputs.unit,complete_functions:I.expected_outputs,before_counts:r.before_counts,after_counts:r.after_counts,local_delta:D.local_counts.delta,full_unit_forward_inverse_equal:true,two_BN_affine_orders_full_byte_equal:true,original_BN_static_after_exact:true,unchanged_other_functions:r.unchanged_function_names.length,unchanged_imports:r.unchanged_imports.length,all_old_exports_relative_order:true,actual_called_ABI_count:callees.length,complete_current_caller_blocks:r.callers,fixed_complete_parent_name_check:r.fixed_graph_name_check,retained_prior_components:{BN_seven_literals:true,NLL_other_bodies:true,Gather_all_bodies:true,alpha_companion_descriptor:D.parent.retained_other_parent_unit_descriptor},original14_limits:r.original14_limits,boundaries:D.boundaries,pending:["Complete final SOURCE manifest, aggregate, 82-file closure and inherited 14-client/68-retained bindings","Current full original scope/caller admission rather than the different frozen caller","Final all64 callgraph/SCC, physical stack and object-domain/RELA gates","Original compiler/native/numerical qualification and actual time/memory/output bounds"],qualification_transferred:false};
}
