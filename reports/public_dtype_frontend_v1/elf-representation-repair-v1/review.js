function reviewPublicDtypeELFRepresentationFailure(input,derived,U){
"use strict";
let checks=0;const assertions=[];function need(ok,why){checks++;if(!ok)throw Error(why);assertions.push(why);}
const id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const source=path=>{const row=input.sources[path];need(row&&same(id(row.raw),row.identity),"whole source "+path);return row.raw;};
const common=source("tests/public_dtype_frontend_v1/common.py");
const elf=source("tests/public_dtype_shared_linker_v1/elf.py");
const builder=source("tools/current_runtime/public_dtype_object_runtime_v1/build.py");
const io=source("tools/current_runtime/public_dtype_sysv_v1/build.py");
const originalReader=source("tests/public_dtype_object_v1/readback.py");
const revised=derived.complete_outputs["tests/public_dtype_frontend_v1/common.py"];
function completeFunction(raw,name){const mark="def "+name+"(",at=raw.indexOf(mark);need(at>=0&&raw.indexOf(mark,at+mark.length)===-1,"unique whole function "+name);let end=raw.indexOf("\ndef ",at+1);if(end<0)end=raw.length;return raw.slice(at,end);}
const canonical=completeFunction(common,"canonical"),canonicalAfter=completeFunction(revised,"canonical");
need(canonical===canonicalAfter&&canonical.includes('return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)'),"unchanged complete canonical function keeps all keys and arrays");
const shared=completeFunction(elf,"shared_library");
const ret=shared.slice(shared.lastIndexOf("    return dict("));
const keys=[...ret.matchAll(/\b([A-Za-z_][A-Za-z_0-9]*)=/g)].map(m=>m[1]);
need(same(keys,["kind","machine","bytes","text_bytes","text_offset","dynamic_offset","exports","sections","program_headers","dynamic_tags","hash_words","zero_undefined_symbols","zero_external_relocations","complete_text_preserved","complete_file_read","GNU_RELRO_bytes","GNU_stack"]),"exact seventeen returned inspection fields");
for(const declaration of ['program_headers = [struct.unpack_from("<IIQQQQQQ",raw,64+56*i) for i in range(6)]','sections = [struct.unpack_from("<IIQQQQIIQQ",raw,shoff+64*i) for i in range(7)]','tags = [struct.unpack_from("<QQ",raw,dynamic+16*i) for i in range(6)]'])need(shared.includes(declaration),"nonempty original tuple row constructor "+declaration);
need(builder.includes('library_inspection = elf.shared_library(library_raw,object_raw)')&&builder.includes('inspection=library_inspection,production_bytes_from_HIA_only=True)')&&builder.includes('base.dump(output / "report.json",report)'),"complete builder writes its original inspection");
need(io.includes('raw = (json.dumps(value, sort_keys=True, allow_nan=False) + "\\n").encode()')&&io.includes('return json.loads(self.read(path))'),"original report uses complete JSON serialization/deserialization");
need(common.includes('source = inputs.json(runtime.parent / "report.json")')&&common.includes('inspection = modules["elf"].shared_library(library_raw, object_raw)'),"consumer compares fresh tuples to decoded arrays");
need(originalReader.includes('and declared["sha256"] == sha(library_raw) and same(declared["inspection"],inspection)')&&completeFunction(originalReader,"same").includes('json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False)'),"existing original readback already compares full canonical JSON");
const oldExpression='need(inspection == cold["library"]["inspection"], "whole original ELF inspection remains exact")',newExpression='need(canonical(inspection) == canonical(cold["library"]["inspection"]), "whole original ELF inspection remains exact")';
need(common.split(oldExpression).length===2&&revised===common.replace(oldExpression,newExpression),"only one actual production comparison changes");
const raw={};for(const [name,row] of Object.entries(input.official)){need(typeof row.raw==="string"&&same(id(row.raw),{bytes:row.origin.bytes,sha256:row.origin.sha256}),"whole official input "+name);raw[name]=row.raw;}
const run=JSON.parse(raw.run),jobs=JSON.parse(raw.jobs),artifacts=JSON.parse(raw.artifacts);
need(run.id===50490227220&&run.run_attempt===1&&run.head_sha===input.dtype_parent&&run.workflow_id===460369107&&run.status==="completed"&&run.conclusion==="failure","fixed actual failed run");
need(run.path===".github/workflows/hia-public-dtype-frontend.yml","fixed actual workflow path");
need(jobs.total_count===1&&jobs.jobs.length===1,"complete single original job list");
const job=jobs.jobs[0];need(job.id===155791054245&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual job bound to failed run");
const step=n=>job.steps.find(s=>s.number===n);
need(job.steps.filter(s=>s.conclusion==="failure").length===1&&step(28).conclusion==="failure"&&step(29).conclusion==="skipped","original step28 failure and step29 skipped remain");
for(let n=1;n<28;n++)need(step(n)&&step(n).conclusion==="success","official preceding step status only "+n);
need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole artifact roster");
const artifact=artifacts.artifacts[0];need(artifact.id===17313231563&&artifact.size_in_bytes===1476342027&&artifact.digest==="sha256:80af7ce1e7dc8ed61dbba8e604713b85f8e44ac342c46ab8e1b75638d5df59c9","exact artifact identity only, bytes not received");
need(artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"artifact original run/head");
const log=raw.whole_job_log;
need(id(log).bytes===220220&&id(log).sha256==="7b7b0f98249155f626dcad517d7af0a778d68dd9b3fbb5472ac7c93b5c074214","whole original 220220-byte log");
const traceAt=log.lastIndexOf("Traceback (most recent call last):");
need(traceAt>=0,"actual Python traceback present");
const tail=log.slice(traceAt),end=tail.indexOf("ValueError: public dtype complete join: whole original ELF inspection remains exact");
need(end>=0&&tail.includes('common.py", line 278, in review_case')&&tail.includes('run.py", line 79, in run')&&tail.includes(oldExpression),"exact actual first comparison failure");
const trace=tail.slice(0,end+"ValueError: public dtype complete join: whole original ELF inspection remains exact".length);
class PythonTuple{constructor(values){this.values=values;}}
const tuple=a=>new PythonTuple(a);
function jsonValue(v){if(v instanceof PythonTuple)return v.values.map(jsonValue);if(Array.isArray(v))return v.map(jsonValue);if(v===null||typeof v==="string"||typeof v==="boolean")return v;if(typeof v==="number"){if(!Number.isSafeInteger(v))throw Error("model integer bound");return v;}if(v&&Object.getPrototypeOf(v)===Object.prototype){const out={};for(const k of Object.keys(v).sort())out[k]=jsonValue(v[k]);return out;}throw Error("model type");}
const canon=v=>JSON.stringify(jsonValue(v));
function structuralEqual(a,b){if(a instanceof PythonTuple||b instanceof PythonTuple)return a instanceof PythonTuple&&b instanceof PythonTuple&&structuralEqual(a.values,b.values);if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>structuralEqual(v,b[i]));if(a&&b&&typeof a==="object"&&typeof b==="object"){const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return same(aa,bb)&&aa.every(k=>structuralEqual(a[k],b[k]));}return typeof a===typeof b&&a===b;}
const count=2,textBytes=32,strings=584,hashed=592,names=616,dynamic=8192,shoff=12288;
const inspection={kind:"ET_DYN",machine:"EM_X86_64",bytes:12736,text_bytes:textBytes,text_offset:4096,dynamic_offset:dynamic,exports:[{name:"a",value:4096,bytes:16},{name:"b",value:4112,bytes:16}],
 sections:[[0,0,0,0,0,0,0,0,0,0],[1,1,6,4096,4096,textBytes,0,0,16,0],[7,11,2,512,512,(count+1)*24,3,1,8,24],[15,3,2,strings,strings,5,0,0,1,0],[23,5,2,hashed,hashed,4*(count+4),2,0,4,4],[29,6,3,dynamic,dynamic,96,3,0,8,16],[38,3,0,0,names,48,0,0,1,0]].map(tuple),
 program_headers:[[1,4,0,0,0,4096,4096,4096],[1,5,4096,4096,4096,textBytes,textBytes,4096],[1,6,dynamic,dynamic,dynamic,4096,4096,4096],[2,6,dynamic,dynamic,dynamic,96,96,8],[0x6474e552,4,dynamic,dynamic,dynamic,4096,4096,1],[0x6474e551,6,0,0,0,0,0,16]].map(tuple),
 dynamic_tags:[[4,hashed],[5,strings],[6,512],[10,5],[11,24],[0,0]].map(tuple),hash_words:[1,3,1,0,2,0],zero_undefined_symbols:true,zero_external_relocations:true,complete_text_preserved:true,complete_file_read:true,GNU_RELRO_bytes:4096,GNU_stack:"RW-nonexecuting"};
need(same(Object.keys(inspection),keys),"complete controlled inspection field population equals source return");
const transported=JSON.parse(canon(inspection));
need(!structuralEqual(inspection,transported),"original direct typed equality rejects identical tuple/list transport");
need(canon(inspection)===canon(transported),"full canonical equality aligns only known tuple/list representation");
const controls=[];
function reject(label,path,operation){const changed=JSON.parse(canon(transported));operation(changed);need(canon(changed)!==canon(inspection),"reject full-inspection mismatch "+label);controls.push({label,path,changed_canonical_identity:id(canon(changed)),rejected:true});}
function leafPaths(v,path=[]){if(Array.isArray(v))return v.flatMap((x,i)=>leafPaths(x,path.concat(i)));if(v&&typeof v==="object")return Object.keys(v).flatMap(k=>leafPaths(v[k],path.concat(k)));return[{path,value:v}];}
for(const {path,value} of leafPaths(transported)){reject("changed scalar "+path.join("."),path,changed=>{let at=changed;for(const k of path.slice(0,-1))at=at[k];at[path[path.length-1]]=typeof value==="boolean"?!value:typeof value==="number"?value+1:value+"__changed";});}
for(const key of keys){reject("missing complete key "+key,[key],x=>{delete x[key];});}
reject("additional complete inspection key",["unexpected"],x=>{x.unexpected=true;});
for(const key of ["exports","sections","program_headers","dynamic_tags","hash_words"]){
 reject("ordered array swap "+key,[key],x=>{[x[key][0],x[key][1]]=[x[key][1],x[key][0]];});
 reject("truncated ordered array "+key,[key],x=>{x[key].pop();});
 reject("additional ordered array item "+key,[key],x=>{x[key].push(x[key][0]);});
}
for(const key of ["sections","program_headers","dynamic_tags"]){
 const row=key==="sections"?2:0;
 reject("tuple-row field order "+key,[key,row],x=>{[x[key][row][0],x[key][row][1]]=[x[key][row][1],x[key][row][0]];});
}
reject("missing nested export identity",["exports",0,"name"],x=>{delete x.exports[0].name;});
reject("additional nested export field",["exports",0,"unexpected"],x=>{x.exports[0].unexpected=0;});
const reordered=Object.fromEntries(Object.entries(transported).reverse());need(canon(reordered)===canon(inspection),"mapping insertion order is irrelevant while every value remains");
return{schema:"heptatorch.public-dtype-ELF-representation-failure-review.v1",status:"PASS_SOURCE_CAUSE_AND_FULL_FIELD_REJECTION_MODEL_ONLY",checks,complete_assertions:assertions,official:{run_id:run.id,job_id:job.id,attempt:run.run_attempt,head:run.head_sha,status:run.status,conclusion:run.conclusion,failed_step:step(28),skipped_step:step(29),artifact_id:artifact.id,artifact_bytes:artifact.size_in_bytes,artifact_digest:artifact.digest},complete_actual_traceback:trace,source_cause:{complete_inspection_return:ret,complete_canonical_function:canonical,complete_original_reader_same_function:completeFunction(originalReader,"same"),tuple_row_fields:[{field:"sections",rows:7,columns:10},{field:"program_headers",rows:6,columns:8},{field:"dynamic_tags",rows:6,columns:2}],original_direct_equality_fails_on_nonempty_tuple_vs_list_rows:true},controlled_representation_model:{scope:"Hosted JavaScript type-tagged tuple/list model of all seventeen source-return fields; not Python execution, not generated or received ELF",complete_transport_value:transported,whole_original_representation_rejected:true,canonical_whole_value_accepted:true,complete_different_field_rejections:controls,negative_controls:controls.length},original_failure_reclassified:false,full_job_log_received:true,actual_archive_bytes_received:false,actual_ELF_bytes_received:false,actual_inner_reports_received:false,Python_executed:false,native_executed:false,new_public_dtype_qualification:false,Tensor_execution_qualification:false};
}
