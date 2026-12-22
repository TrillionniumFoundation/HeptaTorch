async function reviewRetainedMseCandidate(read,U,G) {
  const pins={
  "component": {
    "path": "tools/current_runtime/main3908_mse_retained_saved6_v1/complete-function-component.json",
    "blob_sha": "47ba3d04f38593e5cd4e936186a7d0f3d480026f",
    "bytes": 32944,
    "sha256": "f915c2145ef17b891f9453b30fe229dd680ef07a3fa3f726c0f1b0d5ba3124f2"
  },
  "unit": {
    "role": "saved_unit57",
    "path": "tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta",
    "blob_sha": "346b67f038779e8fcf9b7c0b1550558b12b0ccde",
    "bytes": 310949,
    "sha256": "49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"
  },
  "reviewer": {
    "path": "tools/current_runtime/main3908_f64_mse_scalar_broadcast_v1/review-function-calls.js",
    "blob_sha": "8bc567165e42010bc11cae6d40a76df614731d70",
    "bytes": 7405,
    "sha256": "5c0da0721e5e4fdf6b9c7afb64421115bcb7cc2c2624e0687f9bd749964b293d"
  },
  "historical_input": {
    "path": "tools/current_runtime/main3908_f64_mse_scalar_broadcast_v1/finite-call-input.json",
    "blob_sha": "c896612b252993dec0a70ce1a507b2c6e4e9dbb5",
    "bytes": 199805,
    "sha256": "be22336820ae408e028a4ba9d0e6a67666b40bebf4a72d804604958348546f9e"
  }
};

  const raw={};
  for(const [role,pin] of Object.entries(pins)){
    const value=await read(pin);
    if(typeof value!=="string"||G(value,U)!==pin.blob_sha||U.identity(value).bytes!==pin.bytes||U.identity(value).sha256!==pin.sha256)throw Error("whole identity "+role);
    raw[role]=value;
  }
  const C=JSON.parse(raw.component),r=C.replacements[0],e=r.edits[0];
  if(C.replacements.length!==1||C.additions.length||C.moves.length)throw Error("one replacement");
  if(raw.unit.slice(...r.source_range)!==r.before)throw Error("complete original function");
  const afterPrefix=r.after.slice(...e.after_exact_from_complete_after_range);
  if(r.before.split(e.before_exact).length!==2||r.after.split(afterPrefix).length!==2||
      r.before.replace(e.before_exact,afterPrefix)!==r.after||
      r.after.replace(afterPrefix,e.before_exact)!==r.before)throw Error("complete inverse");
  if(r.before.slice(...C.suffix.before_range)!==r.after.slice(...C.suffix.after_range))throw Error("original F32 suffix");
  const names=[...new Set([...r.after.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))];
  const headers=names.map(name=>{
    const fromUnit=raw.unit.match(new RegExp("^fn "+name+"\\([^\\n]+","m"));
    const fresh=C.required_existing_external_declarations.find(x=>x.name===name);
    if(!fromUnit&&!fresh)throw Error("declared callee "+name);
    return (fromUnit?fromUnit[0]:fresh.declaration).replace(/entry\(\w+\)$/,"external()");
  });
  function parse(source){
    const matches=[...source.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\((\w+)\)|external\(\))$/gm)];
    return matches.map((m,i)=>({name:m[1],args:m[2]?m[2].split(",").map(p=>{const [name,type]=p.split(":");return{name,type};}):[],returns:m[3].split(","),effects:m[4].split(","),external:m[5]==="external()",entry:m[6]||null,offset:m.index,end:i+1<matches.length?matches[i+1].index:source.length,header:m[0],body:source.slice(m.index,i+1<matches.length?matches[i+1].index:source.length)}));
  }
  const unit=headers.join("\n")+"\n"+r.after;
  const I={units:[{name:"retained_mse_saved6_inline_candidate",functions:parse(unit)}],component:{replacements:[{name:r.name}],additions:[]},compiler:JSON.parse(raw.historical_input).compiler};
  return new Function("return ("+raw.reviewer+");")()(I);
}
