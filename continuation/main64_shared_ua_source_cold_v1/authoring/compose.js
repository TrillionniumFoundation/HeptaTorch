function composeSharedCold(H, old, binding) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const count=(raw,s)=>raw.split(s).length-1;
 const pin=(p,allowEmpty=false)=>{need(p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&(allowEmpty?p.bytes>=0:p.bytes>0)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bound authority or runtime descriptor");if(p.bytes===0)need(p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","zero-byte descriptor has exact empty-byte identities");};
 const clone=x=>JSON.parse(JSON.stringify(x));
 const prefix="continuation/main64_shared_ua_source_cold_v1/";
 for(const p of [binding.M,binding.MI,binding.B,binding.BI,...Object.values(binding.final)])pin(p);
 need(binding.MIvalue.source_profile===binding.FI.profile&&binding.FI.profile===binding.FD.profile&&binding.FD.profile===binding.FR.profile,"same actual shared-source profile");
 need(binding.MIvalue.final_census.functions===4397&&binding.MIvalue.final_census.units===64,"final exact4397/64 census");
 need(binding.BIvalue.stage_rows.length===9&&binding.BIvalue.stage_rows[8].name==="shared-ua-entry","actual ninth batch stage");
 need(eq(binding.BIvalue.stage_rows[8].program,binding.final.program)&&eq(binding.BIvalue.stage_rows[8].input,binding.final.input)&&eq(binding.BIvalue.stage_rows[8].ready,binding.final.ready),"last stage actual pins");
 const patcher=(raw)=>{
  const before=raw,edits=[];
  const change=(label,a,b,n=1)=>{need(a!==b,"nonempty change "+label);need(count(raw,a)===n,"exact whole literal cardinality "+label);const prior=raw;raw=raw.split(a).join(b);need(raw.split(b).join(a)===prior,"whole inverse "+label);edits.push({label,before:a,after:b,occurrences:n});};
  const constant=(name,value)=>{const re=new RegExp("^"+name+" = [^\\n]+$","m");const row=raw.match(re);need(row,"actual constant "+name);change("constant "+name,row[0],name+" = "+JSON.stringify(value));};
  const result=()=>{let reverse=raw;for(const e of [...edits].reverse()){need(count(reverse,e.after)===e.occurrences,"reverse count "+e.label);reverse=reverse.split(e.after).join(e.before);}need(reverse===before,"entire inverse");return{raw,edits,before:H.identity(before),after:H.identity(raw)};};
  return{change,constant,result};
 };
 const q=patcher(old.Q);
 q.change("complete component description",old.Q.slice(old.Q.indexOf('"""'),old.Q.indexOf('"""',old.Q.indexOf('"""')+3)+3),
 '"""Fixed shared-UA-entry SOURCE batch and observing two-cold producer.\n\nAll materializer, batch and shared-UA-entry source authorities below are complete\nfixed identities. The original full SOURCE chain, object-domain admission and\nall compiler/linker limits remain. SOURCE private client imports execute; the\nlinked HIA image and public tensor computations do not run. This source binding\ndoes not claim actual CPython, SOURCE, cold-build or native qualification.\n"""');
 q.constant("PREFIX",prefix+"cold-source-adapter-v1/");
 q.constant("PROFILE",binding.FI.profile);
 for(const [name,p] of Object.entries({MATERIALIZER:binding.M,MATERIALIZER_INPUT:binding.MI,SOURCE_BATCH:binding.B,SOURCE_BATCH_INPUT:binding.BI,FINAL_SOURCE_PROGRAM:binding.final.program,FINAL_SOURCE_INPUT:binding.final.input,FINAL_SOURCE_DERIVATION:binding.final.derivation,FINAL_SOURCE_READY:binding.final.ready}))q.constant(name,p);
 q.change("binding failure description","the final sealed closed-round SOURCE profile is required","the final sealed shared-UA-entry SOURCE profile is required");
 q.change("exact actual4397 authority count",'counts["functions"] == 4396','counts["functions"] == 4397');
 q.change("exact authority count description","actual final4396/64 census","actual final4397/64 census");
 q.change("exact builder4397 whole-body count",'B["functions"] == B["complete_core_bodies_matched"] == 4396','B["functions"] == B["complete_core_bodies_matched"] == 4397');
 q.change("separate old and new build count description","current4396/64 scopes remain distinct","current4397/64 scopes remain distinct");
 q.change("actual4397 returned build count","current_counts=dict(functions=4396","current_counts=dict(functions=4397");
 q.change("actual nine stage batch",'len(batch_binding[2]["stage_rows"]) == 8','len(batch_binding[2]["stage_rows"]) == 9');
 q.change("explicit new materializer profile",'"main64-final-observing-source-v1"',JSON.stringify(binding.MIvalue.profile));
 q.change("actual final client root","closed-round/client14","shared-ua-entry/client14");
 q.change("ninth stopped reader status",'binding[4][4][7][0]["read_status"]','binding[4][4][8][0]["read_status"]');
 q.change("actual final object-domain roots","closed-round/source82","shared-ua-entry/source82",2);
 q.change("current transfer message","from actual closed-round only","from actual shared-UA-entry only");
 const Q=q.result();
 const qpin={path:prefix+"cold-source-adapter-v1/qualify_two_cold.py",...Q.after};
 const domain=binding.domain;
 need(domain.counts.original_units===52&&domain.counts.current_units===64&&domain.counts.omitted_original_units===0,"entire original52/current64 domain");
 const union=(sets)=>{
  const result=new Map();
  for(const p of sets.flat()){pin(p,true);const prior=result.get(p.path);need(!prior||eq(prior,p),"unique runtime identity "+p.path);result.set(p.path,p);}
  return [...result.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 };
 const I=clone(old.Ivalue);
 I.profile=binding.FI.profile;I.program=qpin;
 I.materializer=binding.M;I.materializer_input=binding.MI;
 I.source_batch_program=binding.B;I.source_batch_input=binding.BI;
 for(const role of ["program","input","derivation","ready"])I["final_source_"+role]=binding.final[role];
 Object.assign(I.build_scope,binding.MIvalue.final_census,{
  runtime:binding.FI.source_runtime,
  original_whole_unit_objects:Object.keys(domain.unchanged_original_objects).length,
  merged_client14_bytes:Object.values(binding.FI.client14).reduce((n,p)=>n+p.bytes,0),
  source_chain_order:old.donorI.build_scope.source_chain_order.concat(binding.BIvalue.stage_rows.map(r=>r.name))
 });
 I.unchanged_original_objects=domain.unchanged_original_objects;
 const additions=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].map(k=>I[k]);
 I.files=union([old.donorI.files,binding.MIvalue.files,binding.BIvalue.files,binding.FI.files,additions,[binding.M,binding.MI,qpin]]);
 I.file_count=I.files.length;I.python_count=I.files.filter(p=>p.path.endsWith(".py")).length;I.full_file_bytes=I.files.reduce((n,p)=>n+p.bytes,0);
 need(eq(I.budget,old.Ivalue.budget),"every original Q budget value");
 const iraw=JSON.stringify(I,null,2)+"\n",ipin={path:prefix+"cold-source-adapter-v1/input.json",...H.identity(iraw)};
 const extraRoles=[{path:"build/shared-ua-entry/REPORT.json",role:"shared-ua-entry-complete-source-report"},{path:"build/shared-ua-entry/FAILURE.json",role:"shared-ua-entry-source-failure"}];
 const extraPriorities=["shared-ua-entry-source-failure","shared-ua-entry-complete-source-report"];
 const headerList=(raw,name)=>JSON.parse(raw.match(new RegExp("^"+name+" = ([^\\n]+)$","m"))[1]);
 const roles=headerList(old.W,"ADDED_ROLES").concat(extraRoles),priorities=headerList(old.W,"ADDED_PRIORITIES").concat(extraPriorities);
 const w=patcher(old.W);
 w.change("actual4397 source description",old.W.slice(old.W.indexOf('"""'),old.W.indexOf('"""',old.W.indexOf('"""')+3)+3),
 '"""Fixed shared-UA-entry4397 observing SOURCE and two-cold outer controller.\n\nThe complete shared-UA-entry Q/input/profile and unchanged211/249-minute budgets\nare bound below. The original main4396 job and physical checkout names remain\nhistorical execution labels; the exact profile/census is4397. Original complete\nevidence and capacity gates remain. No activation or build/numerical claim.\n"""');
 for(const [k,v]of Object.entries({PREFIX:prefix+"outer-source-adapter-v1/",SOURCE_PROFILE:binding.FI.profile,COLD:qpin,COLD_INPUT:ipin,ADDED_ROLES:roles,ADDED_PRIORITIES:priorities}))w.constant(k,v);
 w.change("append two emission roles","== 534","== 536",2);
 w.change("append two priority roles","== 207","== 209");
 w.change("exact final4397 census",'counts["functions"] == 4396','counts["functions"] == 4397');
 w.change("explicit new M profile",'"main64-final-observing-source-v1"',JSON.stringify(binding.MIvalue.profile));
 w.change("actual final client root","closed-round/client14","shared-ua-entry/client14");
 w.change("actual final SOURCE roots","closed-round/source82","shared-ua-entry/source82",3);
 w.change("source domain message","final closed-round and observing SOURCE domains","final shared-UA-entry and observing SOURCE domains");
 const W=w.result(),wpin={path:prefix+"outer-source-adapter-v1/workflow.py",...W.after};
 const f=patcher(old.PF);
 f.change("preflight description",old.PF.slice(old.PF.indexOf('"""'),old.PF.indexOf('"""',old.PF.indexOf('"""')+3)+3),
 '"""Preflight for the fixed shared-UA-entry4397 observing SOURCE/cold component.\n\nRead every whole runtime input and compile all fixed Python sources before\nproject execution, retaining the original actual context and capacity gates.\n"""');
 for(const[k,v]of Object.entries({PREFIX:prefix+"outer-source-adapter-v1/",SOURCE_PROFILE:binding.FI.profile,COLD:qpin,COLD_INPUT:ipin,ADDED_ROLES:roles,ADDED_PRIORITIES:priorities}))f.constant(k,v);
 f.change("append two emission roles","== 534","== 536",2);
 f.change("append two priority roles","== 207","== 209");
 f.change("explicit exact4397/64 preflight scope",'and W["build_scope"] == I["build_scope"]','and W["build_scope"] == I["build_scope"]\n         and W["build_scope"]["functions"] == 4397 and W["build_scope"]["units"] == 64');
 const PF=f.result(),fpin={path:prefix+"outer-source-adapter-v1/preflight.py",...PF.after};
 const WI=clone(old.WIvalue);
 WI.profile=binding.FI.profile;
 WI.programs.cold=qpin;WI.inputs.cold=ipin;WI.programs.workflow=wpin;WI.programs.preflight=fpin;
 WI.build_scope=clone(I.build_scope);WI.source_provider=binding.final.ready;WI.source_runtime=binding.FI.source_runtime;
 WI.emission_roles=old.WIvalue.emission_roles.concat(extraRoles);WI.priority_roles=old.WIvalue.priority_roles.concat(extraPriorities);WI.role_count=WI.emission_roles.length;
 WI.files=union([old.donorWI.files,I.files,[WI.previous_observing_workflow,WI.previous_observing_preflight,WI.previous_observing_workflow_input],Object.values(WI.programs),[ipin]]);
 WI.file_count=WI.files.length;WI.python_count=WI.files.filter(p=>p.path.endsWith(".py")).length;WI.full_file_bytes=WI.files.reduce((n,p)=>n+p.bytes,0);
 need(WI.role_count===536&&WI.priority_roles.length===209&&WI.required_success_whole_roles.length===25,"exact append-only536/209/25");
 need(eq(WI.budget,old.WIvalue.budget)&&eq(WI.actual_context,old.WIvalue.actual_context)&&eq(WI.required_success_whole_roles,old.WIvalue.required_success_whole_roles),"unchanged budget/context/success evidence gate");
 const wiraw=JSON.stringify(WI,null,2)+"\n",wipin={path:prefix+"outer-source-adapter-v1/workflow-input.json",...H.identity(wiraw)};
 return {Q:{...Q,pin:qpin},I:{value:I,raw:iraw,pin:ipin},W:{...W,pin:wpin},PF:{...PF,pin:fpin},WI:{value:WI,raw:wiraw,pin:wipin}};
}
