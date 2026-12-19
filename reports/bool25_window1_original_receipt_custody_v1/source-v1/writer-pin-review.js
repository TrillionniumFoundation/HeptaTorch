return function reviewBoolWindow1WriterPins(I,U){
const checks=[];function need(v,name){checks.push({name,pass:!!v});if(!v)throw Error(name);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),C=JSON.parse(I.contract),B=JSON.parse(I.unchanged["original-body-contract.json"]),L=JSON.parse(I.unchanged["original-body-source-lock.json"]),W=JSON.parse(I.unchanged["original-body-workflow.json"]);
need(eq(U.identity(I.unchanged["original-failed-export-inventory.json"]),B.two_window_export.complete_original_failed_inventory),"entire original failed inventory identity");
need(eq(U.identity(I.unchanged["original-transport-bound-diagnostic.json"]),B.two_window_export.complete_original_failed_diagnostic),"entire original failed diagnostic identity");
need(eq(U.identity(I.unchanged["original-body-source-lock.json"]),C.original_source_lock),"whole original source-lock identity");
need(eq(U.identity(I.unchanged["original-body-workflow.json"]),C.original_receipt_workflow_source),"whole original workflow identity");
need(Object.keys(L.files).length===15&&Object.keys(C.complete_original_locked_inputs).length===15,"full15 original source population");
need(eq(Object.keys(L.files).sort(),Object.keys(C.complete_original_locked_inputs).sort()),"all15 complete original paths");
for(const[n,p]of Object.entries(L.files))need(eq(p,C.complete_original_locked_inputs[n]),"complete original source identity "+n);
const steps=C.windows[0].complete_fixed_job.steps;
for(let i=0;i<W.jobs.receive.steps.length;i++)need(W.jobs.receive.steps[i].name===steps[i+1].name,"actual original step name "+i);
return{schema:"heptatorch.bool25-window1.complete-writer-pins.v1",status:"PASS_FIXED_ORIGINAL_WRITER_PINS",checks,check_count:checks.length,Python_executed:false,actual_received:false,qualification:"HOLD"};
};