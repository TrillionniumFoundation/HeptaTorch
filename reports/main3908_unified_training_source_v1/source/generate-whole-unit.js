async function generateUnifiedTrainingUnitBatch(start,end,tools,store,load) {
 const E=new Function(load("UF:env")+";return env;")()(tools,store,load),pins=load("UF:pins"),T=new Function(load("UF:raw:"+pins.tools.blob_sha)+";return createStateCopySourceTools;")()(E),F=new Function(load("UF:final-compose-code")+";return createUnifiedTrainingSource;")()(E,T);
 const D=load("UF:final-D"),R=load("UF:final-R"),L=load("UF:final-layout"),C=load("UF:C"),typed=load("UF:raw:"+pins.typed.blob_sha),ledger=JSON.parse(load("UF:raw:"+pins.typed_inverse.blob_sha)),records=C.complete_units.map(p=>({name:p.name,pin:p,raw:load("UF:raw:"+p.blob_sha)})),old=Object.fromEntries(load("UF:new-units").map(p=>[p.name,p])),units=load("UF:final-units"),returns=load("UF:final-unit-returns");
 if(units.length!==start||returns.length!==start)throw Error("exact next deterministic unit slot");
 for(let i=start;i<Math.min(end,records.length);i++){
  const name=records[i].name,result=F.unit(D,L,records,R,typed,ledger,name),originalRaw=JSON.stringify(result)+"\n";
  store("UF:final-unit-inflight",{index:i,name,complete_return:originalRaw});
  const pin=E.identity(result.raw),same=old[name]&&E.same(pin,old[name]),row={name,path:"tools/current_runtime/main3908_unified_f64_headroom_v1/units/"+name+".hepta",...pin,reused_complete_3956_verified_body:!!same};
  if(!same)await E.freeze("training3960-whole-unit-"+name,result.raw);
  const parsed=T.parse(result.raw);parsed.program_header=parsed.name;parsed.name=name;store("UF:final-parsed:"+name,parsed);
  const other={...result};delete other.raw;
  returns.push({name,complete_return_identity:E.identity(originalRaw),complete_key_order:Object.keys(result),raw_source:row,complete_other_fields:other});
  units.push(row);store("UF:final-units",units);store("UF:final-unit-returns",returns);store("UF:final-unit-inflight",null);
  if(pin.blob_sha!==records[i].pin.blob_sha)store("UF:raw:"+pin.blob_sha,null);
 }
 return units.slice(start);
}