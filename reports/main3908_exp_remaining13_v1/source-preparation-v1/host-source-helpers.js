async function readH13(pin,tools,load,store){
 const U=new Function(load("H13R:U"))(),G=new Function(load("H13R:G")+";return gitBlobSha;")();
 const sha=typeof pin==="string"?pin:pin.blob_sha||pin.git_blob||pin.git_blob_sha1;
 if(!/^[0-9a-f]{40}$/.test(sha))throw Error("complete Git identity required");
 const cached=load("H13R:source:"+sha);
 if(cached){if(typeof pin!=="string"&&pin.bytes!==undefined&&(cached.pin.bytes!==pin.bytes||cached.pin.sha256!==pin.sha256))throw Error("cached pin mismatch");return cached;}
 let response;try{response=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:sha});}catch(thrown){store("H13R:read-failure:"+sha,{kind:"THROWN",request:{blob_sha:sha},complete_original_thrown:thrown});throw thrown;}
 store("H13R:response:"+sha,response);
 if(response.isError||typeof response.structuredContent?.content!=="string")throw {reason:"whole read unavailable",sha,response};
 const raw=response.structuredContent.content,actual={blob_sha:G(raw,U),...U.identity(raw)};
 if(actual.blob_sha!==sha||typeof pin!=="string"&&pin.bytes!==undefined&&(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256))throw {reason:"complete identity mismatch",pin,actual,response};
 const item={raw,pin:actual};store("H13R:source:"+sha,item);return item;
}

async function freezeH13(path,raw,tools,load,store){
 const U=new Function(load("H13R:U"))(),G=new Function(load("H13R:G")+";return gitBlobSha;")();
 if(typeof raw!=="string")throw Error("complete original text required");const pin={path,blob_sha:G(raw,U),...U.identity(raw)};
 if(pin.bytes>900000)throw Error("bounded SOURCE write needed");
 const key="H13R:write:"+path,old=load(key);
 if(old){if(old.status==="VERIFIED"&&old.raw===raw)return old.pin;throw Error("prior write exists; explicit readonly resolution required");}
 const state={status:"CREATE_SENT",pin,raw};store(key,state);
 let response;try{response=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"});}catch(thrown){state.status="UNKNOWN";state.complete_original_thrown=thrown;store(key,state);throw thrown;}
 state.complete_create_response=response;store(key,state);
 if(response.isError||response.structuredContent?.sha!==pin.blob_sha){state.status="UNKNOWN";store(key,state);throw {reason:"CREATE unknown",pin,response};}
 state.status="CREATE_RETURNED";store(key,state);
 const rd=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});state.complete_readback_response=rd;store(key,state);
 if(rd.isError||rd.structuredContent?.content!==raw){state.status="READBACK_INCOMPLETE";store(key,state);throw {reason:"readback incomplete",pin,rd};}
 state.status="VERIFIED";store(key,state);store("H13R:source:"+pin.blob_sha,{raw,pin});return pin;
}
