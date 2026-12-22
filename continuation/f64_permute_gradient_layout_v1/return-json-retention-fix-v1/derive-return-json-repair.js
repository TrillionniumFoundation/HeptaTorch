function deriveRetainedReturnJSONRepair(I,B,H) {
 const checks=[],outputs=[];
 function need(ok,name){if(!ok)throw Error(name);checks.push({name,status:"PASS"});}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 function identity(raw,p,name){need(typeof raw==="string",name+": whole input");const a=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(a[k]===p[k],name+": "+k);}
 function read(p,name){const raw=B[p.blob_sha];identity(raw,p,name);return raw;}
 function finish(key,before,after,edits,restored){need(restored===before,key+": complete inverse");need(/^[\x00-\x7f]*$/.test(after),key+": ASCII byte offsets");const p={path:I.targets[key].before.path,...H.identity(after)};need(same(p,I.targets[key].expected_after),key+": expected output");const r={key,before:I.targets[key].before,after:p,complete_before_source:before,complete_after_source:after,complete_transformations:edits,complete_restored_source:restored,restored_identity:H.identity(restored)};outputs.push(r);return r;}
 need(I.schema==="heptatorch.permute-gradient-version.return-json-repair-input.v1","fixed schema");
 need(I.baseline_commit==="da55e0344a33cc7edf5469fdfe8bd35bc4a147dc","fixed published baseline");
 const old={};for(const key of ["driver","main_fixture","pressure_input","workflow"]){old[key]=read(I.targets[key].before,key);need(/^[\x00-\x7f]*$/.test(old[key]),key+": original ASCII offsets");}
 const packet=JSON.parse(read(I.actual_failure_packet,"actual failure packet")),common=read(I.physical_common,"original physical JSON helper");
 const audit=JSON.parse(read(I.actual_token_audit,"actual key and token audit"));
 need(audit.original_packet.blob_sha===I.actual_failure_packet.blob_sha,"token audit binds actual packet");
 for(const row of audit.complete_rows)need(row.key_order.violations.length===0&&row.full_token_images_equal===true&&row.number_literals_preserved_without_IEEE754_conversion===true,"original "+row.side+": key order and exact numeric token images");
 const basis=Object.fromEntries(packet.complete_source_basis.map(v=>[v.role,v]));
 for(const [role,b]of Object.entries(basis))if(b.identity)identity(b.complete_body,b.identity,"source body "+role);
 need(basis["original-strict-physical-JSON-helper"].complete_body===common,"packet original complete JSON helper equals fixed source");
 need(basis["actual-failing-retain-suite"].complete_body===I.driver_edit.before,"actual failing block is inherited verbatim");
 need(basis["actual-candidate-metadata"].complete_body.includes("shape, strides = tuple(words[3:3 + rank]), tuple(words[7:7 + rank])"),"actual tuple construction");
 need(basis["original-full-metadata-observer"].complete_body.includes("complete_native_metadata=fact"),"original observer retains raw metadata");
 need(common.includes("sort_keys=True, indent=2, allow_nan=False")&&common.includes("return write_bytes(path, encode(value))"),"original encoding and write_bytes semantics");
 need(common.includes('path.open("xb")')&&common.includes("os.fsync(stream.fileno())")&&common.includes('need(whole(path)[0] == raw, "whole output readback")'),"original exclusive creation fsync complete readback");
 need(packet.actual_native_children.length===2,"two original native children");
 for(const row of packet.actual_native_children){const s=row.actual_summary;need(s.complete===true&&s.observations===27&&s.suite_returned===true&&s.primary_present===false,"original "+row.side+": local diagnostic returned");need(s.complete_retention_errors.length===1&&s.complete_retention_errors[0].stage==="complete-original-diagnostic-return","original "+row.side+": sole retention failure");need(s.complete_original_return_equals_saved_suite===true,"original "+row.side+": complete parsed JSON join");}
 const e=I.driver_edit,p=old.driver.indexOf(e.before);
 need(p===e.offset_in_before_bytes&&old.driver.indexOf(e.before,p+1)<0,"unique exact complete failing block");
 const driver=old.driver.slice(0,p)+e.after+old.driver.slice(p+e.before.length);
 need(e.after.includes("actual==fact and saved==expected")&&e.after.includes("base.encode(saved_value)==expected"),"physical identity exact serialized bytes strict roundtrip all required");
 need(e.after.includes('report["complete_suite_report"]=dict(fact=fact,value=saved_value)'),"entire decoded saved value is retained");
 const dr=finish("driver",old.driver,driver,[{...e,offset_in_after_bytes:p}],driver.slice(0,p)+e.before+driver.slice(p+e.after.length));
 function jsonPins(key,rules){
  const value=JSON.parse(old[key]),changes=[];need(JSON.stringify(value,null,2)+"\n"===old[key],key+": original formatting");
  function walk(x,path){if(!x||typeof x!=="object")return;for(const rule of rules)if(x.path===rule.before.path&&x.blob_sha===rule.before.blob_sha){need(same(x,rule.before),key+path+": complete old pin");const before=clone(x);for(const f of ["blob_sha","bytes","sha256"])x[f]=rule.after[f];changes.push({json_path:path,before,after:clone(x)});return;}for(const [k,v]of Object.entries(x))walk(v,path+"/"+k);}
  walk(value,"");need(same(changes.map(c=>c.json_path),I.targets[key].expected_binding_paths),key+": exact fixed binding paths");
  const raw=JSON.stringify(value,null,2)+"\n",inverse=clone(value);
  for(const c of changes){const path=c.json_path.split("/").slice(1);let node=inverse;for(const k of path.slice(0,-1))node=node[k];const k=path[path.length-1];need(same(node[k],c.after),key+c.json_path+": exact inverse pin");node[k]=clone(c.before);}
  return finish(key,old[key],raw,changes,JSON.stringify(inverse,null,2)+"\n");
 }
 const mf=jsonPins("main_fixture",[{before:I.targets.driver.before,after:dr.after}]);
 const pi=jsonPins("pressure_input",[{before:I.targets.driver.before,after:dr.after},{before:I.targets.main_fixture.before,after:mf.after}]);
 let workflow=old.workflow;const edits=[],newPins={driver:dr.after,main_fixture:mf.after,pressure_input:pi.after};
 for(const rule of I.workflow_rules){const before=I.targets[rule.target].before[rule.field],after=newPins[rule.target][rule.field];let count=0,at=0;while((at=workflow.indexOf(before,at))>=0){edits.push({target:rule.target,field:rule.field,offset_in_current_before_bytes:at,offset_in_current_after_bytes:at,before,after});workflow=workflow.slice(0,at)+after+workflow.slice(at+before.length);at+=after.length;count++;}need(count===rule.count,"workflow "+rule.target+" "+rule.field+" exact count");}
 let inverse=workflow;for(const e of [...edits].reverse()){const at=e.offset_in_current_after_bytes;need(inverse.slice(at,at+e.after.length)===e.after,"workflow inverse literal at "+at);inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
 need((workflow.match(/^      - name:/gm)||[]).length===52,"all 52 workflow steps retained");
 need(workflow.slice(0,workflow.indexOf("\njobs:"))===old.workflow.slice(0,old.workflow.indexOf("\njobs:")),"workflow triggers permissions and header unchanged");
 need(workflow.length===old.workflow.length,"workflow equal-width identity substitutions only");
 finish("workflow",old.workflow,workflow,edits,inverse);
 const main=JSON.parse(mf.complete_after_source),pressure=JSON.parse(pi.complete_after_source);
 need(same(main.programs.driver,dr.after)&&same(main.files.find(x=>x.path===dr.after.path),dr.after),"main roles and files bind corrected driver");
 need(same(pressure.roles.main_driver,dr.after)&&same(pressure.roles.main_fixture,mf.after),"pressure roles bind corrected main files");
 need(same(pressure.files.find(x=>x.path===dr.after.path),dr.after)&&same(pressure.files.find(x=>x.path===mf.after.path),mf.after),"pressure full input list binds corrected main files");
 need(main.files.length===117&&pressure.files.length===126,"original main117 pressure126 population");
 need(main.full_comparisons_planned===54,"original54 comparison count preserved");
 const beforeBlocks=old.driver.split(/(?=^(?:def |class ))/m),afterBlocks=driver.split(/(?=^(?:def |class ))/m),unchanged=[];
 need(beforeBlocks.length===afterBlocks.length,"all top-level definitions preserved");
 for(let i=0;i<beforeBlocks.length;i++){const name=(beforeBlocks[i].match(/^(?:def|class) ([A-Za-z_]\w*)/m)||[])[1]||"preamble";if(name!=="child"){need(beforeBlocks[i]===afterBlocks[i],"complete unchanged "+name);unchanged.push({name,identity:H.identity(beforeBlocks[i])});}}
 return {schema:"heptatorch.permute-gradient-version.return-json-repair-return.v1",status:"SOURCE_REPAIR_READY_ACTUAL_NATIVE_PENDING",baseline_commit:I.baseline_commit,
 actual_failure_packet:I.actual_failure_packet,actual_token_audit:I.actual_token_audit,physical_common:I.physical_common,
 outputs,complete_unchanged_top_level_blocks:unchanged,checks,check_count:checks.length,
 limits:{actual_Hosted_JavaScript_source_replay:true,actual_CPython:false,actual_native:false,actual_Torch:false,
 original54_comparator_modified:false,pressure16_suite_or_comparator_modified:false,original_observations_deleted:false,
 numeric_or_address_normalization:false,old_run_failure_reclassified:false,mean_driver_modified:false,branch_ref_modified:false}};
}
