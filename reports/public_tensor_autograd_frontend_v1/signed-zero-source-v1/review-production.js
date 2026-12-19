function reviewSignedZeroTensorProduction(I,R,U){
 "use strict";const checks=[];function need(ok,label,detail=null){checks.push({ordinal:checks.length,pass:!!ok,label,detail});if(!ok)throw Error(label);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),parents=I.complete_parent_files,files={...parents,...R.complete_files};
 const T="tools/public_tensor_autograd_frontend_v1/",N="tests/public_tensor_autograd_frontend_v1/",P="tests/public_tensor_autograd_reference_v1/",wf=".github/workflows/hia-public-tensor-autograd-frontend.yml";
 need(I.parent_commit==="ccec4745d5f0c92babe668187ea67cf3355d8475","fixed published parent");
 need(Object.keys(R.complete_files).length===15,"only fifteen authored production files");
 for(const p of Object.keys(parents)){
  const expected=I.parent_production_roster.find(r=>r.path===p);
  need(!!expected&&same(U.identity(parents[p]),{bytes:expected.bytes,sha256:expected.sha256}),"full exact parent source "+p);
 }
 for(const[p,r]of Object.entries(R.complete_file_edits)){
  need(same(U.identity(parents[p]),r.parent)&&same(U.identity(files[p]),r.current),"whole before/after identities "+p);
  let f=parents[p];for(const e of r.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward exact coordinate "+p);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  need(f===files[p],"complete forward equality "+p);
  for(const e of [...r.complete_edits].reverse()){need(f.slice(e.offset,e.offset+e.after.length)===e.after,"inverse exact coordinate "+p);f=f.slice(0,e.offset)+e.before+f.slice(e.offset+e.after.length);}
  need(f===parents[p],"whole parent restoration "+p);
 }
 for(const p of [T+"package/heptatorch/tensors.py",T+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json",T+"current-ABI.json"])need(files[p]===parents[p]&&!R.complete_files[p],"Runtime ownership/current source untouched "+p);
 const before=JSON.parse(parents[N+"autograd-fixtures.json"]),after=JSON.parse(files[N+"autograd-fixtures.json"]);
 need(files[N+"autograd-fixtures.json"]===files[P+"fixtures.json"],"native and actual reference share entire identical fixture");
 need(before.cases.length===26&&after.cases.length===28,"26 original plus two appended cases");
 for(let i=0;i<26;i++)need(same(before.cases[i],after.cases[i]),"every whole original case unchanged "+i);
 for(const k of Object.keys(before).filter(k=>k!=="cases"))need(same(before[k],after[k]),"entire parent fixture field unchanged "+k);
 need(after.cases[26].name==="mul_relu_negative_weight_signed_zero"&&after.cases[27].name==="relu_negative_upstream_selects_positive_zero","exact new names/order");
 const counts={cases:28,actions:after.cases.reduce((n,r)=>n+r.actions.length,0),captures:after.cases.reduce((n,r)=>n+r.actions.filter(a=>a.expected!==null&&a.expected!==undefined).length,0)+2,refusals:after.cases.reduce((n,r)=>n+r.actions.filter(a=>a.native_status!==undefined).length,0),host_rejections:after.host_rejections.length};
 need(same(counts,{cases:28,actions:295,captures:158,refusals:4,host_rejections:10}),"all actual planned population totals recomputed");
 const pack=values=>{const raw=new Uint8Array(values.length*4),v=new DataView(raw.buffer);values.forEach((x,i)=>v.setFloat32(i*4,x,true));return raw;};
 const hex=raw=>[...raw].map(v=>v.toString(16).padStart(2,"0")).join("");
 function expectedSpec(e){
  const numeric=pack(e.values);
  if(!Object.hasOwn(e,"values_binary32_hex"))return numeric;
  const s=e.values_binary32_hex;
  if(typeof s!=="string"||!/^(?:[0-9a-f]{2})*$/.test(s))throw Error("canonical");
  const explicit=Uint8Array.from(s.match(/../g)||[],h=>parseInt(h,16));
  if(explicit.length!==numeric.length)throw Error("length");
  const a=new DataView(numeric.buffer),b=new DataView(explicit.buffer);
  for(let o=0;o<numeric.length;o+=4){let x=a.getUint32(o,true),y=b.getUint32(o,true);if(x!==y&&((x&0x7fffffff)||(y&0x7fffffff)))throw Error("nonzero");}
  return explicit;
 }
 const representation=[];
 for(let ci=0;ci<after.cases.length;ci++)for(let ai=0;ai<after.cases[ci].actions.length;ai++){
  const e=after.cases[ci].actions[ai].expected;if(!e)continue;
  const raw=expectedSpec(e);
  need(raw.length===4*e.values.length,"complete expected length "+ci+":"+ai);
  if(ci<26)need(hex(raw)===hex(pack(e.values))&&!Object.hasOwn(e,"values_binary32_hex"),"every original expected-bit encoding unchanged "+ci+":"+ai);
  if(Object.hasOwn(e,"values_binary32_hex"))representation.push({case:ci,action:ai,name:after.cases[ci].name,op:after.cases[ci].actions[ai].op,complete_hex:hex(raw)});
 }
 need(representation.length===6,"six explicit full gradient observations");
 need(representation.filter(r=>r.case===26).every(r=>r.complete_hex==="000000000000008000000040000080bf"),"all held negative-weight gradient observations retain minus zero");
 need(representation.filter(r=>r.case===27).every(r=>r.complete_hex==="0000000000000000000080c0"),"all held negative-upstream ReLU observations retain plus zeros");
 const rejects=[
 {values:[0],values_binary32_hex:"0000000000"},
 {values:[0],values_binary32_hex:"0000"},
 {values:[0],values_binary32_hex:"0000000z"},
 {values:[0],values_binary32_hex:"00 00 00 00"},
 {values:[-4],values_binary32_hex:"000080C0"},
 {values:[0],values_binary32_hex:"0000803f"},
 {values:[1],values_binary32_hex:"00000080"},
 {values:[2],values_binary32_hex:"00004040"},
 {values:[0],values_binary32_hex:null}
 ];
 const refusalResults=[];for(const [i,v]of rejects.entries()){let e=null;try{expectedSpec(v);}catch(x){e=String(x);}need(e!==null,"representation-spec rejects malformed/nonzero override "+i);refusalResults.push({ordinal:i,input:v,error:e});}
 need(hex(expectedSpec({values:[0],values_binary32_hex:"00000080"}))==="00000080","explicit expected minus zero survives JSON object regeneration");
 need(hex(expectedSpec({values:[-0],values_binary32_hex:"00000000"}))==="00000000","expected zero sign remains explicit without changing actual data");
 const helper=I.complete_expected_helper;
 for(const s of ['if "values_binary32_hex" not in expected:\n        return numeric','if type(encoded) is not str:','explicit = bytes.fromhex(encoded)','if explicit.hex() != encoded or len(explicit) != len(numeric):','numeric_word, = struct.unpack_from("<I", numeric, offset)','explicit_word, = struct.unpack_from("<I", explicit, offset)','numeric_word & 0x7fffffff or explicit_word & 0x7fffffff','return explicit'])need(helper.includes(s),"literal Python representation guard",s);
 for(const p of [N+"observe.py",N+"readback.py",P+"reference.py",P+"read.py"]){
  need(files[p].split(helper).length===2,"one exact complete expected decoder "+p);
  need(files[p].split("def expected_binary(").length===2,"one new top-level expected helper "+p);
  const edits=R.complete_file_edits[p].complete_edits;
  need(edits.filter(e=>e.label==="expected side only; original actual bytes remain exact").length===1,"one exact expected-side use "+p);
 }
 need(files[N+"observe.py"].includes("raw = binary(values)"),"ordinary native actual pack untouched");
 need(files[N+"readback.py"].includes('actual.extend(record["payload"])'),"wire actual byte collection preserved");
 need(files[P+"read.py"].includes('raw == expected_binary(expected) == bytes.fromhex(data["logical_values_hex"])'),"reference original logical bits still exact");
 const qualifierCountOnly=R.complete_file_edits[N+"qualify.py"].complete_edits;
 need(qualifierCountOnly.every(e=>e.label.startsWith("updated complete additive population")),"qualifier only exact population literals changed");
 need(files[N+"qualify.py"].includes("native_raw == reference_raw")&&files[N+"qualify.py"].includes("c.identity(native_raw) == wanted[\"complete_values\"]"),"full actual native/Torch logical bytes comparison remains");
 const qualifier=files[N+"qualify.py"],nativeReader=files[N+"readback.py"];
 const gates=[["actual_complete_math_cases",counts.cases*2],["actual_fixture_actions",counts.actions*2],["actual_public_observations",counts.captures*2]];
 for(const[key,total]of gates){
  const admission='current["'+key+'"] == '+total;
  const declaration=key+"="+total;
  need(qualifier.includes(admission),"qualifier current-entry population bound from full fixture "+key);
  need(nativeReader.includes(declaration),"native reader full population declaration "+key);
 }
 const d=JSON.parse(files[T+"source-derivations.json"]),pd=JSON.parse(parents[T+"source-derivations.json"]);
 for(const[k,v]of Object.entries(pd).filter(([k])=>k!=="complete_file_derivations"))need(same(d[k],v),"all earlier composition metadata unchanged "+k);
 for(const[p,row]of Object.entries(d.complete_file_derivations)){
  let forward=row.complete_parent;for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"all original/full added derivation coordinate "+p);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  need(forward===row.complete_current&&same(U.identity(forward),row.current_identity),"complete multistage current derivation "+p);
  let inverse=forward;for(const e of [...row.complete_edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"full multistage reverse coordinate "+p);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(inverse===row.complete_parent&&same(U.identity(inverse),row.parent_identity),"original multistage parent restored "+p);
  if(files[p])need(files[p]===row.complete_current,"derivation endpoint binds published file "+p);
 }
 need(d.signed_zero_extension.complete_parent_fixture===parents[N+"autograd-fixtures.json"],"complete26 fixture in source admission");
 const contract=JSON.parse(files[T+"contract.json"]),oldContract=JSON.parse(parents[T+"contract.json"]),rc=JSON.parse(files[P+"source-contract.json"]),oldRC=JSON.parse(parents[P+"source-contract.json"]);
 for(const[k,v]of Object.entries(oldContract)){
  if(["production_files","planned_finite_application","autograd_fixture","reference_contract","source_derivations","planned_reference"].includes(k))continue;
  need(same(contract[k],v),"original complete contract field/budget unchanged "+k);
 }
 for(const[p,id]of Object.entries(contract.production_files)){
  if(files[p])need(same(id,U.identity(files[p])),"current complete file identity "+p);
  else need(same(id,oldContract.production_files[p]),"unchanged immutable production pin "+p);
 }
 need(same(contract.planned_complete_execution,oldContract.planned_complete_execution),"all native/linker/session/observer original budgets unchanged");
 need(same(rc.pinned_Torch,oldRC.pinned_Torch)&&same(rc.reference_execution,oldRC.reference_execution)&&same(rc.complete_original_sources,oldRC.complete_original_sources),"all original fixed Torch sources and reference process predicates retained");
 for(const[p,id]of Object.entries(rc.complete_reference_files))need(same(id,U.identity(files[p])),"complete reference pin "+p);
 need(same(contract.autograd_fixture,U.identity(files[N+"autograd-fixtures.json"]))&&same(contract.reference_contract,U.identity(files[P+"source-contract.json"]))&&same(contract.source_derivations,U.identity(files[T+"source-derivations.json"])),"all composed whole contract endpoints");
 for(const p of [P+"reference.py",P+"read.py",P+"run.py"])need(files[p].includes(U.identity(files[P+"common.py"]).sha256),"all three common-pin consumers "+p);
 const wd=R.complete_file_edits[wf].complete_edits;
 need(wd.length===14&&wd.every(e=>e.label.startsWith("exact workflow complete source pin ")),"workflow fourteen exact source pins only");
 need((files[wf].slice(files[wf].indexOf("    steps:\n")).match(/^      -(?: |$)/gm)||[]).length===57,"same57workflow steps");
 for(const e of wd){const p=e.label.slice("exact workflow complete source pin ".length);need(e.before===JSON.stringify(p)+":"+JSON.stringify(U.identity(parents[p]))&&e.after===JSON.stringify(p)+":"+JSON.stringify(U.identity(files[p])),"whole actual workflow pin "+p);}
 return{schema:"heptatorch.public-tensor-signed-zero-production-review.v1",status:"PASS_SOURCE_ONLY",checks,check_count:checks.length,population:counts,complete_signed_zero_observations:representation,representation_spec_rejections:refusalResults,complete_files:Object.fromEntries(Object.entries(R.complete_files).map(([p,s])=>[p,U.identity(s)])),original_parent_commit:I.parent_commit,original8_baseline_and26_autograd_cases_preserved:true,Runtime_HIA_Owner_unchanged:true,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,representation_probes_are_JS_specification_checks_not_Python_execution:true,full_runtime_qualification:"PENDING"};
}