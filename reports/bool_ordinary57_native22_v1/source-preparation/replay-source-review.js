function replayCombined22ApplicationReview(packet, received, identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const programs=[
 ["complete_application_builder","application_builder"],
 ["complete_workflow_builder","workflow_builder"],
 ["complete_reviewer","reviewer"]
];
for(const[key,pinKey]of programs){
 const raw=packet[key],pin=packet.program_identities[pinKey],got=identity(raw);
 need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete recorded review program "+key);
}
const appBuilder=new Function("return ("+packet.complete_application_builder+")")();
const wfBuilder=new Function("return ("+packet.complete_workflow_builder+")")();
const reviewer=new Function("return ("+packet.complete_reviewer+")")();
const app=appBuilder(received.complete_application_input,identity);
need(JSON.stringify(app.files)===JSON.stringify(received.expected_complete_application_files),"all25 complete generated files equal their whole frozen output");
const wfInput={complete_parent_workflow:received.complete_parent_workflow,
 complete_parent_gate_contract:received.complete_parent_gate_contract,
 application_files:app.files,complete_gate_files:received.complete_application_input.complete_gate_files};
const wf=wfBuilder(wfInput,identity);
need(wf.content===received.expected_complete_workflow,"entire generated21-step workflow equals frozen source");
const report=reviewer({complete_application_input:received.complete_application_input,
 complete_application_result:app,complete_workflow_input:wfInput,complete_workflow_result:wf},identity);
const raw=JSON.stringify(report,null,2)+"\n";
need(raw===received.expected_complete_author_report,"complete source-review output identical to author report");
return{report,complete_report:raw,all_generated_application_sources_equal:true,
 entire_workflow_equal:true,entire_review_report_equal:true,
 complete_source_reads:received.complete_reads,Python_executed:false,HIA_executed:false,
 native_executed:false,Torch_executed:false,qualification:"HOLD"};
}