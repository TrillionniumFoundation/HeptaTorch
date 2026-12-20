function reviewAutograd3908GetwRepair(input,generated,U){
"use strict";
const out=[],eq=(a,b)=>a===b || (a!==null&&b!==null&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&(Array.isArray(a)?a.length===b.length&&a.every((v,i)=>eq(v,b[i])):Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&eq(a[k],b[k])))),J=x=>JSON.stringify(x,null,2)+"\n";
function ok(v,label,detail){if(!v)throw new Error("independent getw SOURCE review: "+label);out.push({label,pass:true,...(detail===undefined?{}:{detail})});}
const s=input.complete_sources,a=generated.complete_production_files,prefix="tools/public_tensor_autograd_main3908_frontend_v1",test="tests/public_tensor_autograd_main3908_frontend_v1",P={lineage:test+"/source_lineage.py",check:test+"/check.py",record:prefix+"/source-derivations.json",contract:prefix+"/contract.json",binding:prefix+"/getw-provider-sources.json",controls:test+"/getw_source_controls.py",wf:".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml"};
for(const[r,p]of Object.entries(input.source_pins))ok(eq(U.identity(s[r]),{bytes:p.bytes,sha256:p.sha256}),"complete original input "+r);
ok(eq(Object.keys(a).sort(),Object.values(P).sort()),"exact seven production outputs");
for(const[p,r]of Object.entries(a))ok(eq(U.identity(r),generated.complete_after_identities[p]),"complete generated output identity "+p);
const oldContract=JSON.parse(s.contract),contract=JSON.parse(a[P.contract]),oldRecord=JSON.parse(s.lineage_record),record=JSON.parse(a[P.record]),binding=JSON.parse(a[P.binding]),core=JSON.parse(s.core),oldABI=JSON.parse(core.complete_parent_ABI),abi=JSON.parse(s.abi),oldPlan=JSON.parse(s.old_plan),plan=JSON.parse(s.new_plan);
const oldRows=Object.fromEntries(oldABI.complete_selected_functions.map(x=>[x.name,x])),newRows=Object.fromEntries(abi.complete_selected_functions.map(x=>[x.name,x]));
ok(Object.keys(oldRows).length===204&&Object.keys(newRows).length===221&&!Object.hasOwn(oldRows,"getw")&&!Object.hasOwn(newRows,"getw"),"original real dictionary lookup has no provider row");
ok(s.lineage.includes('sites == 326 and new_rows["getw"]["body"] == old_rows["getw"]["body"]'),"actual original failed expression is retained");
const failure=JSON.parse(s.complete_failure);
ok(failure.primary_traceback.complete_original_lines.some(x=>x.includes("KeyError: 'getw'"))&&s.log.includes("KeyError: 'getw'"),"exact recorded original error and whole log");
ok(failure.prior_41_source_pins_console_pass_preserved===true&&failure.native_reference_stages_skipped===true&&failure.original_failure_reclassified===false,"original SOURCE failure and skipped actual gates not reclassified");
const def=(raw,name)=>[...raw.matchAll(new RegExp("^fn "+name+"\\([^\\n]*\\) -> \\([^\\n]*\\) effects\\([^\\n]*\\) entry\\([^\\n]*\\)\\n[\\s\\S]*?^end\\n","gm"))];
for(const [label,pl,raw,item,storageKey]of [["old",oldPlan,s.old_unit,binding.original,"blob"],["current",plan,s.new_unit,binding.current,"blob_sha"]]){
const providers=pl.unit_roster.map((r,i)=>({r,i})).filter(x=>x.r.exports.includes("getw"));
ok(providers.length===1&&providers[0].i===5,"unique exported provider "+label);
const row=providers[0].r;
ok(eq(row,item.unit)&&eq(pl.unit_storage_receipts[5],item.storage),"full original row and original storage "+label);
ok(eq(U.identity(raw),row.source)&&item.module_blob===pl.unit_storage_receipts[5][storageKey],"entire actual provider unit "+label);
ok(raw.split("\n")[0]==="hia-asm.v1 hepta.hia.program.v8 "+row.name&&raw.split("\n")[1]==="exports("+row.exports.join(",")+")","entire actual exports line "+label);
const defs=[...raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n/gm)].map(x=>x[1]);
ok(eq(defs,row.complete_defined_function_order)&&defs.length===65,"all65 provider definitions and original ordering "+label);
const m=def(raw,"getw");ok(m.length===1&&m[0].index===item.offset,"whole getw source offset "+label);
ok(eq(U.identity(m[0][0]),binding.body)&&m[0][0].startsWith("fn getw(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"),"809-byte full typed getw definition "+label);
ok(eq([...m[0][0].matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]),["object_address"]),"complete direct-call sequence "+label);
ok(eq(pl.source,item.source)&&eq(U.identity(pl.manifest_raw),pl.manifest_identity)&&eq(JSON.parse(pl.manifest_raw),pl.manifest),"complete plan and manifest join "+label);
ok(pl.manifest.runtime.sha256===pl.source.sha256&&pl.manifest.units[5].sha256===row.source.sha256,"manifest runtime and provider identity "+label);
}
ok(binding.original.complete_source_plan===s.old_plan&&binding.original.complete_unit===s.old_unit,"embedded old plan and old unit are complete original raw bytes");
ok(eq(binding.current.source_plan_identity,U.identity(s.new_plan))&&eq(binding.current.source,contract.source),"current provider is tied to current full fixed plan and source");
ok(def(s.old_unit,"getw")[0][0]===def(s.new_unit,"getw")[0][0],"no getw HIA source change");
ok(binding.original.offset===3427&&binding.current.offset===5418,"byte coordinates remain source-specific");
const forwarders=abi.current3908_rebinding.exact_transparent_forwarders;
ok(forwarders.length===13,"all13 original transparent forwarding definitions");
for(const f of forwarders){
 const r=newRows[f.name];ok(r.body.includes('{"function":"getw"}')&&eq(r.ABI,binding.ABI)&&eq(r.callees,["getw"]),"typed forwarder reaches complete provider "+f.name);
}
let count=0;
for(const r of abi.current3908_rebinding.complete_forwarder_target_inverse){
 const b=newRows[r.name].body, ms=[...b.matchAll(/\{"function":"(main3884calls_getw_[0-9]+)"\}/g)];
 ok(eq(ms.map(m=>({offset:m.index+1,forwarder:m[1]})),r.replacements),"all complete replacement coordinates "+r.name);
 ok(b.replace(/(\{"function":")main3884calls_getw_[0-9]+("\})/g,"$1getw$2")===oldRows[r.name].body,"whole original forwarded body "+r.name); count+=ms.length;
}
ok(count===326,"all326 sites retained without bypass");
for(const path of [P.lineage,P.check,P.record,P.contract,P.wf]){
 const role=path===P.lineage?"lineage":path===P.check?"check":path===P.record?"lineage_record":path===P.contract?"contract":"workflow";
 let text=s[role];
 for(const e of generated.complete_edits[path]){ok(text.slice(e.offset,e.offset+e.before.length)===e.before,"forward coordinate "+path);text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);}
 ok(text===a[path],"whole forward image "+path);
 for(const e of [...generated.complete_edits[path]].reverse()){ok(text.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+path);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
 ok(text===s[role],"whole original inverse image "+path);
}
ok(generated.complete_edits[P.check].length===1&&generated.complete_edits[P.lineage].length===3,"only actual check call plus three precise lineage edits");
ok(generated.complete_edits[P.check][0].before==="    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec)\n"&&a[P.check].includes("        native, source_plan, inputs)\n"),"real check call supplies previously loaded native plan and custody map");
ok(record.complete_parent_source_derivations===oldRecord.complete_parent_source_derivations&&eq(record.parent_source_derivations_identity,oldRecord.parent_source_derivations_identity),"whole historical source-derivations ancestor retained");
const rb=record.current3908_integration.complete_file_rebindings,ob=oldRecord.current3908_integration.complete_file_rebindings,checkKey="tests/public_tensor_autograd_frontend_v1/check.py";
ok(Object.keys(rb).length===21&&eq(Object.keys(rb),Object.keys(ob)),"all21 source derivations remain in their original order");
for(const k of Object.keys(rb)){
 if(k!==checkKey)ok(eq(rb[k],ob[k]),"untouched complete lineage row "+k);
 else{
 ok(rb[k].complete_parent===ob[k].complete_parent&&eq(rb[k].parent_identity,ob[k].parent_identity),"whole original check ancestor retained");
 ok(rb[k].complete_current===a[P.check]&&eq(rb[k].current_identity,U.identity(a[P.check])),"current check body and identity updated together");
 ok(eq(rb[k].complete_edits.slice(0,-1),ob[k].complete_edits)&&eq(rb[k].complete_edits.at(-1),generated.complete_edits[P.check][0]),"append one exact check edit after every original edit");
 }
}
for(const k of Object.keys(oldRecord.current3908_integration).filter(k=>k!=="complete_file_rebindings"))ok(eq(record.current3908_integration[k],oldRecord.current3908_integration[k]),"unchanged integration field "+k);
for(const k of Object.keys(oldContract).filter(k=>!["production_files","source_derivations"].includes(k)))ok(eq(contract[k],oldContract[k]),"original full contract field retained "+k);
ok(Object.keys(contract.production_files).length===42,"40 original production files plus2 source-only files");
for(const[p,v]of Object.entries(contract.production_files)){
 if(a[p])ok(eq(v,U.identity(a[p])),"current whole contract file pin "+p);
 else ok(eq(v,oldContract.production_files[p]),"unmodified whole contract file pin "+p);
}
ok(eq(contract.source_derivations,U.identity(a[P.record])),"full source-derivations contract pin");
ok(contract.getw_provider_source_repair.controls_actual_execution==="PENDING_CI"&&contract.getw_provider_source_repair.HIA_modified===false&&contract.getw_provider_source_repair.original_failure_reclassified===false,"new repair does not claim actual qualification");
const line=a[P.wf].split("\n").find(x=>x.startsWith("          pins = ")&&x.includes('"'+P.lineage+'"')),pins=JSON.parse(line.slice("          pins = ".length));
ok(Object.keys(pins).length===43,"42 production plus entire contract in original workflow pin map");
for(const[p,id]of Object.entries(contract.production_files))ok(eq(pins[p],id),"workflow complete production pin "+p);
ok(eq(pins[P.contract],U.identity(a[P.contract])),"whole new contract workflow pin");
const controlsCmd="python3.12 -I -S -B .tensor-source/"+P.controls+" \\",checkCmd="python3.12 -I -S -B .tensor-source/"+P.check+" \\";
ok(a[P.wf].indexOf(controlsCmd)>0&&a[P.wf].indexOf(controlsCmd)<a[P.wf].indexOf(checkCmd),"real controls run before original source check");
ok(eq(s.workflow.split("\n").filter(x=>/^      - /.test(x)),a[P.wf].split("\n").filter(x=>/^      - /.test(x))),"every original workflow step and order unchanged");
ok(a[P.wf].includes("tools/current_runtime/main3884_call_forwarders_source_v1\n"),"actual provider unit is in existing complete checkout");
const lin=a[P.lineage],ctrl=a[P.controls];
for(const token of ['type(raw) is bytes','raw.decode("ascii", "strict")','row["exports"].count("getw") == 1','"getw" not in row["imports"]','type(offset) is int','matches[0].start() == offset','plan["unit_roster"][ordinal] == row','storage == item["storage"]','c.whole(native / relative, item["unit"]["source"])','inputs[current_fact["path"]] = current_fact','sites == 326 and getw["current_body"] == getw["original_body"]'])ok(lin.includes(token),"actual Python provider guard "+token);
ok(!lin.includes('new_rows["getw"]')&&!lin.includes('old_rows["getw"]'),"failed selected-table lookup removed only from production");
ok(ctrl.includes('proof = lineage.bind(c, ROOT, package, contract, abi, api, spec, native, plan, inputs)')&&ctrl.includes('lineage.bind(c, ROOT, package, contract, shortened, api, spec, native, plan, inputs)'),"regression executes entire real bind positive and325-site refusal");
for(const token of ["original_selected_lookup_reproduces_KeyError","complete_actual_fixed_lineage_accepts","wrong_original_byte_offset","changed_body_even_after_recomputing_module_identity","changed_typed_result_header","CRLF_conversion_is_not_the_original_complete_unit","private_RNG_row_cannot_become_a_second_exported_provider","changed_original_storage_identity","changed_complete_current_plan_pin","changed_original_source_identity","missing_one_of_the_original326_sites"])ok(ctrl.includes('"'+token+'"'),"explicit actual-source control branch "+token);
ok(ctrl.includes("except ValueError as error:")&&ctrl.includes("required_reason in str(error)")&&ctrl.includes("complete_traceback=traceback.format_exc()")&&ctrl.includes("c.recheck(inputs)"),"precise source refusals full errors and original physical recheck");
ok(!/\b(?:subprocess|ctypes|torch|numpy)\b/.test(input.complete_helpers_source)&&!/\b(?:subprocess|ctypes|import torch|import numpy)\b/.test(ctrl),"no numerical/native/reference execution added");
return{schema:"heptatorch.public.autograd.main3908-getw-independent-source-review.v1",status:"PASS_COMPLETE_SOURCE_REPAIR_REVIEW_ONLY",checks:out.length,complete_checks:out,complete_after_identities:generated.complete_after_identities,old_failure_preserved:true,complete_old_and_current_provider_bodies_equal:true,original_interfaces:204,current_interfaces:221,all326_calls_preserved:true,original_getw_body:binding.body,actual_Python_controls_executed:false,actual_HIA_executed:false,actual_native_executed:false,actual_Torch_executed:false,full_frontend_qualified:false};
}