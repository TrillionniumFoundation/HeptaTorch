
function createSourceIO(tools,load,store,U,G) {
 const repo="TrillionniumFoundation/HeptaTorch";
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const check=(raw,p)=>{const q=identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(p[k]!==undefined&&q[k]!==p[k])throw Error("whole SOURCE "+k+" "+p.blob_sha);return q;};
 async function read(p,{cache=true}={}) {
  if(cache){const prior=load("CADR:raw:"+p.blob_sha);if(typeof prior==="string"){check(prior,p);return prior;}}
  const n=load("CADR:read-count")||0;store("CADR:read-count",n+1);let r;
  try{r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:p.blob_sha});}
  catch(e){store("CADR:read:"+n,{pin:p,thrown:e===undefined?{type:"undefined"}:e===null?{type:"null"}:{type:typeof e,name:e?.name,message:e?.message,stack:e?.stack}});throw e;}
  store("CADR:read:"+n,{pin:p,response:r});
  if(r.isError||typeof r.structuredContent?.content!=="string")throw Error("SOURCE full GET failed "+p.blob_sha);
  const raw=r.structuredContent.content;check(raw,p);store("CADR:raw:"+p.blob_sha,raw);store("CADR:pin:"+p.blob_sha,{...p,...identity(raw)});
  return raw;
 }
 async function freeze(path,raw) {
  if(typeof raw!=="string"||U.utf8(raw).length>900000)throw Error("bounded SOURCE freeze");
  const pin={path,...identity(raw)},key="CADR:write:"+path,prior=load(key);
  if(prior){if(prior.pin.blob_sha!==pin.blob_sha)throw Error("immutable SOURCE path conflict");if(prior.status==="PASS")return pin;throw Error("prior unknown SOURCE CREATE preserved "+pin.blob_sha);}
  const record={pin,complete_raw:raw,status:"ENTERED_CREATE_UNKNOWN"};store(key,record);
  let r;try{r=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,encoding:"utf-8",content:raw});}
  catch(e){record.thrown=e===undefined?{type:"undefined"}:e===null?{type:"null"}:{type:typeof e,name:e?.name,message:e?.message,stack:e?.stack};store(key,record);throw e;}
  record.complete_create_response=r;store(key,record);
  if(r.isError||r.structuredContent?.sha!==pin.blob_sha)throw Error("SOURCE CREATE unknown "+pin.blob_sha);
  const back=await read(pin,{cache:false});if(back!==raw)throw Error("SOURCE whole readback mismatch");
  record.status="PASS";store(key,record);
  const roster=load("CADR:frozen")||[];roster.push(pin);store("CADR:frozen",roster);return pin;
 }
 return {read,freeze,identity,check};
}
