function composeCumsumAD(plan,originalUnits,replacements,placements,U,G) {
  const need=(v,m)=>{if(!v)throw new Error(m);};
  const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  need(plan.source.bytes===12837451 && plan.source.sha256==="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b","exact complete parent source");
  const expected=["cumsumad_f32_v1_back","cumsumad_f32_v1_check","cumsumad_f32_v1_getw","cumsumad_f32_v1_make","partial_apply_node","partial_check_node","u1524_rankn_i64_cumsum_tensor"];
  need(JSON.stringify(Object.keys(replacements).sort())===JSON.stringify(expected),"exact seven candidate bodies");
  const fixedPlacements={cumsumad_f32_v1_check:"main_callforward_3908_v1_61",cumsumad_f32_v1_back:"main_callforward_3908_v1_61",cumsumad_f32_v1_getw:"main_callforward_3908_v1_57",cumsumad_f32_v1_make:"main_callforward_3908_v1_57",u1524_rankn_i64_cumsum_tensor:"main_callforward_3908_v1_57",u1524_rankn_i64_cumsum_command:"main_callforward_3908_v1_57"};
  need(JSON.stringify(Object.keys(placements).sort().map(k=>[k,placements[k]]))===JSON.stringify(Object.keys(fixedPlacements).sort().map(k=>[k,fixedPlacements[k]])),"explicit same64 source placement");
  const storage=Object.fromEntries(plan.unit_storage_receipts.map(r=>[r.name,r]));
  need(Object.keys(originalUnits).length===64&&plan.unit_roster.length===64,"all64 complete inputs");
  const oldCore={},unitBodies={},headers={};
  for(const row of plan.unit_roster){
    const raw=originalUnits[row.name],pin=storage[row.name];
    need(typeof raw==="string"&&identity(raw).blob_sha===pin.blob_sha&&U.identity(raw).bytes===pin.bytes&&U.identity(raw).sha256===pin.sha256,"whole original unit "+row.name);
    need(!raw.includes("63290"),"new kind unoccupied in every original unit");
    const byName={};
    for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)){
      need(!byName[m[1]],"unique local function");
      const body={name:m[1],unit:row.name,character_offset:m.index,raw:m[0]};
      byName[m[1]]=body;
      if(row.name.startsWith("main_")){need(!oldCore[m[1]],"unique original core body");oldCore[m[1]]=body;}
    }
    need(JSON.stringify(Object.keys(byName))===JSON.stringify(row.complete_defined_function_order),"complete original function order");
    unitBodies[row.name]=byName;headers[row.name]=raw.split("\n")[0];
  }
  need(Object.keys(oldCore).length===3908,"all3908 original bodies");
  const current={...oldCore};
  for(const name of expected){
    const raw=replacements[name],head=raw.match(/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/);
    need(head&&head[1]===name&&raw.endsWith("\nend\n"),"whole candidate body "+name);
    need(name.startsWith("cumsumad_")?!oldCore[name]:!!oldCore[name],"new versus replaced identity");
    current[name]={name,unit:placements[name]||oldCore[name].unit,raw};
  }
  for(const [name,unit] of Object.entries(placements))current[name]={...current[name],unit};
  const order={};
  for(const row of plan.unit_roster)order[row.name]=row.complete_defined_function_order.filter(n=>!placements[n]||placements[n]===row.name);
  for(const [name,unit] of Object.entries(placements))if(!order[unit].includes(name))order[unit].push(name);
  const providers={};
  for(const row of plan.unit_roster)for(const name of row.exports){
    const body=oldCore[name]?current[name]:unitBodies[row.name][name];
    need(body&&!providers[name],"complete original global provider");providers[name]=body;
  }
  for(const name of expected.filter(n=>n.startsWith("cumsumad_"))){need(!providers[name],"new global name");providers[name]=current[name];}
  const abi=raw=>{
    const m=raw.split("\n")[0].match(/^fn (\w+)\((.*?)\) -> \((.*?)\) effects\((.*?)\)/);
    need(m,"exact original three-segment ABI");
    const a=[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
    need(a[0].length<=16&&a[1].length<=3,"unchanged ABI hard caps");return a;
  };
  const units={},metrics=[],dependencies={},changed=[],derivations=[],calls={all:0,external:0};
  for(const row of plan.unit_roster){
    const before=originalUnits[row.name];let after=before,imports=row.imports;
    if(row.name.startsWith("main_")){
      const names=order[row.name],definitions=names.map(n=>current[n]);
      const imported=[...new Set(definitions.flatMap(x=>[...x.raw.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1])).filter(n=>!names.includes(n)))].sort();
      const oldImports={};for(const line of before.split("\n")){const m=line.match(/^fn (\w+).* external\(\)$/);if(m)oldImports[m[1]]=line+"\n";}
      imports={};
      const declarations=imported.map(name=>{
        const body=providers[name];need(body,"complete provider "+name);
        const generated=body.raw.split("\n")[0].replace(/entry\(\w+\)$/,"external()")+"\n";
        imports[name]=abi(generated);
        if(oldImports[name])need(JSON.stringify(abi(oldImports[name]))===JSON.stringify(imports[name]),"unchanged complete imported ABI "+name);
        return oldImports[name]||generated;
      }).join("");
      const generated=headers[row.name]+"\nexports("+names.join(",")+")\n"+declarations+definitions.map(x=>x.raw).join("");
      const differs=definitions.some(x=>!unitBodies[row.name][x.name]||unitBodies[row.name][x.name].raw!==x.raw)||Object.keys(unitBodies[row.name]).length!==names.length;
      if(differs){after=generated;changed.push(row.name);}
      else need(generated===before,"all other complete source bytes unchanged");
      dependencies[row.name]=[...new Set(imported.map(n=>providers[n].unit))].sort();
      for(const body of definitions){const targets=[...body.raw.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1]);calls.all+=targets.length;calls.external+=targets.filter(n=>!names.includes(n)).length;}
      const facts={name:row.name,path:row.path,functions:names.length,signatures:names.length+imported.length,blocks:(after.match(/^block /gm)||[]).length,instructions:(after.match(/ = /g)||[]).length,complete_defined_function_order:names,exports:names,imports,source:U.identity(after)};
      need(facts.functions<=65&&facts.blocks<=1000&&facts.instructions<=3600,"unchanged original packing limits "+row.name);
      need(facts.signatures<=256&&facts.source.bytes<=1048576,"unchanged original per-unit hard limits "+row.name+" signatures="+facts.signatures+" bytes="+facts.source.bytes);
      metrics.push(facts);
    }else{dependencies[row.name]=plan.module_dependencies[row.name];metrics.push(row);for(const body of Object.values(unitBodies[row.name])){const targets=[...body.raw.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1]);calls.all+=targets.length;calls.external+=targets.filter(n=>!unitBodies[row.name][n]).length;}}
    units[row.name]=after;
    if(after!==before)derivations.push({unit:row.name,before:identity(before),after:identity(after),complete_before:before,complete_after:after,original_function_order:row.complete_defined_function_order,current_function_order:order[row.name]});
  }
  const resolved=new Set(),resolution=[];
  while(resolved.size<64){const ready=Object.entries(dependencies).filter(([n,ds])=>!resolved.has(n)&&ds.every(d=>resolved.has(d))).map(([n])=>n).sort();need(ready.length>0,"unchanged no-module-cycle predicate");for(const n of ready)resolved.add(n);resolution.push(ready);}
  need(calls.external<32768,"unchanged strict external-call prediction");
  need(JSON.stringify(changed.slice().sort())===JSON.stringify(["main_callforward_3908_v1_43","main_callforward_3908_v1_44","main_callforward_3908_v1_45","main_callforward_3908_v1_53","main_callforward_3908_v1_57","main_callforward_3908_v1_61"]),"only six whole units differ");
  for(const [name,old] of Object.entries(oldCore))if(!expected.includes(name))need(current[name].raw===old.raw,"all3905 other original bodies exact");
  const ordered=plan.whole_original_topological_function_order.concat(["cumsumad_f32_v1_check","cumsumad_f32_v1_back","cumsumad_f32_v1_getw","cumsumad_f32_v1_make"]);
  need(new Set(ordered).size===3912&&ordered.every(n=>current[n]),"complete distinct candidate population");
  const aggregate="hia-asm.v1 hepta.hia.program.v8 main3908_cumsum_autograd_f32_v1\n"+ordered.map(n=>current[n].raw).join("");
  const manifest={schema:"heptatorch.complete-runtime-source.v1",name:"main3908-cumsum-autograd-f32-v1",runtime:{path:"runtime.hepta",sha256:U.identity(aggregate).sha256,functions:3912,blocks:(aggregate.match(/^block /gm)||[]).length,instructions:(aggregate.match(/ = /g)||[]).length},units:plan.unit_roster.map(r=>({name:r.name,path:r.path,sha256:U.identity(units[r.name]).sha256}))};
  return {schema:"heptatorch.main3908.cumsum-autograd.f32-source-composition.v1",status:"SOURCE_ONLY_COMPOSED_NOT_COMPILED",parent_source:plan.source,source:identity(aggregate),aggregate,manifest,units,unit_roster:metrics,module_dependencies:dependencies,module_resolution:resolution,complete_unit_derivations:derivations,changed_units:changed,core_functions:3912,total_native_defined_functions:3940,global_exports:Object.keys(providers).length,original_unchanged_bodies:3905,original_changed_bodies:3,new_bodies:4,whole_original_supports_unchanged:true,all_calls:calls.all,predicted_external_calls:calls.external,strict_external_limit:32768,compiler_executed:false,native_executed:false,numeric_qualified:false};
}