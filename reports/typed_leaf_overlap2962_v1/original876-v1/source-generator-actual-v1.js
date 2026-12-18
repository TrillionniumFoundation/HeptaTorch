
const K=new Function(load("build-integration:byte-codec-v2"))();
const old=load("2962-original876-v1:payload");
const OT="tests/typed_view_public_state2939_v1/inherited",NT="tests/typed_leaf_overlap2962_v1/inherited";
const OB="tests/typed_view_public_state2939_v1/binding.py",NB="tests/typed_leaf_overlap2962_v1/binding.py";
const OU="tools/current_runtime/typed_view_public_state2937_v1/build.py",NU="tools/current_runtime/typed_leaf_overlap2962_v1/build.py";
const BS="6142b7d60bc90a5aec6870e1df6fd8c4ec4666e04386a53a7156060dcf076527";
const US="1f08b7632c625bfdbb246e6c9219dce29036566fb79f7afc3890d8ea104d73d1";
const SOURCE="6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24";
const NATIVE="40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625";
const files={},proofs=[];
function need(x,m){if(!x)throw Error(m);}
function pin(s){const b=K.utf8(s);return{bytes:b.length,sha256:K.sha256(b)};}
function dump(o){return JSON.stringify(o,null,2)+"\n";}
function put(n,s){need(!(n in files),"unique path "+n);files[n]=s;}
function count(s,x){return s.split(x).length-1;}
function inverse(s,edits){for(const e of [...edits].reverse()){if(e.after_offsets){need(e.after_offsets.length===e.count,"complete inverse offsets");for(const at of [...e.after_offsets].reverse()){need(s.slice(at,at+e.after.length)===e.after,"exact inverse offset");s=s.slice(0,at)+e.before+s.slice(at+e.after.length);}}else{need(count(s,e.after)===e.count,"exact inverse multiplicity "+e.after);s=s.split(e.after).join(e.before);}}return s;}
function forward(s,edits){for(const e of edits){need(count(s,e.before)===e.count,"forward multiplicity");s=s.split(e.before).join(e.after);}return s;}
class Derive{
 constructor(n){this.name=n;const o=old[OT+"/"+n];need(pin(o.text).bytes===o.bytes&&pin(o.text).sha256===o.sha256,"original full pin");this.basis=o.text;this.raw=o.text;this.edits=[];}
 edit(a,b,required=false){const n=count(this.raw,a);need(n||!required,"required selector "+a);if(!n)return;need(a!==b,"actual edit");const existing=this.raw.includes(b),parts=this.raw.split(a),positions=[];let at=parts[0].length;for(const p of parts.slice(1)){positions.push(at);at+=b.length+p.length;}this.raw=parts.join(b);const row={before:a,after:b,count:n};if(existing)row.after_offsets=positions;this.edits.push(row);}
 common(){
  for(const[a,b]of[
   [OT,NT],[OB,NB],[OU,NU],
   ["74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44",SOURCE],
   ["736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b",NATIVE],
   ["5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90",BS],
   ["f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65",US],
   ["typed-view-public2939","typed-leaf-overlap2962"],["viewpublic2939","leafoverlap2962"],["fixed2939","fixed2962"],
   ["ACTUAL2939","ACTUAL2962"],["COMPLETE2939","COMPLETE2962"],["actual2939","actual2962"],
   ["TO2939","TO2962"],["to2939","to2962"],["and2939","and2962"],["complete2939","complete2962"],
   ["functions']==2939","functions']==2962"],["functions=2939","functions=2962"],["functions=2939,units=55","functions=2962,units=56"],
   ["candidate_version=2939","candidate_version=2962"],["'candidate_version': 2939","'candidate_version': 2962"],
   ["to 2939.","to 2962."],["published 2939 complete","published 2962 complete"],["actual 2939 image.","actual 2962 image."],
   ["all55","all56"],["actual55","actual56"],["full55_object56_native_process21_input3_outer","full56_object57_native_process18_input3_outer"],
   ["bound['objects']==55","bound['objects']==56"],["bound['native_processes']==56","bound['native_processes']==57"],
   ["['complete_outer_build']['inputs']==21","['complete_outer_build']['inputs']==18"],["dict(inputs=21,processes=3","dict(inputs=18,processes=3"],
   ["objects=55,native_build_processes=56,outer_inputs=21","objects=56,native_build_processes=57,outer_inputs=18"],
   ["objects=55,native_build_processes=56","objects=56,native_build_processes=57"],
   ["outer_inputs=21","outer_inputs=18"],["56 native processes,21 inputs,3 outer","57 native processes,18 inputs,3 outer"],
   ["all56 objects,56 native processes","all56 objects,57 native processes"]])this.edit(a,b);
 }
 finish(oldproofs){
  need(inverse(this.raw,this.edits)===this.basis&&forward(this.basis,this.edits)===this.raw,"entire original2939 inverse and forward");put(this.name,this.raw);
  const own={schema:"heptatorch.actual2962.complete-wrapper-source-inverse.v1",basis_path:OT+"/"+this.name,basis:pin(this.basis),basis_sha256:pin(this.basis).sha256,source:pin(this.raw),source_sha256:pin(this.raw).sha256,edits:this.edits,
   entire_original_byte_inverse:true,all_original_numeric_Owner_Version_storage_release_assertions_preserved:true,original_deadlines_unchanged:true,
   artifact_population_explicitly_updated:{previous:{functions:2939,objects:55,native_processes:56,direct_inputs:21,outer_processes:3},current:{functions:2962,objects:56,native_processes:57,direct_inputs:18,outer_processes:3},all_old_physical_ancestors_separately_bound:true},numeric_executed_by_derivation:false};
  put(this.name.replace(/\.py$/,"")+"-inverse-to2939.json",dump(own));proofs.push(own);
  for(const pn of oldproofs){const raw=old[OT+"/"+pn].text,p=JSON.parse(raw);need(p.source_sha256===pin(this.basis).sha256,"old composed source pin");const ancestor=inverse(this.basis,p.edits);need(pin(ancestor).sha256===p.basis_sha256,"full older original inverse");p.schema=own.schema;p.source=pin(this.raw);p.source_sha256=pin(this.raw).sha256;p.prior_complete_proof=pin(raw);p.complete_additional2939_inverse=true;p.edits=p.edits.concat(this.edits);need(inverse(this.raw,p.edits)===ancestor&&forward(ancestor,p.edits)===this.raw,"full ancestor inverse and forward");put(pn,dump(p));}
 }
}
need(pin(load("2962-prepare-v1:binder")).sha256===BS,"actual complete2962 binder");
need(pin(load("2962-prepare-v1:source-files")["build.py"]).sha256===US,"actual2962 builder");
for(const[n,pp]of[["native32.py",["native32-source-inverse.json","native32-source-inverse-to2912.json"]],["native24.py",["native24-source-inverse.json","native24-source-inverse-to2912.json"]],["run-four.py",["run-four-source-inverse-to2912.json"]]]){let d=new Derive(n);d.common();d.finish(pp);}
let d=new Derive("original816/prepare-inputs.py");
d.edit("BINDING = {'bytes': 9886, 'sha256': '5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'}","BINDING = {'bytes': 11082, 'sha256': '"+BS+"'}",true);
d.edit("functions=2939,units=55,prefix='hiaviewpublic2939'","functions=2962,units=56,prefix='hiaoverlap2962'",true);
d.common();d.finish(["original816/prepare-source-inverse.json"]);
d=new Derive("original816/run.py");d.edit("8f180e5b532425a207c3fa6d247754e6559e78a8babbcd2e5f291d36078a53dc",pin(files["original816/prepare-inputs.py"]).sha256,true);d.common();d.finish(["original816/run-source-inverse.json"]);
d=new Derive("run-inherited56.py");
const start=d.raw.indexOf("PINS={"),end=d.raw.indexOf("\nBINDING=",start);need(start>=0&&end>start,"whole original PINS block");
const pins=JSON.parse(d.raw.slice(start+5,end)),np={};
for(const[p,v]of Object.entries(pins)){if(p.startsWith(OT+"/"))np[NT+p.slice(OT.length)]=pin(files[p.slice(OT.length+1)]);else if(p===OB)np[NB]=pin(load("2962-prepare-v1:binder"));else if(p===OU)np[NU]=pin(load("2962-prepare-v1:source-files")["build.py"]);else np[p]=v;}
d.edit(d.raw.slice(start,end),"PINS="+JSON.stringify(np,null,2),true);d.common();d.finish(["run-inherited56-source-inverse.json"]);
d=new Derive("run-all.py");d.common();
const extra=["native32.py","native24.py","run-four.py","original816/prepare-inputs.py","original816/run.py","run-inherited56.py","run-all.py"].map(n=>" (TEST+'/"+n+"',TEST+'/"+n.replace(/\.py$/,"")+"-inverse-to2939.json'),").join("\n");
d.edit("INVERSES=[\n","INVERSES=[\n"+extra+"\n",true);
d.finish([]);
need(proofs.length===7&&Object.keys(files).length===22,"seven full wrappers and all old composed proofs");
put("complete-source-derivation.json",dump({status:"PASS_COMPLETE2962_INHERITED876_WRAPPER_SOURCE_INVERSES_ONLY",original2939_lock:pin(load("2962-original876-v1:source-lock")),wrappers:proofs,complete_older_ancestor_inverses_composed:true,all_original_fixtures_references_numeric_observers_unchanged:true,all_original_timeouts_unchanged:true,native_or_Torch_executed:false,old_unknown_jobs_restarted:false,actual_objects:56,actual_native_build_processes:57,actual_outer_inputs:18,actual_outer_processes:3}));
const payload={};for(const[n,s]of Object.entries(files))payload[NT+"/"+n]={text:s,...pin(s)};
payload[NB]={text:load("2962-prepare-v1:binder"),...pin(load("2962-prepare-v1:binder"))};
payload[NU]={text:load("2962-prepare-v1:source-files")["build.py"],...pin(load("2962-prepare-v1:source-files")["build.py"])};
store("2962-original876-v1:new-files",files);store("2962-original876-v1:new-payload",payload);store("2962-original876-v1:new-proofs",proofs);
text({files:Object.keys(payload).length,bytes:Object.values(payload).reduce((n,r)=>n+r.bytes,0),edits:proofs.map(p=>({path:p.basis_path,count:p.edits.length})),runall:pin(files["run-all.py"]),preparer:pin(files["original816/prepare-inputs.py"])});
