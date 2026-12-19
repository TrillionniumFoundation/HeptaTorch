function review3884OriginalAdam16(I,R,N,U){
"use strict";
const checks=[], id=x=>U.identity(x);
const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
function need(v,label){if(!v)throw Error(label);checks.push({label,ok:true});}
function hit(s,t,label){need(s.includes(t),label);}
function fn(s,name){const re=new RegExp("^def "+name+"\\(","gm");let m=re.exec(s);need(m!==null&&!re.exec(s),"one complete top-level definition "+name);const start=m.index,tail=s.slice(start);const next=/\n(?:def |if __name__)/.exec(tail.slice(1));return next?tail.slice(0,next.index+1):tail;}
function inverse(raw,edits,coordinate){let s=raw;for(const e of [...edits].reverse()){need(e.occurrences===1&&e.positions.length===1,"one exact source context for each coordinate edit");if(coordinate){const p=e.positions[0];need(s.slice(p,p+e.after.length)===e.after,"coordinate inverse full context");s=s.slice(0,p)+e.before+s.slice(p+e.after.length);}else{need(s.split(e.after).length===2,"global inverse unique full context");s=s.replace(e.after,e.before);}}return s;}
function jsonLiteral(s,needle){const p=s.indexOf(needle);need(p>=0&&s.indexOf(needle,p+1)<0,"one fixed literal "+needle);const start=p+needle.length;let q=start,depth=0,str=false,esc=false;for(;q<s.length;q++){let c=s[q];if(str){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')str=false;}else if(c==='"')str=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0){q++;break;}}return JSON.parse(s.slice(start,q));}
const files=R.complete_all_application_files,old=JSON.parse(I.old_contract),base=JSON.parse(I.current_contract),native=JSON.parse(I.native_contract);
const c=JSON.parse(files["contract.json"]),sub=JSON.parse(files["original16/contract.json"]),ext=JSON.parse(files["original16-source-provenance.json"]);
const ns="tests/main3884_step64_public16x2_v1",nn="tools/current_runtime/main3884_step64_native_v1";
need(R.status==="PASS_SOURCE_ASSEMBLY_ONLY"&&R.actual_application_qualification==="PENDING"&&!R.Python_executed&&!R.native_executed&&!R.Torch_executed,"assembly remains source only");
need(same(c.source,{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"})&&same(c.source,native.candidate),"fixed complete3884 source");
need(same(c.Owner_source,base.Owner_source)&&same(c.Owner_source,native.Owner_source)&&native.functions===3884&&native.units===63,"full original3884 Owner and63 units remain");
for(const [name,raw] of Object.entries(I.old_files))need(same(id(raw),old.files[name]),"complete original16 before "+name);
for(const [name,raw] of Object.entries(I.current_files))need(same(id(raw),base.local_inputs[name]),"complete original32 before "+name);
need(Object.keys(old.files).length===23&&Object.keys(base.local_inputs).length===26,"complete fixed original input populations");
for(const [name,raw] of Object.entries(N))need(same(id(raw),native.local_inputs[name]),"actual current native interface source "+name);
need(Object.keys(c.local_inputs).length===52&&Object.keys(files).length===53,"complete new52 local inputs plus contract");
need(same(Object.keys(c.local_inputs).sort(),Object.keys(files).filter(x=>x!=="contract.json").sort()),"no missing or additional unpinned current application file");
for(const [name,pin] of Object.entries(c.local_inputs))need(same(pin,id(files[name])),"exact complete current52 pin "+name);
need(Object.keys(sub.files).length===23&&same(Object.keys(sub.files),Object.keys(old.files)),"all original23 local roles retained");
for(const [name,pin]of Object.entries(sub.files))need(same(pin,id(files["original16/"+name])),"exact original16 staged pin "+name);
need(same(sub.native_contract,id(I.native_contract))&&same(sub.native_contract,c.native_producer.contract)&&sub.native_namespace===nn,"one complete native contract for both application cohorts");
need(Object.keys(sub.native_producer_files).length===Object.keys(native.local_inputs).length+1,"complete native producer pin census");
for(const [name,pin]of Object.entries(native.local_inputs))need(same(sub.native_producer_files[nn+"/"+name],pin),"entire native input pin retained "+name);
need(same(sub.native_producer_files[nn+"/contract.json"],id(I.native_contract)),"native contract itself is pinned");
need(!Object.keys(native.repository_inputs).some(x=>x.startsWith(ns+"/")),"unchanged native contract has no application dependency cycle");
need(same(sub.actual_source_preflight,native.source_preflight_actual_receipt)&&sub.actual_runtime_image===null,"actual source preflight is retained without inheriting a runtime image");
const changedOld=new Set(["native.py","build_admission.py","controller.py","archive.py","README.md"]);
for(const [name,raw]of Object.entries(I.old_files))if(!changedOld.has(name))need(files["original16/"+name]===raw,"entire original16 file preserved "+name);
const changedCurrent=new Set(["controller.py","check_source.py","README.md"]);
for(const [name,raw]of Object.entries(I.current_files))if(!changedCurrent.has(name))need(files[name]===raw,"entire existing32 file preserved "+name);
need(fn(files["original16/native.py"],"observe")===fn(I.old_files["native.py"],"observe"),"complete original16 native observer and lazy-step dtype assertion unchanged");
for(const name of ["compare.py","public_wire.py","run_native.py","cases.json","basis-resource.py","basis-supervisor.py"])need(files["original16/"+name]===I.old_files[name],"whole original comparison wire and resource boundary "+name);
need(Object.keys(old.reference_observed_files).length===7&&Object.keys(old.files).filter(n=>n.startsWith("reference-source/")).length===5,"all seven complete historical observations and five complete reference sources");
for(const [name,pin]of Object.entries(old.reference_observed_files))need(same(id(files["original16/reference-observed/"+name]),pin),"entire historical original report "+name);
for(const [name,pin]of Object.entries(old.files).filter(([n])=>n.startsWith("reference-source/")))need(same(id(files["original16/"+name]),pin),"entire original reference source "+name);
need(same(id(files["original16/reference-observed/actual-provenance/adam-default-step-report.json"]),old.fixed_reference),"entire original mathematical reference");
for(const key of ["reference_observed_files","fixed_reference","fixed_case_source","original_reference_source_commit","original_reference_files","original_observer","original_strict_reader","original_wire","original_resource_runner","staged_source_map","comparison","original_resource_limits","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","current_controller_outer_phase_timeout_seconds","planned_per_image","planned_images","planned_native_case_processes","planned_actual_reference_processes"])need(same(sub[key],old[key]),"original16 contract predicate unchanged "+key);
for(const key of Object.keys(base))if(!["local_inputs"].includes(key))need(same(c[key],base[key]),"all existing32 contract fields unchanged "+key);
need(same(ext.complete_original_contract,I.old_contract)&&same(ext.original_contract_identity,id(I.old_contract)),"whole original16 contract included without rewriting");
need(same(ext.complete_original_file_bindings,I.old_origins),"all original source blob origins retained");
need(same(Object.keys(ext.changed_existing_sources).sort(),["check_source.py","controller.py"]),"exact two existing source adapters");
const oldDerived=JSON.parse(I.current_files["source-provenance.json"]).complete_derived_files;
for(const row of oldDerived){
 let active=files[row.name];
 if(ext.changed_existing_sources[row.name]){const extra=ext.changed_existing_sources[row.name];need(active===extra.complete_after,"current extension complete after "+row.name);active=inverse(active,extra.edits,false);}
 need(active===row.complete_after,"existing original source derivation remains exact "+row.name);
}
const expectEdits={"original16/build_admission.py":8,"original16/native.py":3,"original16/controller.py":5,"original16/archive.py":2,"original16/README.md":1,"controller.py":6,"check_source.py":2,"README.md":1,".github/workflows/hia-main3884-step64-native.yml":5};
need(same(Object.keys(expectEdits).sort(),R.complete_source_edits.map(x=>x.name).sort()),"whole precise source edit population");
let edits=0;
for(const row of R.complete_source_edits){
 need(row.edits.length===expectEdits[row.name],"exact edit count "+row.name);
 need(same(id(row.complete_before),row.before_identity)&&same(id(row.complete_after),row.after_identity),"whole before and after source identity "+row.name);
 const prior=row.name.startsWith("original16/")?I.old_files[row.name.slice(11)]:row.name.startsWith(".github/")?I.workflow:I.current_files[row.name];
 need(row.complete_before===prior,"edit starts from exact published complete source "+row.name);
 const actual=row.name.startsWith(".github/")?R.complete_workflow:files[row.name];
 need(row.complete_after===actual,"edit ends at exact candidate complete source "+row.name);
 let current=row.complete_before;
 for(const e of row.edits){
  need(same(id(current),e.before_source),"whole edit before identity");
  need(current.split(e.before).length===e.occurrences+1,"whole edit exact before population");
  need(e.positions.every((p,k)=>current.slice(p,p+e.before.length)===e.before&&U.utf8(current.slice(0,p)).length===e.byte_offsets[k]),"full source coordinate and byte offset");
  current=current.split(e.before).join(e.after);need(same(id(current),e.after_source),"whole edit after identity");edits++;
 }
 need(current===row.complete_after&&inverse(current,row.edits,false)===row.complete_before&&inverse(current,row.edits,true)===row.complete_before,"full forward and two independent inverses "+row.name);
}
const op=JSON.parse(files["original16/cases.json"]);
need(op.expected_case_count===16&&op.cases.length===16&&op.expected_cycle_count===128&&op.expected_snapshot_count===3104,"complete old16 fixture population");
need(op.cases.every(x=>x.parameters.every(p=>p.dtype===0)),"original16 parameters all F32");
need(same(op.comparison,c.comparison)&&same(op.comparison,sub.comparison)&&op.comparison.signed_zero_exact===true&&op.comparison.f32_tolerance===0&&op.comparison.f64_tolerance===0,"no expected dtype, tolerance or signed-zero relaxation");
need(same(op.public_tensor_fields,c.public_fields)&&same([...op.original_tensor_fields].sort(),[...c.archived_reference_fields].sort()),"all twelve public and fourteen archived fields preserved");
const p=old.planned_per_image,one={cases:p.cases,cycles:p.cycles,snapshots:p.snapshots,fields:p.field_comparisons,frames:p.public_frames};
for(const [name,q]of Object.entries(base.profiles)){
 const plan=JSON.parse(files[name+"/cases.json"]);need(plan.cases.length===q.case_count&&plan.cases.every(x=>x.parameters.every(p=>p.dtype===4)),"original F64-parameter cohort "+name);
 for(const key of Object.keys(one))one[key]+=q[{cases:"case_count",cycles:"cycle_count",snapshots:"snapshot_count",fields:"snapshot_count",frames:"frame_count"}[key]]*(key==="fields"?12:1);
}
const both=Object.fromEntries(Object.entries(one).map(([k,v])=>[k,v*2]));
need(same(one,c.combined_expected_populations.per_image)&&same(both,c.combined_expected_populations.both_images),"independently sum all three original cohorts");
need(c.combined_expected_populations.independent_native_case_processes===96&&c.combined_expected_populations.runtime_compiler_linker_children===128&&c.combined_expected_populations.separate_fresh_linker_children===8,"new application count and unchanged native child boundaries");
const b=files["original16/build_admission.py"],ctl=files["original16/controller.py"],outer=files["controller.py"],arch=files["original16/archive.py"],helper=files["original16_source.py"],cs=files["check_source.py"];
need(!b.includes("c55d5622")&&!b.includes("functions\"]==3777")&&!b.includes("MAIN3777_ADAM_ORDER"),"no stale active source/count/status in full original cold reader");
hit(b,"COMMON = "+JSON.stringify(native.local_inputs["common.py"]),"whole actual common identity");
hit(b,'NAMESPACE = "'+nn+'"',"actual current native namespace");
for(const [name,args]of [["originals","inputs, base, contract"],["bind","admission, base, contract"],["check_partition","directory, contract, proof, candidate"]])need(fn(N["source.py"],name).startsWith("def "+name+"("+args+"):")||name==="originals"&&fn(N["source.py"],name).startsWith("def originals(inputs, base, contract):"),"actual current source API "+name);
for(const field of ['complete_partition=dict(current=dict(complete_original_source_check=source_fields))','return proof, binding'])hit(N["source.py"],field,"current source proof interface "+field);
for(const field of ['proof["complete_partition"]["current"]["complete_original_source_check"]','source.bind(build_root/"admission",base,contract)','source.check_partition(source_dir,contract,proof,candidate)','original.check_native(native_dir,contract)','cold.check_native_arguments(native_dir,reports[side],contract)','linker.rebind(build_root,base,upstream,contract)'])hit(b,field,"entire cold API call "+field);
for(const status of ["PASS_COMPLETE_MAIN3884_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY","PASS_EXACT_MAIN3884_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"])need(b.includes(status)&&(N["run.py"]+N["cold.py"]).includes(status),"current actual producer status "+status);
for(const marker of ['tuple(row["phase"] for row in registry["phases"])==run.NORMAL','registry["context"]==current_context','row["argv"]==run.command(row["phase"],build_root,base,upstream,contract)','row["timeout_seconds"]==1800','snapshots==actual["physical_build_files"]','partitions==actual["complete_partition_files"]','len(comparisons)==130','actual["application_compiler_linker_children"]==128','actual["separately_recorded_fresh_linker_children"]==8','(lf["stat"]["st_dev"],lf["stat"]["st_ino"])!=(rf["stat"]["st_dev"],rf["stat"]["st_ino"])','facts=inputs.finish()'])hit(b,marker,"full preserved native predicate "+marker);
for(const marker of ['if config["native_binding_pending"] is False:','pin(registry_raw)==config["production"]["resource_report"]','pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"]','outer_context=config["outer_workflow_context"]','(not current_context or current_context==outer_context)','current_context=outer_context'])hit(b,marker,"inner stripped-environment context bridge preserved "+marker);
hit(ctl,'outer_workflow_context=binding["actual_workflow_context"]',"outer complete context placed into exact production binding");
hit(ctl,'write(source/"native/production-binding.json",encoded(config))',"whole binding is staged");
hit(ctl,'native_files={str(path.relative_to(source/"native")):C.identity(C.read(path)[0])',"whole config included in native manifest");
hit(ctl,'source_files={str(path.relative_to(source)):C.identity(C.read(path)[0])',"whole config included in complete source manifest");
hit(ctl,'output==gate/"applications/step16x2/original-adam16"',"one exact new output subtree");
need(ctl.includes("ROOT=HERE.parents[2]")&&ctl.includes('HERE==producer/"'+ns+'/original16"'),"new directory depth and producer root exact");
for(const marker of ['for side in ("a","b"):','except BaseException as error:','C.write_new(side_root/"failure.txt",traceback.format_exc().encode())','C.save(side_root/"result.json",result);C.save(output/"run.json",report)','need(B.verify(gate,producer,config)==binding','(16,128,3104,12512)','joined["counters"]["field_comparisons"]==37248','joined["public_fields_compared"]==12 and joined["reference_original_fields_archived"]==14'])hit(ctl,marker,"complete original16 independent side attempt "+marker);
hit(outer,I.hook,"whole authored in-process original16 hook");
need(outer.indexOf('for side in ("a","b"):')<outer.indexOf(I.hook)&&outer.indexOf(I.hook)<outer.indexOf('step3884_final_whole_cold_rebind'),"new original16 follows old four attempts and precedes complete final rebind");
need((I.hook.match(/previous_argv=sys\.argv/g)||[]).length===2&&(I.hook.match(/finally:sys\.argv=previous_argv/g)||[]).length===2,"both in-process calls restore argv in finally");
need(I.hook.includes('extension["controller_returncode"]=E.main()')&&!I.hook.includes("subprocess")&&!I.hook.includes("P.execute"),"outer controller keeps full workflow context in same process");
for(const marker of ['finally:\n            if (original16/"run.json").is_file():','A.main()','extension["archive_failure"]=traceback.format_exc()','extension["status"]="FAIL_RETAINED"','original_result["actual_native"]==binding["images"]["a"]["identity"]==binding["images"]["b"]["identity"]','original_result["source"]==G.SOURCE','original_result["original_fixed_reference"]==c["original_adam16_replay"]["fixed_reference"]','original_result["historical_reference_reexecuted"] is False','original_result["runtime_image_inherited"] is False'])hit(I.hook,marker,"new control/identity/failure branch "+marker);
for(const marker of ['and report["original_adam16"]["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_PAIR"','totals==c["expected_populations"]["both_images"]','totals==c["combined_expected_populations"]["both_images"]','report["actual_original_step32_populations"]=dict(totals)','initial_binding=dict(binding);initial_binding.pop("outer_context_input")','final_binding==initial_binding'])hit(outer,marker,"all-cohort conjunction and final custody "+marker);
need(inverse(outer,R.complete_source_edits.find(x=>x.name==="controller.py").edits,false)===I.current_files["controller.py"],"old control flow complete inverse beyond added branch");
need(inverse(arch,R.complete_source_edits.find(x=>x.name==="original16/archive.py").edits,false)===I.old_files["archive.py"],"all original archive modes/bytes/EOF readback preserved");
hit(arch,'root,output=args.root.absolute(),args.output.absolute()',"original archive roots are explicit");
hit(arch,'not output.is_relative_to(root)\n         and not root.is_relative_to(output)',"subarchive remains disjoint from its raw subtree");
hit(N["archive.py"],'rglob',"unchanged native archive has recursive whole-root traversal");
for(const marker of ['actual=invert(actual,extra["edits"])','apply(row["complete_before"],row["edits"])==actual','invert(actual,row["edits"])==row["complete_before"]','original16_source=E.admit(HERE,G,c,inputs,check,extension)'])hit(cs,marker,"source checker complete layered derivation "+marker);
for(const marker of ['profile["native_contract"]==c["native_producer"]["contract"]','profile["fixed_case_source"]==original["fixed_case_source"]','profile["fixed_reference"]==original["fixed_reference"]','observe(original_native["complete_before"])==observe(original_native["complete_after"])','profile["actual_runtime_image"] is None','profile["actual_Torch_reexecuted"] is False'])hit(helper,marker,"source helper exact original scope "+marker);
const oldSteps=I.workflow.split(/^      -\s*$/m),newSteps=R.complete_workflow.split(/^      -\s*$/m);
need(oldSteps.length===19&&newSteps.length===19,"exact18 workflow steps");
const changedSteps=[];for(let i=1;i<oldSteps.length;i++){if(oldSteps[i]!==newSteps[i])changedSteps.push(i-1);else need(oldSteps[i]===newSteps[i],"complete unchanged workflow step "+(i-1));}
need(same(changedSteps,[4,12]),"only pin-admission and application step bodies changed");
const oldPins=jsonLiteral(oldSteps[5],"          pins = "),newPins=jsonLiteral(newSteps[5],"          pins = ");
need(Object.keys(newPins).length===254&&Object.keys(oldPins).length===R.original_workflow_pin_count,"complete first pin population");
for(const [path,pin]of Object.entries(oldPins)){if(!path.startsWith(ns+"/"))need(same(newPins[path],pin),"unchanged full native/source/tool input "+path);}
for(const [name,raw]of Object.entries(files))need(same(newPins[ns+"/"+name],id(raw)),"new complete workflow local pin "+name);
need(newSteps[6]===oldSteps[6]&&newSteps[6].includes("135"),"entire135 historical pin step unchanged");
for(const index of [6,7,8,9,10,11,13,14,15,16,17])need(oldSteps[index+1]===newSteps[index+1],"original native phase/custody/archive/upload control retained "+index);
need(newSteps[13].includes('--contract-sha256 '+id(files["contract.json"]).sha256)&&newSteps[13].includes("always() && steps.cold.outcome == 'success' && steps.historical.outcome == 'success'"),"new whole application contract and original conditional gate");
need(R.complete_workflow.includes("timeout-minutes: 360")&&R.complete_workflow.includes('applications/step16x2'),"original global runtime and output namespace preserved");
need(same(Object.keys(R.complete_production_changes).sort(),[...Object.keys(files).filter(n=>n==="contract.json"||I.current_files[n]!==files[n]).map(n=>ns+"/"+n),".github/workflows/hia-main3884-step64-native.yml"].sort()),"exact production delta roster coverage");
need(Object.keys(R.complete_production_changes).length===31,"31 complete additive production files");
return {schema:"heptatorch.main3884.original16.complete-interface-source-review.v1",status:"PASS_SOURCE_INTERFACE_ONLY",check_count:checks.length,checks,complete_input_identity:id(JSON.stringify(I)),generator_result_identity:id(JSON.stringify(R)),native_interface_inputs:Object.fromEntries(Object.entries(N).map(([k,v])=>[k,id(v)])),complete_source_edits:edits,preserved_original16_files:23,preserved_current_parent_local_files:26,final_application_local_files:52,workflow_steps:18,workflow_complete_pins:254,whole_case_source_identities:{original16:id(files["original16/cases.json"]),f32step16:id(files["f32step16/cases.json"]),f64step16:id(files["f64step16/cases.json"])},expected_per_image:one,expected_both_images:both,complete_new_native_contract:id(I.native_contract),current_native_source_unchanged:true,all_original_numeric_gates_preserved:true,actual_current_image_inherited:false,historical_reference_reexecuted:false,original_c55d_failure_reclassified:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_new_original16_qualification:"PENDING"};
}