function verifySaved219Reference(r,U){
 const need=(x,m)=>{if(!x)throw Error(m);},same=(a,b)=>U.canon(a)===U.canon(b);
 const pins={};for(const[path,row]of Object.entries(r.files)){need(same(U.pin(row.text),row.pin),"whole new source "+path);pins[path]=row.pin;}
 need(Object.keys(pins).length===9&&r.actual_leaves.length===9,"nine complete sources");
 for(const row of r.actual_leaves)need(same(row.pin,pins[row.path])&&row.actual_created===true&&row.full_fetch===true,"actual leaf identity");
 for(const[path,row]of Object.entries(r.dependencies))need(same(U.pin(row.text),row.pin),"whole current dependency "+path);
 need(Object.keys(r.dependencies).length===11,"all eleven common inputs");
 const changes=[];
 for(const[name,x]of Object.entries(r.whole_derivations)){
  let text=x.before;for(const e of x.edits){
   if(e.kind==="all"){need(text.split(e.before).length-1===e.count,"forward count "+name);text=text.split(e.before).join(e.after);}
   else if(e.kind==="last"){const at=text.lastIndexOf(e.before);need(at>=0,"forward last");text=text.slice(0,at)+e.after+text.slice(at+e.before.length);}
   else{need(text.split(e.before).length===2,"forward unique "+name);text=text.replace(e.before,e.after);}
  }need(text===x.after,"whole forward "+name);
  for(const e of [...x.edits].reverse()){
   if(e.kind==="all"){need(text.split(e.after).length-1===e.count,"inverse count "+name);text=text.split(e.after).join(e.before);}
   else if(e.kind==="last"){const at=text.lastIndexOf(e.after);need(at>=0,"inverse last");text=text.slice(0,at)+e.before+text.slice(at+e.after.length);}
   else{need(text.split(e.after).length===2,"inverse unique "+name);text=text.replace(e.after,e.before);}
  }need(text===x.before,"whole inverse "+name);
  changes.push({name,before:U.pin(x.before),after:U.pin(x.after),edits:x.edits.length});
 }
 const base="tools/ci/typed_saved219_reference_v1",text=n=>r.files[base+"/"+n].text;
 const plan=text("reference/fixed-inputs.json"),rows=JSON.parse(plan).cases;
 need(same(U.pin(plan),r.original36_plan)&&rows.length===36&&JSON.parse(plan).case_count===36,"original36 plan exactly");
 need(rows.map(x=>x.case_id).length===new Set(rows.map(x=>x.case_id)).size,"distinct original cases");
 need([0,1,2,4,5,6].every(d=>rows.filter(x=>x.dtype===d).length===6),"six public dtypes by six original geometries");
 const observer=text("reference/reference-observer.py"),helper=r.unchanged_observer_helpers;
 need(observer.includes(helper)&&r.original_observer.includes(helper),"five entire original helpers");
 const files={};for(const[path,pin]of Object.entries(pins))if(!path.startsWith(".github/"))files[path]=[pin.bytes,pin.sha256];
 for(const[path,row]of Object.entries(r.dependencies))files[path]=[row.pin.bytes,row.pin.sha256];
 files[r.candidate.path]=[r.candidate.pin.bytes,r.candidate.pin.sha256];
 need(same(files,r.workflow_input_pins)&&Object.keys(files).length===20,"all20 exact input table");
 const workflow=r.files[".github/workflows/typed-saved219-reference.yml"].text;
 need(workflow===r.whole_derivations.workflow.after,"whole final workflow");
 need(workflow.includes("          expected = "+JSON.stringify(files)),"exact source pin literal");
 const at=workflow.indexOf("    paths:\n"),end=workflow.indexOf("  workflow_dispatch:\n");
 const paths=workflow.slice(at,end).split("\n").filter(x=>x.trim().startsWith("- ")).map(x=>x.trim().slice(2));
 need(same(paths,[".github/workflows/typed-saved219-reference.yml",...Object.keys(files).sort()]),"self+20 exact triggers");
 need(workflow.includes("branches: [codex/hia-native-20261210-closure]")&&workflow.includes("cancel-in-progress: false"),"actual routing and no cancellation");
 need((workflow.match(/^      - name:/gm)||[]).length===14,"fourteen exact stages");
 need(r.new_actual.Torch===null&&r.new_actual.CI===null&&r.new_actual.native_comparison===null,"unbound actual qualification");
 return {schema:"heptatorch.saved219.reference36.full-source-V8.v1",status:"PASS_STATIC_FULL_SOURCE_ONLY",new_sources:pins,
  current_dependencies:Object.fromEntries(Object.entries(r.dependencies).map(([n,x])=>[n,x.pin])),whole_forward_inverse:changes,
  original_rows:36,observer_helper_count:5,workflow_inputs:20,exact_trigger_paths:21,stages:14,
  candidate_source:r.candidate,official_reference_executed:false,native_executed:false,
  static_Python_execution:r.new_actual.source_static_SDK,
  missing_original_static_report_body:r.new_actual.original_static_report_body_received===false};
}
