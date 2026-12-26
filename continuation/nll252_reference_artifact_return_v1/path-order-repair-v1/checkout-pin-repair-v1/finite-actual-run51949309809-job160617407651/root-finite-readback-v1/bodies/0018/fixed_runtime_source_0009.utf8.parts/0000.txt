#!/usr/bin/env node
"use strict";
// Eight tiny pure-contract regressions. Never construct the HOSTED factory.
const assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path");
const crypto=require("node:crypto"), {performance}=require("node:perf_hooks");
const METHODS=[
 "test_01_component_vectors",
 "test_02_unicode_codepoint_and_tuple_order_laws",
 "test_03_index_accepts_retainer_order_and_old_rejects",
 "test_04_runtime_string_sort_still_rejected",
 "test_05_snapshot_string_sort_still_rejected",
 "test_06_source_order_and_duplicates_still_rejected",
 "test_07_path_and_ancestor_guards_unchanged",
 "test_08_inverse_caps_unbound_and_incomplete_preserved"
];
const IDS=["blob_sha","bytes","sha256"];
const TOP=["runtime/READBACK.json","runtime/reference/REFERENCE.json",
 "runtime/reference/worker/REPORT.json","installation/pytorch-install.json",
 "installation/pytorch-reference-support-install.json","installation/pytorch-reference-wheel.whl"];
function identity(raw){
 return{blob_sha:crypto.createHash("sha1").update(Buffer.from("blob "+raw.length+"\0")).update(raw).digest("hex"),
  bytes:raw.length,sha256:crypto.createHash("sha256").update(raw).digest("hex")};
}
function checkedFile(repository,relative,maximum=1000000){
 assert.equal(typeof relative,"string");
 assert(relative.length&&!relative.startsWith("/")&&!relative.includes("\\")
  &&relative.split("/").every(p=>p&&p!=="."&&p!==".."));
 const filename=path.join(repository,relative);
 assert.equal(fs.realpathSync(filename),filename);
 const before=fs.lstatSync(filename,{bigint:true});
 assert(before.isFile()&&before.nlink===1n&&before.size<=BigInt(maximum));
 const raw=fs.readFileSync(filename),after=fs.lstatSync(filename,{bigint:true});
 for(const key of ["dev","ino","mode","nlink","size","mtimeNs","ctimeNs"])assert.equal(before[key],after[key]);
 assert.equal(BigInt(raw.length),before.size);
 const text=raw.toString("utf8");assert(Buffer.from(text,"utf8").equals(raw));
 return raw;
}
function namedFunction(source,name){
 const marks=[...source.matchAll(/^(?:async )?function(?:\*)?\s+([A-Za-z0-9_]+)\(/gm)];
 const hits=marks.filter(m=>m[1]===name);assert.equal(hits.length,1,"one fixed function "+name);
 const at=marks.findIndex(m=>m===hits[0]);assert(at+1<marks.length);
 return source.slice(hits[0].index,marks[at+1].index);
}
function isolatedHosted(source){
 const line=source.split("\n").find(s=>s.startsWith("const POLICY=")),cut=line.indexOf(", LIMITS=");
 assert(cut>0&&line.endsWith(";"));
 const policy=JSON.parse(line.slice("const POLICY=".length,cut));
 const limits=JSON.parse(line.slice(cut+", LIMITS=".length,-1));
 const names=["need","object","same","keys","id","eq","fields","count","identity",
              "relative","absolute","bigint","requiredRuntime","indexContract"];
 const hasComparator=source.includes("\nfunction comparePosixPathComponents(");
 if(hasComparator)names.splice(names.length-1,0,"comparePosixPathComponents");
 const bodies=names.map(name=>namedFunction(source,name)).join("\n");
 assert(!bodies.includes("function readAndSave("));
 assert(!bodies.includes("function createNLLReferenceArtifactHostedReadback("));
 assert(!bodies.includes("async function whole("));
 const selected=Function("H","POLICY","LIMITS",'"use strict";\nconst IDS=["blob_sha","bytes","sha256"];\n'
   +bodies+'\nreturn {indexContract,requiredRuntime,compare:'
   +(hasComparator?"comparePosixPathComponents":"null")+"};")(
    {utf8:s=>Buffer.from(s,"utf8")},policy,limits);
 return{...selected,policy,limits};
}
function tinyIndex(policy,fixtures){
 const repo="/fixture/repository",output="/fixture/nll252-reference-101-1",files=[],immutable=new Map();
 function add(member,filename,pin){
  files.push({member,path:filename,...Object.fromEntries(IDS.map(k=>[k,pin[k]])),
   mode:420,device:1,inode:files.length+1,uid:1,gid:1});
 }
 add("package/input.json",repo+"/"+policy.reference_input.path,policy.reference_input);
 for(const pin of policy.source20)add("source/"+pin.path,repo+"/"+pin.path,pin);
 for(const name of fixtures.runtime_order){
  const body=name===".hidden/empty"?Buffer.alloc(0):Buffer.from("tiny:"+name+"\n");
  add("runtime/"+name,output+"/"+name,identity(body));
 }
 for(const name of fixtures.snapshot_order){
  const pin={...identity(Buffer.from("snapshot:"+name+"\n")),mode:420};immutable.set(name,pin);
  add("installation/pytorch-reference-installed/"+name,
      repo+"/build/pytorch-reference-installed/"+name,pin);
 }
 const index={
  schema:"heptatorch.nll252.reference-only.complete-retention-index.v1",
  status:"RETAINED_ALL_PRESENT_ORIGINAL_BYTES",
  input:{...policy.reference_input,path:repo+"/"+policy.reference_input.path},
  files,file_count:files.length,full_file_bytes:files.reduce((n,x)=>n+x.bytes,0),
  required_top_level_missing:TOP.slice(),saved_independent_reader_status:null,
  original_bytes_reencoded:false,snapshot_modes_preserved:true,
  installed_environment_directory_duplicated:false,
  installed_environment_relation:"synthetic metadata only; no environment entity",
  console_is_complete_payload:false,native_qualification:false,
  numerical_comparison_performed:false,full_PyTorch_qualification:false
 };
 const receipt={
  archive:{path:"/fixture/nll252-reference-retained-101-1/reference-originals.tar.gz"},
  file_count:files.length,full_original_bytes:index.full_file_bytes,
  required_top_level_missing:TOP.slice(),saved_independent_reader_status:null,
  status:"SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER"
 };
 const target={run_id:101,run_attempt:1};
 const authorities={caseIDs:Array.from({length:252},(_,i)=>"fixture-case-"+String(i).padStart(3,"0")),immutable};
 return{index,receipt,target,authorities};
}
function reorderDomain(index,prefix,compare){
 const positions=index.files.map((r,i)=>r.member.startsWith(prefix)?i:-1).filter(i=>i>=0);
 const rows=positions.map(i=>index.files[i]).sort((a,b)=>compare(a.member,b.member));
 positions.forEach((position,i)=>{index.files[position]=rows[i];});
}
function recount(f){
 f.index.file_count=f.index.files.length;f.index.full_file_bytes=f.index.files.reduce((n,r)=>n+r.bytes,0);
 f.receipt.file_count=f.index.file_count;f.receipt.full_original_bytes=f.index.full_file_bytes;
}
function stringOrder(a,b){return a===b?0:a<b?-1:1;}
function exactError(message){return error=>error instanceof Error&&error.message==="reference-artifact-hosted: "+message;}
function main(){
 assert.equal(process.platform,"linux","tiny cross-language POSIX test runner");
 const args=process.argv.slice(2);assert.equal(args.length,6);
 const opts={};for(let i=0;i<args.length;i+=2){assert(["--repository","--input","--input-sha256"].includes(args[i]));assert(!(args[i] in opts));opts[args[i]]=args[i+1];}
 const repository=fs.realpathSync(opts["--repository"]),inputRaw=checkedFile(repository,opts["--input"],65536);
 const inputIdentity=identity(inputRaw);assert.equal(inputIdentity.sha256,opts["--input-sha256"]);
 const config=JSON.parse(inputRaw.toString("utf8"));
 assert.equal(config.schema,"heptatorch.nll252.path-order-repair.finite-input.v1");
 assert.deepEqual(config.javascript_methods,METHODS);
 const pins={...config.sources,...config.tests};assert.equal(new Set(Object.values(pins).map(p=>p.path)).size,Object.keys(pins).length);
 const sources={};
 for(const [name,pin]of Object.entries(pins)){
  const raw=checkedFile(repository,pin.path);
  assert.deepEqual(identity(raw),Object.fromEntries(IDS.map(k=>[k,pin[k]])));
  sources[name]=raw.toString("utf8");
 }
 const fixtures=JSON.parse(sources.fixtures),old=isolatedHosted(sources.hosted_before),fresh=isolatedHosted(sources.hosted_after);
 function fixture(){return tinyIndex(fresh.policy,fixtures);}
 function apply(f,useOld=false){
  const C=useOld?old:fresh;f.authorities.required=C.requiredRuntime(f.authorities.caseIDs);
  return C.indexContract(f.index,JSON.stringify(f.index)+"\n",f.receipt,f.target,f.authorities);
 }
 const tests={
  test_01_component_vectors(){
   for(const v of fixtures.vectors)assert.deepEqual(v.input.slice().sort(fresh.compare),v.expected,v.name);
   assert.notDeepEqual(fixtures.runtime_order.slice().sort(),fixtures.runtime_order);
  },
  test_02_unicode_codepoint_and_tuple_order_laws(){
   const names=fixtures.runtime_order;
   for(let i=0;i<names.length;i++)for(let j=0;j<names.length;j++){
    const actual=fresh.compare(names[i],names[j]);assert.equal(actual===0,i===j);
    if(i!==j)assert.equal(Math.sign(actual),i<j?-1:1);
   }
   assert.deepEqual(["\ue000/file","\u{10000}/file"].sort(),["\u{10000}/file","\ue000/file"]);
   assert(fresh.compare("\ue000/file","\u{10000}/file")<0);
   assert(fresh.compare("a","a/b")<0);
   assert(fresh.compare("e\u0301/file","\u00e9/file")<0);
   assert.equal(fresh.compare("a/file","a/file"),0);
  },
  test_03_index_accepts_retainer_order_and_old_rejects(){
   const f=fixture(),result=apply(f);
   assert.deepEqual(result.names,f.index.files.map(r=>r.member));
   assert.equal(result.snapshotComplete,true);assert.equal(result.declaredComplete,false);
   assert.throws(()=>apply(f,true),exactError("complete original retainer order"));
  },
  test_04_runtime_string_sort_still_rejected(){
   const f=fixture();reorderDomain(f.index,"runtime/",stringOrder);
   assert.throws(()=>apply(f),exactError("complete original retainer order"));
  },
  test_05_snapshot_string_sort_still_rejected(){
   const f=fixture();reorderDomain(f.index,"installation/pytorch-reference-installed/",stringOrder);
   assert.throws(()=>apply(f),exactError("complete original retainer order"));
  },
  test_06_source_order_and_duplicates_still_rejected(){
   let f=fixture();[f.index.files[1],f.index.files[2]]=[f.index.files[2],f.index.files[1]];
   assert.throws(()=>apply(f),exactError("complete original retainer order"));
   f=fixture();f.index.files.splice(1,0,{...f.index.files[0]});recount(f);
   assert.throws(()=>apply(f),exactError("unique original member domain"));
   f=fixture();f.index.files[0].sha256="0".repeat(64);
   assert.throws(()=>apply(f),exactError("whole fixed source descriptor"));
  },
  test_07_path_and_ancestor_guards_unchanged(){
   for(const bad of fixtures.invalid_relative){
    const f=fixture();f.index.files.find(r=>r.member.startsWith("runtime/")).member="runtime/"+bad;
    assert.throws(()=>apply(f),exactError("canonical relative path"));
   }
   const f=fixture();
   f.index.files.splice(21,0,{member:"runtime/a",path:"/fixture/nll252-reference-101-1/a",
      ...identity(Buffer.from("ancestor")),mode:420,device:1,inode:999,uid:1,gid:1});
   reorderDomain(f.index,"runtime/",fresh.compare);recount(f);
   assert.throws(()=>apply(f),exactError("no regular member is an ancestor"));
  },
  test_08_inverse_caps_unbound_and_incomplete_preserved(){
   for(const key of ["consumer","hosted"]){
    let current=sources[key+"_before"];
    for(const op of config.transformations[key]){
     assert.equal(current.split(op.before).length,2);current=current.replace(op.before,op.after);
    }
    assert.equal(current,sources[key+"_after"]);
    for(const op of config.transformations[key].slice().reverse()){
     assert.equal(current.split(op.after).length,2);current=current.replace(op.after,op.before);
    }
    assert.equal(current,sources[key+"_before"]);
   }
   assert.deepEqual(old.policy,fresh.policy);assert.deepEqual(old.limits,fresh.limits);
   assert.equal(fresh.limits.work_seconds,1200);assert.equal(fresh.limits.console_bytes,2097152);
   const ci=JSON.parse(sources.consumer_template),hi=JSON.parse(sources.hosted_template);
   assert.equal(ci.binding_status,"UNBOUND_NO_NETWORK");assert.equal(hi.binding_status,"UNBOUND_NO_CONSUMER_TARGET");
   assert.deepEqual(ci.program,config.sources.consumer_after);assert.deepEqual(hi.program,config.sources.hosted_after);
   for(const k of ["target","artifact","registration_source","retention_receipt_source"])assert.equal(ci[k],null);
   for(const k of ["registered_target","consumer_target","capture_spec","consumer_bound_input","consumer_workflow","persistence_prefix","capture"])assert.equal(hi[k],null);
   const f=fixture(),result=apply(f);assert.equal(result.declaredComplete,false);
   assert.equal(f.authorities.required.length,309);assert(result.missing.length>0);
   assert.equal(f.index.native_qualification,false);assert.equal(f.index.full_PyTorch_qualification,false);
   f.receipt.status="SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER";
   assert.throws(()=>apply(f),exactError("original retention status unchanged"));
  }
 };
 assert.deepEqual(Object.keys(tests),METHODS);
 const started=performance.now(),failures=[];let testsRun=0;
 for(const name of METHODS){
  testsRun++;
  try{tests[name]();process.stderr.write("ok "+name+"\n");}
  catch(error){failures.push({name,error:String(error.stack||error)});process.stderr.write("FAIL "+name+"\n"+String(error.stack||error)+"\n");}
 }
 const complete=testsRun===8&&failures.length===0;
 process.stdout.write(JSON.stringify({
  schema:"heptatorch.nll252.path-order-repair.finite-javascript-result.v1",
  status:complete?"PASS":"FAIL",tests_run:testsRun,expected_methods:METHODS,
  failures,skipped:0,expected_failures:0,unexpected_successes:0,
  source_files_verified:Object.keys(pins).length,full_source_bytes:Object.values(pins).reduce((n,p)=>n+p.bytes,0),
  input_identity:inputIdentity,elapsed_seconds:(performance.now()-started)/1000,
  production_consumer_executed:false,hosted_factory_executed:false,
  network_or_archive_accessed:false,actual_INDEX_observed:false,native_or_numerical_qualification:false
 })+"\n");
 process.exitCode=complete?0:1;
}
main();
