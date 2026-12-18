function reviewA0ebActualCompilerMetadata(buildRaw, oldNativePacket, oldSourcePacket, identity, parseJson) {
 const need=(v,m)=>{if(!v)throw Error("actual a0eb child report: "+m);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const rawFiles=Object.fromEntries(oldNativePacket.complete_files.map(r=>[r.path,r.content]));
 const sourceFiles=Object.fromEntries(oldSourcePacket.complete_files.map(r=>[r.path,r.content]));
 const contract=parseJson(rawFiles[oldNativePacket.namespace+"/contract.json"]).value;
 const plan=parseJson(sourceFiles[contract.source_plan_path]).value;
 need(same(identity(buildRaw),{bytes:116182,sha256:"55a90d0d1f8a5653b82218111061b2a3581b7db9bebfdb1918ccacf18099205a"}),"entire observed original child report");
 const build=parseJson(buildRaw).value;
 need(build.status==="FAIL"&&build.error==="native tool refused: link"&&build.error_type==="ValueError","original failure remains failure");
 need(build.source_sha256===contract.candidate.sha256&&build.functions===3424&&build.complete_core_bodies_matched===3424&&build.units_planned===62,"actual exact original source and complete unit census");
 need(plan.source.sha256===contract.candidate.sha256&&plan.complete_function_count===3424&&plan.units_planned===62,"whole independent original source plan");
 const planned=new Map(plan.unit_roster.map(r=>[r.name,r]));
 need(planned.size===62&&build.units.length===62&&build.processes.length===63,"no omitted duplicate or added native child");
 const root=build.processes[62].cwd,empty="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",rows=[],seen=new Set();let sum=0;
 for(let i=0;i<62;i++){
  const unit=build.units[i],p=build.processes[i],wanted=plan.unit_roster[i];
  need(!seen.has(unit.name)&&unit.name===wanted.name&&p.name===unit.name,"entire actual original unit and child order");seen.add(unit.name);
  need(unit.source_sha256===wanted.source.sha256&&p.input_bytes===wanted.source.bytes&&p.input_sha256===wanted.source.sha256,"all complete source input identities");
  need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.stderr_bytes===0&&p.stderr_sha256===empty,"all actual compiler exits and both complete EOF streams");
  need(p.stdout_sha256===unit.object_sha256&&p.stdout_bytes===unit.object_bytes&&unit.compiler_exit===0&&unit.compiler_stderr_bytes===0,"whole reported compiler output objects");
  need(same(p.tool_identity,contract.compiler)&&p.timeout_seconds===120&&same(p.environment,{PATH:""})&&p.cwd===root&&same(p.argv,[root+"/toolchain/stack-module-compiler"]),"actual fixed compiler argv cwd tool environment and budget");
  need(unit.object_bytes>0&&unit.object_bytes<=contract.limits.object_bytes,"every original object extent gate");
  sum+=unit.object_bytes;rows.push({name:unit.name,source:{bytes:wanted.source.bytes,sha256:wanted.source.sha256},object:{bytes:unit.object_bytes,sha256:unit.object_sha256},complete_process:p});
 }
 const link=build.processes[62];
 need(link.name==="link"&&link.started===true&&link.exit_code===2&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stdout_bytes===0&&link.stderr_bytes===0&&link.stdout_sha256===empty&&link.stderr_sha256===empty,"precise observed linker refusal with complete empty stdout and stderr");
 need(same(link.tool_identity,contract.linker)&&link.timeout_seconds===120&&same(link.environment,{PATH:""})&&same(link.argv,[root+"/toolchain/stack-linker-session"]),"entire original actual linker invocation");
 need(link.input_bytes===sum+36+62*8&&link.input_bytes===16299836&&link.input_sha256==="1db6430d094eaec86e949b38890fd4fbe7bf073e9b28d1ec69bb1140ba03ab96","all62 object extents and full original link request identity");
 const normalized=x=>Array.isArray(x)?x.map(normalized):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalized(x[k])])):x;
 need(same(normalized(build.limits),normalized(contract.limits))&&build.stack.maximum_path_bytes<=contract.limits.stack_path_bytes,"original whole limits and measured static stack acceptance");
 return{source:contract.candidate,compiler:contract.compiler,linker:contract.linker,count:62,sum_object_bytes:sum,whole_original_builder_limits:build.limits,complete_processes:rows,complete_actual_link_process:link,link_input_census_matches:true,qualification:"HOLD"};
}