
async function reviewSharedUAColdOuterInterface(IO, H) {
  "use strict";
  const PINS = {
  "QD": {
    "path": "continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/complete-binding-derivation.json",
    "blob_sha": "732b03ed4ecbc5ad89e86514f8f3f97ea6552946",
    "bytes": 616112,
    "sha256": "5e43526f88548c5d659751faa8951eb5be50ab22743dbd602ddce1ba53ec57f7"
  },
  "WD": {
    "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/complete-binding-derivation.json",
    "blob_sha": "f8359d1416d1cfe933a067772f1b07aae57002db",
    "bytes": 835666,
    "sha256": "18386baf63056ad73e4a4c07dbb287c5e862faa924d8232a5de22fcbe989e754"
  },
  "READY": {
    "path": "continuation/main64_shared_ua_source_cold_v1/READY-q-outer.json",
    "blob_sha": "1368f1b3ec25df423d5ee591d9f6f876f5df6abc",
    "bytes": 17934,
    "sha256": "24a1122ed577fc5f36bfb5771180bedc7b405a978b32d7b36aa9b7896cd0dc4a"
  },
  "Q0": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
    "bytes": 50659,
    "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
  },
  "QI0": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
    "bytes": 289043,
    "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
  },
  "Q": {
    "path": "continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "b442ceaebf92282bcf567e043ddfda95605eb2ca",
    "bytes": 50676,
    "sha256": "e0fbcc9b66fcf5c4e5709e3b28ea2ce73c21c04b51bd031142ba404d95beb2ef"
  },
  "QI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "6ae55becdbe93fb0e5dd389088417f6838268002",
    "bytes": 296494,
    "sha256": "6ad9f2b270a630acdb103a34028fd4302daefa3dc3e4be34fa56921a67d7b45b"
  },
  "W0": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "e05cc3d9d17113015b596d49b46fbae5711f6e29",
    "bytes": 43416,
    "sha256": "563c7cd74cd6ffb237a24bafc16671b4616b62a174668448b66d9b98e4a5d900"
  },
  "PF0": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "3fc5fde97f54e6109542377ab410fba294888d43",
    "bytes": 17882,
    "sha256": "ff0d377a7d0b3f484abb7bb4783fab12dd024a24355259b306b13da61d572130"
  },
  "WI0": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "ce40f9e37944883156245feaf2baf07e26260354",
    "bytes": 361258,
    "sha256": "0270dd4039d21a74cb965ddab719157ccf795d25a1bbbc9041570ae65fcdadf7"
  },
  "W": {
    "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "49d5fc9a3b0b64bcefa2e42ae89e3572a2d3086e",
    "bytes": 43723,
    "sha256": "d565511be283a0ad3bd37c6d507a59ce0cf0d73b1d38a7f5c5746ab0fadead56"
  },
  "PF": {
    "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "e023e3b4822cbe0b9cd281db8a7cb79154229596",
    "bytes": 18221,
    "sha256": "6f67f8bc308716078de74af5b72bb7b3b225e6cf49aae12039e203d4685ea848"
  },
  "WI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "d10232e75c1dd067e8ea2b5ca64ca8a4f1858822",
    "bytes": 369038,
    "sha256": "e9a7b665f43ef5f3d516f9c2dd4f325749ec1de55b2a9b8fea73a9f346a69109"
  },
  "QBASE": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "WBASE": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "B": {
    "path": "continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/batch_source.py",
    "blob_sha": "e0c0cd9acce87d4dd5070616f6aefafe863fa0c9",
    "bytes": 27193,
    "sha256": "5faa1a3e85f8ca023ed207a2837098a70c84b43c190ce77b65fc17db69efd531"
  },
  "BI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/source-cascade-v1/input.json",
    "blob_sha": "6e3b2bc039ce93ee5eb96e2c17c305e561bb6ff0",
    "bytes": 258400,
    "sha256": "68fd75d9129d473d6dd678eec714d406deb9dbf3b83867300508ff59470198b1"
  },
  "M": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "dd56178caed8d42fdf2858918d969bf0cc885f46",
    "bytes": 37231,
    "sha256": "e90030917aa97cb32028fcc9450e3f81950d59678ab757662ec8aa5e8e9e4cd3"
  },
  "MI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "ebd25b152d8a84fb83ba6813eb05807292f5093a",
    "bytes": 320122,
    "sha256": "53bba1e704e4dcaff08a839fb963d5c6b0aacec53bd274b5cedcbda434847148"
  },
  "OI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/original-object-domain-v1/input-shared-ua-source82.json",
    "blob_sha": "1da7ac209732c3d77199d0dbe73ee6ce9354fa17",
    "bytes": 21796,
    "sha256": "2e94816743b5d91302e21ac916ec41d3881a79ca7af7d69444ad758a7a70921a"
  },
  "S": {
    "path": "continuation/main64_shared_ua_entry_source_v1/apply_source.py",
    "blob_sha": "5012e8c603ad20c51630bba4ea1c6d50bce9e1b0",
    "bytes": 43636,
    "sha256": "5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0"
  },
  "SI": {
    "path": "continuation/main64_shared_ua_entry_source_v1/input.json",
    "blob_sha": "47bbc3de77ce5a6e600480b157fb3cd6ae500159",
    "bytes": 271683,
    "sha256": "f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7"
  },
  "SD": {
    "path": "continuation/main64_shared_ua_entry_source_v1/complete-source-derivation.json",
    "blob_sha": "3c3400a31b4bd0d1cb3c33e0d2be01c63c5874b9",
    "bytes": 578514,
    "sha256": "fc97c97cbf148635ab963f1aafd748b47f8ec022c420d4e7749d8a7ac140fb50"
  },
  "SR": {
    "path": "continuation/main64_shared_ua_entry_source_v1/READY-source.json",
    "blob_sha": "e39664da273c8922cd707f7cccf188979a599d0e",
    "bytes": 972973,
    "sha256": "748bbdbbe54f8b16134d608169c3df53acc1ebfd088f0bd669fb7c2d82ea7cc2"
  },
  "SM": {
    "path": "continuation/main64_shared_ua_entry_source_v1/after/manifest.json",
    "blob_sha": "b61f0fe5573d4a7d4dce4c3be8c2224325e3d4cd",
    "bytes": 12655,
    "sha256": "842ce196cc8998c6583637e393e3d19424eb5d2e4958cef6b3264aedc25cf9c2"
  },
  "O": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py",
    "blob_sha": "c2b739923def92411b07c0c3d008218b975405e5",
    "bytes": 17652,
    "sha256": "99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"
  },
  "C": {
    "path": "continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json",
    "blob_sha": "8adae94bd83449453d4b1a5d626de087443f9568",
    "bytes": 70548,
    "sha256": "fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"
  },
  "P": {
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "E": {
    "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
    "bytes": 17618,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
    "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
  },
  "IS": {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "path": "tests/current_runtime_process.py",
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "OS": {
    "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
    "bytes": 12929,
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
    "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
  }
};
  const bodies={}, values={}, complete=[], evidence={};
  let checks=0;
  function need(ok,label){checks++; if(!ok)throw new Error("shared-UA Q/outer peer: "+label);}
  function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
  function equal(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
  function same(a,b,label){need(equal(a,b),label);}
  const copy=v=>JSON.parse(JSON.stringify(v));
  const enc=v=>JSON.stringify(v,null,2)+"\n";
  const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const id2=p=>({bytes:p.bytes,sha256:p.sha256});
  function pin(p,label){
    need(p&&typeof p==="object"&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&!p.path.split("/").some(x=>!x||x==="."||x===".."),label+" relative path");
    need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,label+" three identities");
  }
  const entries=Object.entries(PINS);
  for(let i=0;i<entries.length;i+=8){
    const part=entries.slice(i,i+8);
    const results=await Promise.allSettled(part.map(async ([role,p])=>({role,p,raw:await IO.read(p)})));
    for(let j=0;j<results.length;j++){
      const result=results[j];need(result.status==="fulfilled","whole read "+part[j][0]);if(result.status!=="fulfilled")throw result.reason;
      const {role,p,raw}=result.value;pin(p,role);need(typeof raw==="string",role+" complete UTF8");
      same(H.identity(raw),id3(p),role+" complete byte/Git/SHA256 identity");
      bodies[role]=raw;complete.push({role,...p});
      if(p.path.endsWith(".json"))values[role]=JSON.parse(raw);
    }
  }
  function defs(raw){
    const h=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];
    return h.map((m,i)=>{let end=h[i+1]?.index??raw.indexOf("\nif __name__",m.index);if(end<0)end=raw.length;return {name:m[1],body:raw.slice(m.index,end)};});
  }
  const D={};for(const role of ["Q0","Q","W0","W","PF0","PF","B","M","S"])D[role]=Object.fromEntries(defs(bodies[role]).map(d=>[d.name,d.body]));
  function witness(role,name,text,label){const body=name?D[role][name]:bodies[role];need(typeof body==="string"&&body.includes(text),label);}
  function constant(role,name){
    const re=new RegExp("^"+name+" = (.+)$","m"),m=bodies[role].match(re);
    need(!!m,role+" constant "+name);return JSON.parse(m[1]);
  }
  function programDelta(label,before,after,derivation,expectedNames,expectedCount,expectedLiterals){
    same(derivation.before,id3(PINS[before]),label+" complete preimage identity");same(derivation.after,id3(PINS[after]),label+" complete after identity");
    need(derivation.complete_literal_edits.length===expectedLiterals,label+" complete literal population");
    let text=bodies[before];
    for(const e of derivation.complete_literal_edits){
      need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after,label+" nonempty exact replacement");
      need(Number.isSafeInteger(e.occurrences)&&e.occurrences>0&&text.split(e.before).length-1===e.occurrences,label+" forward exact multiplicity "+e.label);
      text=text.split(e.before).join(e.after);
    }
    need(text===bodies[after],label+" entire forward bytes");
    for(const e of [...derivation.complete_literal_edits].reverse()){
      need(text.split(e.after).length-1===e.occurrences,label+" inverse exact multiplicity "+e.label);
      text=text.split(e.after).join(e.before);
    }
    need(text===bodies[before],label+" entire inverse bytes");
    const a=defs(bodies[before]),b=defs(bodies[after]);
    need(a.length===expectedCount&&b.length===expectedCount,label+" whole definition population");
    same(a.map(x=>x.name),b.map(x=>x.name),label+" unchanged definition order");
    need(derivation.complete_definitions.length===expectedCount,label+" complete definition table");
    const changed=[];
    const rows=a.map((d,i)=>{
      const row=derivation.complete_definitions[i],z=b[i],unchanged=d.body===z.body;
      same(row,{name:d.name,unchanged,before:H.identity(d.body),after:H.identity(z.body)},label+" whole definition identities "+d.name);
      if(!unchanged)changed.push(d.name);
      return {name:d.name,unchanged,before:H.identity(d.body),after:H.identity(z.body)};
    });
    same(changed,expectedNames,label+" only named definitions changed");same(changed,derivation.changed_definition_names,label+" changed-definition declaration");
    need(derivation.whole_forward_and_inverse_equal===true,label+" declared full inverse");
    return {literal_edits:expectedLiterals,definition_count:expectedCount,changed,definitions:rows,whole_forward_inverse_equal:true};
  }
  same(values.QD.before,{program:PINS.Q0,input:PINS.QI0},"Q full preimage paths");same(values.QD.after,{program:PINS.Q,input:PINS.QI},"Q full successor paths");
  same(values.WD.before,{workflow:PINS.W0,preflight:PINS.PF0,input:PINS.WI0},"outer full preimage paths");same(values.WD.after,{workflow:PINS.W,preflight:PINS.PF,input:PINS.WI},"outer full successor paths");
  evidence.complete_program_differences={
    Q:programDelta("Q","Q0","Q",values.QD.complete_program_derivation,["require_bound","final_source_authority","bootstrap","source_state","verify_cold"],17,23),
    outer:programDelta("outer","W0","W",values.WD.complete_workflow_derivation,["workflow_contract","complete_result"],15,14),
    preflight:programDelta("preflight","PF0","PF",values.WD.complete_preflight_derivation,["validate_workflow_contract"],8,10)
  };
  function inputDelta(label,oldRole,newRole,d,expected){
    same(d.before,id3(PINS[oldRole]),label+" preimage identity");same(d.after,id3(PINS[newRole]),label+" successor identity");
    const a=copy(values[oldRole]),b=values[newRole],changed=[];
    same(Object.keys(a),Object.keys(b),label+" full top-level key order");
    for(const k of Object.keys(a))if(!equal(a[k],b[k]))changed.push(k);
    same(changed.sort(),expected.slice().sort(),label+" exact changed fields");
    same(d.complete_top_level_edits.map(e=>e.key).sort(),expected.slice().sort(),label+" complete edit keys");
    for(const e of d.complete_top_level_edits){same(a[e.key],e.before,label+" exact before field "+e.key);a[e.key]=copy(e.after);}
    need(enc(a)===bodies[newRole],label+" full forward JSON bytes");
    for(const e of [...d.complete_top_level_edits].reverse()){same(a[e.key],e.after,label+" exact after field "+e.key);a[e.key]=copy(e.before);}
    need(enc(a)===bodies[oldRole],label+" full inverse JSON bytes");
    same(Object.keys(b).filter(k=>!expected.includes(k)),d.unchanged_top_level_fields,label+" entire unchanged field table");
    need(d.whole_forward_and_inverse_equal===true,label+" inverse declaration");
    return {changed_fields:expected,unchanged_fields:d.unchanged_top_level_fields,whole_forward_inverse_equal:true};
  }
  evidence.complete_input_differences={
    Q:inputDelta("QI","QI0","QI",values.QD.complete_input_derivation,["build_scope","file_count","files","full_file_bytes","profile","program","python_count","materializer","materializer_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"]),
    outer:inputDelta("WI","WI0","WI",values.WD.complete_input_derivation,["build_scope","emission_roles","file_count","files","full_file_bytes","inputs","priority_roles","profile","programs","python_count","role_count","source_provider","source_runtime"])
  };
  const QI=values.QI,WI=values.WI,Q0=values.QI0,W0=values.WI0,QB=values.QBASE,WB=values.WBASE;
  const BI=values.BI,MI=values.MI,SI=values.SI,SD=values.SD,SR=values.SR,SM=values.SM,C=values.C,OI=values.OI;
  const SOURCE="tools/current_runtime/source/",UP=SOURCE+"units/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json",BUILDER="tools/current_runtime/build.py";
  const counts={functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068};
  same(SD.after_counts,counts,"all five fixed current source census values");same(SI.source_counts,counts,"SOURCE input census");same(MI.final_census,counts,"materializer census");
  for(const k of Object.keys(counts)){
    same(MI.final_census_paths[k],["after_counts",k],"explicit materializer census path "+k);
    need(MI.final_census_paths[k].reduce((o,n)=>o[n],SD)===counts[k],"resolved full source derivation count "+k);
  }
  same(SI.source82,SD.source82_after,"entire source82 before observing");
  same(SI.source_runtime,SD.after_runtime,"entire fixed aggregate identity");
  same(SI.client14,SD.client14,"entire14 client identity mapping");
  same(MI.source82_before,SI.source82,"actual materializer full before82");
  same(MI.client14,SI.client14,"actual materializer full client14");
  same(SI.original14_limits,C.limits,"SOURCE retains all14 original limits");
  same(MI.original14_limits,C.limits,"materializer retains all14 limits");
  need(Object.keys(SI.source82).length===82&&Object.keys(SI.client14).length===14&&Object.keys(C.limits).length===14,"82/14/14 exact populations");
  same(id3(PINS.SM),SI.source82[MANIFEST],"complete final manifest identity");
  same({path:"runtime.hepta",sha256:SI.source_runtime.sha256,functions:counts.functions,blocks:counts.blocks,instructions:counts.instructions},SM.runtime,"full manifest runtime");
  const observing=copy(SI.source82);observing[BUILDER]=copy(MI.source82_after[BUILDER]);
  same(observing,MI.source82_after,"observing82 changes only complete builder identity");
  need(!equal(SI.source82[BUILDER],observing[BUILDER]),"observer builder is an explicit successor");
  same(OI.source_input,PINS.SI,"O source input authority");same(OI.source_derivation,PINS.SD,"O source derivation authority");same(OI.source_ready,PINS.SR,"O ready authority");
  same(OI.source82,SI.source82,"O stays on complete unobserved SOURCE root");
  same(OI.original14_limits,C.limits,"O original limits");need(OI.qualification_transferred===false,"O does not transfer execution qualification");

  function deriveDomain(){
    const old={},rows=[],names=new Set(),paths=new Set();
    need(Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,"original70/56 tables");
    same(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52},"original4211/52 domain");
    for(const [path,source] of Object.entries(C.after_source70)){
      same(Object.keys(source).sort(),["bytes","sha256"],"original two-key source identity "+path);
      if(!path.startsWith(UP))continue;
      const name=path.slice(UP.length,-6);
      need(path===UP+name+".hepta"&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)&&!old[name],"original complete unit name "+name);
      need(C.products[name+".o"]!==undefined,"original object "+name);
      old[name]={source_path:path,source,object:C.products[name+".o"]};
    }
    need(Object.keys(old).length===52&&SM.units.length===64,"complete original52 and final64");
    same(Object.keys(C.products).sort(),[...Object.keys(old).map(n=>n+".o"),"heptatorch","link.request.bin","manifest.json","runtime.hepta"].sort(),"full original product names");
    for(const u of SM.units){
      const p=SOURCE+u.path;
      same(Object.keys(u).sort(),["name","path","sha256"],"full unit manifest row "+u.name);
      need(/^[A-Za-z_][A-Za-z0-9_]*$/.test(u.name)&&u.path==="units/"+u.name+".hepta"&&!names.has(u.name)&&!paths.has(p),"unique manifest unit "+u.name);
      names.add(u.name);paths.add(p);need(SI.source82[p]?.sha256===u.sha256,"full source pin matches manifest "+u.name);
      same(Object.keys(SI.source82[p]).sort(),["blob_sha","bytes","sha256"],"full source unit 3ID "+u.name);
      rows.push({name:u.name,source_path:p,source:SI.source82[p]});
    }
    same([...paths].sort(),Object.keys(SI.source82).filter(p=>p.startsWith(UP)).sort(),"all and only64 SOURCE units");
    same(Object.keys(SI.source82).filter(p=>!p.startsWith(UP)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(UP)).sort(),"entire original18 nonunit path set");
    need(Object.keys(old).every(n=>names.has(n)),"no original object unit omitted");
    const unchanged={},changed={},added={};
    for(const r of rows){
      const a=old[r.name],base={source_path:r.source_path,source:r.source};
      if(!a){added[r.name]={...base,original_object_expectation:null};continue;}
      need(a.source_path===r.source_path,"original source path preserved "+r.name);
      if(equal(id2(r.source),a.source))unchanged[r.name]={...base,object:a.object};
      else changed[r.name]={...base,original_source:a.source,historical_original_object:a.object,original_object_expectation:null};
    }
    const domain={manifest_unit_order:rows.map(r=>r.name),all_original_source52:old,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,
      original_object_names:rows.filter(r=>r.name in unchanged).map(r=>r.name),changed_units:rows.filter(r=>!(r.name in unchanged)).map(r=>r.name),
      counts:{original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,without_original_object_equality:64-Object.keys(unchanged).length,omitted_original_units:0},
      all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,
      new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};
    same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"entire original52/final64 exhaustive partition");
    return domain;
  }
  const domain=deriveDomain();
  same(domain,SD.original_object_domain_after,"independently derived entire descriptor domain equals source D");
  same(domain.counts,values.QD.object_domain,"Q derivation declares the actual descriptor domain counts");
  same(domain.unchanged_original_objects,QI.unchanged_original_objects,"all23 Q original object equality gates");
  same(QI.unchanged_original_objects,Q0.unchanged_original_objects,"all23 previous eligible object gates remain complete");
  evidence.original_object_domain={complete_domain:domain,descriptor_derivation_only:true,physical_O_admission_not_executed:true};

  function union(lists,label){
    const m=new Map;
    for(const list of lists)for(const p of list){
      pin(p,label+" member");same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"],label+" exact pin key set "+p.path);
      if(m.has(p.path))same(m.get(p.path),p,label+" duplicate full identity "+p.path);
      m.set(p.path,copy(p));
    }
    return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  }
  const generatedQ=copy(Q0);
  Object.assign(generatedQ,{profile:SI.profile,program:copy(PINS.Q),materializer:copy(PINS.M),materializer_input:copy(PINS.MI),
    source_batch_program:copy(PINS.B),source_batch_input:copy(PINS.BI),final_source_program:copy(PINS.S),final_source_input:copy(PINS.SI),final_source_derivation:copy(PINS.SD),final_source_ready:copy(PINS.SR)});
  Object.assign(generatedQ.build_scope,counts,{runtime:copy(SD.after_runtime),source_chain_order:[...QB.build_scope.source_chain_order,...BI.stage_rows.map(r=>r.name)],original_whole_unit_objects:domain.counts.unchanged_original_objects});
  generatedQ.unchanged_original_objects=copy(domain.unchanged_original_objects);
  generatedQ.files=union([QB.files,MI.files,BI.files,SI.files,["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready","materializer","materializer_input","program"].map(k=>generatedQ[k])],"Q runtime union");
  Object.assign(generatedQ,{file_count:generatedQ.files.length,python_count:generatedQ.files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:generatedQ.files.reduce((s,p)=>s+p.bytes,0)});
  same(generatedQ,QI,"entire independently generated Q input value");need(enc(generatedQ)===bodies.QI,"entire independently generated Q input bytes");
  const generatedW=copy(W0);
  Object.assign(generatedW,{profile:SI.profile,build_scope:copy(generatedQ.build_scope),source_provider:copy(PINS.SR),source_runtime:copy(SD.after_runtime)});
  Object.assign(generatedW.programs,{cold:copy(PINS.Q),workflow:copy(PINS.W),preflight:copy(PINS.PF)});generatedW.inputs.cold=copy(PINS.QI);
  generatedW.emission_roles.push({path:"build/shared-ua-entry/REPORT.json",role:"shared-ua-entry-complete-source-report"},{path:"build/shared-ua-entry/FAILURE.json",role:"shared-ua-entry-source-failure"});
  generatedW.priority_roles.push("shared-ua-entry-source-failure","shared-ua-entry-complete-source-report");generatedW.role_count=generatedW.emission_roles.length;
  generatedW.files=union([WB.files,generatedQ.files,["previous_observing_workflow","previous_observing_preflight","previous_observing_workflow_input"].map(k=>generatedW[k]),Object.values(generatedW.programs),[generatedW.inputs.cold]],"outer runtime union");
  Object.assign(generatedW,{file_count:generatedW.files.length,python_count:generatedW.files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:generatedW.files.reduce((s,p)=>s+p.bytes,0)});
  same(generatedW,WI,"entire independently generated outer input value");need(enc(generatedW)===bodies.WI,"entire independently generated outer input bytes");
  function runtime(label,old,current,d,expected,retired){
    need(current.file_count===expected[0]&&current.python_count===expected[1]&&current.full_file_bytes===expected[2],label+" census");
    same(current.files.map(p=>p.path),current.files.map(p=>p.path).slice().sort(),label+" sorted complete runtime");
    const before=new Map(old.files.map(p=>[p.path,p])),after=new Map(current.files.map(p=>[p.path,p]));
    need(before.size===old.files.length&&after.size===current.files.length,label+" no repeated path");
    const added=current.files.filter(p=>!before.has(p.path)),removed=old.files.filter(p=>!after.has(p.path)),changed=current.files.filter(p=>before.has(p.path)&&!equal(before.get(p.path),p));
    same({added,removed,same_path_changed:changed},d.old_successor_path_delta,label+" complete old/new path delta");
    need(removed.length===retired&&changed.length===0,label+" explicit retired binding paths and no hidden path mutation");
    for(const p of current.files)need(p.bytes<=32*1024*1024,label+" original runtime single-file limit "+p.path);
    const empty=current.files.filter(p=>p.bytes===0);
    need(empty.length===2,label+" both original empty inputs retained");
    same(empty,d.empty_files,label+" exact empty identities");
    same(empty,old.files.filter(p=>p.bytes===0),label+" no empty input omission");
    return {file_count:current.file_count,python_count:current.python_count,full_file_bytes:current.full_file_bytes,
      complete_union_generated:true,complete_input_bytes_reproduced:true,retired_binding_paths:removed,added_paths:added,unchanged_path_identity_changes:changed,zero_byte_inputs:empty,
      all_runtime_bodies_whole_read_in_this_review:false};
  }
  evidence.runtime={
    Q:runtime("Q",Q0,QI,values.QD.runtime_inventory,[876,130,103599281],6),
    outer:runtime("outer",W0,WI,values.WD.runtime_inventory,[899,147,104534789],9)
  };


  const qPinFields={MATERIALIZER:"M",MATERIALIZER_INPUT:"MI",SOURCE_BATCH:"B",SOURCE_BATCH_INPUT:"BI",
    FINAL_SOURCE_PROGRAM:"S",FINAL_SOURCE_INPUT:"SI",FINAL_SOURCE_DERIVATION:"SD",FINAL_SOURCE_READY:"SR"};
  for(const [name,role] of Object.entries(qPinFields))same(constant("Q",name),PINS[role],"Q fixed "+name);
  for(const role of ["Q","W","PF"]){
    need(constant(role,role==="Q"?"PROFILE":"SOURCE_PROFILE")===SI.profile,role+" same actual profile");
    same(constant(role,"CONTROLLER_SECONDS"),12424,role+" unchanged controller cap");
  }
  same(constant("Q","SCHEMA"),QI.schema,"Q input schema");
  for(const role of ["W","PF"]){
    same(constant(role,"COLD"),PINS.Q,role+" actual Q program");
    same(constant(role,"COLD_INPUT"),PINS.QI,role+" actual Q input");
    same(constant(role,"SCHEMA"),WI.schema,role+" actual workflow schema");
    same(constant(role,"PHASE_SECONDS"),{run:11524,read:600},role+" run/read bounds");
    need(constant(role,"EXECUTION_STEP_MINUTES")===211&&constant(role,"JOB_MINUTES")===249,role+" original outer allocation");
    same(constant(role,"ORIGINAL_WORKFLOW_INPUT"),PINS.WBASE,role+" original donor input");
  }
  same(QI.previous_observing_input,PINS.QBASE,"Q explicitly uses original donor input");
  for(const [field,role] of Object.entries({materializer:"M",materializer_input:"MI",source_batch_program:"B",source_batch_input:"BI",final_source_program:"S",final_source_input:"SI",final_source_derivation:"SD",final_source_ready:"SR",program:"Q"}))
    same(QI[field],PINS[role],"entire Q input role "+field);
  for(const [field,role] of Object.entries({workflow:"W",preflight:"PF",cold:"Q",utilities:"P",supervisor:"IS",parent_supervisor:"OS",emitter:"E"}))
    same(WI.programs[field],PINS[role],"entire workflow program role "+field);
  same(WI.inputs.cold,PINS.QI,"outer exact Q input");
  same(WI.source_provider,PINS.SR,"outer exact source READY");
  same(WI.source_runtime,SI.source_runtime,"outer exact whole runtime identity");
  for(const role of ["program","input","derivation","ready"]){
    const names={program:"S",input:"SI",derivation:"SD",ready:"SR"};
    same(values.QD.actual_authorities.final_source[role],PINS[names[role]],"Q derivation source authority "+role);
    same(values.WD.actual_authorities.final_source[role],PINS[names[role]],"outer derivation source authority "+role);
  }
  for(const [key,role] of Object.entries({materializer:"M",materializer_input:"MI",batch:"B",batch_input:"BI",original_object_program:"O",original_object_input:"OI",original_contract:"C"})){
    same(values.QD.actual_authorities[key],PINS[role],"Q actual upstream "+key);
    same(values.WD.actual_authorities[key],PINS[role],"outer actual upstream "+key);
  }

  const args=(role,name)=>{
    const match=bodies[role].match(new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):","m"));
    need(!!match,role+" complete signature "+name);return match[1].replace(/\s+/g," ").split(",").map(s=>s.trim());
  };
  same(args("B","bind"),["repository","input_path","input_sha256"],"batch bind three arguments");
  for(const name of ["run_source","read_source"])same(args("B",name),["bound","scope","output"],"batch "+name+" three arguments");
  same(args("M","bind"),["repository","input_path","input_sha256","retained_root"],"M bind four arguments");
  const m10=["repository","old_M","old_binding","batch","batch_binding","O","I","input_fact","parent_output","output"];
  for(const name of ["run_source","read_source","calculate"])same(args("M",name),m10,"M "+name+" ten arguments");
  same(args("M","source_contract"),m10.slice(0,7),"M source_contract accepts actual binding[:7]");
  const sourceArgs=["root","P","R","closed_round_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","batchnorm_output","closed_round_output","output"];
  for(const name of ["run_source","read_source","calculate"])same(args("S",name),sourceArgs,"actual shared-UA "+name+" twenty-one arguments");
  witness("S","read_source",'return {"status": "PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"',"actual SOURCE return status");
  need(BI.stage_rows.length===9,"actual nine-stage batch");
  same(BI.stage_rows.map(r=>r.name),["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round","shared-ua-entry"],"all original eight and appended ninth stage order");
  same(BI.stage_rows[8],{name:"shared-ua-entry",program:PINS.S,input:PINS.SI,ready:PINS.SR,profile:SI.profile,read_status:"PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"},"last batch row matches real current SOURCE API");
  witness("B","stage_arguments","previous = [paths[name] for name in BASE_DIRS + NAMES[:index]]","actual ordered predecessor directories");
  witness("B","stage_arguments","return (*bound[4][index][2], *previous, paths[NAMES[index]])","actual six-slot stage binding plus physical predecessor paths");
  witness("B","checked_read","S.read_source(*stage_arguments(bound, scope, output, index))","actual original per-stage reader invoked");
  witness("B","checked_read",'set(report) == {"fact", "value"}',"original stage full fact/value returned");
  witness("B","checked_read",'raw == R.encode(report["value"])',"entire stage report bytes recomputed");
  witness("B","read_source","independent_batch_report_recomputed=True","batch independent reader qualifier is real");
  witness("M","bind","return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]","actual M eight-slot return");
  witness("M","parent_source","original = Q.source_state(*old[:13], parent_output, *old[13:])","original Conv source state fully invoked");
  witness("M","parent_source","batch_read = batch.read_source(batch_binding, parent_output,","actual full independent batch read precedes final selected read");
  witness("M","parent_source","final_read = batch.checked_read(batch_binding, parent_output,","actual ninth stage reader invocation");
  witness("M","parent_source",'"source-cascade", 8)',"ninth stage index8");
  witness("M","calculate","raw0, units0, summary0, external0 = A.check_sources(","original-source physical A.check_sources call");
  witness("M","calculate","raw1, units1, summary1, external1 = A.check_sources(","observing-source physical A.check_sources call");
  witness("M","parent_source",'parent_output / "shared-ua-entry/source82"',"true source object domain root");
  witness("M","read_source",'"PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"',"actual M read status consumed by Q");
  witness("M","read_source","original_source_state=value[\"original_source_state\"]","original Conv domain retained in M result");

  const guards=[
    ["Q","bootstrap","len(binding) == 8","Q checks M slot count"],
    ["Q","bootstrap","len(binding[2]) == 5 and len(binding[2][2]) == 15","Q keeps original M/Conv bound layout"],
    ["Q","bootstrap","len(original_chain) == 6 and len(binding[4]) == 5","original chain and batch binding layout"],
    ["Q","bootstrap",'len(batch_binding[2]["stage_rows"]) == 9',"actual9 stage admission"],
    ["Q","bootstrap","chain = (*original_chain, M, binding)","original chain plus actual M authority"],
    ["Q","final_source_authority","actual_I, actual_D, actual_ready, object_input = M.source_contract(*binding[:7])","exact real source contract call"],
    ["Q","final_source_authority",'counts["functions"] == 4397 and counts["units"] == 64',"explicit source4397 gate"],
    ["Q","final_source_authority",'0 < counts["external_calls"] < 32768',"unchanged external call bound"],
    ["Q","source_state",'admission = M.read_source(*binding, output, output / "observing-source")',"full M independent read"],
    ["Q","source_state",'final_read["status"] == binding[4][4][8][0]["read_status"]',"ninth actual read status"],
    ["Q","source_state",'str(output / "shared-ua-entry/client14")',"actual source client14 root"],
    ["Q","source_state",'admission_root=str(output / "shared-ua-entry/source82")',"actual original-object authority root"],
    ["Q","source_state",'pure_authority_substituted=False',"no object admission substitution"],
    ["Q","source_state",'derived = O.derive_domain(C, source82, manifest)',"observing pure domain compared after physical admission"],
    ["Q","source_state",'physical_source82_whole_read',"actual whole82 requirement"],
    ["Q","source_state",'physical_unit64_whole_read',"actual whole64 requirement"],
    ["Q","source_state",'P.same(I["unchanged_original_objects"], domain["unchanged_original_objects"])',"full actual23 map gate"],
    ["Q","run",'admitted = M.run_source(*binding, output, output / "observing-source")',"M physical materialization before first cold"],
    ["Q","run",'independently_read = M.read_source(*binding, output, output / "observing-source")',"M complete read before first cold"],
    ["Q","run",'require(P.same(admitted, independently_read)',"entire run/read same before first cold"],
    ["Q","calculate",'unit_names == domain["manifest_unit_order"]',"physical manifest order drives object partition"],
    ["Q","calculate",'len(original_names) + len(changed) == 64',"complete current64 object domain"],
    ["Q","calculate",'changed_units=changed)',"actual domain complement passed into full cold verification"],
    ["Q","calculate",'expected_external_calls=counts["external_calls"]',"actual SOURCE physical relocation expectation"],
    ["Q","read_complete",'raw == P.encode(result) and P.same(P.decode(raw), result)',"full independent report bytes/value check"],
    ["Q","main",'report=result["report"]',"small stdout carries whole report identity"],
    ["W","child_command",'"-I", "-S", "-B"',"real isolated Q child"],
    ["W","run_workflow",'for phase in ("run", "read"):',"independent run and read children"],
    ["W","run_workflow",'P.same(reports[0], reports[1])',"full run/read results after both stops"],
    ["W","supervise_workflow",'O.execute(argv, directory, CONTROLLER_SECONDS',"real original outer supervisor"],
    ["W","supervise_workflow",'P.stopped(P.api(), custody, O, directory, argv, CONTROLLER_SECONDS,',"same original outer timeout identity"],
    ["W","complete_result",'row["status"] == "PASS_COMPLETE_STOPPED_FINAL_MAIN64_OBSERVING_TWO_COLD_READBACK"',"real Q stdout status"],
    ["W","complete_result",'complete = custody.read(path, row["report"], 64 << 20)',"flat Q report identity contract"],
    ["W","complete_result",'admission["report"]["fact"]["identity"]',"nested M report fact contract"],
    ["W","complete_result",'P.same(custody.files[str(admission_path)], admission["report"]["fact"])',"entire actual M custody fact"],
    ["W","complete_result",'admission_raw == P.encode(admission_value)',"complete M report bytes"],
    ["W","complete_result",'complete_independent_batch_readback',"independent batch read retained"],
    ["W","complete_result",'len(value["terminals"]) == 16',"entire16 terminal receipts"],
    ["W","complete_result",'all68_products_equal',"complete two-cold equality retained"],
    ["W","complete_result",'str(scope / "build/shared-ua-entry/source82")',"same true object-domain root"],
    ["W","complete_result",'str(scope / "build/shared-ua-entry/client14")',"same true final14 root"],
    ["W","complete_result",'value["linked_HIA_image_executed"] is False',"no HIA image execution claim"],
    ["W","emit_workflow",'modes.get(role) == "complete"',"all required evidence must be whole, not INDEX"],
    ["W","emit_workflow",'raise stop_error',"stopping defects remain fatal"]
  ];
  for(const [r,n,t,label] of guards)witness(r,n,t,label);
  need(D.Q.run.indexOf('admitted = M.run_source')<D.Q.run.indexOf('P.run_process('),"full M admission before first builder launch");
  need(D.Q.run.indexOf('independently_read = M.read_source')<D.Q.run.indexOf('P.run_process('),"first-cold independent M read order");
  same(D.Q.commands,D.Q0.commands,"entire commands function preserved");
  same(D.Q.compare_builds,D.Q0.compare_builds,"entire dynamic compare_builds preserved");
  for(const name of ["calculate","read_complete","run","main","output_tree","elf_header"])
    same(D.Q[name],D.Q0[name],"entire original Q "+name+" preserved");
  for(const name of ["setup","child_command","run_workflow","supervise_workflow","retain_failed_tool","seal_common_report","emit_workflow","main"])
    same(D.W[name],D.W0[name],"entire original outer "+name+" preserved");
  same(D.PF.main,D.PF0.main,"entire preflight main and exception retention preserved");
  let oldVerify=D.Q0.verify_cold;
  for(const e of values.QD.complete_program_derivation.complete_literal_edits)
    if(oldVerify.includes(e.before))oldVerify=oldVerify.split(e.before).join(e.after);
  need(oldVerify===D.Q.verify_cold,"verify_cold changes only documented count/description literals");
  evidence.actual_interfaces={
    SOURCE:{bind_slots:6,run_read_arguments:sourceArgs,original_closed_round_read_preserved:true,reviewer_is_SOURCE_author:true},
    Batch:{binding_slots:5,run_read_arguments:["bound","scope","output"],stage_names:BI.stage_rows.map(r=>r.name),stage_argument_counts:BI.stage_rows.map((r,i)=>13+i),full_independent_batch_read:true,last_index:8,global_seconds:600,actual_fit_not_observed:true},
    Materializer:{bind_arguments:args("M","bind"),binding_slots:8,run_read_arguments:m10,original_Conv_domain_retained:true,original_and_observing_physical_builder_checks:2,true_source_root:"build/shared-ua-entry/source82",observing_root:"build/observing-source/source82",client_root:"build/shared-ua-entry/client14",before_cold_run_and_read:true,read_after_cold_not_forbidden:true},
    Q:{bootstrap_slots:15,original_chain_slots:6,extended_chain_slots:8,two_cold:true,independent_read:true,report_schema:constant("Q","STATUS"),read_status:constant("Q","READ_STATUS"),native_image_execution:false},
    outer:{state_slots:12,child_modes:["run","read"],real_parent_context_fields:WI.actual_context.fields,unmodified_historical_job:WI.job,real_BASE3_child_environment:WI.actual_context.inner_environment,current_source_profile:SI.profile}
  };


  same(QI.budget,Q0.budget,"Q entire old budget unchanged");
  same(WI.budget,W0.budget,"outer entire old budget unchanged");
  same(QI.budget,WI.budget,"entire Q/outer budget identical");
  same(values.QD.exact_original_budget,QI.budget,"Q derivation exact budget");
  same(values.WD.exact_original_budget,QI.budget,"outer derivation exact budget");
  const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
  same(C.limits,limits,"all14 exact original limits");same(QI.limits,limits,"Q retains original14");same(Q0.limits,limits,"Q predecessor limits");same(BI.original14_limits,limits,"actual batch original14");
  for(const k of ["compiler","linker"])same(QI[k],C[k],"original complete tool identity "+k);
  for(const obj of [WI,Q0,W0,MI])same(obj.retained_files,QI.retained_files,"all68 original retained descriptors unchanged");
  need(QI.retained_files.length===68,"exact retained68 population");
  for(const obj of [WI,Q0,W0,MI]){same(obj.retained_commit,QI.retained_commit,"same retained commit");same(obj.retained_tree,QI.retained_tree,"same retained tree");}
  need(Object.values(SI.client14).reduce((sum,p)=>sum+p.bytes,0)===344707,"entire final14 client total");
  same(QI.build_scope,WI.build_scope,"Q/outer full build scope");
  for(const [k,v] of Object.entries({source82:82,units:64,tool_processes_per_build:65,products_per_build:68,main_client14:14,current86_client14:14,merged_client14:14,merged_client14_bytes:344707,original_whole_unit_objects:23}))
    need(QI.build_scope[k]===v,"exact preserved public/build population "+k);
  const phases=[["retained",2040],["main-recovery",600],["source",600],["source-read",600],["client",600],["client-read",600],["adamw",600],["adamw-read",600],["fourteen",600],["fourteen-read",600],["conv",600],["conv-read",600],["source-batch",600],["source-batch-read",600],["cold-a",330],["cold-b",330]];
  need(phases.length===16&&phases.reduce((s,p)=>s+p[1],0)===10500,"all sixteen exact stage caps sum");
  witness("Q","commands",'phases = [("retained", retained, 2040)',"original retained2040 preserved");
  for(const [name,seconds] of phases.slice(1,14))need(D.Q.commands.split("\n").some(l=>l.includes('("'+name+'",')&&l.includes(", "+seconds+")")),"actual command cap "+name);
  witness("Q","commands",'compiler, linker, output / label), 330)',"both original cold330 caps");
  witness("Q","commands",'sum(seconds for _, _, seconds in phases) == RUN_PHASE_SECONDS',"production cap sum checked");
  witness("Q","commands",'len(phases) == PHASE_COUNT',"production phase count checked");
  for(const [name,value] of Object.entries({PHASE_COUNT:16,RUN_PHASE_SECONDS:10500,RUN_SECONDS:11524,READ_SECONDS:600,CONTROLLER_SECONDS:12424}))
    need(constant("Q",name)===value,"Q original envelope constant "+name);
  const budget=QI.budget;
  const requiredBudget={phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,independent_complete_reader_seconds:600,
    new_combined_parent_envelope_seconds:12424,inner_run_and_read_caps_sum_seconds:12124,controller_margin_seconds:300,
    explicit_supervisor_wait_seconds_per_phase_conservative:31,explicit_supervisor_wait_seconds_all_phases_conservative:496,
    remaining_run_validation_io_margin_after_explicit_waits_seconds:528,run_envelope_margin_seconds:1024,
    builder_seconds_each:330,tool_seconds_each:120,original_retained_driver_seconds:2040,original_retained_child_seconds:900,original_archive_restore_seconds:600,
    outer_shell_timeout_seconds:12514,outer_shell_kill_after_seconds:30,execution_step_margin_seconds:236,job_minutes:249,total_step_minutes:247,
    preflight_shell_seconds:270,emission_shell_seconds:270,preflight_and_emission_kill_after_seconds:30};
  for(const [k,v] of Object.entries(requiredBudget))need(budget[k]===v,"unchanged budget "+k);
  need(10500+16*31+528===11524&&11524+600+300===12424,"exact run and controller envelope arithmetic");
  same(budget.step_minutes,[10,10,1,5,211,5,5],"original whole step list");
  need(budget.step_minutes.reduce((s,n)=>s+n,0)===247&&249-247===2&&211*60-12424===236&&12514===12424+90,"unchanged outer/step/job reserve arithmetic");
  need(BI.process_seconds===600&&constant("B","CAP_SECONDS")===600,"ninth batch stage remains inside original600 whole-process cap");
  witness("B","deadline","signal.setitimer(signal.ITIMER_REAL, CAP_SECONDS)","original real batch deadline installed");
  witness("B","deadline","if expired or time.monotonic() - began >= CAP_SECONDS:","caught deadline still fails");
  need(budget.actual_runtime_pending===true&&budget.actual_duration_pending===true,"no actual budget-fit claim");
  evidence.budget={entire_before_after_equal:true,phases,full_budget:budget,arithmetic_verified:true,
    new_shared_stage_has_no_new_deadline_allowance:true,remaining_IO528_is_reserve_not_measured_upper_bound:true,
    batch600_actual_duration_pending:true};

  same(WI.actual_context,W0.actual_context,"complete actual context unchanged");
  same(WI.actual_context,WB.actual_context,"original physical context not relabelled");
  for(const name of ["job","build_driver_variant","schema","post_capture","component_derivation","qualification"])same(WI[name],W0[name],"outer original "+name);
  need(WI.job==="main4396-source-cold"&&constant("W","JOB")===WI.job,"historical job name intentionally remains");
  need(constant("W","CURRENT")===WI.actual_context.current&&constant("W","RETAINED")===WI.actual_context.retained,"original exact checkout roots");
  same(WI.actual_context.fields,["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_WORKSPACE","RUNNER_OS","RUNNER_TEMP"],"all real parent context fields");
  same(WI.actual_context.inner_environment,{LANG:"C.UTF-8",LC_ALL:"C.UTF-8",PATH:"os.defpath"},"true BASE3 inner environment unchanged");
  witness("W","setup",'sys.flags.isolated == 1',"parent real -I flag not simulated");
  witness("W","setup",'sys.flags.no_site == 1',"parent real -S flag not simulated");
  witness("W","setup",'context = {key: os.environ[key] for key in FIELDS}',"actual parent context reads");
  witness("M","bind",'and sys.flags.no_site and sys.dont_write_bytecode',"Q binding invokes real M no-site source gate");
  witness("B","bind",'and sys.flags.no_site and sys.dont_write_bytecode',"actual Batch no-site source gate");
  witness("PF","main",'raw, fact = read_complete(input_path, 1 << 20)',"original whole WI1MiB limit");
  witness("PF","main",'0 <= pin["bytes"] <= 32 << 20',"original runtime32MiB limit includes zero-byte input");
  witness("PF","main",'compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)',"all actual Python modules compile under fixed flags");
  witness("PF","main",'report["records"].append(row)',"complete preflight per-file failure records retained");
  need(PINS.WI.bytes<(1<<20),"actual WI under unchanged1MiB input gate");
  need(!WI.files.some(p=>p.path===PINS.WI.path),"external WI identity avoids self-hash cycle");
  const addedRoles=constant("W","ADDED_ROLES"),addedPriority=constant("W","ADDED_PRIORITIES"),addedRequired=constant("W","ADDED_REQUIRED");
  same(addedRoles,constant("PF","ADDED_ROLES"),"controller/preflight complete added roles identical");
  same(addedPriority,constant("PF","ADDED_PRIORITIES"),"controller/preflight added priorities identical");
  same(addedRequired,constant("PF","ADDED_REQUIRED"),"controller/preflight required additions identical");
  same(WI.emission_roles,[...WB.emission_roles,...addedRoles],"all original508 roles and exact appended evidence");
  same(WI.priority_roles,[...WB.priority_roles,...addedPriority],"all original181 priority roles and exact append");
  same(WI.required_success_whole_roles,[...WB.required_success_whole_roles,...addedRequired],"all original23 required plus existing two batch receipts");
  same(WI.emission_roles.slice(0,W0.emission_roles.length),W0.emission_roles,"entire prior534 prefix unchanged");
  same(WI.priority_roles.slice(0,W0.priority_roles.length),W0.priority_roles,"entire prior207 priority prefix unchanged");
  same(WI.required_success_whole_roles,W0.required_success_whole_roles,"entire prior25 whole-required roles unchanged");
  need(WI.role_count===536&&WI.emission_roles.length===536&&WI.priority_roles.length===209&&WI.required_success_whole_roles.length===25,"exact536/209/25 emission");
  const roleNames=WI.emission_roles.map(r=>r.role),paths=WI.emission_roles.map(r=>r.path);
  need(new Set(roleNames).size===536&&new Set(paths).size===536,"unique complete role and physical path populations");
  need(new Set(WI.priority_roles).size===209&&new Set(WI.required_success_whole_roles).size===25,"unique priority/required populations");
  for(const name of [...WI.priority_roles,...WI.required_success_whole_roles])need(roleNames.includes(name),"priority/required actual role "+name);
  same(WI.emission_roles.slice(-2),[{path:"build/shared-ua-entry/REPORT.json",role:"shared-ua-entry-complete-source-report"},{path:"build/shared-ua-entry/FAILURE.json",role:"shared-ua-entry-source-failure"}],"only two new physical reports");
  for(const name of BI.stage_rows.map(r=>r.name)){
    need(WI.emission_roles.some(r=>r.path==="build/"+name+"/REPORT.json")&&WI.emission_roles.some(r=>r.path==="build/"+name+"/FAILURE.json"),"every one of9 SOURCE stages has success and failure roles "+name);
  }
  need(WI.console_bytes===2*1024*1024&&W0.console_bytes===WI.console_bytes&&WB.console_bytes===WI.console_bytes,"single original2MiB console cap");
  witness("W","emit_workflow",'E.LIMIT == W["console_bytes"] == 2 << 20',"whole emitter fixed2MiB admission");
  witness("W","emit_workflow",'modes.get(role) == "complete"',"required INDEX cannot pass");
  need(bodies.E.includes("LIMIT=2*1024*1024")&&bodies.E.includes("blocks=[] if before.st_size<=LIMIT else None"),"original emitter complete-file buffer and shared console limit");
  need(bodies.E.includes('header.update(encoding="gzip", encoded_identity=compressed_identity,')&&bodies.E.includes('"whole gzip encoding reverses to every complete original byte"'),"original lossless per-file encoding and identities retained");
  evidence.emission={original_donor_counts:[508,181,23],previous_counts:[534,207,25],current_counts:[536,209,25],
    new_roles:WI.emission_roles.slice(-2),new_priorities:WI.priority_roles.slice(-2),complete_required_roles:WI.required_success_whole_roles,
    all_original_ordered_prefixes_preserved:true,required_whole_bodies_not_dropped:true,console_and_file_buffer_bytes:2097152,
    emitter:PINS.E,post_capture:WI.post_capture,actual_whole_required_fit_pending:true};

  const stopTerms=['value["stdout_EOF"] is True','value["stderr_EOF"] is True','value["running_descendants_after_cleanup"] == []','value["termination_method"] == "exact-PID-starttime-and-pidfd-signals"','value["timeout_seconds"] == seconds','now["start_ticks"] != row["start_ticks"]','64 << 20'];
  for(const term of stopTerms)need(bodies.P.includes(term),"complete original stop/stream gate "+term);
  for(const r of ["IS","OS"]){
    need(bodies[r].includes("def execute(command, directory, timeout_seconds, *, cwd,"),r+" unchanged supervisor execution API");
    need(bodies[r].includes("termination_method='exact-PID-starttime-and-pidfd-signals'")&&bodies[r].includes("running_descendants_after_cleanup=sorted(remaining)"),r+" exact stopped process incarnations recorded");
    need(bodies[r].includes("stdout_EOF=False, stderr_EOF=False")&&bodies[r].includes("timeout_seconds=timeout_seconds"),r+" original EOF/deadline receipt fields");
  }
  witness("Q","run",'P.run_process(P.api(), custody, S, argv,',"same original stopped child mechanism");
  witness("Q","run",'receipt["value"]["exit_code"] == 0',"all phase success required");
  witness("Q","run",'receipt["value"]["stderr_bytes"] == 0',"all phase empty stderr required");
  witness("Q","run",'P.put_report(output / "FAILURE.json", failure)',"original complete failed phase/traceback retained");
  witness("Q","calculate",'complete=P.observed_terminal(',"independent read rechecks all stopped original processes");
  witness("W","run_workflow",'rows.append(dict(label=phase, complete_original_supervisor=observed))',"full run/read supervisor records retained");
  witness("W","supervise_workflow",'complete_controller_supervisor',"whole root supervisor retained");
  witness("W","retain_failed_tool",'row["last_failed_original_process"] = item',"last actual failed tool record retained");
  witness("W","retain_failed_tool",'row["streams"][role] = dict(path=str(actual), **P.identity(body))',"full failed streams identity retained");
  witness("W","retain_failed_tool",'P.put(target, body)',"full failed stream body copied");
  witness("W","retain_failed_tool",'row["value"] = value',"full observing admission value retained on failure");
  witness("W","retain_failed_tool",'complete_value_in_successful_cold_report',"successful nested M value is retained in whole Q report");
  witness("W","seal_common_report",'gzip.decompress(actual) == raw',"full common report compression inverse");
  witness("W","emit_workflow",'P.stopped(P.api(), custody, O, root_receipt.parent, saved["argv"], CONTROLLER_SECONDS,',"emitter rechecks original controller stop");
  for(const term of ['all65 complete original compiler and linker process records','all68 whole build products','entire exact ordered link packet','all unchanged original object bytes','complete exact relocation table','original complete native stack bound'])
    witness("Q","verify_cold",term,"complete preserved actual cold gate "+term);
  for(const term of ['custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b)','len(left["products"]) == 68','name.endswith(".o")','expected_external_calls'])
    witness("Q","compare_builds",term,"complete preserved two-cold equality "+term);
  evidence.stop_and_failure={
    complete_Q_run_read_and_compare_definitions_unchanged:true,complete_outer_supervise_run_emit_retention_definitions_unchanged:true,
    real_original_supervisor_programs:{inner:PINS.IS,outer:PINS.OS},utilities:PINS.P,
    exact_PID_starttime_descendant_stop:true,EOF_and_streams_preserved:true,all65_original_tool_records:true,all68_whole_products_equal_required:true,
    physical_relocation_total_required:24068,old4211_52_22154_domain_retained_separately:true,
    linked_HIA_image_executed_in_this_review:false,CPython_executed:false};

  need(bodies.P.includes("def read(self, path, expected=None, limit=32 << 20):"),"M put readback default32MiB");
  need(bodies.P.includes('check.read(path, identity(raw)) == raw'),"P.put complete default-bound readback");
  witness("M","run_source",'P.put(output / REPORT, P.encode(value))',"M first admission uses original put");
  need(bodies.P.includes("REPORT_LIMIT = 64 << 20")&&bodies.P.includes('check.read(path, identity(raw), REPORT_LIMIT) == raw'),"P.put_report explicit64MiB gate");
  witness("Q","run",'P.put_report(output / "REPORT.json", value)',"Q whole report uses64MiB");
  witness("Q","output_tree",'1 << 30',"original build tree1GiB bound");
  witness("W","seal_common_report",'P.put(scope / "complete-cold-report.json.gz", body)',"common gzip first write remains effective32MiB");
  witness("W","retain_failed_tool",'limit=4 << 20',"original per-build report read4MiB");
  evidence.capacity={
    fixed_M_first_admission_write_effective_bytes:33554432,
    fixed_Q_and_outer_put_report_bytes:67108864,fixed_build_report_read_bytes:4194304,
    fixed_build_output_tree_bytes:1073741824,fixed_common_gzip_write_effective_bytes:33554432,
    fixed_preflight_W_input_bytes:1048576,actual_W_input_bytes:PINS.WI.bytes,
    fixed_runtime_per_file_bytes:33554432,fixed_complete_file_buffer_and_shared_console_bytes:2097152,
    all_limits_preserved:true,actual_report_sizes_and_compression_fit_observed:false,
    surplus_phase_IO_reserve_seconds:528,surplus_is_not_a_measured_IO_upper_bound:true
  };
  const ready=values.READY;
  same(ready.Q,{program:PINS.Q,input:PINS.QI,derivation:PINS.QD},"final READY actual Q");
  same(ready.outer,{workflow:PINS.W,preflight:PINS.PF,input:PINS.WI,derivation:PINS.WD},"final READY actual outer");
  need(ready.execution_binding_complete===true,"final READY explicitly bound interface");
  same(ready.source_counts,counts,"final READY source census");
  same(ready.budget,QI.budget,"final READY entire original budget");
  for(const [k,v] of Object.entries(ready.qualification))need(v===false,"final READY no runtime qualification "+k);
  need(ready.boundaries.all_declared_runtime_bodies_read===false&&ready.boundaries.CPython_executed===false&&ready.boundaries.Actions_or_artifact_GET===false&&ready.boundaries.ref_write===false,"final READY correct static boundary");
  same(ready.capacity,{M_first_write_effective_bytes:33554432,complete_report_bytes:67108864,output_tree_bytes:1073741824,console_bytes:2097152,actual_encoded_sizes_not_observed:true},"final READY real report capacity distinction");
  evidence.final_READY={pin:PINS.READY,status:ready.status,qualification:ready.qualification,capacity:ready.capacity};

  return {
    schema:"heptatorch.shared-UA-Q-outer.source33-independent-interface-review.v1",
    status:"PASS_LIMITED_COMPLETE_Q_OUTER_INTERFACE_REVIEW",
    profile:SI.profile,
    no_determined_blocker_in_reviewed_scope:true,
    authorship:{reviewer:"source33_branch_recovery",successor_author:"native_held_review",
      reviewer_authored_current_shared_UA_SOURCE_and_earlier_Q_outer:true,
      independence_scope:"Only the held-authored Q/outer/preflight successor and explicit input/authority/role binding are independently reviewed; the review does not confer independent SOURCE semantics on the reviewer's own SOURCE."},
    complete_input_count:complete.length,complete_input_bytes:complete.reduce((s,p)=>s+p.bytes,0),checks,
    complete_inputs:complete,evidence,
    scope:{whole_program_preimages_and_successors:true,whole_literal_forward_and_reverse:true,
      exact_entire_input_forward_reverse_and_independent_regeneration:true,
      all_runtime_descriptors_and_retired_path_deltas:true,
      complete_original52_to_current64_descriptor_partition:true,
      actual8_slot_M_10_argument_call_and_ninth_stage:true,
      all_original_limits_deadlines_STOP_failure_and_whole_required_evidence_preserved:true},
    boundaries:{
      all876_or899_runtime_bodies_re_read:false,all68_retained_bodies_re_read:false,
      whole_SOURCE_aggregate_or64_units_re_read:false,old_closed_entry_replayed:false,
      author_Q_outer_review_entry_invoked:false,CPython_executed:false,
      SOURCE_or_physical_O_admission_executed:false,two_cold_compiler_linker_or_ELF_executed:false,
      native_image_or_public_numerical_cases_executed:false,
      new_protocol_memory_or_numeric_population:false,
      actual_step_duration_or_report_capacity_fit_observed:false,
      YAML_or_Actions_activation_reviewed:false,Actions_logs_or_artifacts_accessed:false,
      ref_written:false,qualification_transferred:false
    }
  };
}
