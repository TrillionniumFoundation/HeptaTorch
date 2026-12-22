"use strict";
function deriveJointSourceMetadata(I,B,U){
"use strict";
const checks=[],outputs=[],ledger=[],need=(x,l)=>{if(!x)throw Error(l);checks.push(l);},clone=x=>JSON.parse(JSON.stringify(x));
const compact=x=>JSON.stringify(x);
function sorted(x){if(Array.isArray(x))return x.map(sorted);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])]));return x;}
function encode(x,sort=false){return (JSON.stringify(sort?sorted(x):x,null,2)+"\n").replace(/[\u0080-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));}
function id(x){return U.identity(x);}
function pair(x){return{bytes:x.bytes,sha256:x.sha256};}
function pin(path,raw){return{path,...id(raw)};}
function put(role,path,raw,before){const p=pin(path,raw);outputs.push({role,pin:p,raw});if(before!==undefined)ledger.push({role,path,before:id(before),after:id(raw),kind:"whole-json-derived",complete_before:before,complete_after:raw});return p;}
function exact(raw,e){need(raw.split(e.before).length===2,"one literal: "+e.label);const after=raw.replace(e.before,e.after);need(after.split(e.after).length===2&&after.replace(e.after,e.before)===raw,"whole literal inverse: "+e.label);return after;}
for(const [role,p]of Object.entries(I.inputs)){need(typeof B[role]==="string"&&compact(id(B[role]))===compact({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole fixed input "+role);}
const C=JSON.parse(B.source),SI=JSON.parse(B.source_interface),P=JSON.parse(B.baseline_plan),K=JSON.parse(B.final_placement),R=JSON.parse(B.final_result),oldK=JSON.parse(B.baseline_placement);
need(R.status==="PASS_COMPLETE_SUCCESSOR_SOURCE_IMAGE" && I.expected_result_status===R.status,"exact successful composition status");
need(R.checks===32439&&R.core_functions===4005&&R.native_definitions===4033&&R.global_exports===4016&&R.objects===64,"actual successful complete populations");
need(compact(R.cumulative_inverse_census)===compact({replacements:12,exact_edits:26,additions:0,moves:1}),"actual cumulative inverse census");
need(R.main.all_calls===45255&&R.main.external_calls===32570&&R.probe.all_calls===45263&&R.probe.external_calls===32577&&R.probe.external_calls<32768,"actual main/probe graph strict cap");
need(R.immediate_changed_units.join(",")==="main_callforward_3908_v1_48,main_callforward_3908_v1_49,main_callforward_3908_v1_52"&&R.immediate_whole_unchanged_units===61,"only three changed current units");
need(R.changed_units.length===7&&R.whole_unchanged_units===57&&R.complete_function_moves.length===1,"seven cumulative changed units and one unchanged historical move");
need(K.replacements.length===12&&K.replacements.reduce((n,r)=>n+r.edits.length,0)===26&&K.additions.length===0&&K.moves.length===1,"actual component body/edit/move census");
const oldUnitMap=new Map(C.complete_units.map(p=>[p.name,p]));
const units=R.complete_units.map(r=>({...clone(oldUnitMap.get(r.name)),...r.pin}));
need(units.length===64&&units.every((p,i)=>p.name===C.complete_units[i].name),"complete64 physical order remains original");
for(const n of ["main_callforward_3908_v1_15","main_callforward_3908_v1_27"])need(compact(units.find(p=>p.name===n))===compact(C.complete_units.find(p=>p.name===n)),"optional FMA whole unit unchanged "+n);
const counts={core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:R.main.all_calls,external_calls:R.main.external_calls,objects:64,changed_units:7,whole_unchanged_units:57};
SI.constructor=clone(I.inputs.final_composer);SI.constructor_input=clone(I.inputs.final_composition_input);SI.canonical_component=clone(I.inputs.final_placement);
SI.source=R.source;SI.complete_units=units;SI.complete_aggregate_definition_order=R.complete_aggregate_definition_order;SI.complete_topological_function_order=R.complete_topological_function_order;
SI.complete_counts=counts;SI.qualification_probe=clone(R.probe);SI.complete_graph_identities={main:R.main.complete_graph,probe:R.probe.complete_graph};SI.function_classes=R.function_classes;SI.changed_units=R.changed_units;SI.source_checks=R.checks;
SI.joint_revision={...clone(K.joint_revision),complete_current_parent_unit_inverse:true,complete_current_parent_aggregate_inverse:true,whole_current_unchanged_units:61,current_changed_units:R.immediate_changed_units,cumulative_inverse_census:R.cumulative_inverse_census,optional_FMA_relocation_applied:false};
SI.failed_optional_FMA_layout=clone(I.failed_optional_FMA_layout);
const sip=put("source_interface",I.paths.source_interface,encode(SI),B.source_interface);
P.source=R.source;P.source_interface=sip;P.canonical_component=clone(I.inputs.final_placement);
P.complete_counts={core_functions:4005,native_definitions:4033,global_exports:4016,units:64,all_calls:R.main.all_calls,external_calls:R.main.external_calls};
P.qualification_calls={storage:clone(C.owners_probe_storage),all_calls:R.probe.all_calls,external_calls:R.probe.external_calls};
P.whole_current_aggregate_definition_order=R.complete_aggregate_definition_order;P.whole_current_topological_function_order=R.complete_topological_function_order;P.joint_revision=clone(SI.joint_revision);
const abi=new Map(P.complete_provider_ABIs.map(p=>[p.name,p.ABI]));
P.unit_roster=R.complete_units.map((r,i)=>({name:r.name,source:units[i],definition_order:r.complete_defined_function_order,exports:r.exports,imports:r.complete_import_order.map(n=>{need(abi.has(n),"complete typed provider "+n);return{name:n,ABI:clone(abi.get(n))};}),metrics:Object.fromEntries(["name","pin","definitions","signatures","blocks","instructions","all_calls","external_calls"].map(k=>[k,r[k]]))}));
need(P.unit_roster.every(r=>r.definition_order.length===r.metrics.definitions),"whole plan definitions correspond");
need(P.unit_roster.reduce((a,r)=>a+r.metrics.all_calls,0)===R.main.all_calls&&P.unit_roster.reduce((a,r)=>a+r.metrics.external_calls,0)===R.main.external_calls,"actual plan call census");
need(Object.keys(P.placements).length===4005&&P.complete_provider_ABIs.length===4016,"all original providers and homes retained");
need(compact(P.whole_current_aggregate_definition_order)===compact(JSON.parse(B.baseline_plan).whole_current_aggregate_definition_order),"joint replacement keeps exact current aggregate order");
P.joint_parent_unit_reconstruction={schema:"heptatorch.view44.joint-current-parent-whole-unit-inverse.v1",source:clone(C.complete_source_identity),plan:clone(C.complete_plan_identity),aggregate_order_unchanged:true,whole_unchanged_units:61,changed_units:R.immediate_changed_units.map(name=>{
 const n=name.slice(-2),raw=B["historical_unit_"+n],old=JSON.parse(B.baseline_plan).unit_roster.find(u=>u.name===name),marker="fn "+old.definition_order[0]+"(";
 const at=raw.indexOf(marker);need(at>0&&raw.indexOf(marker,at+1)<0,"one first actual body header "+name);
 return{name,before:oldUnitMap.get(name),complete_before_envelope:raw.slice(0,at),before_definition_order:old.definition_order};
})};
const planRaw=encode(P),planId=id(planRaw),parts=[];
need(!/[^\x00-\x7f]/.test(planRaw),"complete plan ASCII UTF8 parts boundaries");
for(let start=0,ordinal=0;start<planRaw.length;start+=675000,ordinal++){const raw=planRaw.slice(start,start+675000),path=I.paths.plan+".parts/part-"+String(ordinal).padStart(3,"0")+".json.part";const p=put("plan_part_"+ordinal,path,raw);parts.push({ordinal,start,end_exclusive:start+raw.length,...p});}
need(parts.length===7&&parts.map(p=>outputs.find(x=>x.pin.path===p.path).raw).join("")===planRaw,"complete7 physical plan parts reproduce whole plan");
const PM={schema:"heptatorch.mse4005.scalar-view44-complete-physical-parts.v1",logical_path:I.paths.plan,whole:planId,encoding:"UTF-8",physical_part_max_bytes:675000,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,complete_original_bytes_verified:true,complete_ordered_parts:parts};
const pmp=put("plan_manifest",I.paths.plan_manifest,encode(PM),B.baseline_plan_manifest);
const A=JSON.parse(B.aggregate_reconstruction);A.complete_units=units;A.plan=planId;A.plan_manifest=pmp;A.source=R.source;A.source_interface=sip;
need(A.plan_parts===7&&A.logical_aggregate_GET_permitted===false&&A.logical_aggregate_blob_created===false,"strict unit-only aggregate reconstruction unchanged");
const ap=put("aggregate_reconstruction",I.paths.aggregate_reconstruction,encode(A,true),B.aggregate_reconstruction);
const M=JSON.parse(B.manifest),support=R.complete_units.filter(r=>["owners","rng03"].includes(r.name)),sum=k=>R.complete_units.reduce((a,r)=>a+r[k],0)-support.reduce((a,r)=>a+r[k],0);
M.runtime.sha256=R.source.sha256;M.runtime.blocks=sum("blocks");M.runtime.instructions=sum("instructions");
M.units=M.units.map((p,i)=>({...p,sha256:units[i].sha256}));
const mp=put("manifest",I.paths.manifest,encode(M,true),B.manifest);
return{checks,outputs,ledger,state:{C,SI,P,K,R,oldK,units,counts,sip,planId,pmp,A,ap,mp,planRaw},actual_CPython:false,actual_native:false};
}

function deriveJointSourceConsumers(I,B,phase,U){
"use strict";
const need=(ok,m)=>{if(!ok)throw Error(m);checks.push(m);},checks=[],outputs=[],ledger=[];
const clone=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>U.identity(raw),pair=x=>({bytes:x.bytes,sha256:x.sha256});
function sorted(x){if(Array.isArray(x))return x.map(sorted);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])]));return x;}
const enc=(x,sort=false)=>(JSON.stringify(sort?sorted(x):x,null,2)+"\n").replace(/[\u0080-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
const pin=(path,raw)=>({path,...id(raw)});
function jsonConstant(raw,name){const line=raw.split("\n").find(l=>l.startsWith(name+" = "));need(line&&line.includes("json.loads(r'''")&&line.endsWith("''')"),"actual one-line JSON constant "+name);return JSON.parse(line.slice(line.indexOf("r'''")+4,-4));}
function textEdit(raw,before,after,label,edits){need(before!==after&&raw.split(before).length===2,"one full literal "+label);const at=raw.indexOf(before),next=raw.slice(0,at)+after+raw.slice(at+before.length);need(next.slice(at,at+after.length)===after&&next.slice(0,at)+before+next.slice(at+after.length)===raw,"full literal inverse "+label);edits.push({label,offset:at,before,after,before_identity:id(before),after_identity:id(after)});return next;}
function setConst(raw,name,value,edits){const old=raw.split("\n").find(l=>l.startsWith(name+" = "));need(!!old,"one actual constant "+name);return textEdit(raw,old,name+" = json.loads(r'''"+JSON.stringify(value)+"''')",name,edits);}
function put(role,path,raw,before,edits){const p=pin(path,raw);outputs.push({role,pin:p,raw});ledger.push({role,path,before:id(before),after:id(raw),kind:edits?"complete-literal-edits":"complete-json-after",edits:edits??null,complete_before:before,complete_after:raw});return p;}
for(const [r,p]of Object.entries(I.inputs))need(typeof B[r]==="string"&&same(id(B[r]),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole fixed consumer input "+r);
const {C,SI,P,K:Rk,R,units,counts,sip,planId,pmp,A,ap,mp}=clone(phase.state),K=Rk;
const beforeL=B.lineage,edits=[],oldNames=jsonConstant(beforeL,"REPLACEMENTS"),expected=[];
need(same(pair(id(enc(JSON.parse(B.baseline_placement),true))),jsonConstant(beforeL,"COMPONENT_NORMALIZED")),"old normalized current placement constant exact");
for(const row of K.replacements){
 let raw=row.before;const complete=[];
 for(let ordinal=0;ordinal<row.edits.length;ordinal++){
  const e=row.edits[ordinal],at=raw.indexOf(e.before);need(at===e.offset&&raw.split(e.before).length===2,"complete actual literal coordinate "+row.name);
  need(same(id(e.before),e.before_identity)&&same(id(e.after),e.after_identity),"complete literal fragment identities "+row.name);
  const prior=id(raw);raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
  complete.push({ordinal,offset:at,before:id(e.before),after:id(e.after),complete_before:prior,complete_after:id(raw)});
 }
 need(raw===row.after,"all cumulative edits reach whole candidate "+row.name);
 const abi={parameters:row.ABI.parameters,results:row.ABI.results,effects:[...row.ABI.effects].sort()};
 expected.push({name:row.name,before:id(row.before),after:id(row.after),before_ABI:abi,ABI:abi,normalized_ABI:abi,complete_edits:complete,exact_edits:complete.length,whole_forward:true,whole_inverse:true});
}
need(expected.length===12&&expected.reduce((n,r)=>n+r.exact_edits,0)===26,"actual expected functions12 edits26");
C.canonical_component=clone(I.inputs.final_placement);C.complete_source_identity=clone(R.source);C.source=pair(R.source);C.complete_units=units;C.complete_counts=counts;
C.qualification_only_counts={core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:R.probe.all_calls,external_calls:R.probe.external_calls,objects:64};
C.complete_plan_identity=planId;C.complete_plan_manifest=pmp;C.source_interface=sip;C.aggregate_reconstruction=ap;C.complete_aggregate_reconstruction_descriptor=A;C.manifest=mp;
C.complete_inverse_layers.current_to4005_scalar={additions:0,exact_edits:26,replacements:12,unchanged_body_moves:1};
C.joint_component_sources=clone(K.joint_component_sources);C.joint_revision=clone(SI.joint_revision);
Object.assign(C.scope,{one_sided_equal_shape_F64_subtraction_SOURCE:true,one_sided_equal_shape_F64_subtraction_qualified:false,MSE_binary_parent_queue_SOURCE:true,MSE_binary_parent_queue_qualified:false,optional_FMA_relocation_applied:false});
Object.assign(C.source_composition,{canonical_component:C.canonical_component,constructor:clone(I.inputs.final_composer),constructor_input:clone(I.inputs.final_composition_input),source_candidate_interface:sip,joint_components:clone(K.joint_component_sources),joint_parent_publication:I.canonical_before_commit,immediate_parent_source_publication:I.source_publication_commit,optional_FMA_relocation_applied:false});
C.parent4005_scalar_binding.component=C.canonical_component;C.parent4005_scalar_binding.current_interface=sip;C.parent4005_scalar_binding.current_plan=planId;C.parent4005_scalar_binding.current_source=R.source;C.parent4005_scalar_binding.current_units=units;
let L=beforeL;
L=setConst(L,"BINDING",C.parent4005_scalar_binding,edits);
L=setConst(L,"EXPECTED_FUNCTIONS",expected,edits);
L=setConst(L,"COMPONENT_NORMALIZED",pair(id(enc(K,true))),edits);
L=setConst(L,"REPLACEMENTS",K.replacements.map(r=>r.name),edits);
const constants="\nJOINT_SOURCE = json.loads(r'''"+JSON.stringify(JSON.parse(B.source).complete_source_identity)+"''')\nPRIOR_FORWARD_COMPONENT_NORMALIZED = json.loads(r'''"+JSON.stringify(pair(id(enc(JSON.parse(B.baseline_placement),true))))+"''')\nJOINT_REVISION = json.loads(r'''"+JSON.stringify(K.joint_revision)+"''')\nJOINT_INVERSE = json.loads(r'''"+JSON.stringify(K.complete_joint_inverse)+"''')\nJOINT_SOURCES = json.loads(r'''"+JSON.stringify(K.joint_component_sources)+"''')\n";
L=textEdit(L,"\ndef need(value, message):",constants+"\ndef need(value, message):","complete exact joint constants",edits);
L=textEdit(L,'[r["name"] for r in originals] == REPLACEMENTS[6:]','[r["name"] for r in originals] == REPLACEMENTS[6:8]',"historical forward population stays exactly two",edits);
L=textEdit(L,"def restore_previous_placement(component):",B.joint_helpers+"def restore_previous_placement(component):","joint authored inverse functions",edits);
L=textEdit(L,"    restored = restore_forward_parameter_placement(component)\n","    restored = restore_forward_parameter_placement(restore_joint_placement(component))\n","new exact placement inverse before prior layers",edits);
L=textEdit(L,'sum(r["exact_edits"] for r in rows) == 12','sum(r["exact_edits"] for r in rows) == 26',"actual cumulative literal edits",edits);
L=textEdit(L,'"eight exact replacements and the original unchanged complete-body move"','"twelve exact replacements and the original unchanged complete-body move"',"actual replacement label",edits);
L=textEdit(L,'"whole eight-function candidate and twelve literal forward/inverse edits"','"whole twelve-function candidate and twenty-six literal forward/inverse edits"',"actual edit label",edits);
L=textEdit(L,'"exact view plus seven corrective complete body replacements"','"exact twelve cumulative complete body replacements"',"actual complete inverse label",edits);
L=textEdit(L,'        exact_edits=12,unchanged_original_functions=3997,replaced_original_functions=8,','        exact_edits=26,unchanged_original_functions=3993,replaced_original_functions=12,\n        complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,current,plan,new_units),',"whole immediate current-parent inverse",edits);
L=textEdit(L,'and value["exact_edits"] == 12 and value["unchanged_original_functions"] == 3997\n         and value["replaced_original_functions"] == 8','and value["exact_edits"] == 26 and value["unchanged_original_functions"] == 3993\n         and value["replaced_original_functions"] == 12',"strict proof actual census",edits);
const proofBefore='    rows = value["complete_unit_inverses"]\n';
const proofAfter=String.raw`    immediate = value["complete_joint_parent_inverse"]
    need(immediate["schema"] == "heptatorch.view44.joint-current-parent-whole-inverse.v1"
         and immediate["source"] == JOINT_SOURCE
         and immediate["plan"] == JOINT_REVISION["current_plan"]
         and immediate["source_contract"] == JOINT_REVISION["current_source_contract"]
         and immediate["whole_aggregate_inverse"] is True
         and immediate["whole_unchanged_units"] == 61
         and immediate["actual_native"] is False and immediate["actual_Torch"] is False,
         "entire current-parent inverse retained in actual SOURCE report")
    current_rows = immediate["complete_units"]
    need(len(current_rows) == 64
         and sum(row["whole_unchanged"] for row in current_rows) == 61,
         "every immediate current-parent unit and unchanged count")
    for row,old,new in zip(current_rows,JOINT_REVISION["current_published_units"],binding["current_units"]):
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "complete strict immediate before/after identity")
    rows = value["complete_unit_inverses"]
`;
L=textEdit(L,proofBefore,proofAfter,"validate all64 additional current-parent inverse rows",edits);
C.lineage=put("lineage",I.paths.lineage,L,beforeL,edits);
let controls=B.lineage_controls,cedits=[];
controls=textEdit(controls,'sum(r["exact_edits"] for r in details["complete_functions"]) == 12','sum(r["exact_edits"] for r in details["complete_functions"]) == 26',"controls actual cumulative edits",cedits);
controls=textEdit(controls,'"actual eight complete component bodies and twelve literal edits"','"actual twelve complete component bodies and twenty-six literal edits"',"controls actual cumulative label",cedits);
C.lineage_controls=put("lineage_controls",I.paths.lineage_controls,controls,B.lineage_controls,cedits);
const Cpin=put("source",I.paths.source,enc(C,true),B.source);
let checker=B.source_checker,sedits=[];
function replaceAllExact(before,after,label){const count=checker.split(before).length-1;need(count>0,"actual full text occurrences "+label);for(let n=0;n<count;n++){const at=checker.indexOf(before);checker=checker.slice(0,at)+after+checker.slice(at+before.length);sedits.push({label:label+"/"+n,offset:at,before,after,before_identity:id(before),after_identity:id(after)});}}
const oldContract=checker.split("\n").find(l=>l.startsWith("CONTRACT = ")),oldSource=checker.split("\n").find(l=>l.startsWith("SOURCE = "));
checker=textEdit(checker,oldContract,"CONTRACT = "+JSON.stringify(pair(Cpin)), "new complete SOURCE contract identity",sedits);
checker=textEdit(checker,oldSource,"SOURCE = "+JSON.stringify(pair(R.source)),"new complete aggregate identity",sedits);
for(const [a,b]of [["45211","45255"],["32531","32570"],["45219","45263"],["32538","32577"]])replaceAllExact(a,b,"exact actual count "+a);
checker=textEdit(checker,'         and I["forward_parameter_revision"] == C["forward_parameter_revision"]\n','         and I["forward_parameter_revision"] == C["forward_parameter_revision"]\n         and I["joint_revision"] == C["joint_revision"]\n',"current joint revision linkage",sedits);
checker=textEdit(checker,'    original = source_module(C["immediate_parent_checker"],bind,\n',String.raw`    need(C["joint_component_sources"] == L.JOINT_SOURCES,
         "exact two whole authored joint SOURCE dependencies")
    component = decode(bind(C["canonical_component"]))
    L.validate_joint_sources(component,[bind(row["pin"]) for row in C["joint_component_sources"]])
    original = source_module(C["immediate_parent_checker"],bind,
`,"whole independent authors bound in actual report dependency path",sedits);
put("source_checker",I.paths.source_checker,checker,B.source_checker,sedits);
for(const file of ledger.filter(x=>x.edits)){let raw=file.complete_after;for(const e of file.edits.slice().reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"whole reverse coordinate "+file.role);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===file.complete_before,"entire file inverse "+file.role);}
need(!checker.includes("scalar-broadcast-complete-physical-parts.v1")&&checker.includes("scalar-view44-complete-physical-parts.v1"),"strict exact view44 plan schema preserved");
need(checker.includes('len(parts) == count')&&checker.includes('strict_external_calls=32768'),"complete part count and strict external cap preserved");
return{checks,outputs,ledger,expected_functions:expected,source_contract:C,actual_CPython:false,actual_native:false,source_only:true};
}

function deriveJointSourcePackage(input,bodies,U,capture){
 "use strict";
 const a=deriveJointSourceMetadata(input.phase1,bodies,U);
 const b=deriveJointSourceConsumers(input.phase2,bodies,a,U);
 const out=[...a.outputs,...b.outputs];
 if(out.length!==15)throw Error("all15 complete source consumer outputs");
 for(let i=0;i<out.length;i++){
  if(JSON.stringify(out[i].pin)!==JSON.stringify(input.expected_outputs[i]))throw Error("entire expected output pin "+out[i].role);
  capture("source-output:"+out[i].role,out[i].raw);
 }
 const ledger={schema:"heptatorch.joint-sub-mse-source-complete-consumer-derivation.v1",
  fixed_input:input.inputs,files:[...a.ledger,...b.ledger],
  complete_plan_before:U.identity(bodies.baseline_plan),complete_plan_after:a.state.planId,
  plan_physical_manifest:a.state.pmp,complete_before_plan_storage:input.storage.baseline_plan,
  no_logical_source_or_plan_object_read:true,actual_CPython:false,actual_native:false};
 const ledgerRaw=JSON.stringify(ledger,null,2)+"\n";capture("complete-consumer-derivation",ledgerRaw);
 const result={schema:"heptatorch.joint-sub-mse-source-consumer-generation.v1",
  status:"PASS_COMPLETE_SOURCE_CONSUMER_GENERATION_NOT_CPYTHON",
  checks:a.checks.length+b.checks.length,complete_checks:[...a.checks,...b.checks],
  complete_outputs:out.map(r=>({role:r.role,...r.pin})),
  complete_derivation:U.identity(ledgerRaw),complete_current_plan:a.state.planId,
  original_component_and_function_bodies_unchanged:true,
  old_parent_checkers_and_old_report_functions_unchanged:true,
  source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
 const raw=JSON.stringify(result,null,2)+"\n";capture("complete-original-result",raw);
 return raw;
}
