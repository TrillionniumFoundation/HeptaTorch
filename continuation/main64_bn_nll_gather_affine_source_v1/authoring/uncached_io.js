function createUncachedSourceConstructionIO(T,H){
 "use strict";
 const repo="TrillionniumFoundation/HeptaTorch",stats={complete_gets:0,complete_get_bytes:0,created_blobs:0,created_bytes:0,body_cache_used:false},pins={};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function read(p){
  if(!p||!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>1048576)throw Error("bounded whole Git blob required");
  const r=await T.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:p.blob_sha});
  if(r.isError)throw Error("whole Git blob GET failed "+p.blob_sha);
  const raw=r.structuredContent?.content;
  if(typeof raw!=="string"||!same(H.identity(raw),p))throw Error("complete uncached Git identity mismatch "+p.blob_sha);
  stats.complete_gets++;stats.complete_get_bytes+=p.bytes;pins[p.blob_sha]={blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  return raw;
 }
 async function put(path,raw){
  const p={path,...H.identity(raw)};
  if(p.bytes>1048576)throw Error("physical artifact must be split before CREATE");
  const r=await T.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:raw,encoding:"utf-8"});
  if(r.isError||r.structuredContent?.sha!==p.blob_sha)throw Error("immutable CREATE mismatch "+path);
  if(await read(p)!==raw)throw Error("whole immutable readback mismatch "+path);
  stats.created_blobs++;stats.created_bytes+=p.bytes;
  return p;
 }
 return {read,put,stats,identity_roster:pins};
}
