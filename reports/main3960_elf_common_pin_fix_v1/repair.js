function repairUnified3960ELFCommonPin(input,U,G) {
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),checks=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true});}
 const fixed={
  elf:{blob_sha:"45a4efcce11347fdc692e0a91f8a39c34df384b9",bytes:7884,sha256:"3253a1de9f261a4cf2c22d590f96e202e7def11d3d22497a6343aaa608bb8089"},
  contract:{blob_sha:"4bdbaccb68c98e01cf9245722afffd5b1426e732",bytes:16196,sha256:"df5d36c07c5299a4e28e938816a07fd8bd0f9762fdc25bcd424a0d4cc409170d"},
  checker:{blob_sha:"16dbc2fa0c8b3ab90d4c3f3a4ecc99d293f52ca3",bytes:11446,sha256:"19606d3512b26003b3dfd66fa6250df214e3f1f105f0c984aba3dbe81666bcce"},
  common:{blob_sha:"7212a8f6e205e6d3bdb0541190f91a3d0b5b4bd2",bytes:5126,sha256:"114c309a02a5b37b7d1f5963aa94a9cb10feeb064121dd23c49a8ec9aebb8988"}
 };
 for(const [name,pin] of Object.entries(fixed)){need(typeof input[name]==="string","entire original "+name);const actual=id(input[name]);for(const k of ["blob_sha","bytes","sha256"])need(actual[k]===pin[k],"complete original "+name+"/"+k);}
 const ledger=[];
 function edit(raw,before,after,label){const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+before.length)<0,"one exact literal "+label);const result=raw.slice(0,at)+after+raw.slice(at+before.length);need(result.slice(at,at+after.length)===after,"complete new literal "+label);const inverse=result.slice(0,at)+before+result.slice(at+after.length);need(inverse===raw,"whole inverse "+label);ledger.push({label,offset:at,before,after,complete_before:id(raw),complete_after:id(result)});return result;}
 const oldCommon="1eeb078ff7055bde3c73fbb11d932c91e344b3863f81d2dbc3ecb7e5a57a7a1e";
 need(!input.elf.includes(fixed.common.sha256)&&input.elf.includes(oldCommon),"original inherited common mismatch retained");
 const elf=edit(input.elf,oldCommon,fixed.common.sha256,"ELF importer binds exact current common");
 const cut=input.elf.indexOf("\nimport collections\n");need(cut>0&&elf.slice(cut)===input.elf.slice(cut),"entire original ELF reader including all predicates unchanged");
 const ep=id(elf);
 let contract=edit(input.contract,fixed.elf.blob_sha,ep.blob_sha,"native contract exact ELF Git identity");
 contract=edit(contract,fixed.elf.sha256,ep.sha256,"native contract exact ELF whole SHA256");
 const c0=JSON.parse(input.contract),c1=JSON.parse(contract);
 need(JSON.stringify(c0.local_inputs["common.py"])===JSON.stringify(fixed.common),"original contract exact whole common");
 need(JSON.stringify(c1.local_inputs["elf.py"])===JSON.stringify(ep),"new contract complete ELF identity");
 const restored=JSON.parse(contract);restored.local_inputs["elf.py"]=c0.local_inputs["elf.py"];
 need(JSON.stringify(restored)===JSON.stringify(c0),"all other contract fields and nested arrays unchanged");
 const cp=id(contract);
 const checker=edit(input.checker,fixed.contract.sha256,cp.sha256,"consumer gate exact new native contract");
 need(input.checker.includes("inputs.module(NATIVE / name")&&checker.includes("inputs.module(NATIVE / name")&&checker.includes('"elf.py"'),"original real import of every Python consumer retained");
 const paths={
  elf:"tools/current_runtime/main3908_unified_training_native_v1/elf.py",
  contract:"tools/current_runtime/main3908_unified_training_native_v1/contract.json",
  checker:"tools/current_runtime/main3908_unified_f64_headroom_v1/check_consumers.py"
 };
 const rows=Object.entries({elf,contract,checker}).map(([role,raw])=>({role,path:paths[role],before:{...fixed[role]},after:id(raw),complete_before:input[role],complete_after:raw}));
 need(rows.length===3&&ledger.length===4,"three production paths and four exact identity edits");
 return {schema:"heptatorch.unified3960.ELF-common-pin-repair.v1",status:"PASS_EXACT_SOURCE_REPAIR_ONLY",historical_source_defect:{file:paths.elf,original_common_guard:oldCommon,actual_common:fixed.common,actual_CPython_failure_observed:false},rows,ledger,unchanged_common:fixed.common,checks,check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,units_changed:0,regression_populations_changed:false,refs_written:false};
}