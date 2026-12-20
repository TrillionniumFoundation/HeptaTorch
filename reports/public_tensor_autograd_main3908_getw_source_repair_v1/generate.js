function generateAutograd3908GetwSourceRepair(input,U){
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw new Error("getw source generation: "+label);checks.push({label,pass:true});}
const J=x=>JSON.stringify(x,null,2)+"\n";
const cp=x=>JSON.parse(JSON.stringify(x));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sources=input.complete_sources;
for(const [role,pin]of Object.entries(input.source_pins)){
 need(typeof sources[role]==="string","whole input "+role);
 need(same(U.identity(sources[role]),{bytes:pin.bytes,sha256:pin.sha256}),"whole fixed identity "+role);
}
const oldPlan=JSON.parse(sources.old_plan),plan=JSON.parse(sources.new_plan),abi=JSON.parse(sources.abi),core=JSON.parse(sources.core),oldABI=JSON.parse(core.complete_parent_ABI),contract=JSON.parse(sources.contract),record=JSON.parse(sources.lineage_record),failure=JSON.parse(sources.complete_failure);
need(J(contract)===sources.contract&&J(record)===sources.lineage_record,"exact JSON roundtrip of only mutated original records");
need(failure.status==="FAIL_ACTUAL_SOURCE_LINEAGE_KEYERROR_GETW"&&failure.original_failure_reclassified===false,"retain exact actual failure");
need(failure.complete_original_log.sha256===input.source_pins.log.sha256&&sources.log.includes("KeyError: 'getw'"),"whole original failure log binding");
const oldRows=Object.fromEntries(oldABI.complete_selected_functions.map(x=>[x.name,x]));
const newRows=Object.fromEntries(abi.complete_selected_functions.map(x=>[x.name,x]));
need(Object.keys(oldRows).length===204&&Object.keys(newRows).length===221&&!oldRows.getw&&!newRows.getw,"actual two selected domains omit getw");
function provider(p,raw,label){
 const rows=p.unit_roster.map((row,ordinal)=>({row,ordinal})).filter(x=>x.row.exports.includes("getw"));
 need(rows.length===1&&rows[0].ordinal===5,"unique exported provider "+label);
 const{row,ordinal}=rows[0],storage=p.unit_storage_receipts[ordinal];
 need(same(row.source,U.identity(raw)),"whole provider unit "+label);
 need(/^[\x00-\x7f]*$/.test(raw),"ASCII exact byte offsets "+label);
 need(raw.startsWith("hia-asm.v1 hepta.hia.program.v8 "+row.name+"\nexports("+row.exports.join(",")+")\n"),"whole header and exports "+label);
 const defs=[...raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n/gm)].map(x=>x[1]);
 need(same(defs,row.complete_defined_function_order)&&defs.length===row.functions,"whole definition order "+label);
 const matches=[...raw.matchAll(/^fn getw\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n/gm)];
 need(matches.length===1,"single complete getw definition "+label);
 const m=matches[0],body=m[0];
 need(body.startsWith("fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"),"exact typed header "+label);
 need(body.endsWith("end\n")&&same([...body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(x=>x[1]),["object_address"]),"whole call list "+label);
 need(storage.ordinal===ordinal&&storage.name===row.name&&storage.path===row.path&&storage.bytes===row.source.bytes&&storage.sha256===row.source.sha256&&storage.whole_readback===true,"complete fixed storage "+label);
 return{row,ordinal,storage,offset:m.index,body};
}
const a=provider(oldPlan,sources.old_unit,"original"),b=provider(plan,sources.new_unit,"current");
need(a.offset===3427&&b.offset===5418&&a.body===b.body,"both exact source offsets and equal complete body");
const body=U.identity(a.body);
need(body.bytes===809&&body.sha256==="ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a","fixed whole809 getw");
need(same(oldPlan.source,oldABI.source)&&same(plan.source,abi.source)&&same(abi.source,contract.source),"all source identities tied to the original ABI and current contract");
const rewrites=abi.current3908_rebinding.complete_forwarder_target_inverse;
let sites=0;
for(const r of rewrites){
 const cur=newRows[r.name].body,previous=oldRows[r.name].body;
 const ms=[...cur.matchAll(/\{"function":"(main3884calls_getw_[0-9]+)"\}/g)];
 need(same(ms.map(m=>({offset:m.index+1,forwarder:m[1]})),r.replacements),"whole326 coordinate subset "+r.name);
 const restored=cur.replace(/(\{"function":")main3884calls_getw_[0-9]+("\})/g,"$1getw$2");
 need(restored===previous,"exact complete prior HIA body "+r.name);
 sites+=ms.length;
}
need(rewrites.length===31&&sites===326,"all31 bodies and326 original sites preserved");
const base="tools/public_tensor_autograd_main3908_frontend_v1",test="tests/public_tensor_autograd_main3908_frontend_v1";
const paths={lineage:test+"/source_lineage.py",check:test+"/check.py",lineage_record:base+"/source-derivations.json",contract:base+"/contract.json",workflow:".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",binding:base+"/getw-provider-sources.json",controls:test+"/getw_source_controls.py"};
const before={};for(const k of ["lineage","check","lineage_record","contract","workflow"])before[paths[k]]=sources[k];
const after={},edits={};
function edit(path,raw,old,next,label){
 const at=raw.indexOf(old);need(at>=0&&raw.indexOf(old,at+Math.max(1,old.length))<0,"unique exact edit "+label);
 const entry={offset:at,before:old,after:next,label};
 (edits[path]??=[]).push(entry);
 return raw.slice(0,at)+next+raw.slice(at+old.length);
}
const oldSignature="def bind(c, root, package, contract, current_abi, current_api, current_spec):\n";
const newSignature="def bind(c, root, package, contract, current_abi, current_api, current_spec,\n         native, source_plan, inputs):\n";
let lin=edit(paths.lineage,sources.lineage,oldSignature,input.complete_helpers_source+newSignature,"complete provider helpers and explicit actual native inputs");
const oldCondition='    c.need(sites == 326 and new_rows["getw"]["body"] == old_rows["getw"]["body"],\n           "all326 exact substitutions reach unchanged getw")\n';
const newCondition='    getw = bind_getw_providers(c, root, native, inputs, contract, source_plan,\n        current_spec, original_abi, current_abi)\n    c.need(sites == 326 and getw["current_body"] == getw["original_body"],\n           "all326 exact substitutions reach unchanged getw")\n';
lin=edit(paths.lineage,lin,oldCondition,newCondition,"replace missing selected lookup with entire actual provider binding");
lin=edit(paths.lineage,lin,"            whole_forwarders=13, dispatch_wrappers=4, whole_original_entry_recovered=True,\n","            whole_forwarders=13, dispatch_wrappers=4, whole_original_entry_recovered=True,\n            getw_source_binding=getw[\"admission\"],\n","full provider admission without changing any existing gate");
after[paths.lineage]=lin;
const oldCall="    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec)\n";
const newCall="    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec,\n        native, source_plan, inputs)\n";
after[paths.check]=edit(paths.check,sources.check,oldCall,newCall,"pass existing checked source plan native root and input custody");
const oldPath="tests/public_tensor_autograd_frontend_v1/check.py";
const rebind=record.current3908_integration.complete_file_rebindings[oldPath];
need(rebind.path===paths.check&&rebind.complete_current===sources.check&&same(rebind.current_identity,U.identity(sources.check)),"full prior check beforeimage inside original21 derivations");
const former=cp(rebind);
rebind.complete_current=after[paths.check];rebind.current_identity=U.identity(after[paths.check]);rebind.complete_edits.push(cp(edits[paths.check][0]));
need(Object.keys(record.current3908_integration.complete_file_rebindings).length===21,"keep all21 source derivations");
const nextRecord=J(record);
function delta(path,old,next,label){
 let p=0;while(p<old.length&&p<next.length&&old[p]===next[p])p++;
 let q=0;while(q<old.length-p&&q<next.length-p&&old[old.length-1-q]===next[next.length-1-q])q++;
 const row={offset:p,before:old.slice(p,old.length-q),after:next.slice(p,next.length-q),label};
 edits[path]=[row];return next;
}
after[paths.lineage_record]=delta(paths.lineage_record,sources.lineage_record,nextRecord,"only original21 check binding appends the exact current call edit");
const binding={schema:"heptatorch.public.autograd.main3908-getw-providers.v1",
 ABI:[["mutbuf","u64"],["u64"],["read","trap","write"]],body,
 original:{source:oldPlan.source,source_plan_identity:U.identity(sources.old_plan),complete_source_plan:sources.old_plan,unit:a.row,ordinal:a.ordinal,storage:a.storage,module_blob:input.source_pins.old_unit.blob_sha,offset:a.offset,complete_unit:sources.old_unit},
 current:{source:plan.source,source_plan_identity:U.identity(sources.new_plan),unit:b.row,ordinal:b.ordinal,storage:b.storage,module_blob:input.source_pins.new_unit.blob_sha,offset:b.offset,repository_path:"tools/current_runtime/main3884_call_forwarders_source_v1/"+b.row.path},
 whole_original_getw_body_unchanged:true,selected204_or221_rows_changed:false,actual_HIA_executed:false,full_frontend_qualified:false};
after[paths.binding]=J(binding);after[paths.controls]=input.complete_controls_source;
for(const p of [paths.lineage,paths.check,paths.lineage_record,paths.binding,paths.controls])contract.production_files[p]=U.identity(after[p]);
contract.source_derivations=U.identity(after[paths.lineage_record]);
contract.getw_provider_source_repair={original_failed_run:50575879140,original_failed_source:"09dd262bf2e7c52c9fb3df3b7fc08a27fa782ffb",original_failure_report:input.source_pins.complete_failure,original_failure_reclassified:false,binding_file:paths.binding,current_provider_path:binding.current.repository_path,original_selected_interfaces:204,current_selected_interfaces:221,exact_forwarded_calls:326,whole_original_provider_body:body,controls:paths.controls,controls_actual_execution:"PENDING_CI",HIA_modified:false,canonical_matmul_route_modified:false};
after[paths.contract]=delta(paths.contract,sources.contract,J(contract),"only complete repaired source pins and explicit source-only repair facts");
let wf=sources.workflow;
const pinPrefix="          pins = ";
const pinLine=wf.split("\n").find(x=>x.startsWith(pinPrefix)&&x.includes('"'+paths.lineage+'"'));
need(typeof pinLine==="string","exact original autograd whole source pin map");
const oldPins=JSON.parse(pinLine.slice(pinPrefix.length));
need(Object.keys(oldPins).length===41&&same(oldPins[paths.lineage],U.identity(sources.lineage))&&same(oldPins[paths.check],U.identity(sources.check))&&same(oldPins[paths.contract],U.identity(sources.contract)),"original41 whole workflow pins");
for(const[p,raw]of Object.entries(after))oldPins[p]=U.identity(raw);
const newPinLine=pinPrefix+JSON.stringify(oldPins);
wf=edit(paths.workflow,wf,pinLine,newPinLine,"update all affected autograd source and contract pins exactly once");
const oldCmd="          python3.12 -I -S -B .tensor-source/tests/public_tensor_autograd_main3908_frontend_v1/check.py \\\n";
const newCmd="          python3.12 -I -S -B .tensor-source/tests/public_tensor_autograd_main3908_frontend_v1/getw_source_controls.py \\\n            --native-producer \"$GITHUB_WORKSPACE/.tensor-native\" \\\n            --output \"$RUNNER_TEMP/hia-public-tensor-autograd-main3908/getw-source-controls.json\"\n"+oldCmd;
wf=edit(paths.workflow,wf,oldCmd,newCmd,"run complete source regression in the existing source step before native");
after[paths.workflow]=wf;
need(same(sources.workflow.split("\n").filter(x=>/^      - /.test(x)),wf.split("\n").filter(x=>/^      - /.test(x))),"all existing workflow steps and order unchanged");
for(const[path,rows]of Object.entries(edits)){
 let f=before[path];
 for(const e of rows){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward edit coordinate "+path+" "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
 need(f===after[path],"full forward bytes "+path);
 let inv=after[path];
 for(const e of [...rows].reverse()){need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"inverse edit coordinate "+path+" "+e.label);inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);}
 need(inv===before[path],"full exact prior production recovered "+path);
}
const changedPrior=Object.keys(before);need(changedPrior.length===5&&Object.keys(after).length===7,"five existing production changes plus two new source-only files");
for(const[p,id]of Object.entries(JSON.parse(sources.contract).production_files)){
 if(!after[p])need(same(id,contract.production_files[p]),"unmodified production pin "+p);
}
const currentRows={};for(const[p,raw]of Object.entries(after))currentRows[p]=U.identity(raw);
return{schema:"heptatorch.public.autograd.main3908-getw-source-repair-generated.v1",
status:"PASS_SOURCE_DERIVATION_ONLY_ACTUAL_CPYTHON_PENDING",complete_production_files:after,complete_edits:edits,
complete_before_identities:Object.fromEntries(Object.entries(before).map(([p,r])=>[p,U.identity(r)])),
complete_after_identities:currentRows,new_paths:[paths.binding,paths.controls],complete_original21_check_before:former,
source_findings:{original_selected204_contains_getw:false,current_selected221_contains_getw:false,original_provider_ordinal:a.ordinal,current_provider_ordinal:b.ordinal,original_offset:a.offset,current_offset:b.offset,whole_body:body,complete_original_getw:a.body,complete_current_getw:b.body,original_plan:U.identity(sources.old_plan),current_plan:U.identity(sources.new_plan),original_unit:U.identity(sources.old_unit),current_unit:U.identity(sources.new_unit),preserved31_bodies:rewrites.length,preserved326_sites:sites,whole_unit_selection_uses_export_not_private_RNG:true},
complete_checks:checks,checks:checks.length,original_failure_report:input.source_pins.complete_failure,original_failure_reclassified:false,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,full_frontend_qualified:false};
}