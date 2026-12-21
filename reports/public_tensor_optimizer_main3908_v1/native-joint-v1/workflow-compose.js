function buildOptimizer3924Workflow(input,U,G) {
 const checks=[];const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 const pin=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const original=input.complete_dtype_workflow;
 need(same(pin(original),input.dtype_workflow),"whole original dtype workflow");
 const start=original.indexOf("    steps:\n");
 need(start>=0,"exact original steps block");
 const body=original.slice(start+"    steps:\n".length);
 const cuts=[...body.matchAll(/^      - name: (.*)$/gm)].map(m=>({at:m.index,name:m[1]}));
 need(cuts.length===32,"all32 original steps");
 const steps=cuts.map((x,i)=>({name:x.name,raw:body.slice(x.at,i+1<cuts.length?cuts[i+1].at:body.length)}));
 need(steps[0].raw.includes("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803")
  &&steps[29].raw.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),
  "exact original action pins");
 let header=input.templates.header;
 for(const name of ["NATIVE","INTERFACE","TOOLCHAIN"]){
   const p=input[name.toLowerCase()];need(/^[0-9a-f]{64}$/.test(p.sha256),"complete contract pin "+name);
   const token="@"+name+"@";need(header.includes(token),"contract replacement exists "+name);
   header=header.split(token).join(p.sha256);
 }
 need(!/@[A-Z]+@/.test(header),"all exact source contract substitutions");
 const originalArchive=steps[28].raw;
 const begin=originalArchive.indexOf("          roots = ");
 const end=originalArchive.indexOf("          manifest = helper.pack");
 need(begin>=0&&end>begin,"complete original archive boundaries");
 let archive=originalArchive.slice(0,begin)+input.templates.archive_inputs+originalArchive.slice(end);
 archive=archive.replace("name: Archive every source, original ZIP and actual cold stream with mode-preserving complete readback",
                         "name: Archive all complete own3924 sources products and actual process streams");
 archive=archive.replace('root = runner / "hia-public-dtype-sysv"','root = runner / "hia-optimizer3924"');
 const raw=header+steps.slice(0,28).map(x=>x.raw).join("")+input.templates.extra+
   steps.slice(28).map(x=>x.raw).join("")+archive+input.templates.upload;
 let position=0;const preserved=[];
 for(let ordinal=0;ordinal<steps.length;ordinal++){
  const step=steps[ordinal],at=raw.indexOf(step.raw,position);
  need(at>=position,"entire original step retained in order "+ordinal);
  preserved.push({ordinal,name:step.name,...pin(step.raw),offset:at});
  position=at+step.raw.length;
 }
 const native=raw.slice(raw.indexOf("  native:\n"));
 need([...native.matchAll(/^      - name:/gm)].length===42,"32 original plus10 explicit native steps");
 need(raw.includes("    needs: source\n    if: false\n"),"native disabled until exact actual source qualification");
 need(archive.endsWith(originalArchive.slice(end)),"complete original archive mode and whole-body readback unchanged");
 const report={schema:"heptatorch.optimizer3924.source-workflow-composition.v1",status:"PASS_SOURCE_CONSTRUCTION_ONLY",
  before:input.dtype_workflow,after:pin(raw),complete_original_steps:preserved,complete_checks:checks,
  source_steps:3,native_steps:42,original_native_steps:32,added_native_steps:10,
  source_timeout_minutes:15,original_native_timeout_minutes:360,original_run_bodies_unchanged:true,
  original_archive_reader_unchanged:true,original_dtype_precedes_own_installation:true,
  native_execution_enabled:false,actual_CPython:false,actual_native:false,actual_Torch:false};
 return {workflow:raw,report,archive_derivation:{complete_before:originalArchive,complete_after:archive,
   complete_original_readback_tail_unchanged:true}};
}