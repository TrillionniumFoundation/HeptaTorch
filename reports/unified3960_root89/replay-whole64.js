"use strict";
function createUnifiedTrainingGraphReplay(U) {
 const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(v,m){if(!v)throw Error(m);}
 async function replay(I,readSource,capture){
  need(typeof readSource==="function"&&typeof capture==="function","explicit complete read and before-equality capture callbacks");
  const reads=[],checks=[],check=(v,m)=>{checks.push({label:m,pass:!!v});need(v,m);};
  async function read(pin,label){const raw=await readSource(pin);need(typeof raw==="string","whole raw source string "+label);const identity=U.identity(raw);check(same(identity,pin),"complete immutable source "+label);reads.push({label,pin,identity});return raw;}
  try{
   const tr=await read(I.source_tools,"original-source-parser");
   const T=new Function(tr+";return createStateCopySourceTools;")()(U),units=[];
   check(I.units.length===64&&new Set(I.units.map(x=>x.name)).size===64,"exact complete64 physical units");
   for(const pin of I.units){const raw=await read(pin,pin.name),p=T.parse(raw),header=pin.name==="rng03"?"tensor_rng_frozen03":pin.name==="owners"?"tensor_generator_owners01":pin.name;
    check(p.name===header,"exact original program header "+pin.name);p.program_header=p.name;p.name=pin.name;units.push(p);
    check(p.rows.length<=256&&p.rows.filter(r=>!r.external).length<=256&&p.blocks<=2560&&p.instructions<=8192&&p.identity.bytes<=1048576,"complete compiler hard bounds "+pin.name);
    for(const r of p.rows.filter(r=>!r.external))check(r.blocks<=256,"complete function block bound "+pin.name+"/"+r.name);
   }
   const main=T.graph(units),mainRaw=JSON.stringify(main,null,2)+"\n";capture("complete-main-graph-before-equality",mainRaw);
   check(same(U.identity(mainRaw),I.expected_main_graph),"entire generated main graph exact");
   const joint=await read(I.owner_probe,"whole-original-owner-probe"),p=T.parse(joint);
   check(p.name==="tensor_generator_owners01","exact Owner probe program header");p.program_header=p.name;p.name="owners";
   const probe=T.graph(units.map(x=>x.name==="owners"?p:x)),probeRaw=JSON.stringify(probe,null,2)+"\n";capture("complete-probe-graph-before-equality",probeRaw);
   check(same(U.identity(probeRaw),I.expected_probe_graph),"entire generated probe graph exact");
   check(main.complete_core_definitions.length===3960&&main.all_calls===44405&&main.external_calls===31812,"whole current3960 main census");
   check(probe.complete_core_definitions.length===3960&&probe.all_calls===44413&&probe.external_calls===31819,"whole current3960 probe census");
   check(main.external_calls<32768&&probe.external_calls<32768,"both complete strict call bounds");
   const report={schema:"heptatorch.unified-training.complete-physical-source-replay.v1",status:"PASS_WHOLE64_SOURCE_GRAPH_ONLY",complete_main_graph:main,complete_probe_graph:probe,complete_checks:checks,checks:checks.length,complete_read_roster:reads,actual_CPython:false,actual_compiler:false,actual_native:false,actual_ELF_stack_cold_builds:false,old_image_qualification_transferred:false};
   capture("complete-original-return-before-equality",JSON.stringify(report,null,2)+"\n");
   return report;
  }catch(error){capture("complete-failure",{error,complete_checks:checks,complete_read_roster:reads});throw error;}
 }
 return {replay};
}
