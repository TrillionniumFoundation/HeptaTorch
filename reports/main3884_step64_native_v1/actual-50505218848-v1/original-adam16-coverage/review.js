function reviewAdam16And3884Coverage(input,U) {
"use strict";
const checks=[];function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("complete Adam16/step32 source mapping: "+label);}
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
const equal=(a,b)=>canon(a)===canon(b),files=input.files;
for(const [name,row]of Object.entries(files))need(equal(U.identity(row.raw),{bytes:row.bytes,sha256:row.sha256}),"entire fixed file "+name);
const parsed=name=>JSON.parse(files[name].raw),old=parsed("old/cases.json"),s32=parsed("f32step16/cases.json"),s64=parsed("f64step16/cases.json"),contract=parsed("current-contract.json");
for(const file of ["cases.json","native.py","compare.py","public_wire.py"])need(equal(U.identity(files["old/"+file].raw),parsed("old/contract.json").files[file]),"complete original Adam16 contract binds "+file);
for(const [name,plan]of [["old",old],["f32step16",s32],["f64step16",s64]])need(plan.cases.length===16&&plan.expected_case_count===16&&plan.expected_cycle_count===128,"complete sixteen-case population "+name);
need(old.cases.every(c=>c.parameters.every(x=>x.dtype===0)),"all original16 parameters are F32");
need(s32.cases.every(c=>c.parameters.every(x=>x.dtype===4))&&s64.cases.every(c=>c.parameters.every(x=>x.dtype===4)),"all new32 parameters are F64");
need(old.cases.filter(c=>c.expected_state_creation_dtypes.some(d=>d===4)).length===12,"exact twelve original F64/default-step recipes");
need(s32.cases.every(c=>equal(c.expected_state_creation_dtypes,[0,0,0]))&&s64.cases.every(c=>equal(c.expected_state_creation_dtypes,[4,4,4])),"new groups use homogeneous step dtypes, no mixed recipe");
for(const plan of [s32,s64])need(equal(plan.native_tensor_fields,old.native_tensor_fields)&&equal(plan.original_tensor_fields,old.original_tensor_fields)&&equal(plan.comparison,old.comparison),"all original12/14 field names and exact zero tolerances preserved");
function differences(a,b,path="") {
 if(equal(a,b))return[];
 if(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)){let out=[];for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort()){const ap=Object.hasOwn(a,k),bp=Object.hasOwn(b,k),at=path+"/"+k.replaceAll("~","~0").replaceAll("/","~1");if(!ap||!bp)out.push({path:at,before_present:ap,after_present:bp,before:ap?a[k]:null,after:bp?b[k]:null});else out.push(...differences(a[k],b[k],at));}return out;}
 return[{path,before_present:true,after_present:true,before:a,after:b}];
}
const mapping=[];
for(const [profile,plan]of [["f32step16",s32],["f64step16",s64]])for(let ordinal=0;ordinal<16;ordinal++){
 const current=plan.cases[ordinal],matches=old.cases.map((c,i)=>({c,i})).filter(x=>current.name.startsWith(x.c.name+"_"));
 need(matches.length===1,"unique actual original recipe prefix "+profile+"/"+ordinal);
 const base=matches[0];need(base.i===4*Math.floor(ordinal/4),"only original all-F32-step base selected "+profile+"/"+ordinal);
 need(current.optimizer===base.c.optimizer&&current.algorithm===base.c.algorithm&&current.defaults.amsgrad===base.c.defaults.amsgrad,"actual optimizer and AMSGrad lineage "+profile+"/"+ordinal);
 need(equal(current.parameters.map(({dtype,...rest})=>rest),base.c.parameters.map(({dtype,...rest})=>rest)),"entire parameter shapes/values/requirements preserved "+profile+"/"+ordinal);
 need(equal(current.cycles.map(x=>x.action),base.c.cycles.map(x=>x.action)),"all eight cycle actions preserved "+profile+"/"+ordinal);
 const delta=differences(base.c,current);
 need(delta.some(x=>x.path.startsWith("/parameters/"))&&delta.some(x=>x.path.startsWith("/defaults/"))&&delta.some(x=>x.path.includes("public_step_fills")),"changes exceed step representation "+profile+"/"+ordinal);
 mapping.push({profile,ordinal,original_ordinal:base.i,original_name:base.c.name,current_name:current.name,complete_original_case:base.c,complete_current_case:current,complete_recursive_differences:delta,whole_case_equal:false,only_step_representation_changed:false});
}
const oldExact=old.cases.map((c,i)=>({ordinal:i,name:c.name,expected_state_creation_dtypes:c.expected_state_creation_dtypes,parameter_dtypes:c.parameters.map(x=>x.dtype),exact_new_matches:[...s32.cases,...s64.cases].map((x,k)=>equal(c,x)?k:null).filter(x=>x!==null),used_as_transformation_base:mapping.some(m=>m.original_ordinal===i)}));
need(oldExact.every(x=>x.exact_new_matches.length===0),"zero exact old-case replacements in current32");
need(oldExact.filter(x=>x.used_as_transformation_base).map(x=>x.ordinal).join(",")==="0,4,8,12","only four original nonmixed recipes used as lineage bases");
function definitions(raw) {
 const lines=raw.split("\n"),starts=[];let offset=0;
 for(let i=0;i<lines.length;i++){const m=/^( *)(def|class) ([A-Za-z_][A-Za-z_0-9]*)\b/.exec(lines[i]);if(m)starts.push({line:i,indent:m[1].length,kind:m[2],name:m[3],offset});offset+=lines[i].length+1;}
 for(const n of starts){let e=n.line+1;while(e<lines.length){if(lines[e].trim()&&lines[e].length-lines[e].trimStart().length<=n.indent)break;e++;}while(e>n.line+1&&!lines[e-1].trim())e--;n.end=e;n.raw=lines.slice(n.line,e).join("\n")+"\n";const parent=starts.filter(p=>p!==n&&p.line<n.line&&p.end>n.line&&p.indent<n.indent).sort((a,b)=>b.indent-a.indent)[0];n.key=(parent?parent.key+".":"")+n.name;}
 need(new Set(starts.map(x=>x.key)).size===starts.length,"unique exact Python definition paths");
 return new Map(starts.map(n=>[n.key,n]));
}
function compareDefinitions(aName,bName) {
 const a=definitions(files[aName].raw),b=definitions(files[bName].raw),rows=[];
 for(const key of [...new Set([...a.keys(),...b.keys()])].sort()){const x=a.get(key),y=b.get(key);rows.push({key,kind:x?.kind||y?.kind,before_present:!!x,after_present:!!y,byte_equal:!!x&&!!y&&x.raw===y.raw,before:x?{first_line:x.line+1,end_line:x.end,source_offset:x.offset,...U.identity(x.raw)}:null,after:y?{first_line:y.line+1,end_line:y.end,source_offset:y.offset,...U.identity(y.raw)}:null});}
 return{before:aName,after:bName,entire_file_byte_equal:files[aName].raw===files[bName].raw,definitions:rows};
}

const comparisons=[
 compareDefinitions("old/native.py","f32step16/native.py"),compareDefinitions("old/native.py","f64step16/native.py"),compareDefinitions("f32step16/native.py","f64step16/native.py"),
 compareDefinitions("old/public_wire.py","f32step16/public_wire.py"),compareDefinitions("old/compare.py","f32step16/reader.py"),compareDefinitions("old/compare.py","f64step16/reader.py"),compareDefinitions("f32step16/reader.py","f64step16/reader.py"),compareDefinitions("f32step16/compare_component.py","f64step16/compare_component.py")];
for(const row of comparisons)need(row.definitions.length>0,"complete definition census "+row.before+" -> "+row.after);
for(const idx of [0,1])for(const key of ["observe.default_dtype","observe.set_default_dtype","observe.keep","observe.drop","observe.membership","observe.gradient","observe.state","observe.phase"])need(comparisons[idx].definitions.find(x=>x.key===key)?.byte_equal===true,"original complete public observation helper remains byte-identical "+idx+"/"+key);
for(const key of ["Session","Session.tensor","Session.create","Session.finish","parse"])need(comparisons[3].definitions.find(x=>x.key===key)?.byte_equal===true,"complete public wire helper remains byte-identical "+key);
need(comparisons[3].definitions.find(x=>x.key==="packet")?.byte_equal===false,"wire packet actually changes to wide-option header");
need(files["old/public_wire.py"].raw.includes("b'HTORCH03'")&&!files["old/public_wire.py"].raw.includes("HTOPT067")&&files["f32step16/public_wire.py"].raw.includes("b'HTOPT067'"),"actual original and wide protocol header distinction");
need(files["old/native.py"].raw.includes("struct.unpack('<I',struct.pack('<f',options[k]))")&&files["f32step16/native.py"].raw.includes("struct.unpack('<Q',struct.pack('<d',options[k]))"),"old F32 options and new binary64 options distinct");
for(const idx of [4,5])for(const key of ["SavedAdamDefaultReader.snapshot","SavedAdamDefaultReader.default_dtype","SavedAdamDefaultReader.set_default","SavedAdamDefaultReader.gradient","main.tensor"])need(comparisons[idx].definitions.find(x=>x.key===key)?.byte_equal===true,"original metadata/gradient/exact field read helper remains byte-identical "+idx+"/"+key);
const oldPhase=definitions(files["old/compare.py"].raw).get("SavedAdamDefaultReader.phase").raw;
need(definitions(files["f32step16/reader.py"].raw).get("SavedAdamDefaultReader.phase").raw===oldPhase.replace("one scalar-step increment for each defined registered gradient","one rounded scalar-step addition for each defined registered gradient"),"F32 phase changes only the complete diagnostic message, exact predicates remain");
need(definitions(files["f64step16/reader.py"].raw).get("SavedAdamDefaultReader.phase").raw===oldPhase,"F64 phase remains whole-byte identical");
const prov=parsed("source-provenance.json");
for(const profile of ["f32step16","f64step16"]){const origins=prov.complete_original_profile_sources[profile];need(origins&&typeof origins==="object","complete historical profile source origins "+profile);}
need(prov.original_case_objects_changed===false&&prov.original_public_wire_changed===false&&prov.original_pure_reader_changed===false&&prov.original_comparator_changed===false,"current3884 preserves its declared historical step-profile originals, distinct from original Adam16");
for(const profile of ["f32step16","f64step16"])for(const file of ["cases.json","native.py","reader.py","compare_component.py","public_wire.py"]){const name=profile+"/"+file;if(files[name])need(equal(U.identity(files[name].raw),contract.local_inputs[name]),"current complete contract binds source "+name);}
const actual=input.complete_actual_application_stdout_records,comparison=actual.filter(r=>r.value.status==="PASS_EXACT_FROZEN_PUBLIC12_FIELDS");
need(comparison.length===4&&comparison.every(r=>r.value.cases===16&&r.value.cycles===128&&r.value.snapshots===3168&&r.value.fields===38016&&r.value.difference_count===0),"four original complete stdout comparison observations");
const final=actual.filter(r=>r.value.status==="PASS_CURRENT3884_ORIGINAL_F32STEP16_AND_F64STEP16_ON_BOTH_COLD_IMAGES");
need(final.length===1&&final[0].value.actual_total_native_case_processes===64&&final[0].value.actual_cycles===512&&final[0].value.actual_frames===50944&&final[0].value.actual_snapshots===12672&&final[0].value.actual_public_fields===152064,"actual controller stdout counts retained with explicit limited scope");
need(input.complete64_actual_case_stdout_records.length===64,"all actual case stdout records retained");
return{schema:"heptatorch.adam16-to-main3884-step32.complete-source-and-observation-map.v1",status:"PASS_COMPLETE_SOURCE_MAPPING_AND_ORIGINAL_STDOUT_ONLY",check_count:checks.length,complete_checks:checks,complete_input_identities:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,{blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256}])),complete_original16_mapping:oldExact,complete32_lineage:mapping,complete_definition_comparisons:comparisons,complete_new32_pair_differences:s32.cases.map((x,i)=>({ordinal:i,complete_differences:differences(x,s64.cases[i])})),same_public_fields:old.native_tensor_fields,same_archived_fields:old.original_tensor_fields,same_exact_comparison:old.comparison,actual_original_comparison_stdout:comparison,actual_controller_stdout:final[0],actual_case_stdout_count:64,old16_exact_cases_rerun_in_current32:0,original12_F64_default_failures_requalified:false,current_homogeneous_F64_parameters_and_step_boundary_stdout_success:true,complete_current_application_reports_received:false,complete_current_case_wire_received:false,source_does_not_identify_original_failure_cause:true,old_historical_failures_preserved:true,new_native_or_Torch_execution:false,conclusion:"The new current3884 groups are distinct historical wide-option/F64-parameter boundary suites, preserving their own original cases and strict reader. They share exact public observation/metadata helpers with original Adam16 but use different case recipes, F64 option encoding and explicit step fills. None of the original16 whole cases, including the twelve F32-parameter mixed/F64-default cases, is rerun here. This original stdout evidence demonstrates successful homogeneous F64-parameter step32 execution; it does not replace the original12 failure qualification or identify their first failing request."};
}
