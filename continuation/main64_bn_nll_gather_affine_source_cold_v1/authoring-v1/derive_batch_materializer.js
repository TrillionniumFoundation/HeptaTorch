(async function deriveBatchAndMaterializer(IO,H,authority){
  const FIXED = {
  "Batch": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/batch_source.py",
    "blob_sha": "2d7b9881586897a0f231ad757ca77d2bcb5c5522",
    "bytes": 30032,
    "sha256": "968e528c3aefe38be452bfa43caf55d615acb545218959b95090e8573ed86ca9"
  },
  "BI": {
    "path": "continuation/main64_source_batch_aggregate_parse_reuse_v1/input.json",
    "blob_sha": "8610dd32837f59db43c0138b90f0cc86ef85d89e",
    "bytes": 258664,
    "sha256": "5a5827310691b08909a0140c2930cea9ab45bea297f61255e69a782d80d07b91"
  },
  "M": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "d03b6df6cba613fbdbcfc066a62da3102fd888d5",
    "bytes": 37221,
    "sha256": "b6e666bfe1b445b0fb3c1fdeaf4ad589c4a279514369ee071b50cd74dea8b839"
  },
  "MI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "bfb6680fb7a25d280c6199e5bc20911f5314ead4",
    "bytes": 320376,
    "sha256": "d4b752358a1c6c95988d91b918d1d8f2c00c4d01277c16dd2cce6d79f53d8766"
  },
  "OI": {
    "path": "continuation/main64_shared_ua_source_cold_v1/original-object-domain-v1/input-shared-ua-source82.json",
    "blob_sha": "1da7ac209732c3d77199d0dbe73ee6ce9354fa17",
    "bytes": 21796,
    "sha256": "2e94816743b5d91302e21ac916ec41d3881a79ca7af7d69444ad758a7a70921a"
  },
  "O": {
    "path": "continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py",
    "blob_sha": "c2b739923def92411b07c0c3d008218b975405e5",
    "bytes": 17652,
    "sha256": "99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"
  },
  "Source": {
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
  "sourceInterface": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/interface-plan.json",
    "blob_sha": "7b778ee77257d480aae16f58511f32a941e8a80a",
    "bytes": 5989,
    "sha256": "ebda0275d579fbc0640c32388236f6f3828f24efd556138f0521148e18ddfddb"
  }
};
  const PATCHES = {
  "batch_doc": {
    "before": "#!/usr/bin/env python3\n\"\"\"Run the same nine SOURCE stages with exact unit and aggregate parse reuse.\n\nAll original physical reads, stage run/read calls and complete check_sources\ngates remain. Only successful parses of identical complete bytes and bool mode\nmay be reused within one batch run or read, in separate bounded raw-key pools.\nEvery return has independent mutable containers. Original stage reports,\nsource outputs, the 600s cap and all toolchain limits stay unchanged.\nActual performance, total Python memory and native qualification are unmeasured.\n\"\"\"\n",
    "after": "#!/usr/bin/env python3\n\"\"\"Run nine SOURCE stages with the explicit four-component final successor.\n\nThe first eight stages are unchanged. The final selected stage retains the\noriginal shared-UA producer, its independent complete read and separate\nhistory root, then derives the new complete source. Both real parent edges\nare verified. All original physical reads, bounded exact-parser reuse,\ncomplete reports and the 600-second batch deadline remain mandatory.\nNo actual performance, cold-build or numerical qualification is implied.\n\"\"\"\n"
  },
  "materializer_doc": {
    "before": "#!/usr/bin/env python3\n\"\"\"Materialize the fixed final shared-UA observing SOURCE only.\n\nBATCH, FINAL_SOURCE and ORIGINAL_OBJECT_INPUT below name complete sealed\nprograms and inputs. Binding is source work; no actual Python materialization,\ncold build, native image or numerical qualification is claimed here.\n\nThe object helper admits the actual shared-ua-entry/source82 authority. The\nobserving copy is independently read and checked; only the complete builder\nchanges. Equal unit/manifest bytes and complete domain recomputation justify\nusing the same original-object expectations at the second physical root.\n\"\"\"\n",
    "after": "#!/usr/bin/env python3\n\"\"\"Materialize the fixed four-component observing SOURCE only.\n\nThe final authority is the explicit BN/NLL/Gather/Affine producer. The\nhistorical shared-ua-entry directory names its selected final output; its\nretained original 5012 parent has a separate complete history sibling.\nThe original object helper admits the actual final source82 authority.\nOnly the complete original 75f builder is replaced with observing 05c.\nBoth physical source gates, all 81 other files, all 64 units, the whole\nmanifest, original 14 limits and complete domain transfer remain unchanged.\nNo actual SOURCE runtime, cold-build or numerical qualification is claimed.\n\"\"\"\n"
  },
  "hop": {
    "before": "        parent = BASE_CONV if index == 0 else STAGE_ROWS[index - 1]\n        require(R.same(S.PARENT, parent[\"program\"])\n                and R.same(S.PARENT_INPUT, parent[\"input\"])\n                and S.PROFILE == row[\"profile\"],\n                \"exact original adjacent SOURCE stage\")\n        stages.append((row, S, current_binding))\n        S, current_binding = current_binding[1], current_binding[3]\n",
    "after": "        parent = BASE_CONV if index == 0 else STAGE_ROWS[index - 1]\n        if index == 8:\n            require(R.same(S.PARENT, RETAINED_SHARED_UA[\"program\"])\n                    and R.same(S.PARENT_INPUT, RETAINED_SHARED_UA[\"input\"])\n                    and R.same(S.PARENT_READY, RETAINED_SHARED_UA[\"ready\"])\n                    and S.PROFILE == row[\"profile\"]\n                    and callable(S.run_stage) and callable(S.read_stage),\n                    \"actual final successor and complete retained shared-UA parent\")\n            retained_S, retained_binding = current_binding[1], current_binding[3]\n            require(len(retained_binding) == 6 and retained_binding[0] == root\n                    and retained_binding[2] is R\n                    and R.same(retained_binding[4][\"program\"], RETAINED_SHARED_UA[\"program\"])\n                    and Path(retained_S.__file__).resolve(strict=True)\n                        == root / RETAINED_SHARED_UA[\"program\"][\"path\"],\n                    \"real six-slot retained5012 module and original utility\")\n            R.complete(root / RETAINED_SHARED_UA[\"program\"][\"path\"],\n                       RETAINED_SHARED_UA[\"program\"])\n            _, retained_fact = R.complete(root / RETAINED_SHARED_UA[\"input\"][\"path\"],\n                                          RETAINED_SHARED_UA[\"input\"])\n            require(R.same(retained_fact, retained_binding[5]),\n                    \"whole retained shared-UA input custody\")\n            R.complete(root / RETAINED_SHARED_UA[\"ready\"][\"path\"],\n                       RETAINED_SHARED_UA[\"ready\"])\n            require(R.same(retained_S.PARENT, parent[\"program\"])\n                    and R.same(retained_S.PARENT_INPUT, parent[\"input\"])\n                    and retained_S.PROFILE == RETAINED_SHARED_UA[\"profile\"],\n                    \"unchanged original shared-UA to closed-round parent edge\")\n            next_module, next_binding = retained_binding[1], retained_binding[3]\n        else:\n            require(R.same(S.PARENT, parent[\"program\"])\n                    and R.same(S.PARENT_INPUT, parent[\"input\"])\n                    and S.PROFILE == row[\"profile\"],\n                    \"exact original adjacent SOURCE stage\")\n            next_module, next_binding = current_binding[1], current_binding[3]\n        stages.append((row, S, current_binding))\n        S, current_binding = next_module, next_binding\n"
  },
  "read_dispatch": {
    "before": "    result = S.read_source(*stage_arguments(bound, scope, output, index))\n",
    "after": "    reader = S.read_stage if index == 8 else S.read_source\n    result = reader(*stage_arguments(bound, scope, output, index))\n"
  },
  "run_dispatch": {
    "before": "            produced = S.run_source(*stage_arguments(bound, scope, output, index))\n",
    "after": "            runner = S.run_stage if index == 8 else S.run_source\n            produced = runner(*stage_arguments(bound, scope, output, index))\n"
  },
  "retained_union": {
    "before": "    for row in (*STAGE_ROWS, BASE_CONV):\n        for name in (\"program\", \"input\", \"ready\"):\n            add(row[name])\n",
    "after": "    for row in (*STAGE_ROWS, RETAINED_SHARED_UA, BASE_CONV):\n        for name in (\"program\", \"input\", \"ready\"):\n            add(row[name])\n"
  },
  "history_report": {
    "before": "    require(report[\"value\"][\"cold_build_executed\"] is False\n            and report[\"value\"][\"source82_count\"] == 82\n            and report[\"value\"][\"client14_count\"] == 14,\n            \"all original physical 82-source and 14-client domains\")\n    return result\n",
    "after": "    require(report[\"value\"][\"cold_build_executed\"] is False\n            and report[\"value\"][\"source82_count\"] == 82\n            and report[\"value\"][\"client14_count\"] == 14,\n            \"all original physical 82-source and 14-client domains\")\n    if index == 8:\n        history = scope / HISTORY_BASENAME\n        parent = report[\"value\"][\"parent_complete_shared_UA_source_readback\"]\n        parent_input = stage_binding[3][4]\n        require(history.is_dir() and not history.is_symlink()\n                and history == history.resolve(strict=True)\n                and report[\"value\"][\"parent_shared_UA_output\"] == str(history)\n                and parent[\"status\"] == RETAINED_SHARED_UA[\"read_status\"]\n                and parent[\"profile\"] == RETAINED_SHARED_UA[\"profile\"]\n                and parent[\"public_source_merge_complete\"] is True\n                and all(parent[key] is False for key in (\n                    \"native_executed\", \"Torch_executed\", \"numerical_qualification\",\n                    \"compatibility_qualification\", \"qualification_transferred\")),\n                \"complete retained original shared-UA readback and physical history root\")\n        require(set(parent[\"report\"]) == {\"fact\", \"value\"}\n                and parent[\"report\"][\"fact\"][\"path\"] == str(history / \"REPORT.json\")\n                and R.same(parent[\"report\"][\"value\"][\"source_runtime\"],\n                           parent_input[\"source_runtime\"])\n                and R.same(parent[\"report\"][\"value\"][\"whole_client14\"],\n                           parent_input[\"client14\"])\n                and parent[\"report\"][\"value\"][\"source82_count\"] == 82\n                and parent[\"report\"][\"value\"][\"client14_count\"] == 14\n                and parent[\"report\"][\"value\"][\"cold_build_executed\"] is False,\n                \"whole original parent report remains embedded with exact authority\")\n    return result\n"
  }
};
  const PREFIX="continuation/main64_bn_nll_gather_affine_source_cold_v1";
  const TARGET={source_profile:"main64-bn-nll-gather-affine-source-v1",read_status:"PASS_COMPLETE_STOPPED_BN_NLL_GATHER_AFFINE_PUBLIC_SOURCE_READBACK",history:"shared-ua-entry-4397-history",batch_profile:"main64-bn-nll-gather-affine-nine-source-stages-v1",materializer_profile:"main64-bn-nll-gather-affine-observing-source-v1"};
  const PATHS={Batch:PREFIX+"/source-cascade-v1/batch_source.py",BI:PREFIX+"/source-cascade-v1/input.json",OI:PREFIX+"/original-object-domain-v1/input-four-component-source82.json",M:PREFIX+"/observing-source-v1/materialize_source.py",MI:PREFIX+"/observing-source-v1/input.json",derivation:PREFIX+"/binding-v1/complete-binding-derivation.json"};
  const checks=[];const reads=[];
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

  // Fail before reading or deriving anything unless every new immutable role exists.
  exactKeys(authority,["program","input","derivation","ready","manifest"],"five real sealed final SOURCE roles required");
  for(const p of Object.values(authority)){pin(p);need(p.bytes>0&&p.bytes<=(4<<20),"actual nonempty bounded SOURCE authority");}
  need(new Set(Object.values(authority).map(p=>p.path)).size===5,"five distinct physical SOURCE authority files");
  const before={};for(const[k,p]of Object.entries(FIXED))before[k]=await read("before."+k,p);
  const J={};for(const k of["BI","MI","OI","SI","OriginalMI","Contract","sourceInterface"])J[k]=JSON.parse(before[k]);
  const sp=await read("final.program",authority.program),siRaw=await read("final.input",authority.input),fdRaw=await read("final.derivation",authority.derivation),frRaw=await read("final.ready",authority.ready),mfRaw=await read("final.manifest",authority.manifest,1<<20);
  const SI=JSON.parse(siRaw),D=JSON.parse(fdRaw),READY=JSON.parse(frRaw),manifest=JSON.parse(mfRaw);
  const final={program:authority.program,input:authority.input,derivation:authority.derivation,ready:authority.ready};
  const plan=J.sourceInterface,retained=J.BI.stage_rows[8],limits=J.MI.original14_limits;
  need(plan.profile===TARGET.source_profile&&plan.stage_adapter.parent_history_basename===TARGET.history&&plan.stage_adapter.output_basename==="shared-ua-entry"&&plan.run_read.count===22&&plan.stage_adapter.count===21,"fixed source author interface plan");
  need(Object.values(final).every(p=>p.path.startsWith(plan.namespace)),"actual production authority namespace, not artifact-only READY");
  samePin(SI.program,final.program,"I actual program");samePin(D.program,final.program,"D actual program");samePin(READY.program,final.program,"READY actual program");samePin(SI.derivation,final.derivation,"I actual D");samePin(READY.input,final.input,"READY actual I");samePin(READY.derivation,final.derivation,"READY actual D");
  need(SI.profile===D.profile&&D.profile===READY.profile&&SI.profile===TARGET.source_profile&&SI.execution_ready===true&&SI.qualification_transferred===false,"one explicit new SOURCE profile and source-only gate");
  need(equal(SI.original14_limits,limits)&&equal(D.original14_limits,limits)&&equal(READY.original14_limits,limits),"all14 limits across complete new authorities");
  samePin(assignment(sp,"PARENT").value,retained.program,"real new ->5012 program");samePin(assignment(sp,"PARENT_INPUT").value,retained.input,"real new ->47bbc input");samePin(assignment(sp,"PARENT_READY").value,retained.ready,"real new ->e396 READY");need(assignment(sp,"PROFILE").value===TARGET.source_profile,"actual new producer profile");
  samePin(assignment(before.Source,"PARENT").value,J.BI.stage_rows[7].program,"unchanged5012 ->2025");samePin(assignment(before.Source,"PARENT_INPUT").value,J.BI.stage_rows[7].input,"unchanged5012 ->9c4b input");
  const signatures={};for(const[n,count]of Object.entries({bind:3,services:2,run_source:22,read_source:22,run_stage:21,read_stage:21}))signatures[n]=signature(sp,n,count);
  need(sp.includes(TARGET.read_status)&&sp.includes(TARGET.history)&&sp.includes("parent_complete_shared_UA_source_readback")&&sp.includes("parent_shared_UA_output"),"actual producer exposes fixed stage/result/history names; full semantics require peer");
  need(SI.read_status===TARGET.read_status&&SI.report_status==="PASS_COMPLETE_BN_NLL_GATHER_AFFINE_PUBLIC_SOURCE_ONLY"&&equal(SI.stage_contract,{ordinary_run_read_arguments:22,adapter_arguments:21,run_adapter:"run_stage",read_adapter:"read_stage",unchanged_output_basename:"shared-ua-entry",parent_history_basename:TARGET.history,parent_stage_run_and_independent_read_required:true,read_stage_must_not_run_or_repair:true,explicit_batch_two_hop_binding_required:true,existing9_stage_and600_second_boundary_unchanged:true,actual_deadline_fit_pending:true}),"sealed source input explicit natural/stage/history contract");
  const source82=sourceMap(SI.source82),runtimePath="tools/current_runtime/source/runtime.hepta",manifestPath="tools/current_runtime/source/manifest.json",builderPath="tools/current_runtime/build.py";
  need(equal(Object.keys(source82).sort(),Object.keys(J.SI.source82).sort())&&equal(source82,D.source82_after),"full82 paths and D map");
  need(equal(SI.client14,J.SI.client14)&&equal(SI.client14,J.MI.client14)&&Object.keys(SI.client14).length===14,"all original14 client descriptors unchanged");
  need(equal(SI.source_runtime,source82[runtimePath])&&equal(SI.source_runtime,D.after_runtime)&&equal(SI.source_runtime,READY.after_runtime),"whole final aggregate identity");
  samePin(id3(authority.manifest),source82[manifestPath],"whole declared final manifest");
  need(Array.isArray(SI.files)&&SI.files.some(p=>equal(p,authority.manifest)),"real complete manifest carrier belongs to final files");
  const census={};for(const k of["functions","blocks","instructions","units","external_calls"]){need(obj(D.after_counts)&&Number.isSafeInteger(D.after_counts[k])&&D.after_counts[k]>0,"sealed actual census "+k);census[k]=D.after_counts[k];}
  need(census.functions===4400&&census.units===64&&census.external_calls<32768&&equal(census,SI.source_counts),"actual4400/64 census and source input");
  need(manifest.runtime.functions===census.functions&&manifest.runtime.blocks===census.blocks&&manifest.runtime.instructions===census.instructions,"whole manifest actual census");
  const objectDomain=domain(J.Contract,source82,manifest);
  need(equal(J.OI.program,FIXED.O)&&equal(J.OI.original14_limits,limits)&&equal(J.Contract.limits,limits),"unchanged original object helper and original limits");
  need(equal(id3(FIXED.Contract),id3(J.OI.original_contract)),"whole original object contract body");
  need(equal(J.MI.compiler,J.Contract.compiler)&&equal(J.MI.linker,J.Contract.linker),"original compiler/linker exact");
  const finalFiles=union([SI.files]);need(finalFiles.length===SI.file_count&&finalFiles.reduce((n,p)=>n+p.bytes,0)===SI.full_file_bytes&&finalFiles.filter(p=>p.path.endsWith(".py")).length===SI.python_files,"complete final descriptor roster arithmetic");
  const ff=new Map(finalFiles.map(p=>[p.path,p]));for(const p of J.SI.files)need(equal(ff.get(p.path),p),"all prior shared-UA runtime descriptors preserved");
  const last={...clone(retained),program:final.program,input:final.input,ready:final.ready,profile:TARGET.source_profile,read_status:TARGET.read_status};
  const newRows=J.BI.stage_rows.map((r,i)=>i===8?last:clone(r));
  const bOps=[
    {name:"explicit final successor documentation",...PATCHES.batch_doc},
    {name:"new Batch namespace",before:assignment(before.Batch,"PREFIX").text,after:"PREFIX = "+JSON.stringify(PREFIX+"/source-cascade-v1")},
    {name:"explicit selected nine-stage profile",before:assignment(before.Batch,"PROFILE").text,after:"PROFILE = "+JSON.stringify(TARGET.batch_profile)},
    {name:"only final selected stage authority",before:JSON.stringify(retained),after:JSON.stringify(last)},
    {name:"explicit frozen parent and history root",before:"BASE_CONV = ",after:"RETAINED_SHARED_UA = "+JSON.stringify(retained)+"\nHISTORY_BASENAME = "+JSON.stringify(TARGET.history)+"\nBASE_CONV = "},
    {name:"two true immutable parent edges",...PATCHES.hop},
    {name:"complete retained source roles in runtime union",...PATCHES.retained_union},
    {name:"only index8 read-stage adapter",...PATCHES.read_dispatch},
    {name:"only index8 run-stage adapter",...PATCHES.run_dispatch},
    {name:"complete original parent report remains explicit",...PATCHES.history_report}
  ];
  const Bdelta=edit(before.Batch,bOps),B=artifact(PATHS.Batch,Bdelta.raw),baseConv=J.BI.base_conv,parsePin=assignment(before.Batch,"PARSE_REUSE").value;
  const BI=clone(J.BI);BI.profile=TARGET.batch_profile;BI.program=B.pin;BI.stage_rows=newRows;
  setRoster(BI,union([SI.files,newRows.flatMap(r=>[r.program,r.input,r.ready]),[retained.program,retained.input,retained.ready,baseConv.program,baseConv.input,baseConv.ready,B.pin,parsePin]]));
  need(BI.stage_rows.length===9&&BI.process_seconds===600&&equal(BI.stage_rows.slice(0,8),J.BI.stage_rows.slice(0,8))&&equal(BI.original14_limits,J.BI.original14_limits)&&equal(BI.qualification,J.BI.qualification),"exact first8/9stages/600/original limits and qualification");
  const BIdelta=jsonDelta(before.BI,BI),BIfile=artifact(PATHS.BI,BIdelta.raw);
  const OI=clone(J.OI);OI.source_input=final.input;OI.source_derivation=final.derivation;OI.source_ready=final.ready;OI.source82=source82;OI.manifest_runtime=manifest.runtime;
  const OIdelta=jsonDelta(before.OI,OI),OIfile=artifact(PATHS.OI,OIdelta.raw);
  const batch={program:B.pin,input:BIfile.pin};
  const mOps=[{name:"explicit final observing documentation",...PATCHES.materializer_doc},
    {name:"new M namespace",before:assignment(before.M,"PREFIX").text,after:"PREFIX = "+JSON.stringify(PREFIX+"/observing-source-v1")},
    {name:"explicit final observing profile",before:assignment(before.M,"PROFILE").text,after:"PROFILE = "+JSON.stringify(TARGET.materializer_profile)},
    {name:"actual new Batch pair",before:assignment(before.M,"BATCH").text,after:"BATCH = "+JSON.stringify(batch,null,4)},
    {name:"actual new final SOURCE four authorities",before:assignment(before.M,"FINAL_SOURCE").text,after:"FINAL_SOURCE = "+JSON.stringify(final,null,4)},
    {name:"actual final-source object input",before:assignment(before.M,"ORIGINAL_OBJECT_INPUT").text,after:"ORIGINAL_OBJECT_INPUT = "+JSON.stringify(OIfile.pin,null,4)}];
  const Mdelta=edit(before.M,mOps),M=artifact(PATHS.M,Mdelta.raw);
  const MI=clone(J.MI);MI.profile=TARGET.materializer_profile;MI.source_profile=TARGET.source_profile;MI.program=M.pin;MI.batch=batch;MI.final_source=final;MI.original_object_input=OIfile.pin;MI.source82_before=clone(source82);MI.source82_after=clone(source82);
  samePin(source82[builderPath],J.MI.source82_before[builderPath],"frozen75f original builder in new SOURCE");MI.source82_after[builderPath]=clone(J.MI.source82_after[builderPath]);
  MI.client14=clone(SI.client14);MI.source_runtime=clone(SI.source_runtime);MI.manifest_runtime=clone(manifest.runtime);MI.final_census=census;
  MI.final_census_paths=Object.fromEntries(Object.keys(census).map(k=>[k,["after_counts",k]]));
  setRoster(MI,union([J.OriginalMI.files,BI.files,Object.values(MI.fixed),Object.values(batch),Object.values(final),[OIfile.pin,M.pin]]));
  need(equal(MI.original14_limits,J.MI.original14_limits)&&equal(MI.compiler,J.MI.compiler)&&equal(MI.linker,J.MI.linker)&&equal(MI.retained_files,J.MI.retained_files)&&MI.retained_files.length===68&&equal(MI.qualification,J.MI.qualification),"all original M limits/tools/retained68/qualification");
  need(equal(Object.keys(MI.source82_before).filter(p=>!equal(MI.source82_before[p],MI.source82_after[p])),[builderPath]),"only original75f-to-observing05c whole builder changes");
  const MIdelta=jsonDelta(before.MI,MI),MIfile=artifact(PATHS.MI,MIdelta.raw);
  const b0=definitions(before.Batch),b1=definitions(B.raw),m0=definitions(before.M),m1=definitions(M.raw);
  need(equal(Object.keys(b0),Object.keys(b1))&&Object.keys(b0).length===20,"all20 original Batch definitions retained");
  const changed=Object.keys(b0).filter(n=>b0[n]!==b1[n]);need(equal(changed.sort(),["_run_source","bind","checked_read"].sort()),"only Batch bind/last dispatch/history report definitions changed");
  need(equal(Object.keys(m0),Object.keys(m1))&&Object.keys(m0).length===13&&Object.keys(m0).every(n=>m0[n]===m1[n]),"all13 complete M definitions byte-identical");
  need(equal(assignment(B.raw,"PARSE_REUSE").value,parsePin)&&b0.parse_reuse_policy===b1.parse_reuse_policy&&b0.parser_scope===b1.parser_scope&&b0.deadline===b1.deadline,"original complete parser reuse and600 deadline code identical");
  need(equal(assignment(M.raw,"KNOWN").value,J.MI.fixed)&&equal(MI.fixed,J.MI.fixed),"unchanged original M/O helpers and fixed roles");
  const products=[B,BIfile,OIfile,M,MIfile],afterPins=Object.fromEntries(["Batch","BI","OI","M","MI"].map((r,i)=>[r,products[i].pin]));
  const derivation={schema:"heptatorch.main64-four-component.batch-materializer-binding-derivation.v1",status:"COMPLETE_UNPUBLISHED_SOURCE_BINDING_ONLY",
    source_authority:authority,source_interface_plan:FIXED.sourceInterface,before:FIXED,after:afterPins,
    program_derivations:{Batch:{before:FIXED.Batch,after:B.pin,edits:Bdelta.journal,whole_inverse_equal:true,changed_definitions:changed,unchanged_definitions:Object.keys(b0).filter(n=>b0[n]===b1[n])},M:{before:FIXED.M,after:M.pin,edits:Mdelta.journal,whole_inverse_equal:true,all13_definitions_byte_identical:true}},
    input_derivations:{BI:{before:FIXED.BI,after:BIfile.pin,fields:BIdelta.fields,whole_inverse_equal:true},OI:{before:FIXED.OI,after:OIfile.pin,fields:OIdelta.fields,whole_inverse_equal:true},MI:{before:FIXED.MI,after:MIfile.pin,fields:MIdelta.fields,whole_inverse_equal:true}},
    actual_source_signatures:signatures,source_census:census,original_object_domain_from_complete_descriptors:objectDomain,
    physical_original_object_admission_executed:false,
    preserved:{stages:9,phases:16,batch_seconds:600,roles:536,priorities:209,required_whole:25,console_bytes:2097152,original14_limits:limits,retained68:MI.retained_files,parse_reuse:parsePin,cache_implementation_modified:false,compiler:MI.compiler,linker:MI.linker},
    downstream:{materializer_bind_slots:8,materializer_run_read_arity:10,batch_bind_slots:5,batch_stage_count:9,final_stage_index:8,final_output_basename:"shared-ua-entry",history_basename:TARGET.history,source_profile:TARGET.source_profile,materializer_profile:TARGET.materializer_profile,source_census_paths:MI.final_census_paths,original_object_names:objectDomain.original_object_names,unchanged_original_objects:objectDomain.unchanged_original_objects},
    metadata_reads:reads,checks:checks.length,
    boundary:{actual_source_execution:false,Python_or_parser_execution:false,full_runtime_bodies_read:false,actual_cold_or_native_execution:false,new_workflow:false,refs_written:false,qualification_transferred:false,actual_600_fit_demonstrated:false}};
  const Dfile=artifact(PATHS.derivation,encode(derivation));
  return{status:"DERIVED_UNPUBLISHED_BINDING_REQUIRING_INDEPENDENT_REVIEW",artifacts:[...products,Dfile],pins:{...afterPins,derivation:Dfile.pin},derivation};
})
