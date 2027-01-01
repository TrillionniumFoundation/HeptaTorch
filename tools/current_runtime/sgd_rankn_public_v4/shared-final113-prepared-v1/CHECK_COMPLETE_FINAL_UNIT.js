function checkFinalUnit(parent, candidate, request, API, hash) {
const need=(x,m)=>{if(!x)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function unit(text){
 need(typeof text==="string"&&text.startsWith("hia-asm.v1 hepta.hia.program.v8 scan3920v1_24\n"),"fixed complete module header");
 const split=text.indexOf("\n",text.indexOf("\n")+1),prefix=text.slice(0,split+1);
 const em=/^exports\(([^\n]*)\)\n$/.exec(prefix.slice(prefix.indexOf("\n")+1));need(em,"exact complete exports");
 const exports=em[1].split(","),defs={},sigs={},imports={},order=[];let cursor=split+1;
 while(cursor<text.length){
  const e=text.indexOf("\n",cursor);need(e>=cursor,"complete declaration line");
  const head=text.slice(cursor,e),m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\((\w+)\)|external\(\))$/.exec(head);
  need(m&&!Object.hasOwn(sigs,m[1]),"strict unique whole declaration");
  const p=m[2]?m[2].split(",").map(x=>{const z=/^(\w+):(readbuf|mutbuf|u64|usize|u8|bool)$/.exec(x);need(z,"complete typed parameter");return {name:z[1],type:z[2]};}):[];
  const sig={parameters:p.map(x=>x.type),results:m[3]?m[3].split(","):[],effects:m[4]};sigs[m[1]]=sig;order.push(m[1]);
  if(m[5]==="external()"){imports[m[1]]=head+"\n";cursor=e+1;continue;}
  const end=text.indexOf("\nend\n",e);need(end>=e,"whole function boundary");
  const body=text.slice(cursor,end+5);const f=API.readFunction(body);
  need(f.name===m[1]&&eq(f.parameters,p),"independent complete typed header");
  defs[m[1]]=body;cursor=end+5;
 }
 need(cursor===text.length&&new Set(exports).size===exports.length&&eq([...exports].sort(),Object.keys(defs).sort()),"whole EOF and exact physical exports");
 return {defs,sigs,imports,exports,prefix,order};
}
const p=unit(parent),c=unit(candidate),base=unit(request.pre_SGD_complete_unit);
need(hash(parent).git_blob_sha==="d14c3b3347838d05e2b0be613a44e2b8335eb95c","whole fixed original unit");
need(eq(hash(candidate),{...hash(candidate),...request.candidate_unit_expected}),"whole requested final candidate identity");
need(hash(candidate).git_blob_sha==="06304096f2b77005efc4f128aafc2ab81e3b8cbe","exact final unit frozen before original native attempt");
need(eq(request.pre_SGD_complete_unit_pin,Object.fromEntries(Object.keys(request.pre_SGD_complete_unit_pin).map(k=>[k,hash(request.pre_SGD_complete_unit)[k]]))),"whole fixed original55 baseline");
need(Object.keys(p.defs).length===95&&Object.keys(c.defs).length===96&&Object.keys(base.defs).length===55,"fixed complete body populations");
need(Object.keys(p.imports).length===89&&Object.keys(c.imports).length===89&&eq(p.imports,c.imports),"all89 original import bytes unchanged");
need(Object.keys(p.sigs).length===184&&Object.keys(c.sigs).length===185,"complete declaration limits");
need(eq(request.original14_limits,{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}),"all original14 caps");
const removed=new Set(request.remove_names),changed=request.changed_whole_functions,added=request.new_whole_functions;
need(removed.size===7&&Object.keys(changed).length===10&&Object.keys(added).length===8,"exact transformation population");
for(const n of removed)need(p.defs[n]&&!base.sigs[n]&&!changed[n]&&!added[n],"only explicitly introduced private names removed");
let result=parent;const edits=[];
function edit(before,after,kind,name){need(result.split(before).length===2,"unique whole edit "+name);const offset=result.indexOf(before);edits.push({kind,name,offset,before,after});result=result.slice(0,offset)+after+result.slice(offset+before.length);}
for(const[n,r]of Object.entries(changed)){need(p.defs[n]===r.before&&c.defs[n]===r.after,"whole changed body "+n);edit(r.before,r.after,"complete-body",n);}
for(const n of request.remove_names)edit(p.defs[n],"","remove-unqualified-private",n);
const addition=Object.values(added).join("");need(result.endsWith("\nend\n")&&addition.startsWith("fn "),"strict append boundary");
edits.push({kind:"append-complete-helpers",name:"eight",offset:result.length,before:"",after:addition});result+=addition;
const oldExp=/^exports\([^\n]*\)\n/m.exec(result)[0],nextExports=p.exports.filter(x=>!removed.has(x)).concat(Object.keys(added));
edit(oldExp,"exports("+nextExports.join(",")+")\n","complete-export-header","unit24");
need(result===candidate,"entire final unit reconstructed byte-for-byte");
for(const e of edits.slice().reverse()){need(result.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse slice");result=result.slice(0,e.offset)+e.before+result.slice(e.offset+e.after.length);}
need(result===parent,"entire original unit recovered byte-for-byte");
const retained=[],unchanged=[],callers={},typed=[];
for(const[n,sig]of Object.entries(p.sigs))if(!removed.has(n)){need(eq(c.sigs[n],sig),"every retained ABI "+n);retained.push({name:n,signature:sig});}
for(const[n,sig]of Object.entries(base.sigs))need(eq(c.sigs[n],sig),"all original55 baseline definitions and imports retained "+n);
for(const[n,body]of Object.entries(p.defs))if(!removed.has(n)&&!changed[n]){need(c.defs[n]===body,"whole unchanged function "+n);unchanged.push({name:n,identity:hash(body)});}
need(unchanged.length===78&&retained.length===177,"78 untouched bodies and177 retained declarations");
for(const n of Object.keys(added)){need(!p.sigs[n]&&c.defs[n]===added[n],"whole fresh helper "+n);callers[n]=[];}
for(const[n,body]of Object.entries(c.defs)){
 for(const m of body.matchAll(/ = call\([^\n]*\) \{"function":"(\w+)"\}/g)){
  need(c.sigs[m[1]]&&!removed.has(m[1]),"no absent or removed callee");
  if(Object.hasOwn(callers,m[1])){need(changed[n]||added[n],"all local new-helper callers covered by whole transformed bodies");callers[m[1]].push({caller:n,body_offset:m.index,complete_call:m[0]});}
 }
}
for(const name of [...Object.keys(changed),...Object.keys(added)])typed.push(API.typed(API.readFunction(c.defs[name]),c.sigs));
return {schema:"heptatorch.final-loop-nan-dce-complete-unit.v1",status:"PASS_COMPLETE_UNIT_CONSTRUCTION_ABI_TYPED_CALLS_AND_FULL_INVERSE_ONLY",parent:hash(parent),candidate:hash(candidate),baseline:hash(request.pre_SGD_complete_unit),counts:{parent_definitions:95,final_definitions:96,imports:89,retained_declarations:177,unchanged_full_bodies:78,changed_full_bodies:10,removed_private_bodies:7,new_helpers:8,typed_transformed_bodies:typed.length},whole_before:parent,whole_after:candidate,edits,retained_declarations:retained,unchanged_complete_bodies:unchanged,complete_new_helper_local_callers:callers,complete_typed_transformed_functions:typed,scope:{all_original_parameters_results_effects_and_legacy_ABIs_preserved:true,original_caps_unchanged:true,full_runtime_other_units_callers_checked:false,new_full113_package_executed:false,new_native_success:false,whole_Owner_proven:false,source_domain_equivalence_is_bound_to_prior_full_proof_streams:true}};
}