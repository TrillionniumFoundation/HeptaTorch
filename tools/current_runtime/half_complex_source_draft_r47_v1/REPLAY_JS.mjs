#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {fileURLToPath} from "node:url";
const root=path.dirname(fileURLToPath(import.meta.url));
const hash=(algorithm,data)=>crypto.createHash(algorithm).update(data).digest("hex");
const pin=text=>{const bytes=Buffer.from(text,"utf8");return{bytes:bytes.length,sha256:hash("sha256",bytes),git_blob_sha1:hash("sha1",Buffer.concat([Buffer.from("blob "+bytes.length+"\0"),bytes]))};};
const read=name=>fs.readFileSync(path.join(root,name),"utf8");
const lock=JSON.parse(read("LOCK.json")),manifestRaw=read("PACKAGE_MANIFEST.json");
const mp=pin(manifestRaw);
for(const key of ["bytes","sha256"])if(mp[key]!==lock.manifest[key])throw Error("manifest identity");
const manifest=JSON.parse(manifestRaw);
if(Object.keys(manifest.files).length!==manifest.file_count)throw Error("manifest membership");
for(const[name,expected]of Object.entries(manifest.files)){
 if(path.isAbsolute(name)||name.split("/").some(x=>!x||x==="."||x===".."))throw Error("relative path");
 const actual=pin(read(name));
 for(const key of ["bytes","sha256","git_blob_sha1"])if(expected[key]!==actual[key])throw Error("file identity "+name);
}
function replayLocalModels(input,pin,b64){
 const fn=s=>new Function("return ("+s+")")();
 const lane=fn(input.lane_runner_source),exports=fn(input.export_guard_source),shared=fn(input.shared_runner_source),seeds=fn(input.seed_runner_source);
 const patch={additions:input.helper_bodies},contracts={rankn_to_copy_value:input.original_copy_value};
 const result={
  lane:lane(input.synthetic_rows,patch,contracts,input.model_source,input.memory_source,input.original_taddr),
  exports:exports(patch,input.model_source,input.memory_source,input.original_taddr),
  shared:shared(input.pure_shared_helper,input.helper_bodies.native_half_complex_owned_graph_type_admit_r47_v1,
    input.helper_bodies.normalization_cast_complex_owned_r47_v1,input.helper_bodies.normalization_cast_complex_type_r47_v1,
    input.model_source,pin,b64),
  seeds:seeds(input.original_failed_seed_records,input.seed_body,input.helper_bodies.normalization_cast_complex_type_r47_v1,input.model_source,input.memory_source)
 };
 for(const [key,row]of Object.entries(result))if(row.failures?.length)throw Error("local model failures "+key);
 const negatives=[];
 for(const control of input.negative_lane_controls){
  const old=input.helper_bodies[control.fn];
  if(old.split(control.before).length!==2)throw Error("negative mutation nonunique");
  const next=old.replace(control.before,control.after);
  if(JSON.stringify(pin(old))!==JSON.stringify(control.original)||JSON.stringify(pin(next))!==JSON.stringify(control.mutated))throw Error("negative mutation identity");
  const mutant={additions:{...input.helper_bodies,[control.fn]:next}};
  const report=lane(input.synthetic_rows,mutant,contracts,input.model_source,input.memory_source,input.original_taddr);
  if(report.failures.length!==control.difference_count||JSON.stringify(report.failures)!==JSON.stringify(control.complete_differences))throw Error("negative differences not reproduced");
  negatives.push({name:control.name,differences:report.failures.length,rejected:report.failures.length>0});
 }
 for(const control of input.negative_shared_controls){
  const old=input.helper_bodies.normalization_cast_complex_owned_r47_v1;
  if(old.split(control.before).length!==2)throw Error("negative shared mutation nonunique");
  const next=old.replace(control.before,control.after);let error=null;
  try{shared(input.pure_shared_helper,input.helper_bodies.native_half_complex_owned_graph_type_admit_r47_v1,next,input.helper_bodies.normalization_cast_complex_type_r47_v1,input.model_source,pin,b64);}
  catch(e){error=String(e);}
  if(error!==control.error)throw Error("negative shared rejection changed");
  negatives.push({name:control.name,error,rejected:true});
 }
 return {result,negatives};
}
const actual=replayLocalModels(JSON.parse(read("MODEL_INPUTS.json")),pin,b=>Buffer.from(b).toString("base64"));
const expected=JSON.parse(read("MODEL_EXPECTED.json"));
for(const key of Object.keys(actual.result)){
 if(JSON.stringify(actual.result[key])!==JSON.stringify(expected[key]))throw Error("model report mismatch "+key);
}
const si=JSON.parse(read("SOURCE_STRUCTURE_BODIES.json"));
const structure=new Function("return ("+read("SOURCE_STRUCTURE_CHECKER.js")+")")()(si.bodies,si.signature_inputs);
const recorded=JSON.parse(read("SOURCE_STRUCTURE_CHECK.json"));
for(const key of ["errors","unknown_calls","functions"])if(JSON.stringify(structure[key])!==JSON.stringify(recorded[key]))throw Error("source structure mismatch "+key);
process.stdout.write(JSON.stringify({
 status:"PASS_LOCAL_JS_MODELS_ONLY",
 counts:{forward:actual.result.lane.forward_raw,exports:actual.result.lane.export_raw,
         gradients:actual.result.lane.successful_gradient_steps,partition:actual.result.shared.checks,
         export_bounds:actual.result.exports.checks,seeds:actual.result.seeds.records.length},
 negatives:actual.negatives,
 source_structure_functions:structure.functions.length,
 HIA_parser:null,cold:null,native:null,original318:null
},null,2)+"\n");
