function derive3908DptrNativeWorkflow(input,U){
"use strict";
const id=x=>U.identity(x),clone=x=>JSON.parse(JSON.stringify(x)),need=(v,m)=>{if(!v)throw Error(m);},ns=input.namespaces;
const old=input.complete_parent_workflow,N=JSON.parse(input.native_files["contract.json"]),A=JSON.parse(input.app_files["contract.json"]),W=JSON.parse(input.archive_files["contract.json"]);
const mark="    steps:\n",split=old.indexOf(mark);
need(split>=0&&old.indexOf(mark,split+1)<0,"one full workflow steps sequence");
let header=old.slice(0,split+mark.length);
const originalSteps=old.slice(split+mark.length).split("      -\n").slice(1).map(s=>"      -\n"+s),steps=[...originalSteps],derivations=[];
need(steps.length===18&&Object.keys(input.native_files).length===19&&Object.keys(input.app_files).length===55&&Object.keys(input.archive_files).length===5,"complete current workflow populations");
const oldNative="tools/current_runtime/main3884_call_forwarders_native_v1",oldApp="tests/main3884_call_forwarders_public48_v1",oldArchive="tools/current_runtime/main3908_original48_application_gate_v1";
function replace(s,b,a,label){need(b!==a&&s.split(b).length===2,"one entire "+label);return s.replace(b,a);}
function all(s,b,a,label){need(b!==a&&s.includes(b),"all exact "+label);return s.split(b).join(a);}
function jsonLiteral(v){return JSON.stringify(v,null,2).split("\n").map((l,i)=>i?"          "+l:l).join("\n");}
function pinMap(s,index){let at=-1,from=0;for(let i=0;i<=index;i++){at=s.indexOf("          pins = {",from);need(at>=0,"complete pin map");from=at+1;}
 const start=at+"          pins = ".length;let end=start,depth=0,q=false,escape=false;
 for(;end<s.length;end++){const ch=s[end];if(q){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')q=false;}else if(ch==='"')q=true;else if(ch==="{")depth++;else if(ch==="}"&&--depth===0){end++;break;}}
 const raw=s.slice(start,end),value=JSON.parse(raw.split("\n").map((l,i)=>i?l.slice(10):l).join("\n"));
 return {start,end,raw,value};
}
header=replace(header,'name: "HIA exact3908 double-cold original48 behavior and bounded report windows"',
'name: "HIA dptr-inline3908 double-cold original48 behavior and bounded report windows"',"distinct workflow name");
header=replace(header,'    if: "true"','    if: "'+(N.native_execution_enabled?"true":"false")+'"',"explicit actual-source activation");
header=replace(header,'"'+oldNative+'/**"','"'+ns.native+'/**"',"independent native trigger");
header=replace(header,'"tools/current_runtime/main3884_call_forwarders_source_v1/**"','"'+ns.source+'/**"',"independent source trigger");
header=replace(header,'"'+oldApp+'/**"','"'+ns.app+'/**"',"independent application trigger");
header=replace(header,'"'+oldArchive+'/**"','"'+ns.archive+'/**"',"independent archive trigger");
header=replace(header,'".github/workflows/hia-main3884-call-forwarders-native.yml"','"'+ns.workflow+'"',"independent workflow trigger");
steps[0]=replace(steps[0],'name: "Check out exact3908 source, complete source qualification and independent native controller"',
'name: "Check out dptr-inline3908 source, complete new source qualification and independent native controller"',"current checkout name");
const add=[ns.native,ns.source,ns.preflight,ns.app,ns.archive,"reports/main3908_dptr_inline_source_v1"];
steps[0]+=(steps[0].endsWith("\n")?"":"\n")+add.map(p=>"            "+p+"\n").join("");
const pins=clone(N.repository_inputs);
for(const [name,raw]of Object.entries(input.native_files)){
 const p=ns.native+"/"+name;need(!(p in pins),"current native source map disjoint "+p);pins[p]=id(raw);
}
const first=pinMap(steps[4],0);
need(Object.keys(first.value).length===303,"original complete303-entry native map");
steps[4]=steps[4].slice(0,first.start)+jsonLiteral(pins)+steps[4].slice(first.end);
const afterMap=pinMap(steps[4],0);
let tail=steps[4].slice(afterMap.end);
tail=all(tail,oldNative,ns.native,"all current native source CLI/module paths");
tail=replace(tail,'{"bytes":12839315,"sha256":"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}',
JSON.stringify(N.candidate),"complete candidate bytes");
tail=replace(tail,"PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY","PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY","new complete actual source prerequisite");
tail=replace(tail,"'external_calls':32732,'accepted':True","'external_calls':31671,'accepted':True","current strict source population");
tail=replace(tail,"assert contract['parent_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':40265,'accepted':False}",
"assert contract['parent_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32732,'accepted':True}\n          assert contract['historical3884_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':40265,'accepted':False}","parent and full historical refusal kept distinct");
tail=replace(tail,"assert len(pins)==303","assert len(pins)=="+Object.keys(pins).length,"complete native input population");
tail=replace(tail,"PASS_COMPLETE_MAIN3908_NATIVE_PRODUCTION_PINS","PASS_COMPLETE_MAIN3908_DPTR_INLINE_NATIVE_PRODUCTION_PINS","independent source step outcome");
steps[4]=steps[4].slice(0,afterMap.end)+tail;
steps[4]=replace(steps[4],'name: "Admit all3908 bodies, complete actual source reports,64 units and unchanged21-import Owner"',
'name: "Admit all3908 inline bodies, complete new actual source reports,64 units and unchanged21-import Owner"',"complete source phase name");
const historical=pinMap(steps[5],0),window=pinMap(steps[5],1);
need(Object.keys(historical.value).length===135&&Object.keys(window.value).length===5,"all original historical/transport maps");
const windowPins=Object.fromEntries(Object.entries(input.archive_files).map(([n,r])=>[ns.archive+"/"+n,id(r)]));
steps[5]=steps[5].slice(0,window.start)+jsonLiteral(windowPins)+steps[5].slice(window.end);
const currentWindow=pinMap(steps[5],1);
let final=steps[5].slice(currentWindow.end);
final=all(final,oldArchive,ns.archive,"current archive source-control path");
final=replace(final,oldTransportHash(),id(input.archive_files["contract.json"]).sha256,"current transport contract source-check argument");
steps[5]=steps[5].slice(0,currentWindow.end)+final;
function oldTransportHash(){return "38771d616c955a413ba101ce25e3163942f8f0e875e33000448602e0e3d860ba";}
for(const i of [6,7,8,9,10,11,13])steps[i]=all(steps[i],oldNative,ns.native,"same original native phase "+(i+1));
steps[12]=all(steps[12],oldApp,ns.app,"same original48 application CLI");
steps[12]=replace(steps[12],"bb4044ce766a93ec6dffb152446c36e2a1e01185ebdccd0caa84be31c65ef322",id(input.app_files["contract.json"]).sha256,"whole current application contract argument");
steps[14]=all(steps[14],oldArchive,ns.archive,"same complete archive CLI");
steps[14]=replace(steps[14],"311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206",id(input.native_files["contract.json"]).sha256,"whole current native archive contract argument");
steps[14]=replace(steps[14],oldTransportHash(),id(input.archive_files["contract.json"]).sha256,"whole current archive-window contract argument");
for(let i=0;i<steps.length;i++)if(steps[i].includes("hia-main3908-call-forwarders"))
 steps[i]=all(steps[i],"hia-main3908-call-forwarders","hia-main3908-dptr-inline","independent exact output/artifact directory "+(i+1));
need(pinMap(steps[5],0).raw===historical.raw,"entire original135 historical reference map unchanged");
for(let i=0;i<steps.length;i++)if(steps[i]!==originalSteps[i])derivations.push({ordinal:i+1,complete_before:originalSteps[i],complete_after:steps[i],before:id(originalSteps[i]),after:id(steps[i])});
const wf=header+steps.join("");
let inverse=wf;for(const row of [...derivations].reverse())inverse=replace(inverse,row.complete_after,row.complete_before,"entire workflow step inverse "+row.ordinal);
inverse=replace(inverse,header,old.slice(0,split+mark.length),"entire header inverse");
need(inverse===old,"whole parent workflow bytes recovered");
need(N.native_execution_enabled===A.execution_enabled,"same native/application activation");
need(W.native_contract.sha256===id(input.native_files["contract.json"]).sha256
 &&W.application_contract.identity.sha256===id(input.app_files["contract.json"]).sha256,"all whole downstream contract bindings");
return {schema:"heptatorch.main3908.dptr-inline.original48.complete-workflow-derivation.v1",
 complete_before:old,complete_after:wf,original:id(old),current:id(wf),
 header:{complete_before:old.slice(0,split+mark.length),complete_after:header},
 complete_step_derivations:derivations,complete_original_step_count:18,complete_current_step_count:18,
 exact_unchanged_steps:steps.map((s,i)=>s===originalSteps[i]?i+1:null).filter(x=>x!==null),
 complete_native_source_pins:pins,complete_historical_source_pins:historical.value,
 complete_window_source_pins:windowPins,
 complete_source_qualification_required:true,workflow_enabled:N.native_execution_enabled,
 all_original_resource_limits_unchanged:true,all_original48_cases_unchanged:true,
 old_namespaces_modified:false,actual_Python_executed:false,actual_native_executed:false,
 actual_behavior_executed:false,qualification:"SOURCE_ONLY_PENDING_COMPLETE_NEW_ACTUAL_SOURCE_RECEIPT"};
}