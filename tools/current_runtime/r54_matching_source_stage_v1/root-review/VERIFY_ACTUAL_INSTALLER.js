function verifySourceInstallActual(reportRaw, requestRaw, handoffRaw, stageFiles, helpers) {
const {parse,pin}=helpers,r=parse(reportRaw),q=JSON.parse(requestRaw),h=JSON.parse(handoffRaw);
function need(v,m){if(!v)throw Error(m);}
function pinEq(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
need(r.status==="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY","status");
need(q.fixed_inputs.length===312&&r.whole_input_rows.length===312&&r.runtime_input_readback.length===624,"complete populations");
for(let i=0;i<312;i++){
 const f=q.fixed_inputs[i],row=r.whole_input_rows[i];need(row.path===f.path&&pinEq(row,f),"fixed row "+i);
 const a=r.runtime_input_readback[i],b=r.runtime_input_readback[i+312];
 for(const x of [a,b]){need(x.input.path===f.path&&pinEq(x.input,f)&&pinEq(x.result,f),"actual read "+i);need(x.version.st_size===f.bytes,"version size "+i);}
 for(const key of Object.keys(a.version))need(a.version[key]===b.version[key],"before after version "+i+" "+key);
}
need(Object.keys(r.output_rows).length===26&&Object.keys(q.output_pins).length===26&&h.files.length===26,"all outputs");
for(const [name,row]of Object.entries(r.output_rows)){need(pinEq(row,q.output_pins[name]),"fixed output "+name);const src=stageFiles[name];need(typeof src==="string"&&pinEq(pin(src),row),"whole source output "+name);need(h.files.some(f=>f.name===name&&f.H.path===row.path&&pinEq(f.H,row)),"handoff "+name);}
need(r.AST.length===15&&r.whole_inverse_checks.length===20,"complete inverse and AST counts");
for(const x of r.whole_inverse_checks){need(x.whole_forward_inverse===true||x.independent_Query_copy===true,"complete inverse or independent copy "+x.name);if(x.independent_Query_copy===true)need(pinEq(pin(stageFiles[x.name]),x.after),"independent Query copy whole bytes "+x.name);}
need(r.stage_atomic_publish_completed===true&&r.all_outputs_whole_readback===true&&r.all_inverse_checks_before_creation===true,"publication order");
for(const field of ["full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"])need(r[field]===null,"no qualification "+field);
need(r.SOURCE_executed===false&&r.model_executed===false&&r.native_executed===false,"materialization scope");
need(r.SOURCE_resource.timeout_seconds===180&&r.SOURCE_resource.memory_max_bytes===2147483648,"SOURCE bounds");
return {schema:"r54.matching-source26.root-actual-complete-review.v2",status:"PASS_COMPLETE_ACTUAL_INSTALLER_READBACK_ONLY",report:pin(reportRaw),complete_fixed_inputs:312,complete_fixed_bytes:q.fixed_inputs.reduce((n,x)=>n+x.bytes,0),actual_readbacks:624,complete_ordered_input_passes:2,every_before_after_version_equal:true,whole_source_matched_outputs:26,AST:15,whole_inverses_or_copies:20,atomic_publish:true,full_SOURCE_admission:null};
}
