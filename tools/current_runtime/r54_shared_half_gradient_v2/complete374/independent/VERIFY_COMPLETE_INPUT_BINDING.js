function verify374Inputs(raw,indexRaw,B,E){
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>E(a)===E(b),pin=x=>B.pin(x),empty=pin("");
 const ix=JSON.parse(indexRaw),top=JSON.parse(raw.top),pf=JSON.parse(raw.preflight),fixed=JSON.parse(raw.fixed),plan=JSON.parse(raw.plan),frozen=JSON.parse(raw.frozen);
 const H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1",candidate=H+"/r54-module80-candidate-source-v5b/candidate",nd=H+"/r54-module80-cold-v4/native";
 const ip={bytes:22939,sha256:"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},np={bytes:16773120,sha256:"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"};
 need(same(pin(indexRaw),ip)&&same(pf.source_index,ip)&&same(top.source_index,ip),"exact current source index");need(same(pf.native,np)&&same(top.native,np)&&16777216-np.bytes===4096,"exact native and original image limit");
 need(same(top.limits,ix.limits)&&same(pf.limits,ix.limits)&&Object.keys(ix.limits).length===14,"original fourteen limits");
 need(Object.keys(ix.files).length===110&&same(ix.files,pf.files),"complete110 identities");
 const bound={};for(const[n,p]of Object.entries(ix.files))bound[candidate+"/"+n]=p;bound[H+"/r54-module80-candidate-source-v5b/SOURCE_INDEX.json"]=ip;bound[nd+"/build.json"]=pf.build_report;bound[nd+"/heptatorch"]=np;need(same(bound,pf.bound_inputs)&&Object.keys(bound).length===113,"whole113 input closure");
 need(same(top.bound_build,pf.build_report)&&same(pf.build_report,{bytes:109077,sha256:"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254"}),"actual original65 build");
 need(pf.complete_cold_build_bound===true&&pf.machine_graph_reaudit_performed===false,"actual preflight scope");
 const unitNames=Object.keys(ix.files).filter(n=>n.startsWith("source82/tools/current_runtime/source/units/")).sort(),build={};for(const n of ["source82/tools/current_runtime/build.py","source82/tools/current_runtime/source/manifest.json","source82/tools/current_runtime/source/runtime.hepta","source82/tools/stack_budget/inspect_stack.py",...unitNames])build[n]=ix.files[n];need(unitNames.length===64&&same(build,pf.build_source_inputs),"complete68 source/build inputs");
 const procs=pf.compiler_and_linker_processes,units=new Set(),artifacts={},rows=[];need(procs.length===65,"original65 population");
 for(let i=0;i<65;i++){const p=procs[i];need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.stderr_bytes===0&&p.stderr_sha256===empty.sha256,"all65 clean recorded terminals");
  if(i<64){need(p.name!=="link"&&!units.has(p.name),"unique compile name");units.add(p.name);const name="source82/tools/current_runtime/source/units/"+p.name+".hepta";need(same(ix.files[name],{bytes:p.input_bytes,sha256:p.input_sha256}),"entire compile source pin");const obj={bytes:p.stdout_bytes,sha256:p.stdout_sha256};artifacts[nd+"/"+p.name+".o"]=obj;artifacts[nd+"/"+p.name+".stderr"]=empty;rows.push({unit:p.name,input:ix.files[name],object:obj});}
  else need(p.name==="link"&&same({bytes:p.stdout_bytes,sha256:p.stdout_sha256},np),"actual linker native output");
 }
 need(same([...units].sort(),unitNames.map(n=>n.split("/").pop().slice(0,-6)).sort())&&Object.keys(artifacts).length===128&&same(artifacts,pf.build_artifacts),"whole64 and128 bijections");
 need(fixed.length===187&&new Set(fixed.map(c=>c.name)).size===187&&same(plan.cases,fixed)&&same(plan.roles,["client14","canonical-client14"]),"unchanged complete original187 plan");
 need(raw.frozen===raw.client_frozen&&raw.frozen===raw.canonical_frozen&&frozen.cases_per_client===187&&frozen.total_cases===374&&same(frozen.roles,plan.roles),"original and both actual frozen manifests");
 for(const[k,n]of [["fixed","FIXED_PLAN.json"],["runner","run.py"],["cases","cases.py"]])need(same(pin(raw[k]),frozen.files["tests/integrated_module_gradient_r54_v2/"+n]),"exact original frozen "+n);
 return{schema:"r54.c8fd.original374.independent-input-binding.v1",status:"PASS",source_index:ip,native:np,original14:ix.limits,image_margin:4096,files110:110,bound_inputs113:113,build_inputs68:68,build_artifacts128:128,original65_receipts:65,compile:rows,original_fixed_plan:pin(raw.fixed),original_frozen_manifest:pin(raw.frozen),unchanged_runner:pin(raw.runner),unchanged_cases:pin(raw.cases),machine_graph_reaudit_performed:false,new_native_or_model_executed:false};
}
