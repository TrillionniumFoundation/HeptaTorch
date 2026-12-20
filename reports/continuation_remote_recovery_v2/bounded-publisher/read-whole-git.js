async function readWholeGit26(pin,tools,state,U,G,namespace){
const sha=typeof pin==="string"?pin:pin.blob_sha;
if(!/^[0-9a-f]{40}$/.test(sha))throw new Error("Invalid immutable Git identity");
let raw=state.get(namespace+":raw:"+sha);
if(typeof raw!=="string"){
const request={repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:sha};
const response=await tools.mcp__codex_apps__github_fetch_blob(request);
state.set(namespace+":complete-response:"+sha,{request,response});
raw=response?.structuredContent?.content??response?.structuredContent?.structuredContent?.content;
if(response?.isError||typeof raw!=="string")throw new Error("Complete immutable UTF8 body absent "+sha);
}
const identity=U.identity(raw);
if(G(raw)!==sha||(typeof pin!=="string"&&(identity.bytes!==pin.bytes||identity.sha256!==pin.sha256)))throw new Error("Complete immutable identity differs "+sha);
state.set(namespace+":raw:"+sha,raw);
return raw;
}