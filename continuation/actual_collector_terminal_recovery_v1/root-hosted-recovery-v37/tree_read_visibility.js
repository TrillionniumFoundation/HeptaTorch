function createResilientRootHelpers(T,load,store) {
  const B=load("Recovery:Bootstrap");
  const base=Function(B.create_helpers+";return createRootHelpers")()(T,load,store);
  const fetch=async args=>{
    const original=await T.mcp__codex_apps__github_fetch(args);
    if(!original.isError)return original;
    const match=args.url.match(/^https:\/\/api\.github\.com\/repos\/TrillionniumFoundation\/HeptaTorch\/git\/trees\/([a-f0-9]{40})$/);
    const errorText=JSON.stringify(original);
    if(!match||!errorText.includes("404"))return original;
    const result=await T.mcp__codex_apps__github_fetch({url:args.url+"?recursive=1"});
    if(result.isError)return original;
    const raw=result.structuredContent?.content;
    if(typeof raw!=="string")throw Error("missing complete recursive Git tree response");
    const value=JSON.parse(raw);
    if(value.sha!==match[1]||value.truncated||!Array.isArray(value.tree))throw Error("complete untruncated same-object tree response required");
    const direct=value.tree.filter(e=>!e.path.includes("/"));
    const derived=JSON.stringify({...value,tree:direct});
    store("R163:Publication:TreeReadFallback:"+match[1],{
      sha:match[1],original_endpoint_returned404:true,recursive_endpoint:args.url+"?recursive=1",
      complete_recursive_response:base.H.identity(raw),complete_recursive_entries:value.tree.length,
      complete_direct_entries:direct.length,direct_projection_identity:base.H.identity(derived),
      verified_Git_tree_reader_still_recomputes_entire_direct_tree_identity:true});
    return {...result,structuredContent:{...result.structuredContent,content:derived}};
  };
  const G=Function(B.git_code+";return createVerifiedGit")()(base.H,
    {fetch,createTree:a=>T.mcp__codex_apps__github_create_tree(a)},load,store);
  return {...base,G};
}
