return async function reviewPrivateImportPower(IO,H){
'use strict';
const READS=[
  {
    "role": "D",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/complete-authority-derivation.json",
      "blob_sha": "63548dc4d4ced8fa7bec5e763ca2ab14e6ddd3c3",
      "bytes": 604619,
      "sha256": "f90c446e4c1360a61143ee1077bb056713ccbb59934519ff61207f12578074d2"
    }
  },
  {
    "role": "FI",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json",
      "blob_sha": "4d797f0897fc42d0492a9ed71e504908beb84063",
      "bytes": 69253,
      "sha256": "e78f3d75598ab20b537a748550c72a9c717f8dee67b4a13627df9ebf26788bd2"
    }
  },
  {
    "role": "CW",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/workflow-input.json",
      "blob_sha": "f342896a420e16daf2e56a642474a0a4e0e9b80a",
      "bytes": 85136,
      "sha256": "2faf5d22df2f160f46d582003f4930dab0669278aee5c42b8ea135312dc581a9"
    }
  },
  {
    "role": "AW",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow-input.json",
      "blob_sha": "f25171de922b1f9c2135f8a94c332aa3de2ab04e",
      "bytes": 169823,
      "sha256": "a3ebc8d61aa43a5db7a85faa6a7a0478e54320907a68175cee7f62b5418a2182"
    }
  },
  {
    "role": "old_support",
    "pin": {
      "blob_sha": "4265ae9aa113757171ef61e9669bde934b8c69e9",
      "bytes": 23518,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/support.py",
      "sha256": "ba26a3c2e670f896a5c8ebdda69e5aae10ecfd849a3bb76bb0b08cd0f05c382e"
    }
  },
  {
    "role": "support",
    "pin": {
      "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
      "bytes": 23528,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
      "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
    }
  },
  {
    "role": "old_native",
    "pin": {
      "blob_sha": "08b08eb07be66ec1f6868f019b12433fd3b47146",
      "bytes": 30755,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/native_power.py",
      "sha256": "3117b063fae6454a747caebeaac73f61aab3eb6921c54dc5484896271819e239"
    }
  },
  {
    "role": "native",
    "pin": {
      "blob_sha": "fa61e2621448185812603949fa67a1d0b6587f7a",
      "bytes": 30760,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/native_power.py",
      "sha256": "e48ced18fe732d88cba4840effb6a311224dbfc5b2872fdbdba673bb605054f4"
    }
  },
  {
    "role": "old_reference",
    "pin": {
      "blob_sha": "bbebe429fe14fc7cb5fead53b9cdba4d7d9f86da",
      "bytes": 15568,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/reference_power.py",
      "sha256": "b0926815cf655f51a27861abc51f5e2d9001b56e8825af61b6a5dcea25ce2c52"
    }
  },
  {
    "role": "reference",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/reference_power.py",
      "blob_sha": "a878709be6fb692512f4dd76bcdd528099d659ec",
      "bytes": 15997,
      "sha256": "e95e09b9c0aa5270244d61e969762f2b2742752444317c7f59e7c40fe0541cf8"
    }
  },
  {
    "role": "old_runner",
    "pin": {
      "blob_sha": "e9fb6f1dcf399bd08e081a01e52149f8400cbf85",
      "bytes": 29489,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/run_functional.py",
      "sha256": "896195aa8357ab529ecacbf00122ddb5eaa382c8af1b59def565b62329af50c2"
    }
  },
  {
    "role": "runner",
    "pin": {
      "blob_sha": "b51672a18c278ef685ebea07442e3206b3eddb62",
      "bytes": 29494,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/run_functional.py",
      "sha256": "60db4dad57089c8a6e3ecd4c1ab66dc90fc69c608f061b84532092ffa4fd3992"
    }
  },
  {
    "role": "old_preflight",
    "pin": {
      "blob_sha": "b9374192661c09b2e1605d58c2d8f1ff5aec2cf9",
      "bytes": 5465,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/preflight.py",
      "sha256": "a4fa593424cf1a8c89b5314af685b7c53fd90e76d5ba8c887c81871ec0e5d16a"
    }
  },
  {
    "role": "preflight",
    "pin": {
      "blob_sha": "653ff6b9a27787e2f0075b03b262c440108cc365",
      "bytes": 5470,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/preflight.py",
      "sha256": "c0b36e63df34f39834d1301cc6d6ddd1e358d8ceb10b1444809edb23396e47e2"
    }
  },
  {
    "role": "old_controller",
    "pin": {
      "blob_sha": "6d15e6d72cfd001f750c0f26c27034e9ecdc6424",
      "bytes": 42156,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/controller.py",
      "sha256": "ed400b2074a1d12fb3a7b29d742446be8de8142478f6dcbf3a35fc65be3b4d80"
    }
  },
  {
    "role": "controller",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/controller.py",
      "blob_sha": "cf23bf3c77c5ae81af89c653121ebc8156706986",
      "bytes": 42200,
      "sha256": "a4ce6d14c224acfbe1886162b3e85e33c6c16793ca3f6eace641039d1b498a72"
    }
  },
  {
    "role": "old_controllerPreflight",
    "pin": {
      "blob_sha": "28a3421ad56906a336df00196672ff2b5b3c5733",
      "bytes": 8614,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/preflight.py",
      "sha256": "568a664455df8713e578fe5c1ff50322b3dc45de82d83a4299babe54eb1ad3f8"
    }
  },
  {
    "role": "controllerPreflight",
    "pin": {
      "blob_sha": "6f550d08383a9ca2c91c5405225fa9de1003c26d",
      "bytes": 8619,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/preflight.py",
      "sha256": "9c5da314a249b34134368561a5afc0d3baa248ab755300eb9a8535bef031ff42"
    }
  },
  {
    "role": "old_actions",
    "pin": {
      "blob_sha": "c75823688890edd1f89f3a362428cb267b4028a0",
      "bytes": 46425,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-actions-v1/workflow.py",
      "sha256": "94eaaafe756bf02f1e9c1f1505f2d0cd0a4a4c05173bf0fea456efcc104753a7"
    }
  },
  {
    "role": "actions",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-actions-v1/workflow.py",
      "blob_sha": "e4481dd499688c47202750f185f195f7d98e5faa",
      "bytes": 46488,
      "sha256": "567bba420e59feb388452cc7d26c7aeb4cb0633bc7c231abc941010299a36c8a"
    }
  },
  {
    "role": "old_functionalInput",
    "pin": {
      "blob_sha": "95e797fdc76dd47fd6ecee7bdffb89de23d51ffb",
      "bytes": 63438,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-functional-v1/functional-input.json",
      "sha256": "4445fc86dfabb18cd4e06660bb87acb2f6b942b6c463406b94401ce96634805d"
    }
  },
  {
    "role": "old_controllerInput",
    "pin": {
      "blob_sha": "a022fe3406032fa7ba6bee84a7b2058f12d2c33a",
      "bytes": 78764,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/workflow-input.json",
      "sha256": "46d9f3add0d06339d3c739b9735d5dc2390efd4514d9c7b2983920a665d5532d"
    }
  },
  {
    "role": "old_actionsInput",
    "pin": {
      "blob_sha": "8eaed7214e40b606e4a0bcc82d1cd416cfd55da7",
      "bytes": 161120,
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-actions-v1/workflow-input.json",
      "sha256": "c7208d0e9d40300317e5fde64df2e73d1686644a6c83589fe573baaf1bde1668"
    }
  },
  {
    "role": "consumer_input",
    "pin": {
      "blob_sha": "dd2faa43470f90edf634f1100146e6b63f27bf53",
      "bytes": 13035,
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/input.json",
      "sha256": "e5ec9a002c4bcf4e8a1515b03052963e1d233ebd393bbcccf49c4f6923aaf61f"
    }
  },
  {
    "role": "acquisition_input",
    "pin": {
      "blob_sha": "61c5590198b542b6988e669bf218c2ff1d4cacbe",
      "bytes": 15158,
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/input.json",
      "sha256": "90319520d378a88c48669786c318e33577c756f65aaf29a68902319e10a4756b"
    }
  },
  {
    "role": "producer_program",
    "pin": {
      "blob_sha": "d649840933d8334e7faee9e35b6328d4d2ea5978",
      "bytes": 72722,
      "path": "continuation/pytorch_private_import_origin_oracle_v1/build_oracle.py",
      "sha256": "d578511f95d93903218a09298bc5d1b76b6658446a64666657658d107a29d24c"
    }
  },
  {
    "role": "producer_input",
    "pin": {
      "blob_sha": "411ce82094d1bba20a6b6cadcca00aa598fc5cc4",
      "bytes": 27713,
      "path": "continuation/pytorch_private_import_origin_oracle_v1/input.json",
      "sha256": "541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a"
    }
  },
  {
    "role": "old_producer",
    "pin": {
      "blob_sha": "fd281d6120bc6d1636e25057a0edc35e6e5d162f",
      "bytes": 69026,
      "path": "continuation/pytorch_canonical_wheel_metadata_oracle_v1/build_oracle.py",
      "sha256": "5ab07c2f8cac2978958033ca3e576155000efbe0e90506e202b36a1ee528a7c6"
    }
  },
  {
    "role": "consumer",
    "pin": {
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/consume_oracle.py",
      "blob_sha": "8e2f00a3b96960d4c5bd74cbebd21f9613371277",
      "bytes": 41088,
      "sha256": "1703b4eeae1452ec9ffbebdae4b951fee16c7aba7128ebe0a195702de26ff00f"
    }
  },
  {
    "role": "common",
    "pin": {
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/common.py",
      "blob_sha": "25b4e00a48eea22b06d83030c3d609793e1d5f9a",
      "bytes": 16402,
      "sha256": "6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"
    }
  },
  {
    "role": "acq_support",
    "pin": {
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py",
      "blob_sha": "0e5f964a3a935ea19208a85c2ca2565df7a9950b",
      "bytes": 28089,
      "sha256": "837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"
    }
  },
  {
    "role": "acquire",
    "pin": {
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/acquire_artifact.py",
      "blob_sha": "23007bbddf6f9f324a0317550024c13c0d14eeb0",
      "bytes": 24476,
      "sha256": "f150bd6fab0800bf359d92b6ce518950d974b582b2100d7d602745744af10b4c"
    }
  },
  {
    "role": "checkout",
    "pin": {
      "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/checkout_producer.py",
      "blob_sha": "ed62d1a272e52f948b6f4a63a781e262977dc5ae",
      "bytes": 18939,
      "sha256": "f16aba142058b509603bb5b857b2441685d943c029c79fa976de5eb93ccc2a79"
    }
  },
  {
    "role": "yaml",
    "pin": {
      "path": ".github/workflows/hia-i64-power-portable-root-seed-native.yml",
      "blob_sha": "c562fc74d99d5152e2692967f1e8c93dd46bf667",
      "bytes": 30640,
      "sha256": "f4ba1cc0f032e337a503ccfc57941a8633363c4c9c263626f7877ecc0df36d2b"
    }
  },
  {
    "role": "yamlD",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-yaml-v1/complete-workflow-derivation.json",
      "blob_sha": "8222c1f7322a739e9d4c9f8de0c80a5a1bfc583f",
      "bytes": 122074,
      "sha256": "cad9f480e72a14a3a5c72c796f116fe3be9368c96023d17793c09a402ea40fad"
    }
  },
  {
    "role": "old_yaml",
    "pin": {
      "path": ".github/workflows/hia-i64-power-portable-root-seed-native.yml",
      "blob_sha": "08d85f97d14a438259b6dbc1ee4248793c796b0e",
      "bytes": 28002,
      "sha256": "28b66dd061874bc34cdd9f6d063f998ab4917dd00548f18375474492233ee3c4"
    }
  },
  {
    "role": "probe",
    "pin": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/probe_oracle.py",
      "blob_sha": "ba97397e078780006005dcb1ecfd90f7d44bac8d",
      "bytes": 12002,
      "sha256": "4134cc1c5595fbad6fdd393d6f00199587cc7cdd44c63f392da591b132917c28"
    }
  },
  {
    "role": "upstream_init",
    "pin": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/__init__.py",
      "blob_sha": "c2b2908922116f997b7dfeb92f0fdd8e18bf1a6d",
      "bytes": 133486,
      "sha256": "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
    }
  },
  {
    "role": "upstream_classes",
    "pin": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/_classes.py",
      "blob_sha": "a811c7c30be612bf0a89e5c8a5473e9d54d02ba3",
      "bytes": 1786,
      "sha256": "0db3dc302e28fd085065ea2883ce33fa4af406b9fd1439f2a431f053e9a764b9"
    }
  },
  {
    "role": "upstream_ops",
    "pin": {
      "path": "continuation/pytorch_private_import_origin_oracle_v1/upstream/torch/_ops.py",
      "blob_sha": "481846f08673facc383ec003294d8cfc40c428c9",
      "bytes": 67363,
      "sha256": "55e4d9a86949d4960649283a43d2a09e20340f7d5fd8e83621646be5806cd72a"
    }
  },
  {
    "role": "middle_reference",
    "pin": {
      "blob_sha": "e33bd35280b4265d15ddbd9ab605870f9450b310",
      "bytes": 15573,
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/before-private-origin-scan-v1/functional/reference_power.py",
      "sha256": "efa57cc2bbaeb6e5f20eb2ca11324d333298a29ad2229d9355493042aabbaebb"
    }
  },
  {
    "role": "ready",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/READY-source-successor.json",
      "blob_sha": "b01065b06d88c6916b39a32472ee48bceae64161",
      "bytes": 201856,
      "sha256": "b0e0d765d1db670377ceae0a3ba9ce41b137b3b3ced973f44f1568fa51df8ec9"
    }
  },
  {
    "role": "middle_yaml",
    "pin": {
      "path": "continuation/i64_tensor_power_v1/portable-private-import-yaml-v1/intermediate/workflow.yml",
      "blob_sha": "186fd11b461b6767e0637bdd7040ee6021becc18",
      "bytes": 30640,
      "sha256": "fc42a969817d0d0ba35f5507ea8caad441470fe4644f791e3965984418a6a85e"
    }
  }
];
let checks=0;
const need=(ok,message)=>{checks++;if(!ok)throw new Error("Private-import Power limited peer: "+message);};
const canonical=v=>v!==null&&typeof v==="object"?(Array.isArray(v)?v.map(canonical):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]))):v;
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const equal=(a,b,message)=>need(same(a,b),message);
const enc=v=>JSON.stringify(canonical(v),null,2)+"\n";
const encOrdered=v=>JSON.stringify(v,null,2)+"\n";
const raw={},pins={},whole_reads=[];
for(let at=0;at<READS.length;at+=4){
 const batch=READS.slice(at,at+4),results=await Promise.allSettled(batch.map(row=>IO.read(row.pin)));
 for(let j=0;j<batch.length;j++){
  const row=batch[j],result=results[j];
  need(result.status==="fulfilled","selected whole read "+row.role);
  const body=result.value;need(typeof body==="string","whole UTF8 "+row.role);
  equal(H.identity(body),{blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256},"all three complete identities "+row.role);
  need(!Object.hasOwn(raw,row.role),"unique selected role "+row.role);
  raw[row.role]=body;pins[row.role]=row.pin;whole_reads.push({role:row.role,...row.pin});
 }
}
function json(role){
 const body=raw[role];need(typeof body==="string","JSON selected whole "+role);
 const unquoted=body.replace(/"(?:\\.|[^"\\])*"/g,'""');
 for(const m of unquoted.matchAll(/-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/g)){
  if(/^-?\d+$/.test(m[0]))need(Number.isSafeInteger(Number(m[0])),"safe exact descriptor integer "+role);
 }
 return JSON.parse(body);
}
function definitions(body){
 const m=[...body.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};
 for(let i=0;i<m.length;i++){
  const end=i+1<m.length?m[i+1].index:body.indexOf("\nif __name__",m[i].index);
  need(!Object.hasOwn(out,m[i][1]),"unique Python definition "+m[i][1]);
  out[m[i][1]]=body.slice(m[i].index,end<0?body.length:end).trimEnd()+"\n";
 }
 return out;
}
function assigned(body,name){
 const rawJson=new RegExp("^"+name+" = json\\.loads\\(r'''([\\s\\S]*?)'''\\)","m").exec(body);
 if(rawJson)return JSON.parse(rawJson[1]);
 const token="\n"+name+" = ",start=body.indexOf(token);
 need(start>=0&&body.indexOf(token,start+1)<0,"one fixed literal "+name);
 let i=start+token.length,quote=false,escape=false,depth=0,end=i;
 for(;end<body.length;end++){
  const c=body[end];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;continue;}
  if(c==='"'){quote=true;continue;}if(c==="{"||c==="[")depth++;if(c==="}"||c==="]")depth--;
  if((c==="\n"&&depth===0)||(depth===0&&(c==="}"||c==="]"))){if(c!=="\n")end++;break;}
 }
 return JSON.parse(body.slice(i,end));
}
function contains(body,fragment,message){need(body.includes(fragment),message);}
function absent(body,fragment,message){need(!body.includes(fragment),message);}
function count(body,fragment){need(fragment.length>0,"nonempty exact fragment");return body.split(fragment).length-1;}
function literalRoute(before,after,edits,label){
 let f=before;
 for(const [i,e]of edits.entries()){
  need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after,"real complete literal "+label+":"+i);
  equal(count(f,e.before),e.count,"exact forward count "+label+":"+i);
  for(let n=0;n<e.count;n++)f=f.replace(e.before,e.after);
 }
 need(f===after,"entire forward "+label);
 let b=after;
 for(const [i,e]of [...edits].reverse().entries()){
  equal(count(b,e.after),e.count,"exact inverse count "+label+":"+i);
  for(let n=0;n<e.count;n++)b=b.replace(e.after,e.before);
 }
 need(b===before,"entire inverse "+label);
 return {literal_groups:edits.length,before:H.identity(before),after:H.identity(after),whole_forward:true,whole_inverse:true};
}
function get(v,path){for(const key of path){need(v!==null&&typeof v==="object"&&Object.hasOwn(v,key),"real JSON path "+path.join("/"));v=v[key];}return v;}
function clone(v){return JSON.parse(JSON.stringify(v));}
function set(v,path,value){let p=v;for(const k of path.slice(0,-1))p=p[k];p[path[path.length-1]]=clone(value);}
function has(v,path){for(const key of path){if(v===null||typeof v!=="object"||!Object.hasOwn(v,key))return false;v=v[key];}return true;}
function remove(v,path){let p=v;for(const k of path.slice(0,-1))p=p[k];delete p[path[path.length-1]];}
function jsonRoute(before,after,ops,label){
 let f=clone(before);const paths=new Set;
 for(const e of ops){
  need(typeof e.before_exists==="boolean"&&typeof e.after_exists==="boolean","explicit field existence "+label);
  need(!paths.has(JSON.stringify(e.path)),"no duplicated field operation "+label);paths.add(JSON.stringify(e.path));
  equal(has(f,e.path),e.before_exists,"whole preimage field existence "+label);
  if(e.before_exists)equal(get(f,e.path),e.before,"complete JSON preimage "+label+":"+e.path.join("/"));
  if(e.after_exists)set(f,e.path,e.after);else remove(f,e.path);
 }
 equal(f,after,"whole JSON forward "+label);
 let b=clone(after);
 for(const e of [...ops].reverse()){
  equal(has(b,e.path),e.after_exists,"whole inverse field existence "+label);
  if(e.after_exists)equal(get(b,e.path),e.after,"whole JSON inverse preimage "+label);
  if(e.before_exists)set(b,e.path,e.before);else remove(b,e.path);
 }
 equal(b,before,"whole JSON inverse "+label);
 return {operations:ops.length,whole_forward:true,whole_inverse:true,forward:f,inverse:b};
}
function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function union(lists,label){
 const map=new Map;
 for(const list of lists)for(const p of list){
  equal(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"],"complete pin fields "+label);
  need(typeof p.path==="string"&&p.path&&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"relative descriptor "+label);
  need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete descriptor identities "+label);
  if(map.has(p.path))equal(map.get(p.path),p,"duplicate path whole equality "+label);
  map.set(p.path,p);
 }
 return [...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
}
function census(value,label,bytesKey="file_bytes",pyKey="python_count"){
 const rows=value.files;
 equal(rows.map(p=>p.path),[...new Set(rows.map(p=>p.path))].sort(),"unique sorted list "+label);
 equal(rows.length,value.file_count,"file census "+label);
 equal(rows.reduce((s,p)=>s+p.bytes,0),value[bytesKey],"byte census "+label);
 equal(rows.filter(p=>p.path.endsWith(".py")).length,value[pyKey],"Python census "+label);
 return {files:rows.length,python:rows.filter(p=>p.path.endsWith(".py")).length,bytes:rows.reduce((s,p)=>s+p.bytes,0)};
}

const D=json("D"),FI=json("FI"),CW=json("CW"),AW=json("AW");
const oldFI=json("old_functionalInput"),oldCW=json("old_controllerInput"),oldAW=json("old_actionsInput");
const CI=json("consumer_input"),AI=json("acquisition_input"),PI=json("producer_input");
const ds={},program_routes=[];
let top=0,unchangedTop=0,allDefinitions=0;
for(const route of D.program_routes){
 const r=route.role,b=raw["old_"+r],a=raw[r];
 equal(pins["old_"+r],route.before,"actual predecessor pin "+r);equal(pins[r],route.after,"actual successor pin "+r);
 const q=literalRoute(b,a,route.literals,r),bd=definitions(b),ad=definitions(a);
 equal(Object.keys(bd),Object.keys(ad),"all top-level names unchanged "+r);
 const changed=Object.keys(ad).filter(n=>ad[n]!==bd[n]);
 const allCount=[...a.matchAll(/^[ \t]*(?:def|class)\s+\w+/gm)].length;allDefinitions+=allCount;
 const declaration=D.definition_summary.find(row=>row.role===r);
 equal(allCount,declaration.all_definitions_including_nested,"complete nested definitions including class "+r);
 equal(changed,route.changed_definitions,"actual changed full definitions "+r);
 top+=Object.keys(ad).length;unchangedTop+=Object.keys(ad).length-changed.length;
 ds[r]=ad;
 program_routes.push({role:r,...q,top_level_definitions:Object.keys(ad).length,unchanged_top_level_definitions:Object.keys(ad).length-changed.length,changed_definitions:changed});
}
equal(top,D.exact_change_counts.top_level_definitions,"independent top-level definition census");
equal(allDefinitions,D.exact_change_counts.all_definitions_including_nested,"all function/class definition census");
equal(unchangedTop,D.exact_change_counts.unchanged_top_level_definitions,"whole unchanged definition census");
equal(program_routes.reduce((n,r)=>n+r.literal_groups,0),D.exact_change_counts.literal_operations,"literal groups census");
const inputMap={functionalInput:["old_functionalInput","FI"],controllerInput:["old_controllerInput","CW"],actionsInput:["old_actionsInput","AW"]};
const input_routes=[];
for(const r of D.input_routes){
 const [b,a]=inputMap[r.role];equal(pins[b],r.before,"input predecessor pin");equal(pins[a],r.after,"input successor pin");
 const v=jsonRoute(json(b),json(a),r.operations,r.role);
 need(enc(v.forward)===raw[a],"whole serialized forward input "+r.role);
 need(enc(v.inverse)===raw[b],"whole serialized inverse input "+r.role);
 input_routes.push({role:r.role,operations:v.operations,before:pins[b],after:pins[a],whole_forward:true,whole_inverse:true});
}
equal(input_routes.reduce((n,r)=>n+r.operations,0),D.exact_change_counts.JSON_field_operations,"JSON operations census");
const functionalProgramRoles=["support","native","reference","runner","preflight"];
const uf=union([oldFI.files,CI.files,[pins.consumer_input,FI.portable_consumer_ready],functionalProgramRoles.map(r=>pins[r])],"functional");
equal(uf,FI.files,"complete functional descriptor union");
const uc=union([oldCW.files,FI.files,[pins.FI,pins.controller,pins.controllerPreflight]],"controller");
equal(uc,CW.files,"complete controller descriptor union");
const ua=union([oldAW.files,CW.files,[pins.CW],AI.files,[pins.acquisition_input,pins.actions]],"actions");
equal(ua,AW.files,"complete Actions descriptor union");
const runtime={functional:census(FI,"functional","full_file_bytes"),controller:census(CW,"controller"),actions:census(AW,"actions")};
for(const [old,v,label]of [[oldFI,FI,"functional"],[oldCW,CW,"controller"],[oldAW,AW,"actions"]]){
 const by=new Map(v.files.map(p=>[p.path,p]));
 for(const p of old.files)equal(by.get(p.path),p,"full predecessor runtime descriptor retained "+label+":"+p.path);
 const dr=D.runtime_unions.find(r=>r.role==={functional:"functionalInput",controller:"controllerInput",actions:"actionsInput"}[label]);
 equal({files:v.file_count,python:v.python_count,bytes:v.full_file_bytes??v.file_bytes},{files:dr.after_count,python:dr.after_python_count,bytes:dr.after_bytes},"derived union declaration "+label);
}
for(const [input,label,roles]of [[FI,"functional",[...Object.values(FI.programs),...Object.values(FI.inputs),FI.cases,FI.portable_consumer_ready]],[CW,"controller",[...Object.values(CW.fixed),...Object.values(CW.programs)]],[AW,"actions",[...Object.values(AW.fixed),...Object.values(AW.programs)]]]){
 const by=new Map(input.files.map(p=>[p.path,p]));for(const p of roles)equal(by.get(p.path),p,"every exact execution role in runtime "+label+":"+p.path);
}
equal(FI.programs.oracle,CI.producer.program,"functional oracle is real current producer");
equal(FI.inputs.oracle,CI.producer.input,"functional input is real current producer input");
equal(CI.producer.program,pins.producer_program,"selected producer program identity");
equal(CI.producer.input,pins.producer_input,"selected producer input identity");
equal(CI.producer,AI.original_producer,"same complete producer across consumer/acquisition");
equal(FI.programs.portable_oracle,pins.consumer,"functional consumer exact");
equal(FI.inputs.portable_oracle,pins.consumer_input,"functional consumer input exact");
equal(FI.programs.portable_common,pins.common,"functional common exact");
equal(CW.fixed.common,pins.common,"controller common exact");
equal(AW.fixed.common,pins.common,"Actions common exact");
equal(CW.fixed.consumer,pins.consumer,"controller consumer exact");
equal(CW.fixed.consumer_input,pins.consumer_input,"controller consumer input exact");
equal(AW.fixed.acquisition_input,pins.acquisition_input,"Actions acquisition input exact");
equal(AW.fixed.acquisition_support,pins.acq_support,"Actions acquisition support exact");
equal(AW.fixed.acquire,pins.acquire,"Actions acquire exact");
equal(AW.fixed.producer_checkout,pins.checkout,"Actions producer checkout exact");
equal(AI.portable_input,pins.consumer_input,"acquisition uses current consumer input");
equal(assigned(raw.controller,"FIXED"),CW.fixed,"controller fixed dictionary");
equal(assigned(raw.actions,"FIXED"),AW.fixed,"Actions fixed dictionary");
for(const r of ["native","reference","runner"])equal(assigned(raw[r],"SUPPORT"),pins.support,"exact complete SUPPORT "+r);
for(const r of ["native","reference","runner","support","preflight"])equal(FI.programs[r],pins[r],"current functional program "+r);
equal(CW.fixed.collector,pins.runner,"controller calls current runner");
equal(CW.fixed.functional_input,pins.FI,"controller calls current complete FI");
equal(AW.fixed.controller,pins.controller,"Actions current controller");
equal(AW.fixed.preflight,pins.controllerPreflight,"Actions current controller preflight");
equal(AW.fixed.controller_input,pins.CW,"Actions current CW");
equal(AW.programs.workflow,pins.actions,"Actions current launcher");
const producerDefs=definitions(raw.producer_program),oldProducerDefs=definitions(raw.old_producer);
for(const n of ["file_fact","read_bytes"])need(producerDefs[n]===oldProducerDefs[n],"used physical helper whole preserved "+n);
const preservedFI=["budgets","case_count","cases","client14","dtype","forms","native_seconds","oracle_build_version","oracle_read_seconds","outer_seconds","overload","parent_source_profile_ready","primary_calls","profile","profile_read_seconds","read_seconds","reference_seconds","requires_grad","same_job","schema","scope","source_commit","source_contract_repair_ready","source_runtime"];
for(const k of preservedFI)equal(FI[k],oldFI[k],"unchanged original functional field "+k);
equal(FI.programs.profile,oldFI.programs.profile,"integrated86 producer unchanged");
equal(FI.inputs.profile,oldFI.inputs.profile,"integrated86 input unchanged");
equal(Object.keys(FI.client14).length,14,"all fourteen frozen clients");
equal([FI.case_count,FI.primary_calls,FI.forms],[37,111,["method","function","operator"]],"original finite public population");
equal(assigned(raw.support,"PROFILE"),assigned(raw.old_support,"PROFILE"),"integrated86 profile label");
equal(assigned(raw.support,"CASE_PROFILE"),assigned(raw.old_support,"CASE_PROFILE"),"original standalone case provenance label");
for(const k of ["retained_files","retained_commit","retained_tree","retained_file_count","retained_file_bytes"]){
 equal(CW[k],oldCW[k],"original controller retained "+k);equal(AW[k],oldAW[k],"original Actions retained "+k);equal(CW[k],AW[k],"same retained "+k);
}
equal(CW.retained_file_count,68,"exact retained68");
for(const k of ["branch_caps","phase_caps","controller_seconds","grace_seconds","budget","environment","original_functional_population"])equal(CW[k],oldCW[k],"original controller contract "+k);
for(const k of ["branch_caps","supervision_caps","outer_budget","budget","emission","job","schema"])equal(AW[k],oldAW[k],"original Actions contract "+k);
equal(AW.emission.roles.length,415,"all ordered emission roles");
equal(AW.emission.priorities.length,239,"all ordered priority roles");
equal(AW.emission.console_bytes,2*1024*1024,"unchanged shared console bound");
equal([FI.outer_seconds,FI.read_seconds,FI.oracle_read_seconds],[7800,4200,2400],"full original read budgets");
equal(FI.budgets.serial_run_explicit_seconds,2*2400+600+600+600+600,"all run components accounted");
equal(FI.budgets.serial_read_explicit_seconds,2400+600+600,"all read components accounted");
equal([FI.budgets.required_prior_portable_run_seconds,FI.budgets.required_prior_portable_initial_read_seconds],[4200,2400],"mandatory prior portable installation and initial independent read");
const B=AW.outer_budget;
equal(B.total_step_minutes,Object.values(B.step_minutes).reduce((a,b)=>a+b,0),"whole actual Actions minute sum");
equal([B.total_step_minutes,B.job_minutes],[359,360],"actual minute envelope remains359/360");
equal(AW.budget.total_step_minutes,357,"legacy controller ledger remains separate");
equal(B.explicit_acquisition_command_bound_seconds,B.initial_compile_seconds+B.initial_report_seconds+B.setup_seconds+B.acquisition_body_seconds+B.acquisition_final_report_seconds,"complete acquisition deadline arithmetic");
need(B.explicit_acquisition_command_bound_seconds+B.acquisition_step_remaining_seconds===B.actions_acquisition_seconds,"whole acquisition envelope1440");
equal(B.original_controller_seconds+B.original_controller_grace_seconds+B.controller_wrapper_setup_seconds+B.controller_step_remaining_seconds,B.actions_controller_seconds,"whole controller setup and cleanup envelope");

const commonDefs=definitions(raw.common),consumerDefs=definitions(raw.consumer),acqDefs=definitions(raw.acq_support),checkoutDefs=definitions(raw.checkout);
equal(CI.programs.common,pins.common,"consumer pins new common");equal(assigned(raw.acq_support,"COMMON"),pins.common,"acquisition pins new common");
equal(CI.programs.consumer,pins.consumer,"consumer input self program");
equal(CI.source_commit,FI.source_commit,"same exact frozen commit");equal(AI.original_source_commit,FI.source_commit,"acquisition exact frozen commit");
equal(CI.consumer_job,CW.environment.job,"real consumer job contract");equal(AI.consumer_job,CI.consumer_job,"acquisition current job");
equal(AW.job,CI.consumer_job,"Actions real job equals consumer");
contains(ds.support.bootstrap,'and A.same(portable["producer"]["program"], I["programs"]["oracle"])',"actual strict producer program equality");
contains(ds.support.bootstrap,'and A.same(portable["producer"]["input"], I["inputs"]["oracle"])',"actual strict producer input equality");
contains(ds.support.bootstrap,'bool(sys.flags.no_site) is (not site)',"actual caller site mode checked");
contains(ds.support.bootstrap,'and cases["profile"] == CASE_PROFILE',"original case provenance kept separate");
contains(ds.support.bootstrap,'and cases["expected_refusals"] == 0 and cases["scalar_grid_values"] == 437',"original successful recipes and scalar source grid");
contains(ds.support.profile_read,'profile=PROFILE',"explicit full profile reader keyword");
contains(ds.support.oracle_read,'P.read_installation(',"actual consumer reader invoked");
contains(consumerDefs.read_installation,'def read_installation(repository, input_path, input_sha256, origin_path, origin_sha256,',"consumer nine-parameter read signature");
contains(consumerDefs.read_installation,'producer_checkout, artifact_root, artifact_archive, output)',"consumer nine-parameter read tail");
contains(ds.support.oracle_read,'A.same(result, saved)',"whole independent initial readback equality");
contains(commonDefs.consumer_context,'sys.flags.no_site == 1',"real current consumer no-site requirement");
contains(commonDefs.consumer_context,'and job["GITHUB_JOB"] == spec["consumer_job"]',"real current job exact");
contains(commonDefs.consumer_context,'Path(os.environ["GITHUB_WORKSPACE"]).resolve() == root',"actual workspace exact");
contains(ds.runner.run,'with S.deadline(I["oracle_read_seconds"], "complete portable exact31a oracle before"):',"complete before oracle read deadline");
contains(ds.runner.run,'with S.deadline(I["oracle_read_seconds"], "complete portable exact31a oracle after"):',"complete after oracle read deadline");
contains(ds.runner.read_complete,'with S.deadline(I["oracle_read_seconds"], "whole stopped portable exact31a source oracle"):',"independent final full oracle read");
contains(ds.runner.run,'A.same(after, oracle)',"complete pre/post oracle equality");
contains(ds.runner.main,'with S.deadline(7800 if args.mode == "run" else 4200',"original functional run/read total deadlines");
contains(ds.runner.command_reference,'"-I", "-B"',"site-enabled actual reference command");
absent(ds.runner.command_reference,'"-S"',"reference command does not disable site");
contains(ds.runner.command_native,'"-I", "-S", "-B"',"native command actual no-site");
contains(ds.reference.main,'"reference", site=True)',"only reference explicitly site-enabled");
absent(raw.reference,"S.profile_read(","reference does not invoke strict profile reader");
absent(raw.reference,"read_installation(","reference does not call current consumer reader");
absent(raw.native,"site=True","native caller remains no-site");
absent(raw.runner,"site=True","parent bootstrap remains no-site");
contains(ds.runner.make_request,'identity_report_domain="current_portable_consumer"',"fresh installation identity domain explicit");
contains(ds.runner.make_request,'historical_producer_job=portable["producer_context"]',"historical producer context separate");
contains(ds.runner.paths,'consumer_context(',"parent real current context invoked");
contains(ds.controller.original_command,'str(paths["controller"] / "installation-readback.json")',"external initial full readback location");
contains(ds.controller.original_command,'"--origin-sha256", L["origin"]["sha256"], "--producer-checkout", L["producer_checkout"]',"complete producer/origin parameters unchanged");
contains(ds.controller.original_command,'"--artifact-root", L["artifact_root"], "--artifact-archive", L["artifact_archive"]',"whole archive and extracted tree forwarded");
contains(ds.controller.preparation_branch,'read = phase(X, L, "portable_read", directory / "portable-read-process")',"mandatory independent initial read after install");
contains(ds.controller.preparation_branch,'read["summary"]["complete_readback"]',"actual independent readback identity from child");
contains(ds.controller.current_paths,'and len(set(paths.values())) == 4',"four disjoint real output scopes");
contains(ds.controller.preparation_branch,'os.environ == env',"exact original branch environment");
contains(ds.controller.execute_controller,'CONTROLLER_SECONDS + GRACE_SECONDS',"original outer stop grace preserved");
contains(ds.controller.execute_controller,'X["B"].stopped(',"original complete process stop reread");
contains(ds.actions.branch_command,'[python,"-I","-S","-B",str(root/pin["path"]),"run"',"actual acquisition run CLI");
contains(ds.actions.branch_command,'"--request",request["path"],"--request-sha256",request["sha256"],"--output",str(scope)',"exact externally pinned request and separate scope");
contains(ds.actions.branch_command,'str(P["actions"]/"readbacks"/(role+".json"))',"independent acquisition readback files");
contains(ds.actions.acquire,'"PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"',"strict actual27 stopped checkout status");
absent(ds.actions.acquire,'"PASS_COMPLETE_STOPPED_REAL_PRODUCER24_CHECKOUT"',"no stale24 success acceptance");
contains(commonDefs.checkout_spec,'len(rows) == 27 and len({p["path"] for p in rows}) == 27',"actual27 proof specification");
contains(raw.checkout,'READ_PASS = "PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"',"producer child exact27 return state");
contains(acqDefs.request_value,'"frozen-pytorch-cpu-private-imports-%d-%d"',"exact private-import artifact name");
contains(ds.actions.prepare_execute,'need(TOKEN not in os.environ',"secret absent from ordinary numerical stage");
contains(ds.actions.main,'with stage_deadline(SETUP_SECONDS,"complete fixed wrapper and original entry preparation"):',"full setup/acquired/bootstrap in original20-second envelope");
contains(ds.actions.main,'prepared=prepare_execute(X)',"execute preparation under setup deadline");
contains(ds.actions.main,'prepared=prepare_preflight(X)',"preflight preparation under setup deadline");
contains(ds.actions.main,'return execute(X,prepared)',"numerical controller runs after setup domain");
const selected_interface_bodies=[
["support","bootstrap"],["support","profile_read"],["support","oracle_read"],["support","inspect_reference"],
["runner","make_request"],["runner","command_reference"],["runner","command_native"],["runner","run"],["runner","read_complete"],["runner","main"],
["reference","main"],["native","run_native"],["native","read_native"],
["controller","bootstrap"],["controller","current_paths"],["controller","original_command"],["controller","make_binding"],["controller","preparation_branch"],["controller","execute_controller"],
["actions","setup"],["actions","branch_command"],["actions","acquire"],["actions","acquired"],["actions","prepare_preflight"],["actions","prepare_execute"],["actions","main"]];
const interface_identities=selected_interface_bodies.map(([role,name])=>{need(ds[role]&&ds[role][name],"selected complete interface "+role+"."+name);return {role,name,...H.identity(ds[role][name])};});

const probeDefs=definitions(raw.probe),contract=assigned(raw.probe,"ORIGIN_CONTRACT");
equal(FI.programs.private_import_probe,pins.probe,"actual reference probe role fixed to ba973");
equal(CI.producer.probe,pins.probe,"same selected producer probe");
equal(PI.programs.probe,pins.probe,"producer original input probe");
equal(contract.source_commit,FI.source_commit,"probe contract exact frozen source");
equal(contract,PI.private_import_origins,"complete original producer import-origin contract");
equal(Object.keys(contract.source_files).sort(),["torch","torch._classes","torch._ops"],"three complete owner file contracts");
equal(Object.keys(contract.synthetic_namespaces).sort(),["torch.classes","torch.ops"],"only exact two original namespaces");
for(const [name,role]of [["torch","upstream_init"],["torch._classes","upstream_classes"],["torch._ops","upstream_ops"]]){
 equal(contract.source_files[name].identity,pin3(pins[role]),"whole frozen owner identity "+name);
 need(PI.files.some(p=>same(p,pins[role])),"producer frozen owner descriptor "+name);
 need(FI.files.some(p=>same(p,pins[role])),"functional frozen owner descriptor "+name);
}
contains(raw.upstream_classes,'class _Classes(types.ModuleType):\n    __file__ = "_classes.py"',"actual frozen class sentinel");
contains(raw.upstream_ops,'class _Ops(types.ModuleType):\n    __file__ = "_ops.py"',"actual frozen ops sentinel");
contains(raw.upstream_init,'sys.modules.setdefault(f"{__name__}.ops", ops)',"actual registered ops object");
contains(raw.upstream_init,'sys.modules.setdefault(f"{__name__}.classes", classes)',"actual registered classes object");
contains(probeDefs.imported_origins,'def imported_origins(torch, environment, result):',"real original three-parameter live API");
contains(probeDefs.imported_origins,'site = environment / "lib/python3.12/site-packages"',"real fresh installed owner root");
contains(probeDefs.imported_origins,'Path(vars(owner)["__file__"]).resolve() == expected',"exact physical owner path");
contains(probeDefs.imported_origins,'_, fact = whole(expected, 1 << 20)',"whole three original owners read");
contains(probeDefs.imported_origins,'== descriptor["identity"]',"all original owner identities");
contains(probeDefs.imported_origins,'module is vars(torch)[spec["torch_attribute"]]','actual torch exported object identity');
contains(probeDefs.imported_origins,'and module is vars(owner)[spec["export_name"]]','actual owner exported object identity');
contains(probeDefs.imported_origins,'type(module) is cls and cls.__module__ == spec["owner"]',"exact owner class and module");
contains(probeDefs.imported_origins,'vars(cls)["__file__"] == spec["sentinel"] and "__file__" not in instance',"class sentinel distinct from instance physical origin");
for(const fragment of ['instance.get("__name__") == name','instance.get("__spec__") is None','instance.get("__loader__") is None','instance.get("__package__") is None','"__path__" not in instance'])contains(probeDefs.imported_origins,fragment,"original complete synthetic origin condition");
contains(probeDefs.imported_origins,'resolved.is_relative_to(environment)',"ordinary physical paths retain original private installation gate");
contains(probeDefs.imported_origins,'set(synthetic) == set(ORIGIN_CONTRACT["synthetic_namespaces"])',"both exact namespaces must be inspected");
contains(probeDefs.imported_origins,'result["import_origin_scan_complete"] = True',"complete origin scan only after all gates");
contains(probeDefs.imported_origins,'return imported, synthetic',"actual tuple return shape");
const transition=D.private_import_scan_correction.complete_middle_transitions.find(r=>r.role==="reference");
equal(pin3(transition.before),pin3(pins.middle_reference),"archived intermediate reference full identity");
equal(transition.original_unpublished_locator,{...pins.middle_reference,path:pins.reference.path},"actual original intermediate locator");
equal(transition.after,pins.reference,"final correction exact pin");
const correction=literalRoute(raw.middle_reference,raw.reference,transition.literals,"only inherited final scan repair");
need(transition.literals.length===1,"exactly one complete scanner replacement");
const refBeforeDefs=definitions(raw.middle_reference);
need(refBeforeDefs.construct===ds.reference.construct&&refBeforeDefs.snapshot===ds.reference.snapshot&&refBeforeDefs.load_support===ds.reference.load_support,"all reference helpers unchanged after repair");
const e=transition.literals[0];
need(refBeforeDefs.main.replace(e.before,e.after)===ds.reference.main,"full main inverse has exactly the corrected scan");
need(refBeforeDefs.main.indexOf('report["actual_power_calls"] == 111')<refBeforeDefs.main.indexOf(e.before),"intermediate failure occurs after original population if preceding gates succeed");
contains(e.before,'Path(path).resolve()',"intermediate resolves relative sentinel");
contains(e.before,'path.is_relative_to(installed)',"intermediate rejects sentinel outside fresh environment");
absent(raw.reference,e.before,"old unconditional sentinel scanner absent");
contains(ds.reference.main,'A.same(probe_pin, portable_input["producer"]["probe"])',"strict same selected original probe role");
contains(ds.reference.main,'A.load_module(bodies[probe_pin["path"]], root / probe_pin["path"],',"whole already admitted probe is actual called module");
contains(ds.reference.main,'private_probe.imported_origins(torch, installed, report)',"exact live API passes actual imported Torch and private installation");
contains(ds.reference.main,'report["import_origin_scan_complete"] is True',"complete actual origin scan required");
contains(ds.reference.main,'A.same(report["imported_torch_modules"], imported)',"full ordinary return/report equality");
contains(ds.reference.main,'A.same(report["synthetic_torch_modules"], synthetic)',"full synthetic return/report equality");
contains(ds.reference.main,'report["private_import_probe"] = probe_pin',"probe source identity retained in whole report");
contains(ds.reference.main,'pin = A.json_report(output / "REPORT.json", report)',"all new origin fields retained in whole original report");
contains(ds.support.inspect_reference,'raw = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)',"complete stopped reference report remains read");
contains(ds.support.inspect_reference,'return dict(report=report, report_pin=dict(path=str(output / "REPORT.json"), **A.identity(raw)),',"full reference report and exact pin retained by original stopped reader");
const resolved_blocker={
 kind:"source_proven_inherited_reference_sentinel_scan",
 intermediate:pins.middle_reference,
 final:pins.reference,
 evidence:[pins.probe,pins.upstream_init,pins.upstream_classes,pins.upstream_ops],
 call_condition:"After the original37 recipes and111 calls and original import-file post-read succeed, the intermediate reference main resolves every truthy torch.* __file__ relative to its outside-install reference cwd. Frozen torch.classes/torch.ops use class sentinels, so the installed-path assertion rejects them. This was found from complete source; no new failure execution was observed.",
 repair:"One whole final scanner replacement invokes the unchanged ba973 imported_origins(torch, installed, report), with exact selected probe equality, all three complete owner identities, actual object/class/loader-origin checks, ordinary private-path checks, both full return dictionaries and full report retention.",
 correction,live_execution_verified:false,
 report_reader_boundary:"The existing stopped reference reader retains and reads the entire report and pins it; this peer does not claim a new independent live-object scan in the stopped parent. Original full portable installation reads remain before/after and in the independent parent read."
};

const YD=json("yamlD"),Y=json("yaml"),oldY=json("old_yaml");
equal(YD.before.workflow,pins.old_yaml,"complete original YAML pin");
equal(YD.after.workflow,pins.yaml,"complete final YAML pin");
equal(YD.before.input,pins.old_actionsInput,"original Actions input YAML source");
equal(YD.before.program,pins.old_actions,"original launcher YAML source");
equal(YD.after.input,pins.AW,"final Actions input YAML binding");
equal(YD.after.program,pins.actions,"final launcher YAML binding");
equal(YD.workflow.length,6,"exact six complete YAML leaves");
const yamlOps=YD.workflow.map(e=>({...e,before_exists:true,after_exists:true}));
const yroute=jsonRoute(oldY,Y,yamlOps,"YAML");
need(encOrdered(yroute.forward)===raw.yaml,"whole YAML bytes forward");
need(encOrdered(yroute.inverse)===raw.old_yaml,"whole YAML bytes inverse");
const jobName=CI.consumer_job;
equal(Object.keys(Y.jobs),[jobName],"one exact existing current consumer job");
const job=Y.jobs[jobName],oldJob=oldY.jobs[jobName];
equal(Y.name,oldY.name,"original workflow name");
equal(Y.permissions,{actions:"read",contents:"read"},"original minimal read permissions");
equal(Y.permissions,oldY.permissions,"permissions complete unchanged");
equal(Object.keys(Y.on),["push"],"only declared original push event");
equal(Y.on.push.branches,oldY.on.push.branches,"exact original branch");
equal(Y.on.push.paths,[AW.selection_path],"only exact future selection trigger");
equal(AW.activation.only_push_path,AW.selection_path,"input activation path agreement");
equal(job["runs-on"],"ubuntu-24.04","original runner");
equal(job["timeout-minutes"],360,"original maximum job duration");
equal(job.steps.length,6,"six original stages");
const stepCaps=job.steps.map(s=>s["timeout-minutes"]);
equal(stepCaps,[7,24,6,316,1,5],"original actual six deadlines");
equal(stepCaps.reduce((a,b)=>a+b,0),359,"actual whole 359minute sum");
need(stepCaps.reduce((a,b)=>a+b,0)<job["timeout-minutes"],"strict existing360minute job envelope");
const step0=job.steps[0],checkout=step0.with;
equal(step0.uses,oldJob.steps[0].uses,"original pinned checkout action");
equal(checkout.ref,"$"+"{{ github.sha }}","real current exact commit");
equal(checkout.path,".","current workspace root");
equal(checkout["fetch-depth"],1,"original exact shallow current checkout");
equal(checkout["persist-credentials"],false,"credentials not persisted");
equal(checkout["sparse-checkout-cone-mode"],false,"rooted exact sparse mode");
const requested=[...new Set([...AW.files.map(p=>"/"+p.path),"/"+pins.AW.path,"/"+pins.yaml.path,"/"+AW.selection_path])].sort();
equal(checkout["sparse-checkout"].split("\n"),requested,"every actual sparse path equals runtime plus W/self/selection");
equal(requested.length,AW.file_count+3,"239runtime plus three explicit current paths");
equal(requested.length,242,"current checkout242");
equal(YD.checkout.paths,requested,"full derivation checkout roster");
equal(YD.retained.files,AW.retained_files,"all original retained68 exact");
equal([YD.retained.commit,YD.retained.tree,YD.retained.count,YD.retained.bytes],[AW.retained_commit,AW.retained_tree,AW.retained_file_count,AW.retained_file_bytes],"complete retained metadata agreement");
equal(YD.budgets.outer,AW.outer_budget,"actual outer budget same complete object");
equal(YD.budgets.controller,CW.budget,"legacy357 controller record separate");
equal([YD.emission.roles,YD.emission.priorities,YD.emission.console_bytes],[AW.emission.roles.length,AW.emission.priorities.length,AW.emission.console_bytes],"whole emission role/priority census");
equal(YD.census,runtime.actions,"actual complete runtime descriptor census in YAML");
equal(YD.current_bindings.controller,pins.controller,"actual controller in YAML derivation");
equal(YD.current_bindings.preflight,pins.controllerPreflight,"actual preflight in YAML derivation");
equal(YD.current_bindings.controller_input,pins.CW,"actual CW in YAML derivation");
let shellLiteralCount=0;const shell_routes=[];
for(const r of YD.literals){
 const before=oldJob.steps[r.stage].run,after=job.steps[r.stage].run;
 equal(H.identity(before),r.before,"complete old shell stage identity "+r.stage);
 equal(H.identity(after),r.after,"complete new shell stage identity "+r.stage);
 shell_routes.push({stage:r.stage,...literalRoute(before,after,r.edits,"shell"+r.stage)});
 shellLiteralCount+=r.edits.length;
}
equal(shellLiteralCount,13,"only thirteen complete shell literal edits");
const stages=["acquire","preflight","execute","emit"];
for(let i=1;i<=4;i++){
 const script=job.steps[i].run,mode=stages[i-1];
 need(script.startsWith('set -eu\numask 077\ncd "$GITHUB_WORKSPACE"\n'),"real shell cwd and private output "+mode);
 contains(script,'python3.12 -I -S -B "$GITHUB_WORKSPACE/'+pins.actions.path+'" --mode '+mode+' --repository "$GITHUB_WORKSPACE" --input "$GITHUB_WORKSPACE/'+pins.AW.path+'" --input-sha256 '+pins.AW.sha256,"exact launcher/input/SHA/CLI "+mode);
 contains(script,'printf \'%s\\n\' "$portable_'+(mode==="acquire"?"acquire":mode==="emit"?"emit":"phase")+'_exit"',"whole observed shell exit saved "+mode);
 contains(script,'exit "$portable_'+(mode==="acquire"?"acquire":mode==="emit"?"emit":"phase")+'_exit"',"child exit preserved "+mode);
 equal(job.steps[i].shell,"bash","actual bash stage");
}
equal(job.steps[1].env,{HEPTATORCH_ACQUISITION_TOKEN:"$"+"{{ github.token }}"},"token only in original acquisition step env");
for(const i of [2,3,4,5])need(!Object.hasOwn(job.steps[i],"env"),"no new explicit acquisition token in later step"+i);
const initial=job.steps[1].run;
const expectedMatch=/^expected=(\{.*\})$/m.exec(initial);need(!!expectedMatch,"one full initial expected pin");
equal(JSON.parse(expectedMatch[1]),pins.AW,"all three initial compile input identities");
contains(initial,'env -u HEPTATORCH_ACQUISITION_TOKEN python3.12 -I -S -B - ',"initial isolated compiler drops token");
contains(initial,"<<'PY'\n","quoted Python heredoc");
equal(count(initial,"\nPY\n"),1,"one complete nonexpanded heredoc terminator");
contains(initial,'signal.setitimer(signal.ITIMER_REAL,20)',"original20second initial compiler");
contains(initial,'signal.setitimer(signal.ITIMER_REAL,5)',"original5second initial save");
contains(initial,'sum(p["path"].endswith(".py") for p in rows)==W["python_count"]',"all original initial compile count derived from W");
contains(initial,'compile(raw,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)',"whole actual Python compile gate");
contains(initial,'if [ "$portable_initial_exit" -ne 0 ]; then exit "$portable_initial_exit"; fi',"initial failure prevents later acquisition");
equal(job.steps[4].if,"$"+"{{ always() }}","original emission always retained");
equal(job.steps[5],oldJob.steps[5],"all upload roots/action/settings unchanged");
equal(job.steps[5].with.path.split("\n").length,12,"all twelve original upload domains");
const yaml_review={before:pins.old_yaml,after:pins.yaml,derivation:pins.yamlD,complete_leaf_operations:6,whole_forward:true,whole_inverse:true,shell_literal_groups:shellLiteralCount,shell_routes,current_checkout_paths:requested.length,retained_checkout_paths:AW.retained_file_count,actual_step_minutes:stepCaps,actual_total_minutes:359,job_minutes:360,selection_created:false,selection_read:false,workflow_dispatched:false};


const middleYaml=YD.resolved_intermediate_blocker;
equal(pin3(middleYaml.reference_before),pin3(pins.middle_reference),"same intermediate reference blocker across derivations");
equal(middleYaml.reference_after,pins.reference,"same final reference correction across derivations");
equal(middleYaml.downstream_complete_derivation,pins.D,"YAML binds final component derivation");
equal(middleYaml.final_functional_input,pins.FI,"YAML binds corrected full functional input");
equal(middleYaml.exact_private_import_probe,pins.probe,"YAML selected original probe exact");
const yamlMiddleRoute=literalRoute(raw.middle_yaml,raw.yaml,middleYaml.intermediate_to_final_yaml,"unpublished intermediate YAML identity cascade");
yaml_review.intermediate={workflow:pins.middle_yaml,whole_forward:true,whole_inverse:true,literal_groups:yamlMiddleRoute.literal_groups,qualified:false};
const ready=json("ready");
for(const [role,pin]of Object.entries(ready.execution.programs))equal(pin,pins[role],"READY exact current program "+role);
equal(ready.execution.inputs,{functional:pins.FI,controller:pins.CW,actions:pins.AW},"READY exact three current input pins");
equal(ready.exact_source_cascade.derivation,pins.D,"READY final derivation pin");
equal(ready.runtime.Actions.complete_manifest,AW.files,"READY complete Actions descriptors exactly current input");
equal(ready.execution.APIs.private_origin_scan.module,pins.probe,"READY scanner module exact");
need(ready.status==="READY_COMPLETE_SOURCE_SUCCESSOR_NO_SELECTION_NO_ACTIVATION","SOURCE-only READY status");
for(const name of ["actual_CPython","actual_Torch","actual_HIA","actual_native_numeric","ZIP_download","actual_portable_installation","whole_runtime_execution","prior_qualification_transferred","full_PyTorch_qualification"])
 equal(ready.qualification[name],false,"READY no execution or qualification "+name);

const finding={
 schema:"heptatorch.private-import-power.held-limited-interface-peer.v1",
 status:"COMPLETE_LIMITED_STATIC_INTERFACE_REVIEW",
 conclusion:"The inherited reference sentinel scan was a definite source-level blocker in the unpublished intermediate candidate. Its one complete scanner replacement is closed by the unchanged fixed original ba973 imported_origins interface. No further definite ordinary-call or binding blocker was found within the selected final source scope.",
 independence:{
  author_of_current_functional_controller_and_actions:"source33_branch_recovery",
  author_of_current_yaml:"native_activation",
  reviewer:"native_held_review",
  prior_related_work:"The reviewer authored earlier M/O materializer/object-authority binding work and the earlier manual Power supervision controller base, and performed earlier Power interface reviews. Preserved base design is not presented as independently authored or independently re-reviewed here. Independence in this round is limited to source33 current authority-binding/scanner changes and native_activation current YAML changes, plus their concrete cross-component interfaces.",
  scanner_fix_role:"Reviewer identified the inherited scan blocker and proposed reuse of the fixed original probe. Source33 authored the actual replacement and complete pin/input cascade.",
  current_scope:"Whole selected source pairs, exact literal/JSON inverses, current producer/consumer/acquisition role propagation, actual Python call shapes/context boundaries, final scanner API and complete frozen owner source identities, and the concrete YAML/shell roster/budgets."
 },
 source_anchors:{derivation:pins.D,functional_input:pins.FI,controller_input:pins.CW,actions_input:pins.AW,component_ready:pins.ready,yaml:pins.yaml,yaml_derivation:pins.yamlD},
 complete_selected_reads:whole_reads,
 whole_read_census:{selected_files:whole_reads.length,distinct_blobs:new Set(whole_reads.map(x=>x.blob_sha)).size,bytes:whole_reads.reduce((n,p)=>n+p.bytes,0)},
 checks,
 programs:program_routes,
 input_routes,
 definition_census:{top_level_functions:top,unchanged_top_level_functions:unchangedTop,all_function_or_class_definitions_including_nested:allDefinitions,changed_top_level_functions:D.exact_change_counts.changed_definitions},
 runtime_descriptor_census:runtime,
 complete_runtime_bodies_not_read:true,
 runtime_descriptor_boundary:"All207/220/239 path+Git blob+bytes+SHA256 descriptors and their exact unions were compared. Only the explicitly listed whole selected files were read; no claim that the entire239-body runtime closure was reread.",
 preserved_scope:{
  profile:FI.profile,profile_program:FI.programs.profile,profile_input:FI.inputs.profile,source_runtime:FI.source_runtime,
  client14:FI.client14,cases:FI.cases,case_count:FI.case_count,primary_calls:FI.primary_calls,forms:FI.forms,
  dtype:FI.dtype,requires_grad:FI.requires_grad,overload:FI.overload,
  original_case_label:assigned(raw.support,"CASE_PROFILE"),
  original_native_implementation_whole_unchanged:true,original_reference_construct_snapshot_whole_unchanged:true,
  original37_by3_values_metadata_versions_and_Owner_paths_unchanged:true,
  original_reference_remaining_main_exact_after_reversing_scanner_literal:true,
  no_new_numeric_protocol_memory_population:true
 },
 authority_interfaces:{
  producer:CI.producer,consumer:pins.consumer,consumer_input:pins.consumer_input,common:pins.common,
  acquisition_input:pins.acquisition_input,acquisition_support:pins.acq_support,acquire:pins.acquire,checkout:pins.checkout,
  exact_producer_inputs:PI.file_count,producer_checkout_paths:PI.file_count+2,
  stopped_checkout_status:"PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT",
  artifact_name_pattern:"frozen-pytorch-cpu-private-imports-RUN-ATTEMPT",
  selected_profile_is_original4230_53_integrated86:true,
  consumer_full_reader_positional_parameters:9,collector_parent_positional_parameters:7,
  original_initial_read_seconds:2400,
  reference_only_site_enabled:true,
  current_real_consumer_context_and_historical_producer_context_distinct:true,
  external_initial_complete_readback_outside_verified_roots:true,
  complete_before_after_and_independent_portable_read_preserved:true,
  source_identity_not_inferred_from_version_or_git_string:true,
  authority_scope_boundary:"Selected actual call interfaces were reviewed. The full private-import authority algorithm is a separately reviewed component; this peer does not repeat every source/archive/wheel validation body or any real installation."
 },
 resolved_blocker,
 interface_function_identities:interface_identities,
 budgets:{
  functional:FI.budgets,
  original_controller_legacy_record:CW.budget,
  actual_actions:AW.outer_budget,
  retained_files:AW.retained_file_count,retained_commit:AW.retained_commit,retained_tree:AW.retained_tree,retained_bytes:AW.retained_file_bytes,
  emission_roles:AW.emission.role_count,priority_roles:AW.emission.priority_count,console_bytes:AW.emission.console_bytes,
  actual_resource_completion_or_time_fit_measured:false,
  note:"Original individual caps, stops and read gates are preserved. The actual outer schedule is359/360minutes; the357minute controller ledger is retained historical data, not the Actions schedule."
 },
 yaml:yaml_review,
 qualification:{
  actual_CPython_executed:false,actual_Torch_executed:false,actual_HIA_executed:false,
  numerical_qualification:false,native_qualification:false,full_PyTorch_qualification:false,
  input_selection_created:false,input_selection_read:false,Actions_API_access:false,
  logs_or_artifacts_accessed:false,refs_modified:false,old_entries_replayed:false,
  all_runtime_source_bodies_reread:false,original_cases_executed:false,
  failed_or_successful_runtime_claimed:false
 },
 limits:[
  "This is a finite source and interface review, not an execution result or whole dependency closure replay.",
  "The intermediate sentinel failure was derived from source; no run of the intermediate candidate was observed.",
  "The live imported-origin helper checks both actual frozen namespace objects and all ordinary private paths. The existing stopped reference reader retains the complete resulting report but does not newly rerun a live Python object scan.",
  "No future selection file or exact successful artifact instance was read or generated in this peer. Real acquisition must still pass all original success and complete-origin gates.",
  "Actual branch path availability and the final selection remain subject to the root publication/activation lease; this peer compares exact current and retained path rosters only.",
  "No qualification is transferred to newer4396 SOURCE, unrelated F64 workloads, or whole PyTorch."
 ]
};
finding.checks=checks;
return enc(finding);

}
