async function readWholeGit41(p,tools,state,U,G,namespace){
 if(!p||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>16777216||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("complete bounded immutable source pin required");
 const repository=p.repository||state.get("repo"),key="Recovery41:raw:"+repository+":"+p.blob_sha;
 const existing=state.get(key);
 function verify(raw){if(typeof raw!=="string")throw Error("whole original blob text required");const id=U.identity(raw);if(id.bytes!==p.bytes||id.sha256!==p.sha256||G(raw,U)!==p.blob_sha)throw Error("complete byte extent/SHA/Git identity mismatch "+p.blob_sha);return raw;}
 if(existing!==undefined)return verify(existing);
 const r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repository,blob_sha:p.blob_sha});
 state.set(namespace+":complete-response:"+p.blob_sha,r);
 if(r?.isError){const e=new Error("immutable source GET failed; no automatic retry");e.complete_original_response=r;e.expected=p;throw e;}
 const raw=verify(r?.structuredContent?.content);state.set(key,raw);return raw;
}