"use strict";
function createLinearF64AffineSources(U) {
 const require=(v,m)=>{if(!v)throw Error(m);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const identity=x=>U.identity(x);
 function derive(I) {
  require(I.schema==="heptatorch.linear-f64.affine-source-input.v1","exact affine input");
  const originals={}, outputs={},derivations=[],checks=[];
  for(const row of I.complete_original_functions) {
   require(typeof row.name==="string"&&!Object.hasOwn(originals,row.name),"unique complete original");
   require(same(identity(row.complete_source),row.identity),"complete original identity "+row.name);
   require(row.complete_source.startsWith("fn "+row.name+"(")&&row.complete_source.endsWith("end\n"),"complete defined body "+row.name);
   originals[row.name]=row.complete_source;
  }
  function change(beforeName,afterName,edits){
   let raw=originals[beforeName];require(typeof raw==="string","original exists "+beforeName);const before=raw,ledger=[];
   for(const e of edits){
    require(typeof e.before==="string"&&e.before.length&&typeof e.after==="string","exact edit");
    const positions=[];let at=0;
    while((at=raw.indexOf(e.before,at))>=0){positions.push(at);at+=e.before.length;}
    require(positions.length===e.count,"exact occurrence "+beforeName+" "+e.label);
    for(let i=positions.length-1;i>=0;i--){const p=positions[i];raw=raw.slice(0,p)+e.after+raw.slice(p+e.before.length);ledger.push({label:e.label,at:p,before:e.before,after:e.after});}
   }
   require(raw.startsWith("fn "+afterName+"("),"after named header");
   let restored=raw;
   for(const e of [...ledger].reverse()){require(restored.slice(e.at,e.at+e.after.length)===e.after,"inverse after");restored=restored.slice(0,e.at)+e.before+restored.slice(e.at+e.after.length);}
   require(restored===before,"whole inverse "+beforeName);
   let again=restored;for(const e of ledger){require(again.slice(e.at,e.at+e.before.length)===e.before,"second forward");again=again.slice(0,e.at)+e.after+again.slice(e.at+e.before.length);}
   require(again===raw,"second whole forward");
   outputs[afterName]=raw;derivations.push({before_name:beforeName,after_name:afterName,complete_before:before,complete_after:raw,before_identity:identity(before),after_identity:identity(raw),complete_edits:ledger,full_inverse_equal:true,second_full_forward_equal:true});
   checks.push("whole exact inverse "+beforeName+" -> "+afterName);
  }
  const edit=(label,before,after,count=1)=>({label,before,after,count});
  change("valid_f32","linear_f64_valid",[edit("new typed validator name","fn valid_f32(","fn linear_f64_valid("),edit("native binary64 dtype","  v11:u64 = const() {\"value\":0}","  v11:u64 = const() {\"value\":4}")]);
  change("vector_shape","linear_f64_vector_shape",[edit("new typed vector name","fn vector_shape(","fn linear_f64_vector_shape("),edit("binary64 validation","{\"function\":\"valid_f32\"}","{\"function\":\"linear_f64_valid\"}")]);
  change("linear","linear_f64_previous_linear",[edit("original F32 body alias only","fn linear(","fn linear_f64_previous_linear(")]);
  change("linear","linear_f64_affine",[edit("binary64 affine name","fn linear(","fn linear_f64_affine("),edit("typed input and weight validators","{\"function\":\"valid_f32\"}","{\"function\":\"linear_f64_valid\"}",2),edit("typed vector bias","{\"function\":\"vector_shape\"}","{\"function\":\"linear_f64_vector_shape\"}"),edit("native bias AD dispatch","call(v146,v164,v154,v149) {\"function\":\"binary\"}","call(v146,v154,v149) {\"function\":\"linear_f64_bias_add\"}")]);
  const nv=I.node_validator_delta;
  change("f64binaryad_node_valid","linear_f64_bias_node_valid",[
   edit("new bias node","fn f64binaryad_node_valid(","fn linear_f64_bias_node_valid("),
   edit("exact local getw forwarder","{\"function\":\"main3884calls_getw_48\"}","{\"function\":\"main3884calls_getw_49\"}",I.original_node_getw_count),
   edit("unique node kind first","  v209:u64 = const() {\"value\":1}","  v209:u64 = const() {\"value\":63291}"),
   edit("unique node kind second","  v211:u64 = const() {\"value\":3}","  v211:u64 = const() {\"value\":63291}"),
   edit("zero or one left edge","  v223:bool = compare.eq(v221,v222)","  v223:bool = compare.le(v221,v222)"),
   edit("zero or one right edge","  v228:bool = compare.eq(v226,v227)","  v228:bool = compare.le(v226,v227)"),
   edit("separate affine node original work ceiling","  v232:u64 = const() {\"value\":256}","  v232:u64 = const() {\"value\":16777216}"),
   edit("original matmul or constant product","call(left_s,left_left) {\"function\":\"f64inplacead_leaf_valid\"}","call(left_s,left_left) {\"function\":\"linear_f64_bias_product_valid\"}"),
   edit("full original typed leaf invariant","call(right_s,right_right) {\"function\":\"f64inplacead_leaf_valid\"}","call(right_s,right_right) {\"function\":\"f64mmad2806_previous_f64ad_node_valid\"}"),
   edit("exact vector broadcast shape","call(shape_s,shape_node,shape_right) {\"function\":\"gradient_shape_matches\"}","call(shape_s,shape_node,shape_right) {\"function\":\"linear_f64_bias_shape\"}"),
   edit("actual parent flags and bias leaf",nv.before,nv.after),
   edit("bias add has no Saved operands","  v322:u64 = const() {\"value\":1}","  v322:u64 = const() {\"value\":63291}")
  ]);
  change("f64ad_node_valid","f64ad_node_valid",[edit("retain prior full validators then exact new kind",I.node_dispatch.before,I.node_dispatch.after)]);
  change("f64ad_chain_check","f64ad_chain_check",[edit("exact new terminal preflight",I.chain_dispatch.before,I.chain_dispatch.after)]);
  change("f64clonejoin_previous_backward","f64clonejoin_previous_backward",[edit("exact new terminal reverse rule",I.backward_dispatch.before,I.backward_dispatch.after)]);
  for(const name of ["ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release"]){
   const before='  v1:u64 = call(start_s,start_node) {"function":"f64binaryad_node_valid"}\n  v2:u64 = const() {"value":1}\n  v3:bool = compare.eq(v1,v2)';
   const after=before.replace('  v3:bool = compare.eq(v1,v2)','  linear_f64_old:bool = compare.eq(v1,v2)\n  linear_f64_new:u64 = call(start_s,start_node) {"function":"linear_f64_bias_node_valid"}\n  linear_f64_valid:bool = compare.eq(linear_f64_new,v2)\n  v3:bool = bool.or(linear_f64_old,linear_f64_valid)');
   change(name,name,[edit("same original private and ordered release with exact new node",before,after)]);
  }
  for(const [name,raw] of Object.entries(I.authored_functions)){
   require(!Object.hasOwn(outputs,name)&&!Object.hasOwn(originals,name)||name==="linear","no accidental overwrite "+name);
   require(raw.startsWith("fn "+name+"(")&&raw.endsWith("end\n"),"complete authored body "+name);outputs[name]=raw;
  }
  require(I.parent_publication==="297d0433dd21be05cdb374dd7c802938ab8bd50b","actual parent publication");
  return{schema:"heptatorch.linear-f64.affine-source-result.v1",status:"SOURCE_CANDIDATE_FULL_IMAGE_NOT_YET_ADMITTED",
   parent_publication:I.parent_publication,complete_outputs:outputs,complete_derivations:derivations,
   newly_authored:Object.entries(I.authored_functions).map(([name,complete_source])=>({name,complete_source,identity:identity(complete_source)})),
   complete_unchanged_dependencies:I.complete_unchanged_dependencies,complete_checks:checks,
   current_supported_ad_domain:"Original low-rank F64 matmul accepted inputs, one affine node, vector leaf bias, existing compatible unary suffix; general F64 DAG remains outside this increment",
   source_node_kind:63291,numeric_route:"original mul64/add64 matmul, binary64 vector-bias addition, native add64 bias reduction, original matmul VJP",
   old_f32_body_preserved_under_alias:true,old_numeric_kernels_modified:false,owner_core_modified:false,
   actual_CPython:false,actual_native:false,actual_Torch:false,full_image_admission:null};
 }
 return{derive};
}
