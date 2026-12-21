function deriveTypedToolchain(I,U,G){
 const checks=[],id=r=>({blob_sha:G(r,U),...U.identity(r)}),need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 const before=I.controller.raw,source=I.old_common_sha256,at=before.indexOf(source);
 need(["blob_sha","bytes","sha256"].every(k=>id(before)[k]===I.controller.pin[k]),"complete original controller");
 need(at>=0&&before.indexOf(source,at+1)<0,"unique common import binding");
 const raw=before.slice(0,at)+I.new_common.sha256+before.slice(at+source.length);
 need(raw.slice(0,at)+source+raw.slice(at+I.new_common.sha256.length)===before,"whole controller exact inverse");
 const path=I.root+"/toolchain.py",controller={path,...id(raw)};
 const old=JSON.parse(I.contract.raw),config=JSON.parse(I.contract.raw);
 need(["blob_sha","bytes","sha256"].every(k=>id(I.contract.raw)[k]===I.contract.pin[k]),"whole original toolchain contract");
 config.candidate_source=I.source;config.controller=controller;
 const output={[path]:raw},production=[controller];
 for(const [name,p]of Object.entries(config.runtime_builder_sources)){
   const row=I.basis[name];need(row&&["blob_sha","bytes","sha256"].every(k=>id(row.raw)[k]===p[k]),"entire unchanged tool body "+name);
   const newPath=I.root+"/"+name;config.runtime_builder_sources[name]={...p,path:newPath};output[newPath]=row.raw;production.push({path:newPath,...id(row.raw)});
 }
 config.fixed_source_parents={...old.fixed_source_parents,continuation:I.source_publication,original_toolchain_source_parent:old.fixed_source_parents.continuation};
 for(const key of Object.keys(old))if(!["candidate_source","controller","runtime_builder_sources","fixed_source_parents"].includes(key))need(JSON.stringify(config[key])===JSON.stringify(old[key]),"all original contract field "+key);
 need(config.fresh_runtime_input_copies===427&&config.upstream_support_sources===413&&config.fresh_phases.join(",")==="bootstrap,session,runtime","all original process and input populations");
 const cr=JSON.stringify(config,null,2)+"\n",cp={path:I.root+"/toolchain-contract.json",...id(cr)};output[cp.path]=cr;production.push(cp);
 const publicOld=JSON.parse(I.interface.raw),pub=JSON.parse(I.interface.raw);
 need(["blob_sha","bytes","sha256"].every(k=>id(I.interface.raw)[k]===I.interface.pin[k]),"complete typed public before");
 for(const p of production){
   const priorPath=p.path.replace("main3908_optimizer_typed_native_v1","main3908_optimizer_native_v1");
   need(!!pub.production_files[priorPath],"exact prior toolchain dependency");
   delete pub.production_files[priorPath];pub.production_files[p.path]=p;
 }
 pub.actual_gate.fresh_toolchain.contract=cp;
 for(const key of Object.keys(publicOld))if(!["production_files","actual_gate"].includes(key))need(JSON.stringify(pub[key])===JSON.stringify(publicOld[key]),"complete other public field "+key);
 const priorGate={...pub.actual_gate,fresh_toolchain:{...pub.actual_gate.fresh_toolchain,contract:publicOld.actual_gate.fresh_toolchain.contract}};
 need(JSON.stringify(priorGate)===JSON.stringify(publicOld.actual_gate),"all native and public gates unchanged");
 const pr=JSON.stringify(pub,null,2)+"\n",pp={path:I.interface.pin.path,...id(pr)};output[pp.path]=pr;production.push(pp);
 return{schema:"heptatorch.optimizer3924.typed-toolchain-complete-derivation.v1",output,production,complete_before:I,
 controller_edit:{offset:at,before:source,after:I.new_common.sha256},whole_contract_before:I.contract.raw,whole_contract_after:cr,
 whole_interface_before:I.interface.raw,whole_interface_after:pr,complete_checks:checks,checks:checks.length,
 actual_CPython:false,actual_native:false,actual_compiler:false,actual_Torch:false};
}