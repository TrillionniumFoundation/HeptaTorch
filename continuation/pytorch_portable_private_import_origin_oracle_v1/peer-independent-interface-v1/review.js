const CONFIG = {
  "namespace": "continuation/pytorch_portable_private_import_origin_oracle_v1/peer-independent-interface-v1/",
  "derivation": {
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/complete-authority-derivation.json",
    "blob_sha": "13accf558808a14d019810d09f58572fba12a7b1",
    "bytes": 129717,
    "sha256": "af67431a196bf3cf41108d8cbce889c1c8590fd83ab5e2ef35efa09e6fccd849"
  },
  "foundation": {
    "path": "continuation/main_f32_current86_pool_rank4_v1/review_source.js",
    "blob_sha": "89b4c0281376a77a4e8b98659b19db34934304fe",
    "bytes": 34127,
    "sha256": "4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"
  },
  "producer": {
    "program": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/build_oracle.py",
      "blob_sha": "d649840933d8334e7faee9e35b6328d4d2ea5978",
      "bytes": 72722,
      "sha256": "d578511f95d93903218a09298bc5d1b76b6658446a64666657658d107a29d24c"
    },
    "input": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/input.json",
      "blob_sha": "411ce82094d1bba20a6b6cadcca00aa598fc5cc4",
      "bytes": 27713,
      "sha256": "541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a"
    },
    "workflow": {
      "path": ".github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml",
      "blob_sha": "3426c2e1e24481145d4a9393c987373620e2c9d1",
      "bytes": 10700,
      "sha256": "aa80d6e21ed392354c1bfe9e58fd173b4169fe96b373450ac8f7c67b6543453d"
    },
    "probe": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/probe_oracle.py",
      "blob_sha": "ba97397e078780006005dcb1ecfd90f7d44bac8d",
      "bytes": 12002,
      "sha256": "4134cc1c5595fbad6fdd393d6f00199587cc7cdd44c63f392da591b132917c28"
    },
    "ready": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/READY.json",
      "blob_sha": "e395c7fde9ae5df22f95da77783639e1d99e5116",
      "bytes": 27618,
      "sha256": "f8f165c06903a3322a645523165a63135caabe6481342d48fcf889477b3316ee"
    }
  },
  "predecessor": {
    "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/READY.json",
    "blob_sha": "c3e6a14bbc453f88ad1231462b34009adbf0945f",
    "bytes": 39925,
    "sha256": "80b87c1e29c462944ca72e4aab0e7d080f18c1c3776a190304cc606dca9fb270"
  },
  "program_routes": [
    {
      "role": "common",
      "before": {
        "blob_sha": "61f15f1e7451ff46d0d61e0c701ab6b5a40f3071",
        "bytes": 16402,
        "path": "continuation/pytorch_portable_source_oracle_v1/common.py",
        "sha256": "487d207513ee5a58f000b898c15a2c09ff8835f0ccb08e3cfd95bf1c57506e2b"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/common.py",
        "blob_sha": "25b4e00a48eea22b06d83030c3d609793e1d5f9a",
        "bytes": 16402,
        "sha256": "6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"
      }
    },
    {
      "role": "sourceContent",
      "before": {
        "blob_sha": "fd83f206ef2f328dadfc61c40de14aa194b4b3f0",
        "bytes": 30364,
        "path": "continuation/pytorch_portable_source_oracle_v1/source_content.py",
        "sha256": "e520b800e30f6021add2c541071a2b430dd579d58a3873119d88e4c307ba2901"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/source_content.py",
        "blob_sha": "f8f9ecd939f7bdd91052e1122e605af48bafee97",
        "bytes": 34391,
        "sha256": "3af743646376c7299c51135c985b6cf9894084d2288bbc4b79cae6bfd06224b7"
      }
    },
    {
      "role": "admission",
      "before": {
        "blob_sha": "2194570912d0dcbeaf7193fd08f38870c70ba53c",
        "bytes": 34563,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/admission.py",
        "sha256": "2fef527cc787e5cff235feca2052a2c9040f27976b8d187d6e4bc8fbeccebaed"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/admission.py",
        "blob_sha": "a57ae1e8aebbbb2527b4aef92ad9f805fe3fc4c5",
        "bytes": 34568,
        "sha256": "5b78fe0ac759b675b49917f9421a059a8e0f6b3ea22da7139a782523792f6e16"
      }
    },
    {
      "role": "consumer",
      "before": {
        "blob_sha": "9b42bd25fcc8abe2531d15af534f15e9fa3424b2",
        "bytes": 40866,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/consume_oracle.py",
        "sha256": "b81cffbd287e8948c3cc66f5ce08531f717ccdc9d361f9da249134b77e485275"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/consume_oracle.py",
        "blob_sha": "8e2f00a3b96960d4c5bd74cbebd21f9613371277",
        "bytes": 41088,
        "sha256": "1703b4eeae1452ec9ffbebdae4b951fee16c7aba7128ebe0a195702de26ff00f"
      }
    },
    {
      "role": "preflight",
      "before": {
        "blob_sha": "493736a45025cfcb240e9cba74542b29011ee6b0",
        "bytes": 5105,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/preflight.py",
        "sha256": "9d10d085e4630a4c0c5a346bf7946b65afa51bead03dc223a0c9de69adc48223"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/preflight.py",
        "blob_sha": "6947ec7c322b17da30c32fe5df626bfbe1b5e50f",
        "bytes": 5127,
        "sha256": "a86d1e179199100e23110bec485edb331831265a5fcbe1940188c3be69eac7b7"
      }
    },
    {
      "role": "support",
      "before": {
        "blob_sha": "696c33db7cb0a0228b69ab1d3b77edd5b911708e",
        "bytes": 28045,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1/support.py",
        "sha256": "6d06bf5547cc8c4224b6a79362551e367d89d16b900b876a05592ecfd38949e2"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py",
        "blob_sha": "0e5f964a3a935ea19208a85c2ca2565df7a9950b",
        "bytes": 28089,
        "sha256": "837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"
      }
    },
    {
      "role": "acquire",
      "before": {
        "blob_sha": "4c941627b0845f7a28d395ea89880e4ed7e7b5df",
        "bytes": 24469,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1/acquire_artifact.py",
        "sha256": "12fdc263c3bae675692377a24505a06b8e9022f382d676761d2cffbd3d49c023"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/acquire_artifact.py",
        "blob_sha": "23007bbddf6f9f324a0317550024c13c0d14eeb0",
        "bytes": 24476,
        "sha256": "f150bd6fab0800bf359d92b6ce518950d974b582b2100d7d602745744af10b4c"
      }
    },
    {
      "role": "checkout",
      "before": {
        "blob_sha": "8ce2bb4949eb39440d5445a2d3df3b63741f2597",
        "bytes": 18932,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1/checkout_producer.py",
        "sha256": "81b1e42e3b63216cff521406ded45f42a45753a885e4cff69330533a858954ef"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/checkout_producer.py",
        "blob_sha": "ed62d1a272e52f948b6f4a63a781e262977dc5ae",
        "bytes": 18939,
        "sha256": "f16aba142058b509603bb5b857b2441685d943c029c79fa976de5eb93ccc2a79"
      }
    },
    {
      "role": "acqPreflight",
      "before": {
        "blob_sha": "6e049d8fe33dc0fed1ad7489c7688b5d1fd668d9",
        "bytes": 3446,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1/preflight.py",
        "sha256": "063f76404b1c5bdbc224af11ae3f01907471cd843f79704bc0d9a8f10534f893"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/preflight.py",
        "blob_sha": "835096fa3cbff945e0c6b4e5a8ebe085ce086daa",
        "bytes": 3453,
        "sha256": "467fe89eed4a5b24649dc324ba92c216ccde735dc6c67c0363ba15823370805b"
      }
    }
  ],
  "json_routes": [
    {
      "role": "consumerInput",
      "before": {
        "blob_sha": "b9441cb0580a5f9f2abbd1f8a0ddcd1334469a1f",
        "bytes": 12101,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/input.json",
        "sha256": "9bf56a3efd2a8430d0c41399655ad6e63d47b9911428003c91a853abb9828463"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/input.json",
        "blob_sha": "dd2faa43470f90edf634f1100146e6b63f27bf53",
        "bytes": 13035,
        "sha256": "e5ec9a002c4bcf4e8a1515b03052963e1d233ebd393bbcccf49c4f6923aaf61f"
      }
    },
    {
      "role": "acqInput",
      "before": {
        "blob_sha": "3b43432c3f4d020279adde045b52f99d75c4f1ed",
        "bytes": 14042,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/acquisition-v1/input.json",
        "sha256": "d64a0ac407debeb37c97f8ea8e67f60c29bbd0f316ac00ed71b62a823559a46a"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/input.json",
        "blob_sha": "61c5590198b542b6988e669bf218c2ff1d4cacbe",
        "bytes": 15158,
        "sha256": "90319520d378a88c48669786c318e33577c756f65aaf29a68902319e10a4756b"
      }
    },
    {
      "role": "contract",
      "before": {
        "blob_sha": "d983fb9c21064ace8b6a213b03a844b1d0a58abb",
        "bytes": 5425,
        "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/artifact-acquisition-contract.json",
        "sha256": "e498f84ac41c35728625fae12bea4436910bc4104e68b5db5ec1c577e06dd12b"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/artifact-acquisition-contract.json",
        "blob_sha": "fbe2354ba5bb76c5ae138454aa5c9aa633a5071c",
        "bytes": 5615,
        "sha256": "637b97c3b06b3b5eeb3a83c05b84a5a759860fec6f798f9208a6e5e8c6354f06"
      }
    },
    {
      "role": "requestSchema",
      "before": {
        "blob_sha": "0f62a590613b03feb8c63efeae28e9820e2238fa",
        "bytes": 1653,
        "path": "continuation/pytorch_portable_source_oracle_v1/acquisition-v1/request-schema.json",
        "sha256": "4c79f7ce05f3e4be5cd31fc50b27228fd60e8e8f7232b8e34323b21e4b5e25c5"
      },
      "after": {
        "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/request-schema.json",
        "blob_sha": "ac59fc243b802916fe3e8f74205b18ab57ddf0bd",
        "bytes": 1664,
        "sha256": "fa4b2b255e85d432ef8a22cd823e30441bb4ad96156e5be3b0e8205fc5f6e5af"
      }
    }
  ],
  "expected_changes": {
    "common": [
      "checkout_spec"
    ],
    "sourceContent": [
      "verify_content"
    ],
    "admission": [
      "admit_original"
    ],
    "consumer": [
      "bootstrap",
      "validate_installation"
    ],
    "preflight": [],
    "support": [
      "request_value",
      "bootstrap",
      "report_origin"
    ],
    "acquire": [],
    "checkout": [
      "verify_saved",
      "run"
    ],
    "acqPreflight": []
  },
  "expected_added": {
    "sourceContent": [
      "historical_private_import_origins"
    ]
  },
  "expected_function_counts": {
    "common": [
      19,
      19
    ],
    "sourceContent": [
      8,
      9
    ],
    "admission": [
      14,
      14
    ],
    "consumer": [
      16,
      16
    ],
    "preflight": [
      2,
      2
    ],
    "support": [
      14,
      14
    ],
    "acquire": [
      10,
      10
    ],
    "checkout": [
      9,
      9
    ],
    "acqPreflight": [
      2,
      2
    ]
  },
  "descriptor_only": {
    "path": "compatibility/pytorch-official-wheel-members.json",
    "blob_sha": "6f9073c409a3d7abcbe2475635a7c4f4254ef1f9",
    "bytes": 2227036,
    "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
  },
  "forbidden_actual_fixture_values": [
    "51753297089",
    "159990972074",
    "17850008853"
  ]
};
return async function reviewPortablePrivateOriginInterface(IO,H){
  let checks=0; const whole=new Map(), programRows=[], jsonRows=[], functionRows=[];
  const clone=x=>JSON.parse(JSON.stringify(x));
  const stable=x=>JSON.stringify(x===undefined?null:normalize(x));
  function normalize(x){if(Array.isArray(x))return x.map(normalize);if(x&&typeof x==="object"){const y={};for(const k of Object.keys(x).sort())y[k]=normalize(x[k]);return y;}return x;}
  const same=(a,b)=>stable(a)===stable(b);
  function need(v,m){checks++;if(!v)throw new Error("PRIVATE_ORIGIN_PEER: "+m);}
  function ident(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function pin(p){return {path:p.path,...ident(p)};}
  function sortPins(rows){return rows.map(pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
  async function read(p){
    need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=250000,"small fixed whole input: "+(p&&p.path));
    if(whole.has(p.path)){need(same(whole.get(p.path).pin,pin(p)),"same-path pin remains exact");return whole.get(p.path).raw;}
    const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),ident(p)),"whole UTF8 three identities: "+p.path);
    whole.set(p.path,{pin:pin(p),raw});return raw;
  }
  function occurrence(s,t){need(typeof t==="string"&&t.length>0,"nonempty exact literal");return s.split(t).length-1;}
  function transform(raw,routes,reverse,label){
    let value=raw;
    const rows=reverse?[...routes].reverse():routes;
    for(const [j,r] of rows.entries()){
      const from=reverse?r.after:r.before,to=reverse?r.before:r.after;
      need(typeof from==="string"&&typeof to==="string"&&from!==to&&Number.isSafeInteger(r.count)&&r.count>0,label+" genuine literal "+j);
      need(occurrence(value,from)===r.count,label+" exact complete literal count "+j);
      value=value.split(from).join(to);
    }
    return value;
  }
  function diff(before,after,path=[],be=true,ae=true){
    if(be===ae&&same(before,after))return [];
    if(be&&ae&&before&&after&&typeof before==="object"&&typeof after==="object"&&!Array.isArray(before)&&!Array.isArray(after)){
      const out=[];for(const k of [...new Set([...Object.keys(before),...Object.keys(after)])].sort()){
        const b=Object.prototype.hasOwnProperty.call(before,k),a=Object.prototype.hasOwnProperty.call(after,k);
        out.push(...diff(before[k],after[k],[...path,k],b,a));
      }return out;
    }
    const x={path,before_exists:be,after_exists:ae};if(be)x.before=before;if(ae)x.after=after;return [x];
  }
  function applyOps(source,ops,reverse,label){
    const out=clone(source),rows=reverse?[...ops].reverse():ops;
    for(const op of rows){
      need(Array.isArray(op.path)&&op.path.length>0,label+" nonempty field path");
      let obj=out;for(const k of op.path.slice(0,-1)){need(obj&&typeof obj==="object"&&!Array.isArray(obj)&&Object.prototype.hasOwnProperty.call(obj,k),label+" exact field parent");obj=obj[k];}
      const key=op.path[op.path.length-1],old=reverse?"after":"before",next=reverse?"before":"after";
      need(Object.prototype.hasOwnProperty.call(obj,key)===op[old+"_exists"],label+" exact field presence");
      if(op[old+"_exists"])need(same(obj[key],op[old]),label+" entire field preimage");
      if(op[next+"_exists"])obj[key]=clone(op[next]);else delete obj[key];
    }return out;
  }
  function union(rows,label){
    const m=new Map();for(const p of rows){need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),label+" complete descriptor");if(m.has(p.path))need(same(m.get(p.path),pin(p)),label+" duplicate exact descriptor");else m.set(p.path,pin(p));}
    return sortPins([...m.values()]);
  }
  function census(I,want,label){
    const paths=I.files.map(p=>p.path);need(new Set(paths).size===paths.length,label+" unique complete path domain");
    need(same(paths,[...paths].sort()),label+" original ASCII complete ordering");
    const got=[I.files.length,I.files.filter(p=>p.path.endsWith(".py")).length,I.files.reduce((a,p)=>a+p.bytes,0)];
    need(same(got,want),label+" exact descriptor census");need(same(got,[I.file_count,I.python_files,I.file_bytes]),label+" declared census equals independent sums");
    return {files:got[0],python:got[1],bytes:got[2]};
  }
  function includes(body,parts,label){for(const x of parts)need(body.includes(x),label+": "+x);}
  function constantJSON(raw,name){
    const re=new RegExp("^"+name+" = (\\{[\\s\\S]*?\\n\\})\\n","m"),m=raw.match(re);
    need(!!m,"complete JSON-valued Python constant "+name);return JSON.parse(m[1]);
  }
  function dictPin(raw,name){
    const m=raw.match(new RegExp("^"+name+" = dict\\(([\\s\\S]*?)\\)\\n","m"));need(!!m,"complete dict pin "+name);
    const out={};for(const k of ["path","blob_sha","sha256"]){const q=m[1].match(new RegExp("\\b"+k+'="([^"]+)"'));need(!!q,"dict pin "+name+" "+k);out[k]=q[1];}
    const n=m[1].match(/\bbytes=(\d+)/);need(!!n,"dict pin bytes");out.bytes=Number(n[1]);return out;
  }
  const D=JSON.parse(await read(CONFIG.derivation));
  need(same(D.program_routes.map(({role,before,after})=>({role,before,after})),CONFIG.program_routes),"all nine fixed program routes");
  need(same(D.json_routes.map(({role,before,after})=>({role,before,after})),CONFIG.json_routes),"all four fixed JSON routes");
  need(same(D.actual_producer,CONFIG.producer)&&same(D.predecessor,CONFIG.predecessor),"fixed new producer and predecessor authority");
  const foundation=await read(CONFIG.foundation);
  const parse=Function(foundation+";return completePythonDefinitions")();
  const definitions=raw=>{const rows=parse(raw).filter(r=>r.indent===0);need(new Set(rows.map(r=>r.name)).size===rows.length,"unique whole top-level definitions");return Object.fromEntries(rows.map(r=>[r.name,r.body]));};
  const beforeCode={},afterCode={},beforeDefs={},afterDefs={};
  let literalGroups=0,unchangedDefinitionCount=0,changedDefinitionCount=0,addedDefinitionCount=0;
  for(const r of D.program_routes){
    const b=await read(r.before),a=await read(r.after);beforeCode[r.role]=b;afterCode[r.role]=a;
    need(transform(b,r.literals,false,r.role+" forward")===a,r.role+" complete program forward equality");
    need(transform(a,r.literals,true,r.role+" inverse")===b,r.role+" complete program inverse equality");
    literalGroups+=r.literals.length;
    const bd=definitions(b),ad=definitions(a);beforeDefs[r.role]=bd;afterDefs[r.role]=ad;
    const removed=Object.keys(bd).filter(k=>!(k in ad)).sort(),added=Object.keys(ad).filter(k=>!(k in bd)).sort();
    const changed=Object.keys(bd).filter(k=>k in ad&&bd[k]!==ad[k]).sort(),unchanged=Object.keys(bd).filter(k=>k in ad&&bd[k]===ad[k]).sort();
    need(removed.length===0,r.role+" no removed top-level definition");
    need(same(added,CONFIG.expected_added[r.role]||[]),r.role+" exact added definition set");
    need(same(changed,[...CONFIG.expected_changes[r.role]].sort()),r.role+" independently specified changed function set");
    need(same([Object.keys(bd).length,Object.keys(ad).length],CONFIG.expected_function_counts[r.role]),r.role+" exact before/after definition counts");
    const allB=Object.fromEntries(parse(b).map(x=>[x.name,x.body])),allA=Object.fromEntries(parse(a).map(x=>[x.name,x.body]));
    const allChanged=Object.keys(allB).filter(n=>n in allA&&allB[n]!==allA[n]).sort(),allAdded=Object.keys(allA).filter(n=>!(n in allB)).sort(),allUnchanged=Object.keys(allB).filter(n=>n in allA&&allB[n]===allA[n]).sort();
    need(same(r.definitions.before,Object.keys(allB))&&same(r.definitions.after,Object.keys(allA)),r.role+" entire nested definition inventory");
    need(same([...r.definitions.changed].sort(),allChanged)&&same([...r.definitions.added].sort(),allAdded)&&same([...r.definitions.unchanged].sort(),allUnchanged),r.role+" author complete nested inventory independently verified");
    for(const n of unchanged){need(bd[n]===ad[n],r.role+" entire retained definition "+n);functionRows.push({role:r.role,name:n,status:"UNCHANGED_COMPLETE_DEFINITION",identity:H.identity(ad[n])});}
    for(const n of changed)functionRows.push({role:r.role,name:n,status:"EXPLICIT_CHANGED_COMPLETE_DEFINITION",before:H.identity(bd[n]),after:H.identity(ad[n])});
    for(const n of added)functionRows.push({role:r.role,name:n,status:"EXPLICIT_ADDED_COMPLETE_DEFINITION",after:H.identity(ad[n])});
    unchangedDefinitionCount+=unchanged.length;changedDefinitionCount+=changed.length;addedDefinitionCount+=added.length;
    programRows.push({role:r.role,before:pin(r.before),after:pin(r.after),literal_groups:r.literals.length,removed,added,changed,unchanged,whole_forward_equal:true,whole_inverse_equal:true});
    for(const value of CONFIG.forbidden_actual_fixture_values)need(!a.includes(value),r.role+" no fixed successful run/artifact fixture");
  }
  need(literalGroups===42,"exact 42 program literal groups");
  const J={},OJ={};let jsonFieldOperations=0;
  for(const r of D.json_routes){
    const br=await read(r.before),ar=await read(r.after),b=JSON.parse(br),a=JSON.parse(ar);OJ[r.role]=b;J[r.role]=a;
    const independently=diff(b,a);
    need(same(independently,r.operations),r.role+" all JSON changes independently enumerated");
    need(same(applyOps(b,r.operations,false,r.role+" forward"),a),r.role+" entire JSON forward value");
    need(same(applyOps(a,r.operations,true,r.role+" inverse"),b),r.role+" entire JSON inverse value");
    jsonFieldOperations+=r.operations.length;
    jsonRows.push({role:r.role,before:pin(r.before),after:pin(r.after),field_operations:r.operations.length,paths:r.operations.map(o=>o.path),whole_forward_equal:true,whole_inverse_equal:true});
  }
  need(jsonFieldOperations===107,"exact 107 JSON field operations");
  const I=J.consumerInput,AI=J.acqInput,oldI=OJ.consumerInput,oldAI=OJ.acqInput;
  const pRaw=await read(CONFIG.producer.program),oiRaw=await read(CONFIG.producer.input),probeRaw=await read(CONFIG.producer.probe),wfRaw=await read(CONFIG.producer.workflow);
  const OI=JSON.parse(oiRaw),WF=JSON.parse(wfRaw),PD=definitions(pRaw),probeDefs=definitions(probeRaw);
  await read(CONFIG.producer.ready);await read(CONFIG.predecessor);
  const producerCensus=census(OI,[25,9,2984626],"actual fixed producer");
  const consumerCensus=census(I,[32,14,3154615],"successor consumer");
  const acquisitionCensus=census(AI,[38,18,3248222],"successor acquisition");
  need(same(I.producer,((({program,input,workflow,probe})=>({program,input,workflow,probe}))(CONFIG.producer))),"consumer explicit actual authority four pins");
  need(same(AI.original_producer,I.producer),"acquisition uses exact same actual authority");
  need(same(union([...OI.files,I.producer.input,I.producer.workflow,...Object.values(I.programs)],"consumer union"),sortPins(I.files)),"complete32 is exact actual25 plus input/workflow plus newfive");
  const iPin=D.json_routes.find(r=>r.role==="consumerInput").after;
  need(same(union([...I.files,iPin,AI.artifact_contract,...Object.values(AI.programs)],"acquisition union"),sortPins(AI.files)),"complete38 is exact consumer32 plus input/contract plus newfour");
  need(same(AI.portable_input,iPin),"acquisition exact complete consumer input binding");
  need(same(AI.artifact_contract,D.json_routes.find(r=>r.role==="contract").after),"whole artifact contract binding");
  const excluded=AI.files.filter(p=>p.bytes>250000);
  need(same(excluded.map(pin),[CONFIG.descriptor_only]),"only large historical wheel anchor remains descriptor-only in this peer");
  for(const p of AI.files.filter(p=>p.bytes<=250000))await read(p);
  for(const X of [OI,I,AI,oldI,oldAI])need(same(pin(X.files.find(p=>p.path===CONFIG.descriptor_only.path)),CONFIG.descriptor_only),"historical d0 anchor descriptor retained without source equivalence");
  need(same(I.budgets,oldI.budgets)&&same(AI.budgets,oldAI.budgets),"all consumer and acquisition complete budgets unchanged");
  for(const k of ["schema","source_commit","source_tree","build_version","consumer_job","consumer_scope","authority"])need(same(I[k],oldI[k]),"complete consumer preserved field "+k);
  for(const k of ["schema","repository","original_source_commit","consumer_job","scopes","permissions","authority"])need(same(AI[k],oldAI[k]),"complete acquisition preserved field "+k);
  need(I.budgets.run===4200&&I.budgets.read===2400&&I.budgets.identity===300&&I.budgets.install===600,"original consumer run/read/fresh probe/install caps");
  need(AI.budgets.acquire===1200&&AI.budgets.checkout===600&&AI.budgets.read===600&&AI.budgets.metadata===120&&AI.budgets.download===600&&AI.budgets.extract_and_read===420&&AI.budgets.checkout_network===420&&AI.budgets.checkout_proof===120,"all original acquisition nested caps");
  need(same(constantJSON(afterCode.consumer,"COMMON"),I.programs.common)&&same(constantJSON(afterCode.preflight,"COMMON"),I.programs.common),"both consumer common import pins");
  for(const k of ["acquire","checkout","acqPreflight"])need(same(constantJSON(afterCode[k],"SUPPORT"),AI.programs.support),k+" exact support import");
  for(const [name,expected] of [["COMMON",I.programs.common],["PORTABLE_INPUT",iPin],["ORIGINAL_INPUT",I.producer.input],["ORIGINAL_WORKFLOW",I.producer.workflow],["ADMISSION",I.programs.admission]])need(same(constantJSON(afterCode.support,name),expected),"support explicit "+name);
  need(same(dictPin(afterCode.admission,"INPUT"),I.producer.input)&&same(dictPin(afterCode.admission,"WORKFLOW"),I.producer.workflow),"admission original input/workflow exact");
  const N=afterDefs.consumer,S=afterDefs.sourceContent,A=afterDefs.admission,C=afterDefs.common,AS=afterDefs.support,AC=afterDefs.acquire,G=afterDefs.checkout;
  const positional="repository, input_path, input_sha256, origin_path, origin_sha256, producer_checkout, artifact_root, artifact_archive, output";
  for(const n of ["run","read_installation"]){const h=N[n].slice(0,N[n].indexOf("):")+2).replace(/\s+/g," ");need(h==="def "+n+"("+positional+"):",n+" exact original nine-position API");need(N[n]===beforeDefs.consumer[n],n+" entire original parent/process/read/failure implementation");}
  includes(C.consumer_context,['sys.flags.isolated == 1 and sys.flags.no_site == 1','sys.flags.dont_write_bytecode == 1','os.environ.get(name)','job["GITHUB_JOB"] == spec["consumer_job"]','spec["consumer_scope"] + "-"','Path(os.environ["GITHUB_WORKSPACE"]).resolve() == root'],"real unchanged consumer context");
  includes(C.checkout_spec,['len(rows) == 27','len({p["path"] for p in rows}) == 27','original25 plus input and workflow'],"all27 real producer paths");
  for(const n of ["collect_checkout","verify_checkout","Custody","save","deadline","clean_environment"])need(C[n]===beforeDefs.common[n],"whole original common guard "+n);
  need(OI.scope.job==="frozen-pytorch-cpu-canonical"&&OI.scope.output_basename==="heptatorch-frozen-pytorch-cpu-canonical-RUN_ID-RUN_ATTEMPT","actual old physical scope name remains immutable");
  need(Object.keys(WF.jobs).length===1&&Object.keys(WF.jobs)[0]===OI.scope.job,"actual fixed workflow job key matches original context");
  const upload=WF.jobs[OI.scope.job].steps.filter(s=>typeof s.uses==="string"&&s.uses.includes("upload-artifact"));
  need(upload.length===1&&upload[0].with.name==="frozen-pytorch-cpu-private-imports-${{ github.run_id }}-${{ github.run_attempt }}","actual workflow artifact prefix");
  includes(afterCode.support,["WORKFLOW_NAME = "+JSON.stringify(WF.name)],"acquisition binds actual workflow name");
  includes(AS.request_value,['artifact["name"] == "frozen-pytorch-cpu-private-imports-%d-%d"','set(value) == {"schema", "repository", "producer", "artifact"}'],"external exact real request remains mandatory");
  need(AS.bind_metadata===beforeDefs.support.bind_metadata,"entire original four-record metadata binding retained");
  includes(AS.bind_metadata,['set(values) == {"run", "jobs", "job", "artifact"}','run["conclusion"] == "success"','job["conclusion"] == "success"','artifact["expired"] is False','artifact["digest"]','artifact["archive_download_url"] == "https://api.github.com"','timestamp(run["run_started_at"]) <= timestamp(artifact["created_at"])'],"real successful run/job/artifact association");
  const projection=D.historical_private_origin_projection;
  need(same(projection.original_program,CONFIG.producer.program)&&same(projection.after_program,I.programs.source_content),"history projection belongs to the real new producer and exact consumer source");
  need(same(H.identity(PD.read_private_import_origins),projection.original_whole_function),"entire fixed original private-origin reader identity");
  need(same(H.identity(S.historical_private_import_origins),projection.after_whole_function),"entire historical projection identity");
  need(projection.literals.length===10,"explicit ten original-reader projection literals");
  need(transform(PD.read_private_import_origins,projection.literals,false,"history projection forward")===S.historical_private_import_origins,"whole original reader forward projection");
  need(transform(S.historical_private_import_origins,projection.literals,true,"history projection inverse")===PD.read_private_import_origins,"whole original reader inverse projection");
  includes(S.historical_private_import_origins,[
    'wheel_members = {row["path"]: row for row in wheel["members"]}',
    'len(wheel_members) == len(wheel["members"])',
    'A.same(owners[name], expected)',
    'A.same(O.simple(expected), descriptor["identity"])',
    'A.same(O.simple(wheel_members[relative_name]), descriptor["identity"])',
    'A.same(synthetic[name], expected)',
    'str(path) == location and ".." not in path.parts and path.is_relative_to(site)',
    'relative_name in installed["files"]',
    'installed["files"][relative_name]["path"] == location'
  ],"historical exact facts and full current wheel content boundary");
  need(!/\.(?:resolve|read_bytes|lstat|stat|exists|is_file)\s*\(/.test(S.historical_private_import_origins),"history helper does not claim old host physical files still exist");
  includes(S.verify_content,['historical_private_import_origins(','A.same(private_origins, readback["private_import_origins"])','historical_original_live_files_recreated=False'],"entire original READBACK summary remains bound");
  includes(N.validate_installation,[
    'private_origins = O.read_private_import_origins(\n        probe, installed, output / "work/installed", OI["private_import_origins"])',
    'installed = O.installed_wheel_files(wheel, output / "work/installed")',
    'A.same(installed, saved_installed)',
    'A.same(custody.fact(fact["path"], limit=O.FILE_LIMIT), fact)',
    'private_import_origins=private_origins'
  ],"fresh installation invokes original physical reader after all installed files");
  for(const r of ["consumer","admission","sourceContent"])need(!/\bO\.(?:bind|context|read_complete)\s*\(/.test(afterCode[r]),r+" no old job-context execution");
  need(N.validate_installation.indexOf('installed = O.installed_wheel_files')<N.validate_installation.indexOf('private_origins = O.read_private_import_origins'),"whole installed body precedes fresh original origin read");
  includes(PD.read_private_import_origins,['file_fact(expected["path"], 1 << 20) == expected','path.resolve() == path'],"fresh original reader retains real filesystem verification");
  const originContract=constantJSON(probeRaw,"ORIGIN_CONTRACT");
  need(same(originContract,OI.private_import_origins),"whole actual producer probe and input origin contract agree");
  need(Object.keys(originContract.source_files).length===3&&Object.keys(originContract.synthetic_namespaces).length===2,"exact three physical owner and two synthetic namespace domains");
  const ownerRows=[];
  for(const [name,desc] of Object.entries(originContract.source_files)){
    const row=OI.upstream_files.find(p=>p.upstream_path===desc.relative);need(!!row&&same(ident(row.pin),desc.identity),"actual frozen owner descriptor "+name);
    const raw=await read(row.pin);need(same(H.identity(raw),desc.identity),"whole frozen owner source "+name);
    ownerRows.push({module:name,pin:pin(row.pin)});
  }
  const ownerByName=Object.fromEntries(ownerRows.map(r=>[r.module,whole.get(r.pin.path).raw]));
  includes(ownerByName["torch._classes"],['class _Classes(types.ModuleType):','__file__ = "_classes.py"','classes = _Classes()'],"fixed upstream classes namespace");
  includes(ownerByName["torch._ops"],['class _Ops(types.ModuleType):','__file__ = "_ops.py"','ops: _Ops = _Ops()'],"fixed upstream ops namespace");
  includes(ownerByName.torch,['from torch._ops import ops as ops','from torch._classes import classes as classes'],"actual upstream namespace exports");
  includes(probeDefs.imported_origins,['type(module) is cls and cls.__module__ == spec["owner"]','module is vars(torch)[spec["torch_attribute"]]','module is vars(owner)[spec["export_name"]]','"__file__" not in instance','"__path__" not in instance','result["import_origin_scan_complete"] = True'],"real probe exact synthetic-object inspection");
  for(const n of ["Network","NoRedirect","zip_plan","extract","verify_saved","run","read_complete","main"])need(AC[n]===beforeDefs.acquire[n],"whole original artifact/ZIP/HTTP guard "+n);
  for(const n of ["GitProcesses","physical_files","process_readback","read_complete","main"])need(G[n]===beforeDefs.checkout[n],"whole original Git/process/token guard "+n);
  for(const n of ["token","safe_error","resources","context","qualifications","api_path","bind_metadata","locate_layout"])need(AS[n]===beforeDefs.support[n],"whole original acquisition support guard "+n);
  includes(afterCode.checkout,['PASS = "PASS_COMPLETE_REAL_PRODUCER27_CHECKOUT"','READ_PASS = "PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"'],"explicit new producer27 checkout statuses");
  need(!afterCode.checkout.includes("PRODUCER24"),"old checkout status not relabeled as producer27 success");
  includes(N.main,['with A.deadline(I["budgets"]["run"]','with A.deadline(I["budgets"]["read"]','result = read_installation(*arguments)'],"run and independent read remain separate complete executions");
  need(I.authority.actual_CPython_executed===false&&I.authority.actual_Torch_executed===false&&I.authority.actual_HIA===false&&I.authority.full_PyTorch_qualification===false,"consumer input conveys no new execution qualification");
  need(AI.authority.actual_download_performed===false&&AI.authority.actual_Git_fetch_performed===false&&AI.authority.successful_artifact_supplied===false&&AI.known_boundary.portable_original_artifact_admission_completed===false,"acquisition remains future actual admission");
  need(D.intentional_interface_changes.downstream_controller_actions_must_explicitly_rebind===true,"old downstream callers explicitly not silently upgraded");
  const records=[...whole.values()].map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  const unique=new Map(records.map(p=>[p.blob_sha,p]));
  return {
    schema:"heptatorch.portable-private-import-authority.independent-interface-peer.v1",
    status:"PASS_LIMITED_STATIC_INTERFACE_REVIEW",
    namespace:CONFIG.namespace,
    conclusion:"No definite ordinary interface blocker was found within the fixed whole-code, exact-derivation and descriptor-closure scope.",
    independence:{reviewer:"source33_branch_recovery",author_of_this_authority_successor:false,related_prior_work:"Earlier portable Power controllers and final main64 outer adapters; no authorship of these nine private-import authority successor programs.",author_review_entry_executed:false},
    scope:{programs:9,json_inputs_and_contracts:4,producer_origin_reader_and_probe:true,complete_actual_owner_sources:3,all_new_runtime_descriptors:true,large_historical_anchor_body_read:false,large_SOURCE_read:false,CPython_executed:false,native_executed:false,Actions_access:false,artifact_download:false,logs_read:false,refs_written:false,final_author_READY_not_part_of_this_peer:true},
    actual_result_boundary:{producer_success_is_root_supplied_context_only:true,run_metadata_or_artifact_success_not_reverified_here:true,no_selection_created:true,no_success_fixture_created:true,portable_installation_or_readback_qualified:false,downstream_power_controller_or_Actions_qualified:false},
    coverage:{checks,whole_logical_files:records.length,whole_logical_bytes:records.reduce((s,p)=>s+p.bytes,0),whole_unique_blobs:unique.size,whole_unique_bytes:[...unique.values()].reduce((s,p)=>s+p.bytes,0),whole_runtime_files:AI.files.length-excluded.length,descriptor_only:excluded.map(pin)},
    fixed:{derivation:CONFIG.derivation,producer:CONFIG.producer,predecessor:CONFIG.predecessor,consumer_input:iPin,acquisition_input:D.json_routes.find(r=>r.role==="acqInput").after},
    complete_derivation:{program_literal_groups:literalGroups,JSON_field_operations:jsonFieldOperations,original_reader_projection_literals:projection.literals.length,retained_complete_definitions:unchangedDefinitionCount,changed_complete_definitions:changedDefinitionCount,added_complete_definitions:addedDefinitionCount,programs:programRows,JSON:jsonRows},
    runtime:{producer:producerCensus,producer_checkout_paths:27,consumer:consumerCensus,acquisition:acquisitionCensus,consumer_union_equal:true,acquisition_union_equal:true},
    origin_domains:{historical:{complete_original_function:projection.original_whole_function,complete_projected_function:projection.after_whole_function,all_original_fact_values_retained:true,all_three_owner_contents_bound_to_complete_relocated_wheel_members:true,old_physical_paths_not_read:true,original_READBACK_summary_compared:true},fresh:{exact_original_function_invoked:true,all_installed_files_recomputed_before_call:true,original_physical_file_and_stat_guards_preserved:true,original_probe_contract_equal:true},physical_owners:ownerRows,synthetic_namespace_count:2},
    unchanged_guards:{consumer_nine_argument_run_and_read:true,real_CP312_I_S_B_parent_context:true,real_Torch_site_probe:true,full_Git_commit_tree_blob_modes:true,complete_before_and_after_export_read:true,all_fixed_budgets:true,metadata_four_records:true,artifact_service_digest:true,HTTP_authentication_and_redirect_implementation:true,ZIP_full_inventory_and_CRC:true,Git_token_redaction_and_process_stop:true,failures_never_qualify:true},
    interface_changes_requiring_explicit_successor:{producer_git_paths:27,checkout_run_status:"PASS_COMPLETE_REAL_PRODUCER27_CHECKOUT",checkout_read_status:"PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT",artifact_prefix:"frozen-pytorch-cpu-private-imports",private_origin_result_fields:["historical_private_import_origins","fresh_installation.private_import_origins"],old_controller_not_automatically_compatible:true},
    limits:{consumer:clone(I.budgets),acquisition:clone(AI.budgets),actual_resource_fit_measured:false},
    complete_function_comparisons:functionRows,
    complete_inputs:records
  };
};
