(async function deriveColdAndOuter(IO,H,upstream){
  const FIXED = {
  "Q": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "6753098230d31d10635fb930a19e01f488452ad8",
    "bytes": 50679,
    "sha256": "5ae23bd73b191d2f271b17398c3d464ea6f401b3cef09dee33d2dd3a4525f191"
  },
  "QI": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "8a4ed88b775c5967fb42a6fa2fec119fefe1214e",
    "bytes": 296774,
    "sha256": "319ebd9023749a2ea4e7d64794f6bf4381ee08b7bf8f5d760b9a95d0f10f8fb1"
  },
  "Outer": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "05b563f22b6943e567dbc2d481f718695bd62e47",
    "bytes": 43762,
    "sha256": "cbc3dfa3db0b20b385921f6b40c8d3b814c5458ad59d5bed56f69183517bee6b"
  },
  "PF": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "3fb9dc047a9e0900c4fb0a8d99c0e22cf91215ab",
    "bytes": 18260,
    "sha256": "fd73f77ef9fe1ae772d13e439066460007b7a0392a2683d55640f8a87eefbc9a"
  },
  "W": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "224e46b29302a3194c7bcc998de299cdc168d197",
    "bytes": 369406,
    "sha256": "d351a7810a1949e812ae33c435b65d5b7ca69e6a9d549778557799bd783b5be9"
  },
  "OriginalQI": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "OriginalW": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "oldM": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "d03b6df6cba613fbdbcfc066a62da3102fd888d5",
    "bytes": 37221,
    "sha256": "b6e666bfe1b445b0fb3c1fdeaf4ad589c4a279514369ee071b50cd74dea8b839"
  },
  "oldMI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "bfb6680fb7a25d280c6199e5bc20911f5314ead4",
    "bytes": 320376,
    "sha256": "d4b752358a1c6c95988d91b918d1d8f2c00c4d01277c16dd2cce6d79f53d8766"
  },
  "oldBatch": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/batch_source.py",
    "blob_sha": "2d7b9881586897a0f231ad757ca77d2bcb5c5522",
    "bytes": 30032,
    "sha256": "968e528c3aefe38be452bfa43caf55d615acb545218959b95090e8573ed86ca9"
  },
  "oldBI": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/input.json",
    "blob_sha": "8610dd32837f59db43c0138b90f0cc86ef85d89e",
    "bytes": 258664,
    "sha256": "5a5827310691b08909a0140c2930cea9ab45bea297f61255e69a782d80d07b91"
  },
  "oldOI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/original-object-domain-v1/input-shared-ua-source82.json",
    "blob_sha": "1da7ac209732c3d77199d0dbe73ee6ce9354fa17",
    "bytes": 21796,
    "sha256": "2e94816743b5d91302e21ac916ec41d3881a79ca7af7d69444ad758a7a70921a"
  },
  "OriginalMI": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
    "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
    "bytes": 187302,
    "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
  },
  "Contract": {
    "blob_sha": "8adae94bd83449453d4b1a5d626de087443f9568",
    "bytes": 70548,
    "path": "continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json",
    "sha256": "fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"
  },
  "sourceProgram": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/apply_source.py",
    "blob_sha": "70a4de8992437a436473fbb04580b8385ef3e242",
    "bytes": 53265,
    "sha256": "bd562dc3d4f4fb63d38129fcf393580030970c42f12674550008137fb920c989"
  },
  "sourceInput": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json",
    "blob_sha": "67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a",
    "bytes": 324959,
    "sha256": "45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"
  },
  "sourceDerivation": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/complete-source-derivation.json",
    "blob_sha": "f3eac2cbb21171bcca4f83fde8919f68be394cd6",
    "bytes": 622849,
    "sha256": "491a7214f13877a6c331e1cec1f1fcb8b2897b7fe54664980ea9dbd659d05c09"
  },
  "sourceReady": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/READY-source.json",
    "blob_sha": "45220a4360d1ba3adb992fa38da56f5ec2880e35",
    "bytes": 434875,
    "sha256": "72a231ffcec457140fe372a8c4db6abe72e300ae962eac08003e466f317e5890"
  },
  "Manifest": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/after/manifest.json",
    "blob_sha": "609db51a17b2655d45d2d3d291258749d7b3ebb0",
    "bytes": 12679,
    "sha256": "9733ef5c3f5c6b9f53f6a86e3035cf148471e3eae5b19d7c3e5e9740cfd39a79"
  }
};
  const OLD_DOC = {
  "Q": "#!/usr/bin/env python3\n\"\"\"Fixed shared-UA-entry SOURCE batch and observing two-cold producer.\n\nAll materializer, batch and shared-UA-entry source authorities below are complete\nfixed identities. The original full SOURCE chain, object-domain admission and\nall compiler/linker limits remain. SOURCE private client imports execute; the\nlinked HIA image and public tensor computations do not run. This source binding\ndoes not claim actual CPython, SOURCE, cold-build or native qualification.\n\"\"\"\n",
  "Outer": "#!/usr/bin/env python3\n\"\"\"Fixed shared-UA-entry4397 observing SOURCE and two-cold outer controller.\n\nThe complete shared-UA-entry Q/input/profile and unchanged211/249-minute budgets\nare bound below. The original main4396 job and physical checkout names remain\nhistorical execution labels; the exact profile/census is4397. Original complete\nevidence and capacity gates remain. No activation or build/numerical claim.\n\"\"\"\n",
  "PF": "\"\"\"Preflight for the fixed shared-UA-entry4397 observing SOURCE/cold component.\n\nRead every whole runtime input and compile all fixed Python sources before\nproject execution, retaining the original actual context and capacity gates.\n\"\"\"\n"
};
  const PREFIX="continuation/main64_bn_nll_gather_affine_source_cold_v1";
  const PATHS={Q:PREFIX+"/cold-source-adapter-v1/qualify_two_cold.py",QI:PREFIX+"/cold-source-adapter-v1/input.json",Outer:PREFIX+"/outer-source-adapter-v1/workflow.py",PF:PREFIX+"/outer-source-adapter-v1/preflight.py",W:PREFIX+"/outer-source-adapter-v1/workflow-input.json",derivation:PREFIX+"/tail-binding-v1/complete-binding-derivation.json"};
  const UPSTREAM_PATHS={Batch:PREFIX+"/source-cascade-v1/batch_source.py",BI:PREFIX+"/source-cascade-v1/input.json",OI:PREFIX+"/original-object-domain-v1/input-four-component-source82.json",M:PREFIX+"/observing-source-v1/materialize_source.py",MI:PREFIX+"/observing-source-v1/input.json",derivation_manifest:PREFIX+"/binding-v1/complete-binding-derivation.complete-manifest.json"};
  const checks=[],reads=[];
  function need(ok,message){if(!ok)throw Error("four-component binding: "+message);checks.push(message);}
  function obj(x){return x!==null&&typeof x==="object"&&!Array.isArray(x);}
  function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return JSON.stringify(x)===JSON.stringify(y)&&x.every(k=>equal(a[k],b[k]));}
  function exactKeys(x,keys,label){need(obj(x)&&equal(Object.keys(x).sort(),[...keys].sort()),label);}
  function relative(s){need(typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&s.split("/").every(p=>p!==""&&p!=="."&&p!==".."),"safe exact relative path");return s;}
  function id2(x){need(obj(x)&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&typeof x.sha256==="string"&&/^[0-9a-f]{64}$/.test(x.sha256),"complete safe length and SHA256");return{bytes:x.bytes,sha256:x.sha256};}
  function id3(x){const r=id2(x);need(typeof x.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(x.blob_sha),"complete Git blob identity");if(r.bytes===0)need(x.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&r.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","exact complete empty blob");return{blob_sha:x.blob_sha,...r};}
  function pin(p){exactKeys(p,["path","blob_sha","bytes","sha256"],"complete physical four-field pin");relative(p.path);id3(p);return p;}
  function encode(v){return JSON.stringify(v,null,2)+"\n";}
  function clone(v){return JSON.parse(JSON.stringify(v));}
  function artifact(path,raw){return{pin:{path,...H.identity(raw)},raw};}
  async function read(role,p,max=4<<20){pin(p);need(p.bytes<=max,"bounded small metadata/source: "+role);const raw=await IO.read(p);need(typeof raw==="string"&&equal(H.identity(raw),id3(p)),"whole original three identities: "+role);reads.push({role,pin:p});return raw;}
  function assignment(raw,name){const re=new RegExp("^"+name+" = ","m"),m=re.exec(raw);need(!!m,"fixed Python assignment exists: "+name);const start=m.index+m[0].length;let end;
    if(raw[start]==="{"||raw[start]==="["){let depth=0,quoted=false,escaped=false;for(let i=start;i<raw.length;i++){const c=raw[i];if(quoted){if(escaped)escaped=false;else if(c==="\\")escaped=true;else if(c==='"')quoted=false;continue;}if(c==='"'){quoted=true;continue;}if(c==="{"||c==="[")depth++;else if(c==="}"||c==="]"){depth--;if(depth===0){end=i+1;break;}}}need(end!==undefined,"complete JSON assignment: "+name);}else{end=raw.indexOf("\n",start);if(end<0)end=raw.length;}
    const text=raw.slice(m.index,end),value=JSON.parse(raw.slice(start,end));return{text,value};
  }
  function definitions(raw){const re=/^(?:@[^\n]+\n)*def ([A-Za-z_][A-Za-z0-9_]*)\(/gm,ms=[...raw.matchAll(re)],out={};for(let i=0;i<ms.length;i++){need(!(ms[i][1] in out),"unique top-level definition");out[ms[i][1]]=raw.slice(ms[i].index,i+1<ms.length?ms[i+1].index:raw.indexOf('\nif __name__',ms[i].index)>=0?raw.indexOf('\nif __name__',ms[i].index)+1:raw.length);}return out;}
  function signature(raw,name,count){const m=new RegExp("^def "+name+"\\(([^)]*)\\):","m").exec(raw);need(!!m,"actual selected producer method: "+name);const a=m[1].split(",").map(x=>x.trim()).filter(Boolean);need(a.length===count&&a.every(x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x)),"actual plain positional arity: "+name);return a;}
  function edit(before,ops){let raw=before;const journal=[];for(const op of ops){need(typeof op.before==="string"&&op.before!==""&&typeof op.after==="string"&&op.before!==op.after,"nonempty real edit "+op.name);const n=raw.split(op.before).length-1;need(n===(op.count??1),"exact complete literal multiplicity "+op.name);raw=raw.split(op.before).join(op.after);journal.push({...op,count:n});}let inverse=raw;for(const op of [...journal].reverse()){need(inverse.split(op.after).length-1===op.count,"unique inverse literal "+op.name);inverse=inverse.split(op.after).join(op.before);}need(inverse===before,"whole program exact inverse");return{raw,journal,before:H.identity(before),after:H.identity(raw)};}
  function jsonDelta(beforeRaw,after){const before=JSON.parse(beforeRaw);need(encode(before)===beforeRaw,"original whole JSON canonical spelling");exactKeys(after,Object.keys(before),"input key set retained");const fields=Object.keys(before).filter(k=>!equal(before[k],after[k])).map(key=>({key,before:before[key],after:after[key]}));const raw=encode(after),back=clone(after);for(const r of fields)back[r.key]=r.before;need(encode(back)===beforeRaw,"whole JSON exact inverse");return{raw,fields,before:H.identity(beforeRaw),after:H.identity(raw)};}
  function union(groups){const m=new Map();for(const list of groups)for(const p of list){pin(p);const old=m.get(p.path);need(old===undefined||equal(old,p),"single exact runtime pin per path");m.set(p.path,p);}return[...m.keys()].sort().map(k=>m.get(k));}
  function setRoster(I,files){I.files=files;I.file_count=files.length;I.python_count=files.filter(p=>p.path.endsWith(".py")).length;I.full_file_bytes=files.reduce((n,p)=>n+p.bytes,0);need(Number.isSafeInteger(I.full_file_bytes),"safe complete declared byte sum");}
  function samePin(a,b,label){need(equal(a,b),label);}
  function sourceMap(v){need(obj(v)&&Object.keys(v).length===82,"whole82 source map");for(const [k,p]of Object.entries(v)){relative(k);exactKeys(p,["blob_sha","bytes","sha256"],"source map exact three identities");id3(p);}return v;}
  function domain(C,source82,manifest){
    const base="tools/current_runtime/source/",up=base+"units/";
    need(equal(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52}),"original4211/52 contract");
    need(obj(C.after_source70)&&Object.keys(C.after_source70).length===70&&obj(C.products)&&Object.keys(C.products).length===56,"complete original70/56 tables");
    for(const t of[C.after_source70,C.products])for(const[k,v]of Object.entries(t)){relative(k);exactKeys(v,["bytes","sha256"],"original identity exact two fields");id2(v);}
    const original={};for(const[p,v]of Object.entries(C.after_source70)){if(!p.startsWith(up))continue;const n=p.slice(up.length,-6);need(p.endsWith(".hepta")&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(n)&&!(n in original),"original unit path/name");need(n+".o" in C.products,"original unit object present");original[n]={source_path:p,source:v,object:C.products[n+".o"]};}
    need(Object.keys(original).length===52&&equal(Object.keys(C.products).sort(),[...Object.keys(original).map(n=>n+".o"),"heptatorch","link.request.bin","manifest.json","runtime.hepta"].sort()),"complete52 unit/object bijection");
    need(obj(C.limits)&&Object.keys(C.limits).length===14&&C.limits.objects===64,"original14 limits");for(const k of["compiler","linker"]){exactKeys(C[k],["bytes","sha256"],"whole native tool");id2(C[k]);}
    sourceMap(source82);exactKeys(manifest,["name","schema","runtime","units"],"complete manifest fields");need(manifest.schema==="heptatorch.complete-runtime-source.v1"&&typeof manifest.name==="string"&&manifest.name.length>0&&Array.isArray(manifest.units)&&manifest.units.length===64,"whole64 manifest");
    exactKeys(manifest.runtime,["blocks","functions","instructions","path","sha256"],"runtime manifest keys");need(manifest.runtime.path==="runtime.hepta"&&manifest.runtime.sha256===source82[base+"runtime.hepta"].sha256&&["blocks","functions","instructions"].every(k=>Number.isSafeInteger(manifest.runtime[k])&&manifest.runtime[k]>0),"complete runtime record");
    const rows=[],names=new Set(),paths=new Set();for(const u of manifest.units){exactKeys(u,["name","path","sha256"],"complete manifest unit");need(typeof u.name==="string"&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(u.name)&&!names.has(u.name)&&u.path==="units/"+u.name+".hepta","exact unique64 unit names");const p=base+relative(u.path);need(p in source82&&!paths.has(p)&&source82[p].sha256===u.sha256,"complete manifest/source identity");names.add(u.name);paths.add(p);rows.push({name:u.name,source_path:p,source:source82[p]});}
    need(equal([...paths].sort(),Object.keys(source82).filter(p=>p.startsWith(up)).sort()),"all and only64 unit paths");need(Object.keys(original).every(n=>names.has(n)),"no original unit omission");
    need(equal(Object.keys(source82).filter(p=>!p.startsWith(up)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(up)).sort()),"original18 non-unit paths exact");
    const unchanged={},changed={},added={};for(const r of rows){const p=original[r.name];if(!p)added[r.name]={source_path:r.source_path,source:r.source,original_object_expectation:null};else{need(p.source_path===r.source_path,"original unit exact physical path");if(equal(id2(r.source),p.source))unchanged[r.name]={source_path:r.source_path,source:r.source,object:p.object};else changed[r.name]={source_path:r.source_path,source:r.source,original_source:p.source,historical_original_object:p.object,original_object_expectation:null};}}
    const changedUnits=rows.filter(r=>!(r.name in unchanged)).map(r=>r.name),counts={original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,without_original_object_equality:changedUnits.length,omitted_original_units:0};
    need(counts.unchanged_original_objects+counts.changed_original_units===52&&counts.unchanged_original_objects+counts.without_original_object_equality===64&&counts.changed_original_units+counts.new_units===counts.without_original_object_equality,"exhaustive current64 partition");
    return{manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,original_object_names:rows.filter(r=>r.name in unchanged).map(r=>r.name),changed_units:changedUnits,counts,all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};
  }


  async function completeDerivation(manifestPin){
    const text=await read("upstream.derivation_manifest",manifestPin,1<<20),m=JSON.parse(text);
    need(m.schema==="heptatorch.complete-utf8-parts.v1"&&m.encoding==="utf-8"
      &&m.logical_path===PREFIX+"/binding-v1/complete-binding-derivation.json","fixed complete upstream logical path/schema");
    id3(m.whole_identity);need(m.whole_identity.bytes>0&&m.whole_identity.bytes<=(4<<20),"bounded whole upstream metadata");
    need(Array.isArray(m.parts)&&Number.isSafeInteger(m.part_count)&&m.part_count===m.parts.length&&m.part_count>0&&m.part_count<=16,"all upstream physical parts");
    let offset=0;const texts=[],seen=new Set();
    for(let i=0;i<m.parts.length;i++){
      const row=m.parts[i];exactKeys(row,["ordinal","byte_offset","pin"],"complete part row");
      need(row.ordinal===i+1&&row.byte_offset===offset
        &&row.pin.path.startsWith(PREFIX+"/binding-v1/complete-binding-derivation.parts/")
        &&!seen.has(row.pin.path),"ordered exact part locator");
      seen.add(row.pin.path);need(row.pin.bytes>0&&row.pin.bytes<=400000,"bounded upstream part");
      texts.push(await read("upstream.derivation.part."+row.ordinal,row.pin,400000));offset+=row.pin.bytes;
    }
    const whole=texts.join("");
    need(offset===m.whole_identity.bytes&&equal(H.identity(whole),m.whole_identity),"whole upstream D reconstructed all3 identities");
    return {value:JSON.parse(whole),logical_pin:{path:m.logical_path,...m.whole_identity},manifest:manifestPin,parts:m.parts.map(x=>x.pin)};
  }
  function checkedRoster(I){
    const rows=union([I.files]);
    need(equal(rows,I.files)&&rows.length===I.file_count&&rows.filter(p=>p.path.endsWith(".py")).length===(I.python_count??I.python_files)
      &&rows.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes,"complete sorted runtime and arithmetic");
    return rows;
  }
  function assignmentEdit(raw,name,value){return{name:"fixed "+name,before:assignment(raw,name).text,after:name+" = "+JSON.stringify(value)};}
  function functionProof(before,after,count,changed){
    const a=definitions(before),b=definitions(after);
    need(equal(Object.keys(a),Object.keys(b))&&Object.keys(a).length===count,"complete original definition set");
    const actual=Object.keys(a).filter(n=>a[n]!==b[n]);
    need(equal([...actual].sort(),[...changed].sort()),"only declared whole function changes");
    return{count,changed:actual,unchanged:Object.keys(a).filter(n=>a[n]===b[n]),
      identities:Object.keys(a).map(name=>({name,before:H.identity(a[name]),after:H.identity(b[name]),byte_equal:a[name]===b[name]}))};
  }
  function allowedFields(delta,allowed){need(delta.fields.every(r=>allowed.includes(r.key)),"only permitted complete JSON field changes");}
  function runtimeDelta(oldRows,newRows){
    const a=new Map(oldRows.map(p=>[p.path,p])),b=new Map(newRows.map(p=>[p.path,p]));
    return{retained_exact:newRows.filter(p=>equal(a.get(p.path),p)),added:newRows.filter(p=>!a.has(p.path)),
      replaced:newRows.filter(p=>a.has(p.path)&&!equal(a.get(p.path),p)).map(after=>({before:a.get(after.path),after})),
      retired:oldRows.filter(p=>!b.has(p.path))};
  }

  exactKeys(upstream,Object.keys(UPSTREAM_PATHS),"all six real upstream roles before any read");
  for(const [role,p]of Object.entries(upstream)){pin(p);need(p.path===UPSTREAM_PATHS[role]&&p.bytes>0&&p.bytes<=(4<<20),"actual bounded upstream "+role);}
  need(new Set(Object.values(upstream).map(p=>p.path)).size===6,"distinct physical upstream roles");
  const before={};for(const [role,p]of Object.entries(FIXED))before[role]=await read("fixed."+role,p);
  const J={};for(const role of ["QI","W","OriginalQI","OriginalW","oldMI","oldBI","oldOI","OriginalMI","Contract","sourceInput","sourceDerivation","sourceReady","Manifest"])J[role]=JSON.parse(before[role]);
  const U={};for(const role of ["Batch","BI","OI","M","MI"])U[role]=await read("upstream."+role,upstream[role]);
  const carrier=await completeDerivation(upstream.derivation_manifest),BD=carrier.value;
  const BI=JSON.parse(U.BI),MI=JSON.parse(U.MI),OI=JSON.parse(U.OI);
  const SI=J.sourceInput,SD=J.sourceDerivation,SR=J.sourceReady,manifest=J.Manifest;
  const source={program:FIXED.sourceProgram,input:FIXED.sourceInput,derivation:FIXED.sourceDerivation,ready:FIXED.sourceReady};
  const sourceAuthority={...source,manifest:FIXED.Manifest},counts=clone(SD.after_counts),profile=SI.profile,mprofile=MI.profile;
  exactKeys(counts,["functions","blocks","instructions","units","external_calls"],"all five actual sealed census fields");
  need(Object.values(counts).every(n=>Number.isSafeInteger(n)&&n>0)&&counts.functions===4400&&counts.units===64&&counts.external_calls<32768,"fixed4400/64 actual census");
  need(profile==="main64-bn-nll-gather-affine-source-v1"&&SD.profile===profile&&SR.profile===profile,"one real SOURCE profile");
  need(equal(SI.source_counts,counts)&&equal(SR.after_counts,counts)&&equal(SI.program,source.program)&&equal(SD.program,source.program)&&equal(SR.program,source.program)
    &&equal(SR.input,source.input)&&equal(SR.derivation,source.derivation)&&equal(SI.derivation,source.derivation),"complete SOURCE/P/I/D/READY binding");
  need(SI.execution_ready===true&&SR.execution_ready===true&&SI.qualification_transferred===false,"bound source-only authority");
  const source82=sourceMap(SI.source82),rt="tools/current_runtime/source/runtime.hepta",mf="tools/current_runtime/source/manifest.json",builder="tools/current_runtime/build.py";
  need(equal(source82,SD.source82_after)&&equal(source82,SR.source82)&&equal(SI.source_runtime,SD.after_runtime)&&equal(SI.source_runtime,SR.after_runtime)
    &&equal(SI.source_runtime,source82[rt])&&equal(source82[mf],id3(FIXED.Manifest)),"whole source82/runtime/manifest identities");
  need(equal(manifest.runtime,{blocks:counts.blocks,functions:counts.functions,instructions:counts.instructions,path:"runtime.hepta",sha256:SI.source_runtime.sha256}),"whole manifest census");
  need(equal(SI.original14_limits,J.QI.limits)&&equal(SD.original14_limits,J.QI.limits)&&equal(SR.original14_limits,J.QI.limits)&&Object.keys(J.QI.limits).length===14,"unchanged original14");
  need(equal(BD.source_authority,sourceAuthority)&&equal(BD.after,{Batch:upstream.Batch,BI:upstream.BI,OI:upstream.OI,M:upstream.M,MI:upstream.MI}),"upstream whole D binds real outputs and SOURCE");
  for(const [role,old]of Object.entries({Batch:"oldBatch",BI:"oldBI",M:"oldM",MI:"oldMI",OI:"oldOI"}))need(equal(BD.before[role],FIXED[old]),"upstream exact original "+role);
  for(const role of ["BI","OI","MI"]){
    const old={BI:"oldBI",OI:"oldOI",MI:"oldMI"}[role],now={BI,OI,MI}[role],d=BD.input_derivations[role];
    need(equal(d.before,FIXED[old])&&equal(d.after,upstream[role]),"upstream input endpoints "+role);
    const back=clone(now);exactKeys(back,Object.keys(J[old]),"upstream same complete input key set");
    for(const row of d.fields){need(equal(back[row.key],row.after),"whole upstream input postimage");back[row.key]=row.before;}
    need(encode(back)===before[old]&&d.whole_inverse_equal===true,"whole upstream JSON inverse "+role);
  }
  for(const role of ["Batch","M"]){
    const old=role==="Batch"?"oldBatch":"oldM",d=BD.program_derivations[role],p=edit(before[old],d.edits);
    need(p.raw===U[role]&&equal(d.before,FIXED[old])&&equal(d.after,upstream[role])&&d.whole_inverse_equal===true,"whole upstream program forward/inverse "+role);
  }
  need(equal(MI.program,upstream.M)&&equal(MI.batch,{program:upstream.Batch,input:upstream.BI})&&equal(MI.final_source,source)&&equal(MI.original_object_input,upstream.OI)&&MI.source_profile===profile,"complete actual M roles");
  need(mprofile==="main64-bn-nll-gather-affine-observing-source-v1"&&assignment(U.M,"PROFILE").value===mprofile,"actual materializer profile");
  need(equal(assignment(U.M,"BATCH").value,MI.batch)&&equal(assignment(U.M,"FINAL_SOURCE").value,source)&&equal(assignment(U.M,"ORIGINAL_OBJECT_INPUT").value,upstream.OI),"M code/input constants");
  need(equal(MI.source82_before,source82)&&equal(MI.source_runtime,SI.source_runtime)&&equal(MI.manifest_runtime,manifest.runtime)&&equal(MI.final_census,counts),"M source map and census");
  need(equal(Object.keys(MI.source82_after).sort(),Object.keys(source82).sort())&&equal(Object.keys(source82).filter(k=>!equal(source82[k],MI.source82_after[k])),[builder])
    &&equal(MI.source82_after[builder],J.oldMI.source82_after[builder]),"only original75f to observing05c");
  need(equal(SI.client14,J.oldMI.client14)&&equal(MI.client14,SI.client14)&&Object.keys(MI.client14).length===14,"all14 clients unchanged");
  need(equal(MI.original14_limits,J.QI.limits)&&equal(MI.retained_files,J.QI.retained_files)&&MI.retained_files.length===68&&equal(MI.compiler,J.QI.compiler)&&equal(MI.linker,J.QI.linker),"original14/68/native tools");
  for(const k of Object.keys(counts)){const route=MI.final_census_paths[k];need(equal(route,["after_counts",k]),"actual complete census path "+k);let v=SD;
    for(const key of route){need(obj(v)&&key in v,"census path exists");v=v[key];}need(v===counts[k],"actual census path value");}
  need(equal(OI.source_input,source.input)&&equal(OI.source_derivation,source.derivation)&&equal(OI.source_ready,source.ready)&&equal(OI.source82,source82)
    &&equal(OI.manifest_runtime,manifest.runtime)&&equal(OI.original14_limits,J.QI.limits)&&equal(OI.program,J.oldOI.program)&&equal(OI.original_contract,J.oldOI.original_contract),"unchanged O and actual SOURCE authority");
  need(equal(J.Contract.limits,J.QI.limits)&&equal(J.Contract.compiler,J.QI.compiler)&&equal(J.Contract.linker,J.QI.linker),"full original contract/native tools");
  const objectDomain=domain(J.Contract,source82,manifest);
  need(equal(objectDomain,SD.original_object_domain_after)&&equal(objectDomain,BD.original_object_domain_from_complete_descriptors),"independent entire original52 object-domain equality");
  need(equal(BI.program,upstream.Batch)&&BI.stage_rows.length===9&&BI.process_seconds===600&&equal(BI.original14_limits,J.QI.limits)&&equal(BI.stage_rows.slice(0,8),J.oldBI.stage_rows.slice(0,8)),"first8/9stage/600 unchanged");
  const last=BI.stage_rows[8],retained=J.oldBI.stage_rows[8],base=BI.base_conv,parse=assignment(before.oldBatch,"PARSE_REUSE").value;
  need(equal({program:last.program,input:last.input,ready:last.ready},{program:source.program,input:source.input,ready:source.ready})&&last.profile===profile&&last.name==="shared-ua-entry"&&last.read_status===SI.read_status,"true new last stage");
  need(equal(assignment(U.Batch,"RETAINED_SHARED_UA").value,retained)&&assignment(U.Batch,"HISTORY_BASENAME").value==="shared-ua-entry-4397-history"
    &&equal(assignment(U.Batch,"PARSE_REUSE").value,parse),"explicit retained history and unchanged parser");
  const sourceFiles=checkedRoster(SI);
  need(equal(checkedRoster(BI),union([sourceFiles,BI.stage_rows.flatMap(r=>[r.program,r.input,r.ready]),
    [retained.program,retained.input,retained.ready,base.program,base.input,base.ready,upstream.Batch,parse]])),"actual full Batch runtime union");
  need(equal(checkedRoster(MI),union([J.OriginalMI.files,BI.files,Object.values(MI.fixed),Object.values(MI.batch),Object.values(source),[upstream.OI,upstream.M]])),"actual full M runtime union");
  need(BD.preserved.stages===9&&BD.preserved.phases===16&&BD.preserved.batch_seconds===600&&BD.preserved.roles===536&&BD.preserved.priorities===209&&BD.preserved.required_whole===25&&BD.preserved.console_bytes===2097152,"preserved upstream stage/budget/roles");
  need(equal(BD.source_census,counts)&&BD.physical_original_object_admission_executed===false,"source census and physical admission boundary");

  const qDoc='#!/usr/bin/env python3\n"""Fixed BN/NLL/Gather/Affine SOURCE and observing two-cold producer.\n\nAll final producer, batch and materializer identities are explicit. The\nretained shared-UA parent is independently materialized and read in its\nown history directory. Original source, object, toolchain, stop and readback\ngates remain. No actual SOURCE, cold-build or numerical qualification is\ntransferred by this binding.\n"""\n';
  const qOps=[
    {name:"explicit four-component Q documentation",before:OLD_DOC.Q,after:qDoc},
    assignmentEdit(before.Q,"PREFIX",PREFIX+"/cold-source-adapter-v1/"),assignmentEdit(before.Q,"PROFILE",profile),
    ...Object.entries({MATERIALIZER:upstream.M,MATERIALIZER_INPUT:upstream.MI,SOURCE_BATCH:upstream.Batch,SOURCE_BATCH_INPUT:upstream.BI,
      FINAL_SOURCE_PROGRAM:source.program,FINAL_SOURCE_INPUT:source.input,FINAL_SOURCE_DERIVATION:source.derivation,FINAL_SOURCE_READY:source.ready}).map(([k,v])=>assignmentEdit(before.Q,k,v)),
    {name:"actual materializer profile admission",before:'            and admission["profile"] == "main64-shared-ua-observing-source-v1"\n',after:'            and admission["profile"] == '+JSON.stringify(mprofile)+'\n'},
    {name:"Q sealed source census gate",before:'            and counts["functions"] == 4397 and counts["units"] == 64\n',after:'            and counts["functions"] == '+counts.functions+' and counts["units"] == 64\n'},
    {name:"Q census assertion description",before:'"actual final4397/64 census from explicitly sealed derivation paths, never Conv constants"',after:'"actual final'+counts.functions+'/64 census from explicitly sealed derivation paths, never Conv constants"'},
    {name:"Q physical cold census gate",before:'           and B["functions"] == B["complete_core_bodies_matched"] == 4397\n',after:'           and B["functions"] == B["complete_core_bodies_matched"] == '+counts.functions+'\n'},
    {name:"Q physical scope assertion description",before:'"original4211/52 and current4397/64 scopes remain distinct"',after:'"original4211/52 and current'+counts.functions+'/64 scopes remain distinct"'},
    {name:"Q returned actual cold census",before:'                current_counts=dict(functions=4397, source_files=82, units=64,\n',after:'                current_counts=dict(functions='+counts.functions+', source_files=82, units=64,\n'}
  ];
  const qDelta=edit(before.Q,qOps),Q=artifact(PATHS.Q,qDelta.raw),QI=clone(J.QI);
  QI.program=Q.pin;QI.profile=profile;QI.materializer=upstream.M;QI.materializer_input=upstream.MI;
  QI.source_batch_program=upstream.Batch;QI.source_batch_input=upstream.BI;
  for(const [role,p]of Object.entries(source))QI["final_source_"+role]=p;
  for(const [k,v]of Object.entries(counts))QI.build_scope[k]=v;
  QI.build_scope.runtime=clone(SI.source_runtime);QI.build_scope.original_whole_unit_objects=objectDomain.counts.unchanged_original_objects;
  QI.unchanged_original_objects=clone(objectDomain.unchanged_original_objects);
  const additions={previous_observing_program:J.QI.previous_observing_program,previous_observing_input:J.QI.previous_observing_input,
    source_batch_program:upstream.Batch,source_batch_input:upstream.BI,final_source_program:source.program,
    final_source_input:source.input,final_source_derivation:source.derivation,final_source_ready:source.ready};
  setRoster(QI,union([J.OriginalQI.files,MI.files,BI.files,SI.files,[...Object.values(additions),upstream.M,upstream.MI,Q.pin]]));
  const qiDelta=jsonDelta(before.QI,QI),QIfile=artifact(PATHS.QI,qiDelta.raw);
  allowedFields(qiDelta,["program","profile","materializer","materializer_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready","build_scope","unchanged_original_objects","files","file_count","python_count","full_file_bytes"]);
  need(equal(QI.budget,J.QI.budget)&&equal(QI.retained_files,J.QI.retained_files)&&equal(QI.limits,J.QI.limits)&&equal(QI.qualification,J.QI.qualification),"full Q budget/retained/limits/qualification unchanged");
  const scopeMutable=Object.keys(counts).concat(["runtime","original_whole_unit_objects"]);
  exactKeys(QI.build_scope,Object.keys(J.QI.build_scope),"same complete build scope fields");
  need(Object.keys(J.QI.build_scope).every(k=>scopeMutable.includes(k)||equal(QI.build_scope[k],J.QI.build_scope[k])),"all remaining scope fields unchanged");
  need(QI.build_scope.source82===82&&QI.build_scope.products_per_build===68&&QI.build_scope.tool_processes_per_build===65&&QI.build_scope.units===64
    &&QI.build_scope.merged_client14_bytes===Object.values(SI.client14).reduce((n,p)=>n+p.bytes,0),"unchanged source/client/tool population");

  const outerDoc='#!/usr/bin/env python3\n"""Fixed BN/NLL/Gather/Affine observing SOURCE and two-cold controller.\n\nThe exact final source profile and census identify the sealed new producer.\nThe historical main4396 job and physical names, complete evidence roles,\n211/249-minute budgets, stop gates and source/cold readers are unchanged.\nBinding does not claim observed runtime fit or native qualification.\n"""\n';
  const pfDoc='"""Preflight for the fixed BN/NLL/Gather/Affine SOURCE/cold component.\n\nRead every complete runtime input and compile all declared Python files\nunder the original actual context, resource limits and whole-file gates.\n"""\n';
  function outerEdits(role,doc){
    const r=before[role],ops=[{name:role+" explicit source documentation",before:OLD_DOC[role],after:doc},
      assignmentEdit(r,"PREFIX",PREFIX+"/outer-source-adapter-v1/"),assignmentEdit(r,"SOURCE_PROFILE",profile),
      assignmentEdit(r,"COLD",Q.pin),assignmentEdit(r,"COLD_INPUT",QIfile.pin)];
    ops.push(role==="Outer"?{name:"outer actual source census gate",before:'            and counts["functions"] == 4397 and counts["units"] == 64\n',after:'            and counts["functions"] == '+counts.functions+' and counts["units"] == 64\n'}:
      {name:"preflight actual source census gate",before:'         and W["build_scope"]["functions"] == 4397 and W["build_scope"]["units"] == 64\n',after:'         and W["build_scope"]["functions"] == '+counts.functions+' and W["build_scope"]["units"] == 64\n'});
    return ops;
  }
  const outerDelta=edit(before.Outer,outerEdits("Outer",outerDoc)),pfDelta=edit(before.PF,outerEdits("PF",pfDoc));
  const Outer=artifact(PATHS.Outer,outerDelta.raw),PF=artifact(PATHS.PF,pfDelta.raw),W=clone(J.W);
  W.profile=profile;W.programs.cold=Q.pin;W.programs.workflow=Outer.pin;W.programs.preflight=PF.pin;W.inputs.cold=QIfile.pin;
  W.build_scope=clone(QI.build_scope);W.source_provider=source.ready;W.source_runtime=clone(SI.source_runtime);
  const previous=[W.previous_observing_workflow,W.previous_observing_preflight,W.previous_observing_workflow_input];
  setRoster(W,union([J.OriginalW.files,QI.files,[...previous,...Object.values(W.programs),QIfile.pin]]));
  const wDelta=jsonDelta(before.W,W),Wfile=artifact(PATHS.W,wDelta.raw);
  const wAllowed=["programs","inputs","profile","build_scope","source_provider","source_runtime","files","file_count","python_count","full_file_bytes"];
  allowedFields(wDelta,wAllowed);
  need(QIfile.pin.bytes<=(4<<20)&&Wfile.pin.bytes<=(1<<20),"actual Q/preflight input caps");
  for(const k of Object.keys(J.W))if(!wAllowed.includes(k))need(equal(W[k],J.W[k]),"whole unchanged outer field "+k);
  need(Object.keys(J.W.programs).every(k=>["cold","workflow","preflight"].includes(k)||equal(W.programs[k],J.W.programs[k]))
    &&Object.keys(J.W.inputs).every(k=>k==="cold"||equal(W.inputs[k],J.W.inputs[k])),"all other outer program/input roles unchanged");
  need(equal(W.budget,QI.budget)&&equal(W.budget,J.W.budget)&&W.budget.phase_count===16
    &&W.budget.additional_final_SOURCE_batch_run_seconds===600&&W.budget.additional_final_SOURCE_batch_read_seconds===600,"whole original16-phase budget/two600 caps");
  need(W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&W.console_bytes===2097152
    &&equal(W.emission_roles,J.W.emission_roles)&&equal(W.priority_roles,J.W.priority_roles)&&equal(W.required_success_whole_roles,J.W.required_success_whole_roles),"all536/209/25 roles/2MiB exact");
  need(W.retained_files.length===68&&equal(W.retained_files,QI.retained_files)&&equal(W.retained_files,J.W.retained_files),"full retained68");
  const functions={Q:functionProof(before.Q,Q.raw,17,["final_source_authority","source_state","verify_cold"]),
    Outer:functionProof(before.Outer,Outer.raw,15,["workflow_contract"]),
    PF:functionProof(before.PF,PF.raw,8,["validate_workflow_contract"])};
  const q0=definitions(before.Q),q1=definitions(Q.raw),o0=definitions(before.Outer),o1=definitions(Outer.raw),p0=definitions(before.PF),p1=definitions(PF.raw);
  for(const n of["commands","output_tree","compare_builds","calculate","read_complete","run","main"])need(q0[n]===q1[n],"whole Q control gate unchanged "+n);
  for(const n of["setup","child_command","complete_result","run_workflow","supervise_workflow","retain_failed_tool","seal_common_report","emit_workflow","main"])need(o0[n]===o1[n],"whole outer control gate unchanged "+n);
  need(p0.read_complete===p1.read_complete&&p0.save===p1.save&&p0.main===p1.main,"complete preflight read/save/main unchanged");
  need(q1.output_tree.includes("limit=64 << 20")&&q1.output_tree.includes("total <= 1 << 30"),"whole output64MiB/1GiB unchanged");
  for(const [role,r]of[["Q",Q.raw],["Outer",Outer.raw],["PF",PF.raw]]){
    need(assignment(r,role==="Q"?"PROFILE":"SOURCE_PROFILE").value===profile,"actual final profile "+role);
    if(role!=="Q")need(equal(assignment(r,"COLD").value,Q.pin)&&equal(assignment(r,"COLD_INPUT").value,QIfile.pin),"bound new Q pair "+role);
  }

  const after={Q:Q.pin,QI:QIfile.pin,Outer:Outer.pin,PF:PF.pin,W:Wfile.pin};
  const derivation={
    schema:"heptatorch.bn-nll-gather-affine.cold-outer-binding.v1",
    status:"COMPLETE_SOURCE_ONLY_BINDING_DERIVATION",
    before:{Q:FIXED.Q,QI:FIXED.QI,Outer:FIXED.Outer,PF:FIXED.PF,W:FIXED.W},
    after,
    fixed_small_sources:FIXED,
    source_authority:sourceAuthority,
    source_profile:profile,
    materializer_profile:mprofile,
    source_census:counts,
    upstream:{...upstream,derivation_logical:carrier.logical_pin,derivation_parts:carrier.parts},
    program_derivations:{
      Q:{before:FIXED.Q,after:Q.pin,edits:qDelta.journal,whole_inverse_equal:true},
      Outer:{before:FIXED.Outer,after:Outer.pin,edits:outerDelta.journal,whole_inverse_equal:true},
      PF:{before:FIXED.PF,after:PF.pin,edits:pfDelta.journal,whole_inverse_equal:true}
    },
    input_derivations:{
      QI:{before:FIXED.QI,after:QIfile.pin,fields:qiDelta.fields,whole_inverse_equal:true},
      W:{before:FIXED.W,after:Wfile.pin,fields:wDelta.fields,whole_inverse_equal:true}
    },
    complete_function_identity: functions,
    runtime_derivations:{
      QI:{files:QI.file_count,python:QI.python_count,bytes:QI.full_file_bytes,
        union:"OriginalQI.files + actual MI.files + actual BI.files + actual SOURCE I.files + eight explicit old-observer/new-B/new-source roles + actual M/MI + new Q",
        ...runtimeDelta(J.QI.files,QI.files)},
      W:{files:W.file_count,python:W.python_count,bytes:W.full_file_bytes,
        union:"OriginalW.files + actual QI.files + three original observing outer authorities + all actual programs + actual QI",
        ...runtimeDelta(J.W.files,W.files)}
    },
    actual_descriptor_source82:source82,
    actual_observing_source82:MI.source82_after,
    actual_client14:SI.client14,
    original_object_domain_from_complete_descriptors:objectDomain,
    preserved:{
      complete_Q_budget:QI.budget,complete_W_budget:W.budget,limits:QI.limits,
      retained_files:QI.retained_files,compiler:QI.compiler,linker:QI.linker,
      phase_count:16,stage_count:9,final_stage_index:8,
      natural_source_positional_arguments:22,stage_adapter_positional_arguments:21,
      materializer_binding_slots:8,materializer_run_read_arguments:10,
      source82:82,client14:14,units:64,tool_processes_per_build:65,products_per_build:68,
      roles:536,priorities:209,required_whole:25,console_bytes:2097152,
      source_batch_run_seconds:600,source_batch_read_seconds:600,
      original_cold_seconds:330,original_tool_seconds:120,
      q_whole_file_bytes:64<<20,q_output_tree_bytes:1<<30,
      original_retained_shared_UA_parent_materialized_and_read:true,
      readonly_final_read_and_history_tree_coverage:true,
      original_parse_reuse_policy_and_program_identity_preserved:true,
      original_program_body_preservation:functions
    },
    inventory_path_correction:{
      inventory:"continuation/main64_bn_nll_gather_affine_source_v1/execution-binding-preparation-v1/current-chain-contract.json",
      affected_role:"old W only",
      incorrect_locator_path:"continuation/main64_shared_ua_source_cold_v1/observing-source-v1/outer-source-adapter-v1/workflow-input.json",
      exact_existing_path:FIXED.W.path,
      unchanged_whole_identity:id3(FIXED.W),
      basis:"Complete actual old workflow/PF PREFIX and published W locator. No old body or identity changed."
    },
    complete_small_read_roster:reads,
    static_check_count:checks.length,
    qualification_transferred:false,
    construction_or_source_reader_called:false,
    physical_original_object_admission_executed:false,
    python_or_native_execution:false,
    actual_runtime_fit_measured:false,
    physical_stack_frame_or_native_size_inferred:false,
    actions_or_refs_touched:false,
    pending:["original actual SOURCE run and independent read","fresh observing physical materialization and complete admission","two actual cold builds and full independent read","actual600-second batch fit and heap use","all original native/stack/image limits"]
  };
  const D=artifact(PATHS.derivation,encode(derivation));
  return {status:"DERIVED_UNPUBLISHED_COLD_OUTER_SOURCE_BINDING",
    artifacts:[Q,QIfile,Outer,PF,Wfile,D],pins:{...after,derivation:D.pin},derivation};
})
