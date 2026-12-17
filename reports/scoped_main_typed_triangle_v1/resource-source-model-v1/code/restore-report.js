async function restore_resource_case(key) {
 const rawManifest=load("resource12CaseManifest:"+key);if(typeof rawManifest!=="string")throw Error("missing fixed manifest");
 const m=JSON.parse(rawManifest),identity=new Function(load("fast"))().identity,parts=[];
 let offset=0;
 for(const p of m.parts){const r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:p.blob}),text=r.structuredContent?.content;if(typeof text!=="string"||p.offset!==offset||identity(text).bytes!==p.bytes||identity(text).sha256!==p.sha256)throw Error("whole report part "+p.blob);parts.push(text);offset+=text.length;}
 const whole=parts.join("");if(JSON.stringify(identity(whole))!==JSON.stringify(m.whole))throw Error("whole resource result");
 store("resource12Case:"+key,whole);return{key,whole:m.whole,manifest:load("resource12CaseManifestBlob:"+key)};
}