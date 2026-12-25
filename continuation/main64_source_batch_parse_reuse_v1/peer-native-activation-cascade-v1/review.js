async function reviewParseReuseColdAndWorkflow(IO,H) {
"use strict";
const INPUTS = [
  {
    "role": "oldQ",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "blob_sha": "b442ceaebf92282bcf567e043ddfda95605eb2ca",
      "bytes": 50676,
      "sha256": "e0fbcc9b66fcf5c4e5709e3b28ea2ce73c21c04b51bd031142ba404d95beb2ef"
    }
  },
  {
    "role": "oldQI",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "6ae55becdbe93fb0e5dd389088417f6838268002",
      "bytes": 296494,
      "sha256": "6ad9f2b270a630acdb103a34028fd4302daefa3dc3e4be34fa56921a67d7b45b"
    }
  },
  {
    "role": "oldW",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/workflow.py",
      "blob_sha": "49d5fc9a3b0b64bcefa2e42ae89e3572a2d3086e",
      "bytes": 43723,
      "sha256": "d565511be283a0ad3bd37c6d507a59ce0cf0d73b1d38a7f5c5746ab0fadead56"
    }
  },
  {
    "role": "oldPF",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "e023e3b4822cbe0b9cd281db8a7cb79154229596",
      "bytes": 18221,
      "sha256": "6f67f8bc308716078de74af5b72bb7b3b225e6cf49aae12039e203d4685ea848"
    }
  },
  {
    "role": "oldWI",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "d10232e75c1dd067e8ea2b5ca64ca8a4f1858822",
      "bytes": 369038,
      "sha256": "e9a7b665f43ef5f3d516f9c2dd4f325749ec1de55b2a9b8fea73a9f346a69109"
    }
  },
  {
    "role": "oldM",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
      "blob_sha": "dd56178caed8d42fdf2858918d969bf0cc885f46",
      "bytes": 37231,
      "sha256": "e90030917aa97cb32028fcc9450e3f81950d59678ab757662ec8aa5e8e9e4cd3"
    }
  },
  {
    "role": "oldMI",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
      "blob_sha": "ebd25b152d8a84fb83ba6813eb05807292f5093a",
      "bytes": 320122,
      "sha256": "53bba1e704e4dcaff08a839fb963d5c6b0aacec53bd274b5cedcbda434847148"
    }
  },
  {
    "role": "newM",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/materialize_source.py",
      "blob_sha": "74d7ba30fc232d1a12cab215df4044c2db5c6c7f",
      "bytes": 37201,
      "sha256": "6e687299e667c04b5dab6f1cf4aa62db34cf69fc034adae7cdc8624d4d7d0fc3"
    }
  },
  {
    "role": "newMI",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/observing-source-v1/input.json",
      "blob_sha": "cbf2e87283e5a64f73c604253047c41fde93a82b",
      "bytes": 320326,
      "sha256": "3c0e572f2206eb09fa3ff29ecc3f02c02e83682bc70540c7dbafec9322174825"
    }
  },
  {
    "role": "donorQI",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
      "bytes": 162504,
      "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
    }
  },
  {
    "role": "donorWI",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    }
  },
  {
    "role": "sourceI",
    "pin": {
      "path": "continuation/main64_shared_ua_entry_source_v1/input.json",
      "blob_sha": "47bbc3de77ce5a6e600480b157fb3cd6ae500159",
      "bytes": 271683,
      "sha256": "f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7"
    }
  },
  {
    "role": "batch",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/batch_source.py",
      "blob_sha": "cb9ab1adb76a2c315ab4596ff8c679c7254434ee",
      "bytes": 29531,
      "sha256": "6f877dbd3d78930e99f98474ea2a2d74c0a8c8499f27ffc26fec2dc0da00504c"
    }
  },
  {
    "role": "batchI",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/input.json",
      "blob_sha": "68b5c1fbcc8aca414a596d86804907db53388e1e",
      "bytes": 258634,
      "sha256": "7085d58f4be897a55e292af0d2ad77f9dabb393bbad3bef307c81ae5d835385f"
    }
  },
  {
    "role": "helper",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/exact_unit_parse.py",
      "blob_sha": "88859558c08ac0d918ccb7a586e58b68735ddd71",
      "bytes": 7001,
      "sha256": "ccc88ea8f4ee4e6eaa354f2b5fa2fc31e11257f6e092fa152614487a2cfc54bd"
    }
  },
  {
    "role": "newQ",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "blob_sha": "25a9ab500ebd42d4849d3444216ff6e927dc503d",
      "bytes": 50649,
      "sha256": "c10a5f8589c0390c2b1512c30aed6d734b69384c3c3916227b9d412c380d42fb"
    }
  },
  {
    "role": "newQI",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "5499f7ae81993d7e8d22a19f91f4cd926083a519",
      "bytes": 296704,
      "sha256": "ca820b0ca91412d710a67eaacb66b8d8722cb6e6b55b09cdd9df509df91f6748"
    }
  },
  {
    "role": "newW",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/workflow.py",
      "blob_sha": "8b5847623ce1954e63357e58c54bdf4816787e8f",
      "bytes": 43732,
      "sha256": "5aa04f1030ad5a4c5d7778a6bab5e89cffdc61dfe1df0d459489b113e237d9dc"
    }
  },
  {
    "role": "newPF",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "242bfd8ccfe636627c915031c025fcb9baac6748",
      "bytes": 18230,
      "sha256": "2e5f783f715320757cdc6af3bfa77b4a7acb576996825fa0203764d839613aff"
    }
  },
  {
    "role": "newWI",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "43cdc813b94808ee45d4aec1744e57b92b5976a1",
      "bytes": 369296,
      "sha256": "d3fac486c15223135bd8ccedbf42cbeac0a451d2536347d4305d872e36b17162"
    }
  },
  {
    "role": "QD",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cold-source-adapter-v1/complete-binding-derivation.json",
      "blob_sha": "a27ecb6d16bfc6426ff7fcdb42dd784d34a8c921",
      "bytes": 597853,
      "sha256": "517c6368622ba10fcb8f58ba6c00cc85c8f43832a41a3582a1d8bd0fe22b8c64"
    }
  },
  {
    "role": "outerD",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/complete-binding-derivation.json",
      "blob_sha": "73d5be9b19c0a29fafa0b8f1d1e03d39460b3821",
      "bytes": 606612,
      "sha256": "fa377a6328e95a27b99c91022a4e1a6a7e0f9e950d66363ef680071dd9a7b0e3"
    }
  },
  {
    "role": "composer",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/compose.js",
      "blob_sha": "52f2d1afbd8781a36ee7d3450d5ad912c1a09f0e",
      "bytes": 8495,
      "sha256": "ab1099bb5bfca77b3c426149ea44e11d6712f80b6db1a82565e3288ce37627b6"
    }
  },
  {
    "role": "yaml",
    "pin": {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "c1114b663592793fd6b596e7770918c63578f0a6",
      "bytes": 219521,
      "sha256": "018ea1510780094c75786d7fcdbff9bf690278ba81d6a67a3e5c2558ef2d5b6a"
    }
  },
  {
    "role": "yamlD",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/actual-workflow-derivation.json",
      "blob_sha": "8c69e788e07e08213758e21d5e2b1343a345a8b0",
      "bytes": 524704,
      "sha256": "7530109f6596d26cfa34bad026452d1d0acdd5566271a75ea13696938085a66b"
    }
  },
  {
    "role": "deriver",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/derive_actual_workflow.js",
      "blob_sha": "df39fec8e623ee35bbf9dfcc48ae8d8043304804",
      "bytes": 9974,
      "sha256": "8c2e484f04367c21f16502299522712688c6faf2f0fbbdc92dd2dcb225d51cf5"
    }
  },
  {
    "role": "template",
    "pin": {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "1553c6b48098277c0f3ae25afb999b0fdb5902f6",
      "bytes": 214124,
      "sha256": "2a01b1ce4e866361a7ea29f6a8832d71a3521991647192af512862282d2dfda8"
    }
  },
  {
    "role": "templateWI",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "ce40f9e37944883156245feaf2baf07e26260354",
      "bytes": 361258,
      "sha256": "0270dd4039d21a74cb965ddab719157ccf795d25a1bbbc9041570ae65fcdadf7"
    }
  },
  {
    "role": "templatePF",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "3fc5fde97f54e6109542377ab410fba294888d43",
      "bytes": 17882,
      "sha256": "ff0d377a7d0b3f484abb7bb4783fab12dd024a24355259b306b13da61d572130"
    }
  },
  {
    "role": "oldDeriver",
    "pin": {
      "path": "continuation/main64_shared_ua_source_cold_v1/authoring/derive_actual_workflow.js",
      "blob_sha": "751e754a0c258e36977186c87b5a6e8048bd6d9e",
      "bytes": 9971,
      "sha256": "31d03c49639afe8cb49c3227e2db1828cb531a49d6a7481390b5105df90f7fc0"
    }
  },
  {
    "role": "reviewInput",
    "pin": {
      "path": "continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/review-input.json",
      "blob_sha": "14c9760ba202b201f3e05cca2abbe1fb3a88d8b9",
      "bytes": 7402,
      "sha256": "663c28d3bebc369a0e0590cb0ddcbbe967e3b6c92ab3fbae441a5d1226168216"
    }
  }
];
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}

let checks=0;
const need=(v,s)=>{checks++;if(!v)throw Error("Parse-reuse downstream peer: "+s);};
const same=(a,b)=>{
 if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;
 if(a===null||b===null||typeof a!=="object")return Object.is(a,b);
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
};
const encode=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
const id=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
const records={},values={},whole=[];
for(const row of INPUTS){
 const raw=await IO.read(row.pin);
 need(typeof raw==="string"&&same(H.identity(raw),id(row.pin)),"whole fixed input "+row.role);
 records[row.role]={pin:row.pin,raw};whole.push({role:row.role,pin:row.pin});
 if(row.pin.path.endsWith(".json"))values[row.role]=JSON.parse(raw);
}
const r=k=>records[k].raw,p=k=>records[k].pin,j=k=>values[k];
const occurrence=(raw,part)=>raw.split(part).length-1;
const empty=H.identity("");
function validPin(pin,label){
 need(pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"]),label+" exact four-field pin");
 need(typeof pin.path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(pin.path)&&!pin.path.startsWith("/")&&pin.path.split("/").every(x=>x&&x!=="."&&x!==".."),label+" safe relative path");
 need(/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,label+" three identities");
 need(pin.bytes!==0||same(id(pin),empty),label+" exact empty-file identities");
}
function constant(raw,name){
 const rows=[...raw.matchAll(new RegExp("^"+name+" = (.+)$","gm"))];
 need(rows.length===1,"one whole constant "+name);return JSON.parse(rows[0][1]);
}
function program(oldRole,newRole,edits,names){
 need(same(edits.map(e=>e.name),names),newRole+" exact changed constants");
 let f=r(oldRole),b=r(newRole);
 for(const e of edits){
  need(e.before!==e.after&&occurrence(f,e.before)===1,newRole+" exact literal forward "+e.name);
  need(e.before.startsWith(e.name+" = ")&&e.after.startsWith(e.name+" = ")&&!e.before.includes("\n")&&!e.after.includes("\n"),newRole+" whole header line "+e.name);
  f=f.replace(e.before,e.after);
 }
 for(const e of edits.slice().reverse()){need(occurrence(b,e.after)===1,newRole+" literal inverse "+e.name);b=b.replace(e.after,e.before);}
 need(f===r(newRole)&&b===r(oldRole),newRole+" complete program forward/inverse");
 const a=completePythonDefinitions(r(oldRole)),z=completePythonDefinitions(r(newRole));
 need(same(a.map(x=>[x.name,x.kind,x.indent]),z.map(x=>[x.name,x.kind,x.indent])),newRole+" complete definition roster");
 const out=a.map((x,i)=>{need(x.body===z[i].body,newRole+" whole unchanged definition "+x.name);return{name:x.name,indent:x.indent,before:H.identity(x.body),after:H.identity(z[i].body)};});
 need(r(oldRole).slice(r(oldRole).indexOf("\ndef "))===r(newRole).slice(r(newRole).indexOf("\ndef ")),newRole+" all function tail and main guard");
 return out;
}
function fields(oldRole,newRole,edits,keys){
 const a=j(oldRole),z=j(newRole);need(encode(a)===r(oldRole)&&encode(z)===r(newRole),newRole+" canonical complete input");
 need(same(Object.keys(a).sort(),Object.keys(z).sort())&&same(edits.map(e=>e.key),keys),newRole+" exact field domain");
 let f=clone(a),b=clone(z);
 for(const e of edits){need(same(f[e.key],e.before),newRole+" full field before "+e.key);f[e.key]=clone(e.after);}
 for(const e of edits.slice().reverse()){need(same(b[e.key],e.after),newRole+" full field after "+e.key);b[e.key]=clone(e.before);}
 need(encode(f)===r(newRole)&&encode(b)===r(oldRole),newRole+" complete JSON byte forward/inverse");
 for(const k of Object.keys(a))if(!keys.includes(k))need(same(a[k],z[k]),newRole+" unchanged whole field "+k);
}
const QD=j("QD"),WD=j("outerD"),YD=j("yamlD");
need(same(QD.before,{program:p("oldQ"),input:p("oldQI")})&&same(QD.after,{program:p("newQ"),input:p("newQI")}),"whole Q derivation authority");
need(same(WD.before,{workflow:p("oldW"),preflight:p("oldPF"),input:p("oldWI")})&&same(WD.after,{workflow:p("newW"),preflight:p("newPF"),input:p("newWI")}),"whole outer derivation authority");
need(same(WD.programs.map(x=>x.role),["workflow","preflight"]),"two outer roles");
const functions={
 Q:program("oldQ","newQ",QD.complete_program_literal_edits,["PREFIX","MATERIALIZER","MATERIALIZER_INPUT","SOURCE_BATCH","SOURCE_BATCH_INPUT"]),
 workflow:program("oldW","newW",WD.programs[0].complete_literal_edits,["PREFIX","COLD","COLD_INPUT"]),
 preflight:program("oldPF","newPF",WD.programs[1].complete_literal_edits,["PREFIX","COLD","COLD_INPUT"])
};
fields("oldQI","newQI",QD.complete_input_top_level_field_edits,["file_count","files","full_file_bytes","program","python_count","materializer","materializer_input","source_batch_program","source_batch_input"]);
fields("oldWI","newWI",WD.complete_input_top_level_field_edits,["file_count","files","full_file_bytes","inputs","programs","python_count"]);
need(Object.values(functions).flat().filter(x=>x.indent===0).length===40,"forty whole top-level functions unchanged");
const oldQI=j("oldQI"),QI=j("newQI"),oldWI=j("oldWI"),WI=j("newWI"),MI=j("newMI"),BI=j("batchI"),FI=j("sourceI");
need(same(constant(r("newQ"),"MATERIALIZER"),p("newM"))&&same(constant(r("newQ"),"MATERIALIZER_INPUT"),p("newMI")),"actual Q to M authority");
need(same(constant(r("newQ"),"SOURCE_BATCH"),p("batch"))&&same(constant(r("newQ"),"SOURCE_BATCH_INPUT"),p("batchI")),"actual Q to Batch authority");
for(const role of ["newW","newPF"]){
 need(same(constant(r(role),"COLD"),p("newQ"))&&same(constant(r(role),"COLD_INPUT"),p("newQI")),role+" actual Q authority");
 need(constant(r(role),"PREFIX")==="continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/",role+" bound namespace");
}
need(constant(r("newQ"),"PREFIX")==="continuation/main64_source_batch_parse_reuse_v1/cold-source-adapter-v1/","bound Q namespace");
need(same(MI.batch,{program:p("batch"),input:p("batchI")})&&same(MI.program,p("newM"))&&same(BI.program,p("batch")),"actual M/Batch self authorities");
const mBatchBlock = r("newM").match(/^BATCH = (\{[\s\S]*?^\})$/m);
need(mBatchBlock && same(JSON.parse(mBatchBlock[1]),MI.batch)&&same(constant(r("batch"),"PARSE_REUSE"),p("helper")),"actual Batch/helper executable chain");
for(const key of ["final_source","original_object_input","source82_before","source82_after","client14","final_census","final_census_paths","original14_limits","compiler","linker","retained_files","qualification"])
 need(same(j("oldMI")[key],MI[key]),"unchanged M source/domain/tool "+key);
need(same(MI.final_source.input,p("sourceI"))&&same(QI.final_source_input,p("sourceI")),"whole final SOURCE input authority unchanged");
for(const key of ["program","input","derivation","ready"])need(same(constant(r("newQ"),"FINAL_SOURCE_"+key.toUpperCase()),MI.final_source[key]),"complete final SOURCE "+key);
need(same(FI.source82,MI.source82_before)&&same(FI.client14,MI.client14)&&Object.keys(FI.source82).length===82&&Object.keys(FI.client14).length===14,"complete source82/client14 descriptors unchanged");
need(same(MI.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068}),"unchanged actual4397 census");
need(BI.process_seconds===600&&BI.stage_rows.length===9&&same(BI.stage_rows.map(x=>x.name),["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round","shared-ua-entry"]),"nine actual stages and original600");
need(same(BI.stage_rows[8].program,MI.final_source.program)&&same(BI.stage_rows[8].input,MI.final_source.input)&&same(BI.stage_rows[8].ready,MI.final_source.ready),"actual index8 shared SOURCE");

function union(groups,label){
 const map=new Map();for(const group of groups)for(const pin of group){
  validPin(pin,label+" descriptor");const prior=map.get(pin.path);
  need(!prior||same(prior,pin),label+" exact duplicate "+pin.path);map.set(pin.path,pin);
 }
 return [...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
}
const extra=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].map(k=>QI[k]);
const expectedQ=union([j("donorQI").files,MI.files,BI.files,FI.files,extra,[p("newM"),p("newMI"),p("newQ")]],"Q");
need(same(expectedQ,QI.files),"independently reconstructed full Q runtime union");
const expectedW=union([j("donorWI").files,QI.files,[WI.previous_observing_workflow,WI.previous_observing_preflight,WI.previous_observing_workflow_input],Object.values(WI.programs),[p("newQI")]],"outer");
need(same(expectedW,WI.files),"independently reconstructed full outer union");
function census(I,label){
 const c={file_count:I.files.length,python_count:I.files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:I.files.reduce((n,p)=>n+p.bytes,0)};
 need(same(c,{file_count:I.file_count,python_count:I.python_count,full_file_bytes:I.full_file_bytes}),label+" complete census");
 need(same(I.files.map(p=>p.path),[...new Set(I.files.map(p=>p.path))].sort()),label+" sorted unique paths");return c;
}
const qCensus=census(QI,"Q"),wCensus=census(WI,"outer");
need(same(qCensus,{file_count:877,python_count:131,full_file_bytes:103609001})&&same(wCensus,{file_count:900,python_count:148,full_file_bytes:104544737}),"both actual runtime descriptor censuses");
function changes(before,after){
 const b=new Map(before.map(p=>[p.path,p])),a=new Map(after.map(p=>[p.path,p]));
 return {removed:before.filter(p=>!a.has(p.path)),added:after.filter(p=>!b.has(p.path)),replaced:after.filter(p=>b.has(p.path)&&!same(b.get(p.path),p)).map(p=>({before:b.get(p.path),after:p})),unchanged:after.filter(p=>b.has(p.path)&&same(b.get(p.path),p)).length};
}
const qDelta=changes(oldQI.files,QI.files),wDelta=changes(oldWI.files,WI.files);
need(same(qDelta,QD.runtime_union.changes)&&same(qCensus,QD.runtime_union.after),"complete Q declared runtime delta");
need(same(wDelta,WD.runtime_union.changes)&&same(wCensus,WD.runtime_union.after),"complete outer declared runtime delta");
need(qDelta.removed.length===3&&qDelta.added.length===4&&qDelta.replaced.length===2&&qDelta.unchanged===871,"only explicit Q runtime delta");
need(wDelta.removed.length===6&&wDelta.added.length===7&&wDelta.replaced.length===2&&wDelta.unchanged===891,"only explicit outer runtime delta");
need(same(QI.limits,oldQI.limits)&&same(QI.limits,MI.original14_limits)&&Object.keys(QI.limits).length===14,"all14 original limits");
need(same(QI.unchanged_original_objects,oldQI.unchanged_original_objects)&&Object.keys(QI.unchanged_original_objects).length===23,"all original23 complete object expectations unchanged");
need(same(QI.build_scope,oldQI.build_scope)&&QI.build_scope.units===64&&QI.build_scope.tool_processes_per_build===65&&QI.build_scope.products_per_build===68,"whole64/65/68 build scope unchanged");
for(const key of ["compiler","linker","retained_commit","retained_tree","retained_files"])need(same(QI[key],oldQI[key]),"original Q tool/retained "+key);
for(const key of ["emission_roles","priority_roles","required_success_whole_roles","actual_context","post_capture","component_derivation","retained_files","retained_commit","retained_tree","qualification","build_scope","source_provider","source_runtime","console_bytes","phase_seconds","controller_seconds","execution_step_minutes","job_minutes","job"])
 need(same(WI[key],oldWI[key]),"unchanged whole outer "+key);
need(WI.emission_roles.length===536&&new Set(WI.emission_roles.map(x=>x.role)).size===536&&WI.priority_roles.length===209&&new Set(WI.priority_roles).size===209&&WI.required_success_whole_roles.length===25,"536/209/25 actual distinct evidence roles");
need(WI.retained_files.length===68&&same(WI.retained_files,QI.retained_files)&&same(WI.retained_files,MI.retained_files),"complete retained68 equality");
need(WI.console_bytes===(2<<20)&&WI.file_count+2===902,"fixed console and current path population");
for(const role of ["newW","newPF"]){
 need(same(constant(r(role),"ADDED_ROLES"),WI.emission_roles.slice(508)),role+" actual appended role order");
 need(same(constant(r(role),"ADDED_PRIORITIES"),WI.priority_roles.slice(181)),role+" actual appended priority order");
 need(same(constant(r(role),"ADDED_REQUIRED"),WI.required_success_whole_roles.slice(23)),role+" exact required appended roles");
}
const emptyFiles=WI.files.filter(p=>p.bytes===0);
need(emptyFiles.length===2&&emptyFiles.every(p=>same(id(p),empty)),"two real exact empty fixtures");
for(const pin of emptyFiles)need(oldWI.files.some(x=>same(x,pin)),"preserved original empty fixture "+pin.path);
need(same(QI.budget,oldQI.budget)&&same(WI.budget,oldWI.budget)&&same(QI.budget,WI.budget)&&same(WI.budget,YD.budget),"all complete original budgets identical");
const budget=WI.budget;
for(const [key,value] of Object.entries({phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,independent_complete_reader_seconds:600,new_combined_parent_envelope_seconds:12424,outer_shell_timeout_seconds:12514,outer_shell_kill_after_seconds:30,additional_final_SOURCE_batch_run_seconds:600,additional_final_SOURCE_batch_read_seconds:600,builder_seconds_each:330,tool_seconds_each:120,explicit_supervisor_wait_seconds_all_phases_conservative:496,remaining_run_validation_io_margin_after_explicit_waits_seconds:528,total_step_minutes:247,job_minutes:249}))
 need(budget[key]===value,"original fixed budget "+key);
need(same(budget.step_minutes,[10,10,1,5,211,5,5])&&budget.actual_runtime_pending===true&&budget.actual_duration_pending===true,"exact step caps and unmeasured duration declarations");
const defs={};for(const role of ["newQ","newW","newPF","newM","batch"])defs[role]=Object.fromEntries(completePythonDefinitions(r(role)).map(x=>[x.name,x.body]));
const guards=[
 ["newQ","bootstrap","binding = M.bind(repository, repository / MATERIALIZER_INPUT[\"path\"],\n                     MATERIALIZER_INPUT[\"sha256\"], retained_root)","actual four-argument M binding"],
 ["newQ","bootstrap","require(len(binding) == 8","actual eight-slot M binding"],
 ["newM","bind","return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]","actual eight M return fields"],
 ["newM","parent_source","batch.read_source(batch_binding, parent_output,\n                                   parent_output / \"source-cascade\")","independent actual Batch reader"],
 ["newM","parent_source","parent_output / \"source-cascade\", 8)","actual final checked_read8"],
 ["newQ","source_state","M.read_source(*binding, output, output / \"observing-source\")","actual ten-argument M reader"],
 ["newQ","source_state","binding[4][4][8][0]","final status bound to actual index8"],
 ["newQ","run","admitted = M.run_source(*binding, output, output / \"observing-source\")","complete admission run"],
 ["newQ","run","independently_read = M.read_source(*binding, output, output / \"observing-source\")","complete independent admission read"],
 ["newQ","run","require(P.same(admitted, independently_read)","complete before-cold admission equality"],
 ["newQ","commands","SOURCE_BATCH[\"path\"]","actual Batch executable path"],
 ["newQ","commands","SOURCE_BATCH_INPUT[\"sha256\"]","actual Batch SHA argument"],
 ["newQ","commands","\"source-batch-read\"","independent Batch read phase"],
 ["newQ","read_complete","raw == P.encode(result) and P.same(P.decode(raw), result)","independent whole Q bytes/value recomputation"],
 ["newQ","calculate","P.observed_terminal(","all actual phase terminal receipts"],
 ["newQ","calculate","verify_cold(P.api(), custody, C, output / \"observing-source/source82\"","actual observing cold root"],
 ["newW","child_command","\"--input-sha256\", COLD_INPUT[\"sha256\"]","actual outer to Q SHA"],
 ["newW","run_workflow","for phase in (\"run\", \"read\")","actual independent process order"],
 ["newW","run_workflow","P.same(reports[0], reports[1])","whole run/read stopped equality"],
 ["newW","supervise_workflow","P.stopped(P.api(), custody, O, directory, argv, CONTROLLER_SECONDS","complete original stopped controller"],
 ["newPF","main","need(len(sys.argv) == 5","actual four preflight arguments"],
 ["newPF","main","and sys.flags.no_site and sys.dont_write_bytecode","actual isolated/no-site context"],
 ["newPF","main","for pin in rows:","whole actual preflight read loop"],
 ["newPF","main","0 <= pin[\"bytes\"]","exact empty fixture admission remains"],
 ["batch","main","with deadline():","original actual Batch deadline context"],
 ["batch","main","unit_parse_reuse=result[\"report\"][\"value\"][\"unit_parse_reuse\"]","actual static parse policy disclosure"],
 ["newM","calculate","A.check_sources(\n        B0, R, original_root, originals)","first physical SOURCE gate"],
 ["newM","calculate","A.check_sources(\n        B1, R, source, observing)","second physical SOURCE gate"],
 ["newM","calculate","O.admit_original_object_domain(","actual full O domain admission"]
];
for(const [role,name,part,label]of guards)need(defs[role][name].includes(part),label);
need(defs.batch.deadline.startsWith("@contextlib.contextmanager\n"),"actual deadline decorator and with relationship");
need(defs.newQ.run.indexOf("if label == STAGES[0]:")<defs.newQ.run.indexOf("admitted = M.run_source")&&defs.newQ.run.indexOf("independently_read = M.read_source")<defs.newQ.run.indexOf("receipt = P.run_process"),"run plus independent admission before actual first cold process");

const wfPath=p("yaml").path,NS="continuation/main64_source_batch_parse_reuse_v1/outer-source-adapter-v1/";
need(wfPath===p("template").path&&wfPath===".github/workflows/hia-main4396-observing-source-two-cold.yml","same actual workflow path");
need(same(YD.original_workflow,p("template"))&&same(YD.original_input,p("templateWI"))&&same(YD.original_preflight,p("templatePF"))&&same(YD.successor_input,p("newWI"))&&same(YD.successor_preflight,p("newPF"))&&same(YD.after_workflow,p("yaml")),"whole actual YAML authorities");
const oldNS='const NS="continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/";',newNS='const NS="'+NS+'";';
need(occurrence(r("oldDeriver"),oldNS)===1&&occurrence(r("deriver"),newNS)===1,"one actual deriver namespace literal");
need(r("oldDeriver").replace(oldNS,newNS)===r("deriver")&&r("deriver").replace(newNS,oldNS)===r("oldDeriver"),"complete namespace-only deriver forward/inverse");
need(r("deriver").includes('p.bytes>=0&&(p.bytes>0||equal(id(p),H.identity("")))'),"exact published zero-byte guard preserved");
const donor=j("templateWI");
const oldPaths=[...new Set([wfPath,p("templateWI").path,...donor.files.map(p=>p.path)])].sort();
const currentPaths=[...new Set([wfPath,p("newWI").path,...WI.files.map(p=>p.path)])].sort();
need(oldPaths.length===874&&currentPaths.length===902,"whole real old/new checkout populations");
const indent=raw=>{need(raw.endsWith("\n")&&!raw.includes("\r"),"whole LF Python source");return raw.slice(0,-1).split("\n").map(s=>"          "+s).join("\n")+"\n";};
const begin="<<'MAIN4396_PREFLIGHT'\n",end="          MAIN4396_PREFLIGHT\n";
const expectedEdits=[
 ["complete push path list","    paths:\n"+oldPaths.map(p=>"      - '"+p+"'\n").join("")+"  workflow_dispatch: {}\n","    paths:\n"+currentPaths.map(p=>"      - '"+p+"'\n").join("")+"  workflow_dispatch: {}\n",1],
 ["complete current sparse checkout","          sparse-checkout: |\n"+oldPaths.map(p=>"            "+p+"\n").join("")+"      - name: Checkout original detached retained source carrier\n","          sparse-checkout: |\n"+currentPaths.map(p=>"            "+p+"\n").join("")+"      - name: Checkout original detached retained source carrier\n",1],
 ["complete embedded preflight",begin+indent(r("templatePF"))+end,begin+indent(r("newPF"))+end,1],
 ["supervise and emit program path",donor.programs.workflow.path+" --mode ",WI.programs.workflow.path+" --mode ",2],
 ["three actual input path arguments",'"$PWD/'+p("templateWI").path+'"','"$PWD/'+p("newWI").path+'"',3],
 ["preflight actual whole input SHA256 argument",'"'+p("templateWI").sha256+'" "$MAIN4396_COLD_SCOPE" ','"'+p("newWI").sha256+'" "$MAIN4396_COLD_SCOPE" ',1],
 ["supervise and emit actual whole input SHA256 arguments",'--input-sha256 "'+p("templateWI").sha256+'" --scope ','--input-sha256 "'+p("newWI").sha256+'" --scope ',2],
 ["display name","name: Exact main4396 observing SOURCE and two64-object cold builds\n","name: Exact shared-entry main4397 SOURCE and two64-object cold builds\n",1],
 ["current checkout step label","      - name: Checkout every fixed main4396 SOURCE and cold input\n","      - name: Checkout every fixed shared-entry main4397 SOURCE and cold input\n",1]
];
need(expectedEdits.length===9&&YD.edits.length===9,"exact nine YAML change classes");
let forward=r("template"),reverse=r("yaml");
for(let i=0;i<expectedEdits.length;i++){
 const [label,before,after,n]=expectedEdits[i],record=YD.edits[i];
 need(same(record,{label,before,after,occurrences:n,before_identity:H.identity(before),after_identity:H.identity(after)}),"independent complete change "+label);
 need(occurrence(forward,before)===n,"exact forward occurrence "+label);forward=forward.split(before).join(after);
}
for(const [label,before,after,n]of expectedEdits.slice().reverse()){
 need(occurrence(reverse,after)===n,"exact inverse occurrence "+label);reverse=reverse.split(after).join(before);
}
need(forward===r("yaml")&&reverse===r("template")&&same(H.identity(reverse),YD.whole_inverse),"actual complete YAML forward and original inverse");
need(same(YD.complete_checkout_paths,currentPaths),"all902 actual D checkout paths");
const aSet=new Set(currentPaths),bSet=new Set(oldPaths);
need(same(YD.added_checkout_paths,currentPaths.filter(p=>!bSet.has(p)))&&same(YD.removed_checkout_paths,oldPaths.filter(p=>!aSet.has(p))),"full actual added/removed path lists");
const actualCurrent=[...r("yaml").matchAll(/^            ([A-Za-z0-9_.\/-]+)$/gm)].map(x=>x[1]);
need(same(actualCurrent.slice(0,902),currentPaths)&&actualCurrent.length===970,"all actual902+68 checkout lines");
need(same(actualCurrent.slice(902),WI.retained_files.map(p=>p.path)),"all actual68 retained exact order");
const pfStart=r("yaml").indexOf(begin)+begin.length,pfEnd=r("yaml").indexOf(end,pfStart);
need(pfStart>=begin.length&&pfEnd>pfStart,"one actual preflight heredoc");
const embedded=r("yaml").slice(pfStart,pfEnd).split("\n").slice(0,-1).map(line=>{need(line.startsWith("          "),"exact preflight indentation");return line.slice(10);}).join("\n")+"\n";
need(embedded===r("newPF")&&same(H.identity(embedded),id(p("newPF"))),"entire embedded PF raw and3ID");
const outside=r("yaml").slice(0,pfStart)+r("yaml").slice(pfEnd);
need(occurrence(outside,p("newWI").sha256)===3&&occurrence(outside,p("templateWI").sha256)===0,"exact three actual SHA arguments outside full PF");
need(occurrence(outside,'"'+p("newWI").sha256+'" "$MAIN4396_COLD_SCOPE" ')===1&&occurrence(outside,'--input-sha256 "'+p("newWI").sha256+'" --scope ')===2,"actual positional and flag SHA argument sites");
need(occurrence(outside,'"$PWD/'+p("newWI").path+'"')===3&&occurrence(outside,WI.programs.workflow.path+" --mode ")===2,"all input/executable argument paths");
for(const text of [
 "concurrency:\n  group: hia-main64-final-source-two-cold-$"+"{{ github.ref }}-$"+"{{ github.sha }}\n  cancel-in-progress: false\n",
 "  main4396-source-cold:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 249\n",
 "          ref: fbacd3681ba12533e41ee1aba2cfc664490a526b\n",
 "          path: .main4396-source-cold-current\n",
 "          path: .main4396-source-cold-retained\n",
 "          timeout --signal=TERM --kill-after=30s 12514s /usr/bin/python3.12 -I -S -B \\\n",
 "          retention-days: 30\n","          persist-credentials: false\n"
])need(occurrence(outside,text)===occurrence(r("template"),text)&&occurrence(outside,text)>0,"protected actual fragment "+text.split("\n")[0]);
const timeouts=[...outside.matchAll(/^        timeout-minutes: (\d+)$/gm)].map(x=>+x[1]);
need(same(timeouts,budget.step_minutes)&&timeouts.reduce((a,b)=>a+b,0)===247,"all actual seven step deadlines");
need(YD.runtime_files===900&&YD.python_files===148&&YD.runtime_bytes===104544737&&YD.current_paths===902&&YD.retained_files===68&&YD.emission_roles===536&&YD.priority_roles===209&&YD.required_success_roles===25&&YD.console_bytes===2097152,"whole YAML bound census and evidence fields");
need(same(YD.source_scope,WI.build_scope)&&YD.source_profile===WI.profile&&YD.job===WI.job&&YD.retained_commit===WI.retained_commit&&YD.retained_tree===WI.retained_tree,"complete actual YAML source and context domain");
need(Object.values(YD.qualification).every(x=>x===false),"no YAML execution qualification");
const derive=Function("return "+r("deriver"))();
const derived=derive(records.template,records.templateWI,records.templatePF,records.newWI,records.newPF,H);
need(derived.workflow_raw===r("yaml")&&encode(derived.derivation)===r("yamlD"),"new small actual derivation full outputs equal");
return {
 schema:"heptatorch.parse-reuse-cold-and-workflow.independent-interface-review.v1",
 status:"PASS_FINITE_STATIC_BINDING_AND_ACTUAL_WORKFLOW_REVIEW",
 reviewer:"native_activation",
 independence:{adjacent_materializer_author:true,earlier_batch_binding_author:true,scope:"Independent review of source33 Q/outer/preflight binding and root actual YAML, not independent review of my adjacent M implementation."},
 whole_read:{files:whole.length,bytes:whole.reduce((n,x)=>n+x.pin.bytes,0),inputs:whole},
 checks,
 program_binding:{header_edits:11,per_program:[5,3,3],whole_forward_inverse:true,complete_original_top_level_functions:40,complete_definitions:functions},
 input_binding:{Q_whole_field_edits:9,outer_whole_field_edits:6,whole_JSON_byte_forward_inverse:true,Q_runtime:qCensus,outer_runtime:wCensus,Q_runtime_delta:qDelta,outer_runtime_delta:wDelta,empty_files:emptyFiles,complete900_runtime_bodies_read:false},
 actual_interfaces:{Q_to_M:{bind_arguments:4,binding_slots:8,run_read_arguments:10},M_to_batch:{binding_slots:5,run_read_arguments:3,final_index:8,final_stage:"shared-ua-entry"},batch_stage_arguments:[13,14,15,16,17,18,19,20,21],source82:82,client14:14,units:64,processes_per_cold:65,products_per_cold:68,original_object_expectations:23,original14_limits_unchanged:true,complete_final_SOURCE_identity_unchanged:true,admission_run_and_independent_read_before_first_cold:true,whole_stopped_run_read_and_report_byte_value_gates_unchanged:true,actual_batch_static_policy_disclosed:true},
 workflow:{workflow:p("yaml"),derivation:p("yamlD"),deriver:p("deriver"),deriver_namespace_only_inverse:true,complete_nine_change_classes:expectedEdits.map(([label,before,after,occurrences])=>({label,occurrences,before:H.identity(before),after:H.identity(after)})),complete_whole_forward_inverse:true,new_actual_deriver_outputs_byte_equal:true,current_paths:902,retained_paths:68,complete_current_paths:currentPaths,actual_input_SHA_arguments:3,embedded_preflight:p("newPF"),original_job:WI.job,roles:536,priorities:209,required_success_whole:25,console_bytes:2097152,budget},
 conclusion:{definite_interface_blocker_found:false,scope:"Full fixed small programs, all declared descriptors and complete derivations, actual parameter/header/namespace/root/report/stop/YAML relations.",runtime_scope:"Descriptor review does not replace execution-time whole input reads. Every original fresh physical read and complete independent recomputation remains in the unchanged functions.",duration_scope:"600-second SOURCE and all16 process phases remain unchanged. Parse reuse performance, memory and cold execution are not established by this static review.",not_performed:["CPython execution","HIA compilation or linking","native or numerical cases","complete900 runtime body replay","closed reviewer replay","Actions/log/artifact access","ref update or workflow activation"],qualification_transferred:false}
};
}
