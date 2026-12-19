function replayCompleteMain3722Preparation(raws,I){
 const checks=[];function need(ok,label,detail){if(!ok)throw Error(label);checks.push({label,passed:true,...(detail===undefined?{}:{detail})});}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const s=JSON.parse(raws.source),c=JSON.parse(raws.controllerPeer),a=JSON.parse(raws.audit),p=JSON.parse(raws.auditPeer),controllers=JSON.parse(raws.controllers);
 need(same(c.original_subjects.root_controllers,{blob:"bcf7a8c365d5b738b384d7fc30bd2e88b64e7082",...I.identity(raws.controllers)}),"complete controller peer binds actual root controller derivation");
 need(c.complete_input.controller_raw===raws.controllers,"peer consumes same whole controller derivation");
 need(same(c.original_subjects.source_preparation,{blob:"497dbced8873985541e27f268b7db4c38e6b3ec7",...I.identity(raws.source)}),"peer binds same whole source preparation package");
 for(const name of ["compose","source","lock"])need(c.complete_input[name+"_raw"]===s.complete_inputs.sources[name],"source and controller peer consume identical complete "+name);
 need(s.complete_inputs.sources.common===controllers.complete_current_files["common.py"],"source gate consumes exact controller common.py");
 need(same(p.subject,{blob:"9c98609a5f047886e8b98dc6caf87cb19921b32d",...I.identity(raws.audit)}),"retained peer binds exact author package");
 need(same(p.complete_input.fixed,JSON.parse(a.complete_files["fixed-input.json"])),"independent audit fixed input equals complete original body input");
 need(p.complete_input.fragment===a.complete_files["audit.fragment.hepta"],"independent audit consumes exact new HIA fragment");
 const source=new Function("return ("+s.complete_program+");")()(s.complete_inputs,I);
 need(same(source,s.complete_result),"all 225 source controls and entire result reproduce",I.identity(JSON.stringify(source,null,2)+"\n"));
 const controller=new Function("return ("+c.complete_program+");")()(c.complete_input,I);
 need(same(controller,c.complete_result),"all 193 independent controller controls and entire result reproduce",I.identity(JSON.stringify(controller,null,2)+"\n"));
 const audit=new Function("return ("+a.complete_files["replay.js"]+");")()(a.complete_files);
 need(same(audit,a.complete_replay_receipt),"all 219 author retained audit controls and whole derivation reproduce",audit);
 const auditPeer=new Function("return ("+p.complete_program+");")()(p.complete_input,I);
 need(same(auditPeer,p.complete_result),"all 164 independent retained CFG controls and entire result reproduce",I.identity(JSON.stringify(auditPeer,null,2)+"\n"));
 for(const row of source.files){const file=row.path.split("/").pop(),raw=s.complete_inputs.sources[file==="source-lock.json"?"lock":file.slice(0,-3)];
  need(row.content===raw,"complete final generated production draft "+file,I.identity(raw));
 }
 for(const row of a.complete_roster.files??a.complete_roster){const raw=a.complete_files[row.name];need(typeof raw==="string"&&same(I.identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole frozen retained source member "+row.name);}
 return {schema:"heptatorch.main-ordinary3722.root-complete-preparation-replay.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_ONLY",inputs:Object.fromEntries(Object.entries(raws).map(([k,v])=>[k,I.identity(v)])),checks:checks.length,complete_checks:checks,replayed_source_controls:{source_gate:source.checks,controller_interfaces:controller.checks,retained_audit: audit.checks,retained_independent_CFG:auditPeer.checks},source:source.source,retained_fragment:audit.fragment,retained_current_whole_source:audit.current_source,complete_controller_file_identities:Object.fromEntries(Object.entries(controllers.complete_current_files).map(([k,v])=>[k,I.identity(v)])),retained_scope:a.scope,whole_main_aggregate_recomposed:false,actual_partition_feasible:false,Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
