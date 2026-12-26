function createReferenceArtifactNoCacheIO(H, T, options) {
"use strict";
const REPOSITORY = "TrillionniumFoundation/HeptaTorch";
const MAX_PHYSICAL_BYTES = 1048576;
const FIXED_WHEEL = {"original":{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},"manifest":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/fixed-wheel-anchor-v1/complete-original-wheel-manifest.json.complete-manifest.json","blob_sha":"472013b13b0d6c972a099a6e6fd4b4d3e79eb4c3","bytes":3020,"sha256":"1124bd59c5206d6b7e6b11b2e21579863bcd1626d98e7af555189d4e250c34c3"},"logical_path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/fixed-wheel-anchor-v1/complete-original-wheel-manifest.json"};
const policy = Object.freeze({raw_body_cache_bytes:0,functions_store_evidence_bodies:false});
const counts = {Git_blob_GETs:0,Git_blob_CREATEs:0,whole_source_part_reconstructions:0};
function need(ok,message){if(!ok)throw Error("reference-artifact-no-cache-IO: "+message);}
function sameID(a,b){return !!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
function samePin(a,b){return sameID(a,b)&&a.path===b.path;}
function validPath(path){return typeof path==="string"&&path!==""&&!path.startsWith("/")&&!path.includes("\\")&&!path.includes("\0")&&path.split("/").every(s=>s!==""&&s!=="."&&s!=="..");}
function pin(p){need(p&&validPath(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete immutable relative four-field pin");}
need(H&&typeof H.identity==="function"&&typeof H.utf8==="function"&&T&&typeof T.fetch==="function"&&typeof T.create==="function","explicit identity and Git blob capabilities only");
need(options&&Array.isArray(options.write_prefixes)&&options.write_prefixes.length>0&&options.write_prefixes.length<=2,"exact caller capture and preservation write scopes");
const prefixes=options.write_prefixes.slice();
for(const prefix of prefixes)need(typeof prefix==="string"&&prefix.startsWith("continuation/")&&prefix.endsWith("/")&&validPath(prefix.slice(0,-1)),"canonical continuation write prefix");
need(new Set(prefixes).size===prefixes.length,"distinct exact write scopes");
async function physicalRead(p){
 pin(p);need(p.bytes<=MAX_PHYSICAL_BYTES,"logical aggregate requires its published physical carrier");
 counts.Git_blob_GETs++;
 const response=await T.fetch({repository_full_name:REPOSITORY,blob_sha:p.blob_sha});
 need(response&&!response.isError&&typeof response.structuredContent?.content==="string","complete Git blob UTF8 response");
 const raw=response.structuredContent.content;
 need(sameID(H.identity(raw),p),"full returned Git blob three-identity equality");
 return raw;
}
async function read(p){
 pin(p);
 if(p.bytes<=MAX_PHYSICAL_BYTES)return await physicalRead(p);
 need(samePin(p,FIXED_WHEEL.original),"only unchanged fixed SOURCE wheel manifest has a large-source carrier");
 const manifestRaw=await physicalRead(FIXED_WHEEL.manifest),manifest=JSON.parse(manifestRaw);
 need(manifest.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&manifest.logical_path===FIXED_WHEEL.logical_path&&sameID(manifest.whole_identity,p)&&manifest.whole_forward_join_verified===true&&manifest.partial_body_not_substituted===true,"complete published fixed SOURCE manifest");
 need(Array.isArray(manifest.parts)&&manifest.parts.length===6,"six fixed original SOURCE parts");
 let raw="",offset=0;
 for(let ordinal=0;ordinal<manifest.parts.length;ordinal++){
  const row=manifest.parts[ordinal];
  need(row&&row.ordinal===ordinal&&row.byte_offset===offset&&row.pin.path===FIXED_WHEEL.logical_path+".parts/"+String(ordinal).padStart(4,"0")+".txt"&&row.pin.bytes>0&&row.pin.bytes<=400000,"exact ordered SOURCE part path and bound");
  const part=await physicalRead(row.pin);raw+=part;offset+=row.pin.bytes;
 }
 need(offset===p.bytes&&sameID(H.identity(raw),p),"entire original SOURCE identity after physical join");
 counts.whole_source_part_reconstructions++;
 return raw;
}
async function put(path,raw){
 need(validPath(path)&&prefixes.some(prefix=>path.startsWith(prefix)),"write must remain inside the exact caller capture or preservation scope");
 need(typeof raw==="string","complete UTF8 or explicit ASCII base64 carrier");
 const p={path,...H.identity(raw)};pin(p);
 need(p.bytes<=MAX_PHYSICAL_BYTES,"caller must split complete output before CREATE");
 counts.Git_blob_CREATEs++;
 const response=await T.create({repository_full_name:REPOSITORY,content:raw,encoding:"utf-8"});
 need(response&&!response.isError&&response.structuredContent?.sha===p.blob_sha,"CREATE returned the exact computed Git blob");
 // Deliberately no GET here: the reader awaits its external durable onSeal
 // before the complete readback. No body is stored in a map or global store.
 return p;
}
function forCapture(onSeal){
 need(typeof onSeal==="function","capture needs its own immediate pin journal");
 return Object.freeze({evidence_cache_policy:policy,read,
  put:async(path,raw)=>{
   const p=await put(path,raw);
   await onSeal({kind:"original-capture-physical-pin",pin:p});
   const got=await read(p);
   need(got===raw,"complete journal-first capture write readback");
   return p;
  },
  json:async(path,value)=>{
   const raw=JSON.stringify(value,null,2)+"\n",p=await put(path,raw);
   await onSeal({kind:"original-capture-physical-pin",pin:p});
   const got=await read(p);
   need(got===raw,"complete journal-first capture JSON readback");
   return p;
  }});
}
return Object.freeze({evidence_cache_policy:policy,read,put,forCapture,stats:()=>({...counts})});
}
function createReferenceArtifactMetadataOnlyCaptureStore(rootLoad,rootStore) {
"use strict";
if(typeof rootLoad!=="function"||typeof rootStore!=="function")throw Error("explicit root metadata store required");
const blocked=/^R309:Job(?:CaptureResponse|TerminalRaw):/;
return Object.freeze({
 load:key=>blocked.test(key)?undefined:rootLoad(key),
 store:(key,value)=>{
  if(blocked.test(key))return rootStore(key,{raw_body_cache_omitted:true,reason:"complete originals are preserved in immutable Git physical files",evidence_cache_policy:{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}});
  return rootStore(key,value);
 }
});
}
