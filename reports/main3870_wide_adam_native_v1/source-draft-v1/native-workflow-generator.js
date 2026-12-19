function generateWide3870InactiveNativeWorkflow(input, U) {
"use strict";const identity=typeof U==="function"?U:U.identity;
function require(ok,msg){if(!ok)throw Error(msg);}
const original=input.original_workflow,contract=input.contract,files=input.files,ns=contract.namespace;
require(contract.native_execution_enabled===false&&contract.source_preflight_actual_receipt===null,"inactive pending exact source receipt");
require(contract.candidate.bytes===12638503&&contract.candidate.sha256==="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d","whole3870");
require(contract.units===63&&contract.expected_application_compiler_linker_children===128&&contract.current_fresh_linker_native_children===8,"two independent build populations");
require(identity(files["contract.json"]).sha256===identity(JSON.stringify(contract,null,2)+"\n").sha256,"complete frozen contract");
let text=original;const edits=[];
function edit(before,after,name,expected){
 const count=text.split(before).length-1;require(count===(expected===undefined?1:expected),"exact "+name+" population "+count);
 const offsets=[];for(let p=text.indexOf(before);p>=0;p=text.indexOf(before,p+before.length))offsets.push(p);
 const after_offsets=offsets.map((p,i)=>p+i*(after.length-before.length));text=text.split(before).join(after);edits.push({name,before,after,count,before_character_offsets:offsets,after_character_offsets:after_offsets});
}
edit("name: \"HIA main3777 qualified streamed-linker complete double-cold build\"","name: \"HIA main3870 wide Adam independent double-cold build (inactive draft)\"","workflow title");
edit("  native:\n    runs-on:", "  native:\n    if: false\n    runs-on:","explicit inactive job");
const old="tools/current_runtime/main3777_streamed_linker_native_v1";
edit(old,ns,"only current native namespace before full pin regeneration",text.split(old).length-1);
edit("tools/current_runtime/main3777_streamed_linker_source_v1",contract.source_namespace,"source namespace before full pin regeneration",text.split("tools/current_runtime/main3777_streamed_linker_source_v1").length-1);
edit(".github/workflows/hia-main3777-qualified-streamed-linker-native.yml",contract.workflow_path,"new independent workflow path");
edit("hia-main3777-qualified-streamed","hia-main3870-wide-adam", "new independent output and artifact names",text.split("hia-main3777-qualified-streamed").length-1);
edit("MAIN3777_STREAMED_LINKER","MAIN3870_WIDE_ADAM", "new local source and upload labels",text.split("MAIN3777_STREAMED_LINKER").length-1);
edit("main3777","main3870","remaining human-readable target labels before exact pin replacement",text.split("main3777").length-1);
const first="          sparse-checkout: |\n",start=text.indexOf(first),end=text.indexOf("      -\n",start);
require(start>=0&&end>start,"first current checkout only");
const roots=[...new Set([...Object.keys(contract.repository_inputs),ns+"/contract.json"].map(path=>
 path.startsWith("tools/current_runtime/")?path.split("/").slice(0,3).join("/"):
 path.startsWith(".github/workflows/")?".github/workflows":path.split("/").slice(0,3).join("/")))].sort();
require(roots.every(x=>!x.includes(".."))&&roots.includes(ns)&&roots.includes(contract.source_namespace),"complete current source roots");
edit(text.slice(start,end),first+roots.map(x=>"            "+x+"\n").join(""),"complete explicit current sparse roots");
const pins={};
function add(path,pin){require(!(path in pins)||JSON.stringify(pins[path])===JSON.stringify(pin),"unique exact workflow pin "+path);pins[path]={bytes:pin.bytes,sha256:pin.sha256};}
for(const [path,pin]of Object.entries(contract.repository_inputs))add(path,pin);
for(const [name,source]of Object.entries(files))add(ns+"/"+name,identity(source));
const ordered={};for(const path of Object.keys(pins).sort())ordered[path]=pins[path];
const pinStart=text.indexOf("          pins = "),pinEnd=text.indexOf("\n          for name, pin in pins.items():",pinStart);
require(pinStart>=0&&pinEnd>pinStart,"whole original pin dictionary");
const encoded=JSON.stringify(ordered,null,2).split("\n").map((line,i)=>(i===0?"          pins = ":"          ")+line).join("\n");
edit(text.slice(pinStart,pinEnd),encoded,"whole exact source and controller pin table");
const oldContract=input.original_contract_sha256,newContract=identity(files["contract.json"]).sha256;
edit("--contract-sha256 "+oldContract,"--contract-sha256 "+newContract,"exact archive contract CLI");
require(!/^    env:\r?$/m.test(text),"no forbidden job-level dynamic env");
require((text.match(/^      -$/gm)||[]).length===15,"all fifteen original execution/archive/upload steps retained");
require((text.match(/--phase /g)||[]).length===8,"seven normal phases plus custody");
require(text.includes("timeout-minutes: 360")&&text.includes("if: false")&&text.includes("python3.12 -I -S -B"),"bounds and CPython flags retained");
require(text.includes("6c31c2b753f923276a2e9138709f6cb3974bcfda")&&text.includes("f33d8da316de8fdf27b504371f1a5310997ff548"),"fixed parent and upstream unchanged");
let inverse=text;for(const row of [...edits].reverse()){for(const p of [...row.after_character_offsets].reverse()){require(inverse.slice(p,p+row.after.length)===row.after,"exact coordinate inverse "+row.name);inverse=inverse.slice(0,p)+row.before+inverse.slice(p+row.after.length);}}
require(inverse===original,"complete parent workflow inverse");
return {schema:"heptatorch.wide3870.inactive-native-workflow-source-derivation.v1",workflow:text,workflow_identity:identity(text),workflow_path:contract.workflow_path,complete_original:original,complete_edits:edits,whole_original_inverse:true,complete_pins:ordered,pins:Object.keys(ordered).length,source:contract.candidate,qualified_linker:contract.qualified_streamed_linker.native,source_receipt:null,current_native_identity:null,native_execution_enabled:false,workflow_dispatched:false};
}