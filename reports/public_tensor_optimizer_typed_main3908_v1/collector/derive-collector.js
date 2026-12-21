function deriveTypedCollector(I,U,G){
 const rows=[],output={},checks=[];
 function need(x,label){if(!x)throw Error(label);checks.push({label,passed:true,scope:"SOURCE_ONLY"});}
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function derive(name,parent,mutate){
   const before=parent.raw;need(typeof before==="string"&&G(before,U)===parent.pin.blob_sha&&U.identity(before).bytes===parent.pin.bytes&&U.identity(before).sha256===parent.pin.sha256,"whole parent "+name);
   let text=before;const edits=[];
   function edit(label,a,b,want=1){let count=0,at=0;while((at=text.indexOf(a,at))>=0){edits.push({ordinal:edits.length,label,offset:at,before:a,after:b});text=text.slice(0,at)+b+text.slice(at+a.length);at+=b.length;count++;}need(count===want,"exact edits "+name+" "+label);}
   mutate(edit,()=>text);
   let rev=text;for(const e of [...edits].reverse()){need(rev.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+name+"/"+e.ordinal);rev=rev.slice(0,e.offset)+e.before+rev.slice(e.offset+e.after.length);}
   need(rev===before,"complete inverse "+name);
   output[name]=text;rows.push({label:"typed "+name,path:(name==="install.py"?I.public_prefix:I.test_prefix)+"/"+name,current:true,before:{...parent.pin,complete_utf8:before},after:{...identity(text),complete_utf8:text},complete_edits:edits});return text;
 }
 function names(edit){edit("public namespace","public_tensor_optimizer_main3908_v1","public_tensor_optimizer_typed_main3908_v1",null);}
 function commonEdits(edit,text){
   for(const [a,b] of [["public_tensor_optimizer_main3908_v1","public_tensor_optimizer_typed_main3908_v1"],["main3908_optimizer_native_v1","main3908_optimizer_typed_native_v1"],["main3908-optimizer-state-v1","main3908-optimizer-typed-state-v1"],["heptatorch.public.optimizer3924.","heptatorch.public.optimizer3924.typed-state."],["heptatorch.optimizer3924.","heptatorch.optimizer3924.typed-state."]]){
     const n=text().split(a).length-1;if(n)edit("exact typed identity "+a,a,b,n);
   }
 }
 const common=derive("native_common.py",I.parents["native_common.py"],(edit,text)=>commonEdits(edit,text));
 const oldHash=I.parents["native_common.py"].pin.sha256,newHash=U.identity(common).sha256;
 function boundEdits(edit,text){commonEdits(edit,text);const n=text().split(oldHash).length-1;if(n)edit("new whole public common",oldHash,newHash,n);}
 derive("scenarios.py",I.parents["scenarios.py"],(edit,text)=>{edit("complete original15 prefix plus typed15",text(),text()+I.scenarios_tail);});
 derive("backends.py",I.parents["backends.py"],(edit,text)=>{
   for(const row of I.backend_insertions){need(row.before==="","insert-only backend method");const at=row.offset;const anchor=text().slice(at,at+100);need(anchor.length===100&&text().indexOf(anchor)===at,"unique backend insertion anchor");edit("original native scalar-default thin method "+row.class,anchor,row.after+anchor);}
 });
 derive("readback.py",I.parents["readback.py"],(edit,text)=>{
   commonEdits(edit,text);
   edit("new exact native population status","PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_NATIVE","PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_NATIVE");
   edit("complete native cases and four Owners",'len(report["case_outputs"])==15 and len(report["complete_Owner_journals"])==2','len(report["case_outputs"])==len(report["cases"])==30 and len(report["complete_Owner_journals"])==4');
   edit("native population explanation","complete actual15 native Module/optimizer scenarios and both original Owners","complete original15 plus typed15 native cases and four exact Owners");
   edit("distinct Owner roots",'len(owners)==2,"two distinct actual Owner journal roots"','len(owners)==4,"four distinct actual Owner journal roots"');
   edit("two actual purity cases",'row["id"]=="state-read-does-not-sync-config"','row["id"] in ("state-read-does-not-sync-config","typed-f64-scheduler-retains-state")');
   edit("purity population",'len(purity)==1,"one complete raw-wire state-read purity observation"','len(purity)==2,"two complete raw-wire state-read purity observations"');
   edit("actual finite census","actual_joint_Module_optimizer_cases=15,actual_original_Owners=2","actual_joint_Module_optimizer_cases=30,actual_original_Owners=4");
 });
 derive("worker.py",I.parents["worker.py"],(edit,text)=>{
   boundEdits(edit,text);
   edit("case count declaration","all and only15 own3924 shared training/state scenarios","all original15 plus typed15 own3924 shared training/state scenarios");
   const n=text().split("PASS_OPTIMIZER3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED").length-1;
   edit("typed installation status","PASS_OPTIMIZER3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","PASS_OPTIMIZER_TYPED3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED",n);
   edit("original and two typed foreign Owners",'len(backend.runtimes)==2,"one primary and one explicit foreign Owner"','len(backend.runtimes)==4,"one primary and three explicit foreign Owners"');
   edit("new complete population status","PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_","PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_");
 });
 derive("run.py",I.parents["run.py"],(edit,text)=>{
   boundEdits(edit,text);
   edit("typed installation status","PASS_OPTIMIZER3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","PASS_OPTIMIZER_TYPED3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED");
   edit("typed exact reference status","PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE","PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_FIXED_REFERENCE");
   edit("strict thirty output rows",'len(reference_report["case_outputs"])==len(reference_report["cases"])==15','len(reference_report["case_outputs"])==len(reference_report["cases"])==30');
   edit("unique thirty IDs",'len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==15','len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==30');
   edit("reference count explanation","all15 exact-reference training/state cases actually completed","all30 exact-reference training/state cases actually completed");
   edit("complete two cold corpus",'len(native)==2 and len(reference_report["cases"])==15','len(native)==2 and len(reference_report["cases"])==30');
   edit("sixty full comparisons",'len(report["complete_comparisons"])==30,"all30 exact finite cross-execution comparisons"','len(report["complete_comparisons"])==60,"all60 exact finite cross-execution comparisons"');
   edit("finite actual status","PASS_FINITE_OWN3924_MODULE_OPTIMIZER15_AND_FIXED_REFERENCE_ONLY","PASS_FINITE_TYPED3924_MODULE_OPTIMIZER30_AND_FIXED_REFERENCE_ONLY");
   edit("comparison receipt","actual_Module_optimizer_comparisons=30","actual_Module_optimizer_comparisons=60");
   edit("typed finite success flag","own3924_public_joint_finite_scope_passed","own3924_typed_public_joint_finite_scope_passed");
 });
 derive("install.py",I.parents["install.py"],(edit,text)=>{
   boundEdits(edit,text);
   edit("own image relocation count","==32638","==32639");
   edit("own image call count","==43728","==43729");
   edit("typed admission status","ADMITTED_OWN3924_LOWLEVEL_MODULE_OPTIMIZER_UNEXECUTED","ADMITTED_TYPED3924_LOWLEVEL_MODULE_OPTIMIZER_UNEXECUTED");
   edit("typed installation status","PASS_OPTIMIZER3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED","PASS_OPTIMIZER_TYPED3924_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED");
 });
 derive("native_source_controls.py",I.parents["native_source_controls.py"],(edit,text)=>commonEdits(edit,text));
 need(output["scenarios.py"].startsWith(I.parents["scenarios.py"].raw),"all original fifteen scenarios and comparison function exact");
 need(output["run.py"].includes('type(reference_report["case_outputs"]) is list')&&output["run.py"].includes('fact["path"]==str(expected_path)')&&output["run.py"].includes('len(reference_report["case_outputs"])==len(reference_report["cases"])==30'),"complete fixed reference count and ordered path predicates retained");
 return {schema:"heptatorch.optimizer3924.typed-state.collector-derivation.v1",status:"PASS_SOURCE_ONLY",output,rows,complete_checks:checks,checks:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,full_Optimizer_qualified:false};
}