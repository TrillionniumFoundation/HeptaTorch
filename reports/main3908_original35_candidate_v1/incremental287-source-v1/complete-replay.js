async function replayMain3908Incremental287Ready(ready, readBlobRawString, U) {
"use strict";
if (ready.schema !== "heptatorch.main3908.original35.incremental287.ready.v1") throw Error("exact Ready schema");
if (typeof readBlobRawString !== "function" || typeof U.identity !== "function") throw Error("complete readonly inputs");
const cache=new Map(), reads=[];
let Git=null, UTF8=null;
const id=raw=>U.identity(raw);
function assertPin(pin) {
 if (!pin || !/^[a-f0-9]{40}$/.test(pin.blob_sha) || !/^[a-f0-9]{64}$/.test(pin.sha256) ||
     !Number.isSafeInteger(pin.bytes) || pin.bytes<0 || pin.bytes>1048576) throw Error("bounded exact whole source pin");
}
function match(raw,pin,label) {
 assertPin(pin);
 if (typeof raw!=="string") throw Error("readBlobRawString must return complete raw string "+label);
 const got=id(raw);
 if (got.bytes!==pin.bytes || got.sha256!==pin.sha256) throw Error("whole source identity "+label);
 if (Git && Git.gitBlob(UTF8.encode(raw))!==pin.blob_sha) throw Error("whole Git identity "+label);
 return raw;
}
async function read(pin,label) {
 assertPin(pin);
 if (cache.has(pin.blob_sha)) return match(cache.get(pin.blob_sha),pin,label);
 const raw=match(await readBlobRawString(pin.blob_sha),pin,label);
 cache.set(pin.blob_sha,raw); reads.push({role:label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
 return raw;
}
const identityRaw=await read(ready.identity_factory,"complete identity factory");
const ownU=new Function(identityRaw)();
const utf8Raw=await read(ready.strict_utf8,"complete strict UTF8");
UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();
const gitRaw=await read(ready.git_identity,"complete Git blob identity");
Git=new Function("return ("+gitRaw+");")()(UTF8);
for (const row of reads) match(cache.get(row.blob_sha),row,row.role);
if (JSON.stringify(ownU.identity(identityRaw))!==JSON.stringify(U.identity(identityRaw))) throw Error("supplied identity interface");
const inputRaw=await read(ready.complete_input,"complete fixed source input");
const input=JSON.parse(inputRaw);
const reviewerRaw=await read(ready.complete_reviewer,"complete source reviewer");
const expectedRaw=await read(ready.complete_expected_result,"complete author source result");
const material={generator:await read(input.generator,"complete unchanged source deriver"),components:{},ledger:"",dependencies:{}};
if (!Array.isArray(input.components)||input.components.length!==7 ||
    !Array.isArray(input.complete_original_sources)||input.complete_original_sources.length!==13) throw Error("complete seven components and thirteen original files");
const originalPairs=new Set();
for (const row of input.complete_original_sources) {
 const key=row.component+"\0"+row.key;
 if (originalPairs.has(key)||row.ref!==input.canonical_parent) throw Error("unique fixed-parent original");
 originalPairs.add(key);
}
for (const c of input.components) {
 const m={input:await read(c.input,c.name+" complete input"),result:await read(c.result,c.name+" complete result"),originals:{},files:{}};
 const original=JSON.parse(m.input);
 for (const [key,before] of Object.entries(original.originals)) {
  const rows=input.complete_original_sources.filter(r=>r.component===c.name&&r.key===key);
  if (rows.length!==1||rows[0].path!==before.path||rows[0].bytes!==before.identity.bytes||rows[0].sha256!==before.identity.sha256) throw Error("original mapping "+c.name+"/"+key);
  m.originals[key]=await read(rows[0],c.name+" complete original "+key);
  if (m.originals[key]!==before.raw) throw Error("original embedded source differs from Git "+c.name+"/"+key);
 }
 for (const row of c.files) m.files[row.path]=await read(row,"complete production "+row.path);
 material.components[c.name]=m;
}
material.ledger=await read(input.ledger,"complete exact runtime source ledger");
for (const row of [...input.original_dependencies,...input.prior_scope_dependencies]) {
 const raw=await read(row,"complete existing dependency "+row.path);
 if (Object.hasOwn(material.dependencies,row.path)&&material.dependencies[row.path]!==raw) throw Error("duplicate dependency path differs");
 material.dependencies[row.path]=raw;
}
const review=new Function(reviewerRaw+"\nreturn reviewMain3908Incremental287;")();
const observed=review(input,material,U), raw=JSON.stringify(observed,null,2)+"\n";
match(raw,ready.complete_expected_result,"complete reproduced source result");
if (raw!==expectedRaw) throw Error("complete source result bytes");
if (observed.checks!==411||observed.exact_edits!==108||observed.unchanged_complete_top_level_blocks!==94||
    observed.production_files.length!==14||observed.comparisons!==287||observed.runtime_qualified!==false) throw Error("exact bounded SOURCE scope");
return {
 schema:"heptatorch.main3908.original35.incremental287.fresh-source-replay.v1",
 status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
 complete_original_input:ready.complete_input,
 complete_reviewer:ready.complete_reviewer,
 complete_source_result:ready.complete_expected_result,
 source_review:observed,
 complete_fresh_reads:reads,
 unique_complete_blobs:reads.length,
 complete_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),
 previous_68_production_paths_modified:false,
 actual_CPythons_executed:0,
 native_processes_executed:0,
 Torch_executed:false,
 whole_archive_read:false,
 complete_original35_runtime_qualified:false,
 remaining_groups:{resource7:7,generator131:131}
};
}
